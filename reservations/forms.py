from __future__ import annotations

from django import forms
from django.db import transaction

from .models import Booking, Guest, Room


class StaffBookingCreateForm(forms.Form):
    room = forms.ModelChoiceField(queryset=Room.objects.filter(is_active=True).order_by("number"))
    full_name = forms.CharField(max_length=120)
    phone = forms.CharField(max_length=50)
    check_in = forms.DateField(widget=forms.DateInput(attrs={"type": "date"}))
    check_out = forms.DateField(widget=forms.DateInput(attrs={"type": "date"}))

    source = forms.ChoiceField(choices=Booking.Source.choices, initial=Booking.Source.WALK_IN)
    payment_status = forms.ChoiceField(choices=Booking.PaymentStatus.choices, initial=Booking.PaymentStatus.PAY_AT_HOTEL)

    internal_note = forms.CharField(required=False, widget=forms.Textarea(attrs={"rows": 3}))

    def save(self) -> Booking:
        with transaction.atomic():
            guest = Guest.objects.create(
                full_name=self.cleaned_data["full_name"],
                phone=self.cleaned_data["phone"],
            )

            booking = Booking(
                room=self.cleaned_data["room"],
                guest=guest,
                check_in=self.cleaned_data["check_in"],
                check_out=self.cleaned_data["check_out"],
                source=self.cleaned_data["source"],
                payment_status=self.cleaned_data["payment_status"],
                internal_note=self.cleaned_data.get("internal_note") or "",
            )

            booking.full_clean()  # triggers "no double booking" validation
            booking.save()
        return booking


