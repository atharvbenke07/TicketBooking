from django.urls import path
from . import views

app_name = "bookings"

urlpatterns = [
    path("", views.my_bookings, name="my_bookings"),

    path(
        "movie/<int:movie_id>/shows/",
        views.movie_shows,
        name="movie_shows"
    ),

    path(
        "select-seats/<int:show_id>/",
        views.select_seats,
        name="select_seats"
    ),

    path(
        "cancel/<int:booking_id>/",
        views.cancel_booking,
        name="cancel_booking"
    ),

    path(
        "download-ticket/<int:booking_id>/",
        views.download_ticket_pdf,
        name="download_ticket_pdf"
    ),

    path(
        "verify-ticket/",
        views.verify_ticket,
        name="verify_ticket"
    ),

    path(
        "admin-dashboard/",
        views.admin_dashboard,
        name="admin_dashboard"
    ),
]