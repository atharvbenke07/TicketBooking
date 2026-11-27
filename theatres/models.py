from django.db import models

class City(models.Model):
    name = models.CharField(max_length=100, unique=True)
    state = models.CharField(max_length=100, blank=True)
    def __str__(self): return self.name

class Theatre(models.Model):
    name = models.CharField(max_length=180)
    city = models.ForeignKey(City, on_delete=models.PROTECT, related_name="theatres")
    address = models.TextField()
    phone = models.CharField(max_length=20, blank=True)
    is_active = models.BooleanField(default=True)
    def __str__(self): return self.name

class Screen(models.Model):
    theatre = models.ForeignKey(Theatre, on_delete=models.CASCADE, related_name="screens")
    name = models.CharField(max_length=80)
    def __str__(self): return f"{self.theatre} - {self.name}"

class Seat(models.Model):
    CATEGORY_CHOICES = [("regular", "Regular"), ("premium", "Premium"), ("recliner", "Recliner")]
    screen = models.ForeignKey(Screen, on_delete=models.CASCADE, related_name="seats")
    row = models.CharField(max_length=5)
    number = models.PositiveIntegerField()
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES, default="regular")
    class Meta:
        unique_together = ("screen", "row", "number")
        ordering = ["row", "number"]
    def __str__(self): return f"{self.screen}: {self.row}{self.number}"
