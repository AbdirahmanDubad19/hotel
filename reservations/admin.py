from django.contrib import admin
from .models import Room, Guest, Booking


@admin.register(Room)
class RoomAdmin(admin.ModelAdmin):
    list_display = ("number", "name", "capacity", "base_price_etb", "is_active")
    search_fields = ("number", "name")
    list_filter = ("is_active",)


@admin.register(Guest)
class GuestAdmin(admin.ModelAdmin):
    list_display = ("full_name", "created_at")
    search_fields = ("full_name",)


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ("room", "guest", "check_in", "check_out", "status", "payment_status", "source", "total_amount_etb")
    list_filter = ("status", "payment_status", "source")
    search_fields = ("guest__full_name", "room__number")
