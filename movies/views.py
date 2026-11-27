
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages

from .models import Movie, MovieReview
from .forms import MovieReviewForm


def movie_list(request):
    movies = Movie.objects.filter(is_active=True)

    return render(request, 'movies/movie_list.html', {
        'movies': movies
    })



def movie_detail(request, pk):
    movie = get_object_or_404(Movie, pk=pk)

    reviews = MovieReview.objects.filter(
        movie=movie
    ).order_by('-created_at')

    user_review = None

    if request.user.is_authenticated:
        user_review = reviews.filter(
            user=request.user
        ).first()

    return render(request, 'movies/movie_detail.html', {
        'movie': movie,
        'reviews': reviews,
        'user_review': user_review
    })


@login_required
def submit_review(request, pk):
    movie = get_object_or_404(Movie, pk=pk)

    # Prevent duplicate reviews from the same user
    existing_review = MovieReview.objects.filter(
        movie=movie,
        user=request.user
    ).first()

    if existing_review:
        messages.warning(request, "You have already reviewed this movie.")
        return redirect('movie_detail', pk=movie.pk)

    if request.method == 'POST':
        form = MovieReviewForm(request.POST)

        if form.is_valid():
            review = form.save(commit=False)
            review.movie = movie
            review.user = request.user
            review.save()

            messages.success(request, "Your review has been submitted!")
            return redirect('movie_detail', pk=movie.pk)

    else:
        form = MovieReviewForm()

    return render(request, 'movies/review_form.html', {
        'form': form,
        'movie': movie
    })


@login_required
def edit_review(request, review_id):
    review = get_object_or_404(
        MovieReview,
        pk=review_id,
        user=request.user
    )

    if request.method == 'POST':
        form = MovieReviewForm(request.POST, instance=review)

        if form.is_valid():
            form.save()
            messages.success(request, "Your review has been updated!")
            return redirect('movie_detail', pk=review.movie.pk)

    else:
        form = MovieReviewForm(instance=review)

    return render(request, 'movies/review_form.html', {
        'form': form,
        'movie': review.movie,
        'edit_mode': True
    })


@login_required
def delete_review(request, review_id):
    review = get_object_or_404(
        MovieReview,
        pk=review_id,
        user=request.user
    )

    movie_id = review.movie.pk

    if request.method == 'POST':
        review.delete()
        messages.success(request, "Your review has been deleted!")
        return redirect('movie_detail', pk=movie_id)

    return render(request, 'movies/delete_review.html', {
        'review': review
    })
