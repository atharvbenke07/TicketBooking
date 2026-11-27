import uuid

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.shortcuts import render, get_object_or_404, redirect

from bookings.models import Booking, Ticket
from shows.models import ShowSeat
from .models import Payment


@login_required
def payment_page(request, booking_id):

    booking = get_object_or_404(
        Booking.objects.select_related(
            "show",
            "show__movie",
        ),
        id=booking_id,
        user=request.user,
    )

    payment = get_object_or_404(
        Payment,
        booking=booking,
    )

    if payment.status != "pending" or booking.status != "pending":
        messages.info(
            request,
            "This payment has already been processed.",
        )
        return redirect("bookings:my_bookings")

    return render(
        request,
        "payments/payment_page.html",
        {
            "booking": booking,
            "payment": payment,
        },
    )


@login_required
def payment_success(request, booking_id):

    if request.method != "POST":
        return redirect(
            "payments:payment_page",
            booking_id=booking_id,
        )

    with transaction.atomic():

        booking = get_object_or_404(
            Booking.objects.select_for_update(),
            id=booking_id,
            user=request.user,
        )

        payment = get_object_or_404(
            Payment.objects.select_for_update(),
            booking=booking,
        )

        # Prevent duplicate payment processing
        if (
            payment.status != "pending"
            or booking.status != "pending"
        ):
            messages.error(
                request,
                "This payment cannot be processed.",
            )
            return redirect("bookings:my_bookings")

        # Update payment status
        payment.status = "success"
        payment.save(
            update_fields=["status"],
        )

        # Confirm booking
        booking.status = "confirmed"
        booking.save(
            update_fields=["status"],
        )

        # Generate ticket
        Ticket.objects.get_or_create(
            booking=booking,
            defaults={
                "ticket_number": (
                    f"TKT-{uuid.uuid4().hex[:12].upper()}"
                ),
            },
        )

    messages.success(
        request,
        "Demo payment successful! Your booking is confirmed.",
    )

    return redirect("bookings:my_bookings")


@login_required
def payment_fail(request, booking_id):

    if request.method != "POST":
        return redirect(
            "payments:payment_page",
            booking_id=booking_id,
        )

    with transaction.atomic():

        booking = get_object_or_404(
            Booking.objects.select_for_update(),
            id=booking_id,
            user=request.user,
        )

        payment = get_object_or_404(
            Payment.objects.select_for_update(),
            booking=booking,
        )

        if (
            payment.status != "pending"
            or booking.status != "pending"
        ):
            messages.error(
                request,
                "This payment cannot be cancelled.",
            )
            return redirect("bookings:my_bookings")

        # Mark payment as failed
        payment.status = "failed"
        payment.save(
            update_fields=["status"],
        )

        # Cancel booking
        booking.status = "cancelled"
        booking.save(
            update_fields=["status"],
        )

        # Release reserved seats
        seat_ids = booking.booking_seats.values_list(
            "show_seat_id",
            flat=True,
        )

        ShowSeat.objects.filter(
            id__in=seat_ids,
            show=booking.show,
        ).update(
            is_booked=False,
        )

    messages.error(
        request,
        "Demo payment failed. Your seats have been released.",
    )

    return redirect("bookings:my_bookings")