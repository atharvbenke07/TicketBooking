import base64
import io
import uuid

import qrcode

from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib.auth import get_user_model
from django.db import transaction
from django.db.models import Sum
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from bookings.models import Booking, BookingSeat, Ticket, Cancellation
from movies.models import Movie
from shows.models import Show, ShowSeat
from payments.models import Payment


# ==========================================================
# MY BOOKINGS
# ==========================================================

def my_bookings(request):

    if not request.user.is_authenticated:
        return redirect("login")

    bookings = Booking.objects.filter(
        user=request.user
    ).select_related(
        "show",
        "show__movie",
        "show__screen",
        "show__screen__theatre"
    ).prefetch_related(
        "booking_seats",
        "booking_seats__show_seat",
        "ticket"
    ).order_by("-id")

    for booking in bookings:

        try:
            ticket = booking.ticket

            qr = qrcode.make(str(ticket.ticket_number))
            buffer = io.BytesIO()
            qr.save(buffer, format="PNG")

            qr_base64 = base64.b64encode(
                buffer.getvalue()
            ).decode()

            booking.qr_code_data = "data:image/png;base64," + qr_base64

        except Ticket.DoesNotExist:
            booking.qr_code_data = None

    return render(
        request,
        "bookings/my_bookings.html",
        {"bookings": bookings}
    )


# ==========================================================
# MOVIE SHOWS
# ==========================================================

def movie_shows(request, movie_id):

    movie = get_object_or_404(Movie, id=movie_id)

    shows = Show.objects.filter(
        movie=movie,
        is_active=True
    ).select_related(
        "screen",
        "screen__theatre"
    ).order_by("start_time")

    return render(
        request,
        "bookings/movie_shows.html",
        {
            "movie": movie,
            "shows": shows,
        }
    )


# ==========================================================
# SELECT SEATS AND CREATE BOOKING
# ==========================================================

@login_required
def select_seats(request, show_id):

    show = get_object_or_404(
        Show.objects.select_related("movie", "screen"),
        id=show_id,
        is_active=True
    )

    show_seats = ShowSeat.objects.filter(
        show=show
    ).select_related("seat").order_by(
        "seat__row",
        "seat__number"
    )

    prices = {
        pricing.category: pricing.price
        for pricing in show.prices.all()
    }

    if request.method == "POST":

        selected_seat_ids = request.POST.getlist("seat_ids")

        if not selected_seat_ids:
            selected_seat_ids = request.POST.getlist("selected_seats")

        if not selected_seat_ids:
            messages.error(request, "Please select at least one seat.")
            return redirect(
                "bookings:select_seats",
                show_id=show.id
            )

        with transaction.atomic():

            selected_seats = list(
                ShowSeat.objects.select_for_update().filter(
                    show=show,
                    id__in=selected_seat_ids,
                    is_booked=False
                ).select_related("seat")
            )

            if len(selected_seats) != len(set(selected_seat_ids)):
                messages.error(
                    request,
                    "Some selected seats are unavailable. Please select again."
                )
                return redirect(
                    "bookings:select_seats",
                    show_id=show.id
                )

            total_amount = 0

            for show_seat in selected_seats:

                category = show_seat.seat.category.lower()

                seat_price = prices.get(category)

                if seat_price is None:
                    messages.error(
                        request,
                        f"Price not configured for {category} seats."
                    )
                    return redirect(
                        "bookings:select_seats",
                        show_id=show.id
                    )

                total_amount += seat_price

            booking = Booking.objects.create(
                user=request.user,
                show=show,
                status="pending",
                total_amount=total_amount
            )

            for show_seat in selected_seats:

                category = show_seat.seat.category.lower()

                BookingSeat.objects.create(
                    booking=booking,
                    show_seat=show_seat,
                    price=prices[category]
                )

                show_seat.is_booked = True
                show_seat.save(update_fields=["is_booked"])

            Payment.objects.create(
                booking=booking,
                amount=total_amount,
                status="pending"
            )

        return redirect(
            "payments:payment_page",
            booking_id=booking.id
        )

    return render(
        request,
        "bookings/select_seats.html",
        {
            "show": show,
            "show_seats": show_seats,
            "prices": prices,
        }
    )


