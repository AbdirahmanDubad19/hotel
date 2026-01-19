from datetime import date

from django.contrib.auth.decorators import login_required
from django.http import HttpRequest, HttpResponse
from django.shortcuts import render, redirect
from django.db.models import Q
from .forms import StaffBookingCreateForm



from .models import Booking
from .roles import require_groups, OWNER_ADMIN, MANAGER, FRONT_DESK



def home(request: HttpRequest) -> HttpResponse:
    return render(request, "public/home.html")


@require_groups(OWNER_ADMIN, MANAGER, FRONT_DESK)
def staff_dashboard(request: HttpRequest) -> HttpResponse:
    today = date.today()

    arrivals = (
        Booking.objects.select_related("room", "guest")
        .exclude(status=Booking.Status.CANCELED)
        .filter(check_in=today)
        .order_by("room__number")
    )
    departures = (
        Booking.objects.select_related("room", "guest")
        .exclude(status=Booking.Status.CANCELED)
        .filter(check_out=today)
        .order_by("room__number")
    )

    return render(request, "staff/dashboard.html", {"today": today, "arrivals": arrivals, "departures": departures})

@require_groups(OWNER_ADMIN, MANAGER, FRONT_DESK)
def staff_bookings_list(request: HttpRequest) -> HttpResponse:
    q = (request.GET.get("q") or "").strip()

    bookings = Booking.objects.select_related("room", "guest").order_by("-created_at")
    if q:
        bookings = bookings.filter(Q(guest__full_name__icontains=q) | Q(room__number__icontains=q))

    return render(request, "staff/bookings_list.html", {"bookings": bookings[:300], "q": q})

@require_groups(OWNER_ADMIN, MANAGER, FRONT_DESK)
def staff_booking_create(request: HttpRequest) -> HttpResponse:
    if request.method == "POST":
        form = StaffBookingCreateForm(request.POST)
        if form.is_valid():
            try:
                form.save()
                return redirect("staff_bookings_list")
            except Exception as e:
                from django.core.exceptions import ValidationError

                if isinstance(e, ValidationError):
                    msg = "; ".join(e.messages) if e.messages else str(e)
                    form.add_error(None, msg)
                else:
                    raise
    else:
        form = StaffBookingCreateForm()

    return render(request, "staff/booking_create.html", {"form": form})
