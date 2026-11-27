
import uuid

from django.conf import settings
from django.db import models

from shows.models import Show, ShowSeat


class Booking(models.Model):

    STATUS_CHOICES = [
        ("pending", "Pending"),
        ("confirmed", "Confirmed"),
        ("cancelled", "Cancelled"),
    ]

    booking_code = models.UUIDField(
        default=uuid.uuid4,
        unique=True,
        editable=False
    )

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="bookings"
    )

    show = models.ForeignKey(
        Show,
        on_delete=models.CASCADE,
        related_name="bookings"
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="pending"
    )

    total_amount = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):
        return str(self.booking_code)


class BookingSeat(models.Model):

    booking = models.ForeignKey(
        Booking,
        on_delete=models.CASCADE,
        related_name="booking_seats"
    )

    show_seat = models.ForeignKey(
        ShowSeat,
        on_delete=models.CASCADE,
        related_name="booking_seats"
    )

    price = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    class Meta:
        unique_together = ("booking", "show_seat")

    def __str__(self):
        return f"{self.booking} - {self.show_seat}"


class Ticket(models.Model):

    booking = models.OneToOneField(
        Booking,
        on_delete=models.CASCADE,
        related_name="ticket"
    )

    ticket_number = models.CharField(
        max_length=100,
        unique=True
    )

    issued_at = models.DateTimeField(
        auto_now_add=True
    )

    # Ticket verification and check-in
    checked_in = models.BooleanField(
        default=False
    )

    checked_in_at = models.DateTimeField(
        null=True,
        blank=True
    )

    def __str__(self):
        return self.ticket_number


class Cancellation(models.Model):

    booking = models.ForeignKey(
        Booking,
        on_delete=models.PROTECT,
        related_name="cancellations"
    )

    reason = models.TextField(blank=True)

    cancelled_at = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):
        return f"Cancellation - {self.booking}"