# ==========================================================
# CANCEL BOOKING
# ==========================================================

@login_required
def cancel_booking(request, booking_id):

    booking = get_object_or_404(
        Booking,
        id=booking_id,
        user=request.user
    )

    if request.method != "POST":
        return redirect("bookings:my_bookings")

    if booking.status == "cancelled":

        messages.warning(
            request,
            "This booking is already cancelled."
        )

        return redirect("bookings:my_bookings")

    if booking.status == "confirmed":

        messages.error(
            request,
            "Confirmed booking cancellation is not enabled here."
        )

        return redirect("bookings:my_bookings")

    with transaction.atomic():

        booking.status = "cancelled"
        booking.save(update_fields=["status"])

        booking_seats = BookingSeat.objects.filter(
            booking=booking
        ).select_related("show_seat")

        for booking_seat in booking_seats:

            show_seat = booking_seat.show_seat
            show_seat.is_booked = False
            show_seat.save(update_fields=["is_booked"])

        Cancellation.objects.create(
            booking=booking,
            reason="Cancelled by user"
        )

        try:
            payment = booking.payment

            if payment.status == "pending":
                payment.status = "failed"
                payment.save(update_fields=["status"])

        except Payment.DoesNotExist:
            pass

    messages.success(
        request,
        "Booking cancelled successfully."
    )

    return redirect("bookings:my_bookings")


# ==========================================================
# DOWNLOAD PDF TICKET
# ==========================================================

@login_required
def download_ticket_pdf(request, booking_id):

    from reportlab.lib.pagesizes import A4
    from reportlab.lib import colors
    from reportlab.lib.units import mm
    from reportlab.pdfgen import canvas

    booking = get_object_or_404(
        Booking.objects.select_related(
            "user",
            "show",
            "show__movie",
            "show__screen",
            "show__screen__theatre"
        ).prefetch_related(
            "booking_seats",
            "booking_seats__show_seat",
            "booking_seats__show_seat__seat"
        ),
        id=booking_id,
        user=request.user,
        status="confirmed"
    )

    try:
        ticket = booking.ticket
    except Ticket.DoesNotExist:
        messages.error(request, "Ticket not found.")
        return redirect("bookings:my_bookings")

    buffer = io.BytesIO()

    pdf = canvas.Canvas(
        buffer,
        pagesize=A4
    )

    width, height = A4

    # Heading
    pdf.setFillColor(colors.HexColor("#212529"))
    pdf.setFont("Helvetica-Bold", 24)
    pdf.drawCentredString(
        width / 2,
        height - 35 * mm,
        "CINEBOOK"
    )

    pdf.setFont("Helvetica", 12)
    pdf.drawCentredString(
        width / 2,
        height - 45 * mm,
        "Movie Ticket"
    )

    pdf.setStrokeColor(colors.HexColor("#0d6efd"))
    pdf.line(
        20 * mm,
        height - 50 * mm,
        width - 20 * mm,
        height - 50 * mm
    )

    # Movie details
    pdf.setFont("Helvetica-Bold", 18)
    pdf.drawString(
        20 * mm,
        height - 65 * mm,
        str(booking.show.movie)
    )

    pdf.setFont("Helvetica", 12)

    theatre = booking.show.screen.theatre
    screen = booking.show.screen

    details = [
        f"Theatre: {theatre.name}",
        f"Screen: {screen.name}",
        f"Date: {booking.show.start_time.strftime('%d %b %Y')}",
        f"Time: {booking.show.start_time.strftime('%I:%M %p')}",
        f"Booking ID: {booking.id}",
        f"Ticket Number: {ticket.ticket_number}",
    ]

    y = height - 80 * mm

    for detail in details:

        pdf.drawString(
            20 * mm,
            y,
            detail
        )

        y -= 10 * mm

    # Seats
    pdf.setFont("Helvetica-Bold", 13)
    pdf.drawString(
        20 * mm,
        y - 5 * mm,
        "Seats:"
    )

    y -= 15 * mm

    pdf.setFont("Helvetica", 12)

    seat_names = []

    for booking_seat in booking.booking_seats.all():

        seat = booking_seat.show_seat.seat

        seat_names.append(
            f"{seat.row}{seat.number}"
        )

    pdf.drawString(
        20 * mm,
        y,
        ", ".join(seat_names)
    )

    y -= 15 * mm

    pdf.setFont("Helvetica-Bold", 14)

    pdf.drawString(
        20 * mm,
        y,
        f"Total Amount: Rs. {booking.total_amount}"
    )

    # QR Code
    qr = qrcode.make(
        str(ticket.ticket_number)
    )

    qr_buffer = io.BytesIO()
    qr.save(qr_buffer, format="PNG")
    qr_buffer.seek(0)

    from reportlab.lib.utils import ImageReader

    pdf.drawImage(
        ImageReader(qr_buffer),
        width - 55 * mm,
        30 * mm,
        width=35 * mm,
        height=35 * mm
    )

    pdf.setFont("Helvetica", 9)

    pdf.drawString(
        20 * mm,
        25 * mm,
        "Please present this ticket at the cinema entrance."
    )

    pdf.save()

    buffer.seek(0)

    response = HttpResponse(
        buffer.getvalue(),
        content_type="application/pdf"
    )

    response["Content-Disposition"] = (
        f'attachment; filename="ticket_{booking.id}.pdf"'
    )

    return response


