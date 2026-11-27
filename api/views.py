from rest_framework import viewsets
from rest_framework.permissions import AllowAny
from .serializers import SERIALIZERS
from accounts.models import UserProfile
from movies.models import Movie, Genre, Language, MovieReview
from theatres.models import City, Theatre, Screen, Seat
from shows.models import Show, ShowSeat, Pricing
from bookings.models import Booking, BookingSeat, Ticket
from payments.models import Payment
from reviews.models import ContactMessage, Notification

def build_viewset(model):
    serializer_class = SERIALIZERS[model.__name__]
    class GeneratedViewSet(viewsets.ModelViewSet):
        queryset = model.objects.all()
        permission_classes = [AllowAny]
    GeneratedViewSet.serializer_class = serializer_class
    return GeneratedViewSet

MovieViewSet = build_viewset(Movie)
GenreViewSet = build_viewset(Genre)
LanguageViewSet = build_viewset(Language)
MovieReviewViewSet = build_viewset(MovieReview)
CityViewSet = build_viewset(City)
TheatreViewSet = build_viewset(Theatre)
ScreenViewSet = build_viewset(Screen)
SeatViewSet = build_viewset(Seat)
ShowViewSet = build_viewset(Show)
ShowSeatViewSet = build_viewset(ShowSeat)
PricingViewSet = build_viewset(Pricing)
BookingViewSet = build_viewset(Booking)
BookingSeatViewSet = build_viewset(BookingSeat)
TicketViewSet = build_viewset(Ticket)
PaymentViewSet = build_viewset(Payment)
UserProfileViewSet = build_viewset(UserProfile)
ContactMessageViewSet = build_viewset(ContactMessage)
NotificationViewSet = build_viewset(Notification)
