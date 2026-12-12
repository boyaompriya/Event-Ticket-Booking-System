
from django.utils import timezone
from django.db import transaction
from rest_framework import serializers

from bookings.models import Booking
from events.models import Event


class BookingSerializer(serializers.ModelSerializer):

    ticket_count = serializers.IntegerField(min_value=1)

    event_name = serializers.CharField(
        source='event.name',
        read_only=True
    )
    event_date_time = serializers.DateTimeField(
        source='event.date_time',
        read_only=True
    )
    venue = serializers.CharField(
        source='event.venue',
        read_only=True
    )
    total_amount = serializers.SerializerMethodField()

    class Meta:
        model = Booking
        fields = [
            'id',
            'event',
            'event_name',
            'event_date_time',
            'venue',
            'ticket_count',
            'price_at_booking',
            'total_amount',
            'booking_datetime',
            'status'
        ]
        read_only_fields = [
            'price_at_booking',
            'booking_datetime',
            'status',
            'event_name',
            'event_date_time',
            'venue',
            'total_amount'
        ]

    def get_total_amount(self, booking):
        return booking.price_at_booking * booking.ticket_count

    def validate_event(self, event):
        if event.date_time <= timezone.now():
            raise serializers.ValidationError(
                "Cannot book tickets for a past event."
            )

        if event.available_seats < 1:
            raise serializers.ValidationError(
                "No tickets are available."
            )

        return event

    def create(self, validated_data):
        with transaction.atomic():
            event = Event.objects.select_for_update().get(
                pk=validated_data['event'].pk
            )

            ticket_count = validated_data['ticket_count']

            if event.date_time <= timezone.now():
                raise serializers.ValidationError(
                    "Cannot book tickets for a past event."
                )

            if ticket_count > event.available_seats:
                raise serializers.ValidationError(
                    "Not enough tickets available."
                )

            event.available_seats -= ticket_count
            event.save(update_fields=['available_seats'])

            booking = Booking.objects.create(
                user=validated_data['user'],
                event=event,
                ticket_count=ticket_count,
                price_at_booking=event.ticket_price
            )

        return booking