# ==========================================================
# STAFF TICKET VERIFICATION AND CHECK-IN
# ==========================================================

@staff_member_required
def verify_ticket(request):

    ticket_number = request.POST.get(
        "ticket_number",
        request.GET.get("ticket_number", "")
    ).strip()

    ticket = None
    error_message = None
    success_message = None

    if ticket_number:

        try:

            ticket = Ticket.objects.select_related(
                "booking",
                "booking__user",
                "booking__show",
                "booking__show__movie",
                "booking__show__screen",
                "booking__show__screen__theatre"
            ).get(
                ticket_number=ticket_number
            )

        except Ticket.DoesNotExist:

            error_message = "Ticket not found."

    if request.method == "POST" and ticket:

        if "check_in" in request.POST:

            with transaction.atomic():

                ticket = Ticket.objects.select_for_update().select_related(
                    "booking"
                ).get(
                    id=ticket.id
                )

                booking = ticket.booking

                try:
                    payment = booking.payment
                    payment_status = payment.status
                except Payment.DoesNotExist:
                    payment_status = None

                if booking.status != "confirmed":

                    error_message = "Booking is not confirmed."

                elif payment_status != "success":

                    error_message = "Payment is not successful."

                elif ticket.checked_in:

                    error_message = "This ticket has already been checked in."

                else:

                    ticket.checked_in = True
                    ticket.checked_in_at = timezone.now()

                    ticket.save(
                        update_fields=[
                            "checked_in",
                            "checked_in_at"
                        ]
                    )

                    success_message = "Ticket check-in successful."

    context = {
        "ticket": ticket,
        "ticket_number": ticket_number,
        "error_message": error_message,
        "success_message": success_message,
    }

    return render(
        request,
        "bookings/verify_ticket.html",
        context
    )


# ==========================================================
# ADMIN DASHBOARD ANALYTICS
# ==========================================================

@staff_member_required
def admin_dashboard(request):

    User = get_user_model()

    total_bookings = Booking.objects.count()

    confirmed_bookings = Booking.objects.filter(
        status="confirmed"
    ).count()

    cancelled_bookings = Booking.objects.filter(
        status="cancelled"
    ).count()

    pending_bookings = Booking.objects.filter(
        status="pending"
    ).count()

    total_movies = Movie.objects.count()

    total_customers = User.objects.filter(
        is_staff=False,
        is_superuser=False
    ).count()

    total_revenue = Booking.objects.filter(
        status="confirmed"
    ).aggregate(
        total=Sum("total_amount")
    )["total"] or 0

    recent_bookings = Booking.objects.select_related(
        "user",
        "show",
        "show__movie"
    ).order_by("-id")[:10]

    context = {
        "total_bookings": total_bookings,
        "confirmed_bookings": confirmed_bookings,
        "cancelled_bookings": cancelled_bookings,
        "pending_bookings": pending_bookings,
        "total_movies": total_movies,
        "total_customers": total_customers,
        "total_revenue": total_revenue,
        "recent_bookings": recent_bookings,
    }

    return render(
        request,
        "bookings/admin_dashboard.html",
        context
    )