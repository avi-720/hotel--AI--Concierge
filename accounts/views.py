"""Authentication, profile management, and guest dashboard views."""

from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm
from django.db import transaction
from django.shortcuts import redirect, render
from django.utils import timezone

from bookings.models import Booking
from guest_requests.models import GuestRequest

from .forms import GuestProfileUpdateForm, GuestRegistrationForm
from .models import GuestProfile


def register_view(request):
    """Register a new guest account and create their GuestProfile atomically."""
    if request.user.is_authenticated:
        return redirect("dashboard")

    if request.method == "POST":
        form = GuestRegistrationForm(request.POST)
        if form.is_valid():
            with transaction.atomic():
                user = form.save(commit=False)
                user.email = form.cleaned_data["email"]
                user.first_name = form.cleaned_data["first_name"]
                user.last_name = form.cleaned_data["last_name"]
                user.save()
                GuestProfile.objects.create(
                    user=user,
                    phone_number=form.cleaned_data.get("phone_number", "").strip(),
                )
            login(request, user)
            messages.success(request, "Welcome to The Aurelia Grand! Your guest account is ready.")
            return redirect("dashboard")
    else:
        form = GuestRegistrationForm()

    return render(request, "register.html", {"form": form})


def login_view(request):
    """Authenticate an existing guest using Django session authentication."""
    if request.user.is_authenticated:
        return redirect("dashboard")

    if request.method == "POST":
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            next_url = request.POST.get("next") or request.GET.get("next") or "dashboard"
            return redirect(next_url)
        messages.error(request, "Invalid username or password. Please try again.")
    else:
        form = AuthenticationForm()

    return render(request, "login.html", {"form": form, "next": request.GET.get("next", "")})


def logout_view(request):
    """Log out the current user via POST for CSRF safety."""
    if request.method == "POST":
        logout(request)
        messages.info(request, "You have been signed out.")
    return redirect("home")


@login_required
def dashboard_view(request):
    """Display the authenticated guest's bookings, service requests, and profile editor."""
    profile, _ = GuestProfile.objects.get_or_create(user=request.user)

    if request.method == "POST":
        profile_form = GuestProfileUpdateForm(request.POST, instance=profile, user=request.user)
        if profile_form.is_valid():
            with transaction.atomic():
                request.user.first_name = profile_form.cleaned_data["first_name"]
                request.user.last_name = profile_form.cleaned_data["last_name"]
                request.user.email = profile_form.cleaned_data["email"]
                request.user.save(update_fields=["first_name", "last_name", "email"])
                profile_form.save()
            messages.success(request, "Your guest profile has been updated.")
            return redirect("dashboard")
    else:
        profile_form = GuestProfileUpdateForm(instance=profile, user=request.user)

    today = timezone.localdate()
    all_bookings = (
        Booking.objects.filter(user=request.user)
        .select_related("room", "room__category")
        .order_by("-created_at")
    )
    upcoming_bookings = [
        b for b in all_bookings if b.status == Booking.STATUS_CONFIRMED and b.check_out >= today
    ]
    past_bookings = [
        b for b in all_bookings if b.status != Booking.STATUS_CONFIRMED or b.check_out < today
    ]

    guest_requests = (
        GuestRequest.objects.filter(user=request.user)
        .select_related("booking")
        .order_by("-created_at")
    )
    active_requests = [
        r for r in guest_requests if r.status in {GuestRequest.STATUS_PENDING, GuestRequest.STATUS_ACCEPTED, GuestRequest.STATUS_IN_PROGRESS}
    ]

    return render(
        request,
        "dashboard.html",
        {
            "profile": profile,
            "profile_form": profile_form,
            "upcoming_bookings": upcoming_bookings,
            "past_bookings": past_bookings,
            "guest_requests": guest_requests,
            "active_requests_count": len(active_requests),
        },
    )
