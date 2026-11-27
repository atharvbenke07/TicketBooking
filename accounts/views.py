
from django.shortcuts import render, redirect
from django.contrib.auth import logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.contrib import messages


@login_required
def accounts_dashboard(request):
    return render(request, "accounts/dashboard.html")


@login_required
def profile(request):
    return render(request, "accounts/profile.html")


def logout_view(request):
    if request.method == "POST":
        logout(request)
        return redirect("/")

    return redirect("/")


def register_view(request):
    if request.user.is_authenticated:
        return redirect("/")

    if request.method == "POST":
        form = UserCreationForm(request.POST)

        if form.is_valid():
            form.save()
            messages.success(
                request,
                "Account created successfully! You can now log in."
            )
            return redirect("/accounts/login/")

    else:
        form = UserCreationForm()

    return render(request, "accounts/register.html", {"form": form})
