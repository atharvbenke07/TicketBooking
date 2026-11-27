from django.contrib import admin
from django.utils import timezone

from .models import Payment


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):

    list_display = (
        "transaction_id",
        "booking",
        "amount",
        "status",
        "refund_status",
        "refund_requested_at",
        "refunded_at",
    )

    list_filter = (
        "status",
        "refund_status",
        "created_at",
    )

    search_fields = (
        "transaction_id",
        "booking__booking_code",
        "booking__user__username",
    )

    readonly_fields = (
        "transaction_id",
        "created_at",
        "refund_requested_at",
    )

    ordering = ("-created_at",)

    actions = ["mark_refund_completed"]

    @admin.action(description="Mark selected refunds as completed")
    def mark_refund_completed(self, request, queryset):

        payments = queryset.filter(refund_status="pending")

        for payment in payments:

            payment.refund_status = "completed"
            payment.refunded_at = timezone.now()

            payment.save(
                update_fields=[
                    "refund_status",
                    "refunded_at",
                ]
            )

        self.message_user(
            request,
            "Selected pending refunds have been marked as completed."
        )