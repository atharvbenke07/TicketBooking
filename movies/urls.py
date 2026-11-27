
from django.urls import path
from . import views

urlpatterns = [
    path('', views.movie_list, name='movie_list'),
    path('<int:pk>/', views.movie_detail, name='movie_detail'),

    # Submit review
    path('<int:pk>/review/', views.submit_review, name='submit_review'),

    # Edit review
    path('review/<int:review_id>/edit/', views.edit_review, name='edit_review'),

    # Delete review
    path('review/<int:review_id>/delete/', views.delete_review, name='delete_review'),
]
