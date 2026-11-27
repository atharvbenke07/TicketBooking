from django.contrib import admin
from .models import Booking, BookingSeat, Ticket, Cancellation

admin.site.register(Booking)
admin.site.register(BookingSeat)
admin.site.register(Ticket)
admin.site.register(Cancellation)