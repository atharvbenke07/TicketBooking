from django.contrib import admin
from .models import Genre, Language, CastMember, Director, Movie, MovieReview

admin.site.register([Genre, Language, CastMember, Director, Movie, MovieReview])
