from __future__ import annotations

from django.core.exceptions import ValidationError
from django.db import models


class Room(models.Model):
    number = models.CharField(max_length=20, unique=True)
    name = models.CharField(max_length=80, blank=True)
    capacity = models.PositiveIntegerField(default=2)
    base_price_etb = models.PositiveIntegerField(help_text="Nightly price in ETB")
    is_active = models.BooleanField(default=True)

    def __str__(self) -> str:
        return f"{self.number} - {self.name or 'Room'}"


class Guest(models.Model):
    full_name = models.CharField(max_length=120)
    phone = models.CharField(max_length=50)
    email = models.EmailField(blank=True, default="")
    notes = models.TextField(blank=True, default="")

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self) -> str:
        return self.full_name


class Booking(models.Model):
    class Status(models.TextChoices):
        RESERVED = "RESERVED", "Reserved"
        CHECKED_IN = "CHECKED_IN", "Checked in"
        COMPLETED = "COMPLETED", "Completed"
        CANCELED = "CANCELED", "Canceled"

    class Source(models.TextChoices):
        ONLINE = "ONLINE", "Online"
        PHONE = "PHONE", "Phone"
        WALK_IN = "WALK_IN", "Walk-in"

    class PaymentStatus(models.TextChoices):
        PAID = "PAID", "Paid"
        PENDING = "PENDING", "Pending"
        PAY_AT_HOTEL = "PAY_AT_HOTEL", "Pay at hotel"

    room = models.ForeignKey(Room, on_delete=models.PROTECT, related_name="bookings")
    guest = models.ForeignKey(Guest, on_delete=models.PROTECT, related_name="bookings")

    check_in = models.DateField()
    check_out = models.DateField()

    status = models.CharField(max_length=20, choices=Status.choices, default=Status.RESERVED)
    payment_status = models.CharField(max_length=20, choices=PaymentStatus.choices, default=PaymentStatus.PENDING)
    source = models.CharField(max_length=20, choices=Source.choices, default=Source.ONLINE)

    total_amount_etb = models.PositiveIntegerField(default=0)
    internal_note = models.TextField(blank=True, default="")

    created_at = models.DateTimeField(auto_now_add=True)

    def clean(self) -> None:
        if self.check_out <= self.check_in:
            raise ValidationError("Check-out must be after check-in.")

        overlap_qs = (
            Booking.objects.filter(room_id=self.room_id)
            .exclude(id=self.id)
            .exclude(status=Booking.Status.CANCELED)
            .filter(check_in__lt=self.check_out, check_out__gt=self.check_in)
        )
        if overlap_qs.exists():
            raise ValidationError("Room is already booked for the selected dates.")

    def save(self, *args, **kwargs) -> None:
        self.full_clean()
        if self.total_amount_etb == 0:
            nights = max((self.check_out - self.check_in).days, 0)
            self.total_amount_etb = nights * self.room.base_price_etb
        super().save(*args, **kwargs)

    def __str__(self) -> str:
        return f"{self.guest} @ {self.room} ({self.check_in}→{self.check_out})"
