from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register("movies", views.MovieViewSet)
router.register("genres", views.GenreViewSet)
router.register("languages", views.LanguageViewSet)
router.register("movie-reviews", views.MovieReviewViewSet)
router.register("cities", views.CityViewSet)
router.register("theatres", views.TheatreViewSet)
router.register("screens", views.ScreenViewSet)
router.register("seats", views.SeatViewSet)
router.register("shows", views.ShowViewSet)
router.register("show-seats", views.ShowSeatViewSet)
router.register("pricing", views.PricingViewSet)
router.register("bookings", views.BookingViewSet)
router.register("booking-seats", views.BookingSeatViewSet)
router.register("tickets", views.TicketViewSet)
router.register("payments", views.PaymentViewSet)
# router.register("coupons", views.CouponViewSet)
router.register("profiles", views.UserProfileViewSet)
router.register("contact-messages", views.ContactMessageViewSet)
router.register("notifications", views.NotificationViewSet)

urlpatterns = router.urls
