from django.conf import settings
from django.db import models

class Genre(models.Model):
    name = models.CharField(max_length=80, unique=True)
    def __str__(self): return self.name

class Language(models.Model):
    name = models.CharField(max_length=80, unique=True)
    def __str__(self): return self.name

class CastMember(models.Model):
    name = models.CharField(max_length=150)
    role = models.CharField(max_length=100, blank=True)
    def __str__(self): return self.name

class Director(models.Model):
    name = models.CharField(max_length=150, unique=True)
    def __str__(self): return self.name

class Movie(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    duration_minutes = models.PositiveIntegerField(default=120)
    release_date = models.DateField(null=True, blank=True)
    certificate = models.CharField(max_length=10, blank=True)
    poster = models.ImageField(upload_to="movie_posters/", blank=True, null=True)
    genres = models.ManyToManyField(Genre, blank=True, related_name="movies")
    languages = models.ManyToManyField(Language, blank=True, related_name="movies")
    cast_members = models.ManyToManyField(CastMember, blank=True, related_name="movies")
    director = models.ForeignKey(Director, on_delete=models.SET_NULL, null=True, blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    def __str__(self): return self.title

class MovieReview(models.Model):
    movie = models.ForeignKey(Movie, on_delete=models.CASCADE, related_name="reviews")
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    rating = models.PositiveSmallIntegerField()
    comment = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    class Meta:
        unique_together = ("movie", "user")
    def __str__(self): return f"{self.movie} - {self.rating}"
