
from django.urls import path
from . import views

app_name = "payments"

urlpatterns = [
    # Display payment page
    path(
        "<int:booking_id>/",
        views.payment_page,
        name="payment_page"
    ),

    # Simulate successful payment
    path(
        "<int:booking_id>/success/",
        views.payment_success,
        name="payment_success"
    ),

    # Simulate failed payment
    path(
        "<int:booking_id>/fail/",
        views.payment_fail,
        name="payment_fail"
    ),
]
