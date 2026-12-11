
from rest_framework import serializers
from events.models import Event


class EventSerializer(serializers.ModelSerializer):

    class Meta:
        model = Event
        fields = [
            'id',
            'event_code',
            'name',
            'venue',
            'category',
            'date_time',
            'ticket_price',
            'available_seats',
            'created_at'
        ]
