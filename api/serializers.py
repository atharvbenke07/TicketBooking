from rest_framework import serializers
from movies.models import Movie, Genre, Language, MovieReview
from theatres.models import City, Theatre, Screen, Seat
from shows.models import Show, ShowSeat, Pricing
from bookings.models import Booking, BookingSeat, Ticket
from payments.models import Payment
from accounts.models import UserProfile
from reviews.models import ContactMessage, Notification

class ModelSerializerBase(serializers.ModelSerializer):
    class Meta:
        fields = "__all__"

def serializer_for(model):
    return type(
        f"{model.__name__}Serializer",
        (ModelSerializerBase,),
        {"Meta": type("Meta", (), {"model": model, "fields": "__all__"})},
    )

MODELS = [
    Movie, Genre, Language, MovieReview, City, Theatre, Screen, Seat,
    Show, ShowSeat, Pricing, Booking, BookingSeat, Ticket, Payment,
    UserProfile, ContactMessage, Notification,
]
SERIALIZERS = {model.__name__: serializer_for(model) for model in MODELS}
