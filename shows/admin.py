from django.contrib import admin
from .models import Show, Pricing, ShowSeat

admin.site.register([Show, Pricing, ShowSeat])
