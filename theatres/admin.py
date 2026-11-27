from django.contrib import admin
from .models import City, Theatre, Screen, Seat

admin.site.register([City, Theatre, Screen, Seat])
