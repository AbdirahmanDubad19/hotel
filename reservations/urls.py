from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    path("", views.home, name="home"),

    # Staff
    path("staff/login/", auth_views.LoginView.as_view(template_name="staff/login.html"), name="staff_login"),
    path("staff/logout/", auth_views.LogoutView.as_view(), name="staff_logout"),
    path("staff/", views.staff_dashboard, name="staff_dashboard"),
    path("staff/bookings/", views.staff_bookings_list, name="staff_bookings_list"),
    path("staff/bookings/new/", views.staff_booking_create, name="staff_booking_create"),


]
