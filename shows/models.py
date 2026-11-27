from django.db import models
from movies.models import Movie
from theatres.models import Screen, Seat

class Show(models.Model):
    movie = models.ForeignKey(Movie, on_delete=models.PROTECT, related_name="shows")
    screen = models.ForeignKey(Screen, on_delete=models.PROTECT, related_name="shows")
    start_time = models.DateTimeField()
    end_time = models.DateTimeField()
    is_active = models.BooleanField(default=True)
    def __str__(self): return f"{self.movie} - {self.start_time:%d-%m-%Y %H:%M}"

class Pricing(models.Model):
    CATEGORY_CHOICES = [("regular", "Regular"), ("premium", "Premium"), ("recliner", "Recliner")]
    show = models.ForeignKey(Show, on_delete=models.CASCADE, related_name="prices")
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES)
    price = models.DecimalField(max_digits=8, decimal_places=2)
    class Meta:
        unique_together = ("show", "category")
    def __str__(self): return f"{self.show} - {self.category}"

class ShowSeat(models.Model):
    show = models.ForeignKey(Show, on_delete=models.CASCADE, related_name="show_seats")
    seat = models.ForeignKey(Seat, on_delete=models.CASCADE)
    is_booked = models.BooleanField(default=False)
    class Meta:
        unique_together = ("show", "seat")
    def __str__(self): return f"{self.show} - {self.seat}"
