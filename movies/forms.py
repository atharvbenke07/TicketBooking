from django import forms
from .models import MovieReview


class MovieReviewForm(forms.ModelForm):

    rating = forms.ChoiceField(
        choices=[
            (1, "⭐ 1 - Poor"),
            (2, "⭐ 2 - Fair"),
            (3, "⭐ 3 - Good"),
            (4, "⭐ 4 - Very Good"),
            (5, "⭐ 5 - Excellent"),
        ],
        widget=forms.Select(attrs={"class": "form-select"})
    )

    comment = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={
            "class": "form-control",
            "rows": 4,
            "placeholder": "Write your review..."
        })
    )

    class Meta:
        model = MovieReview
        fields = ["rating", "comment"]