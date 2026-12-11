from django.test import TestCase
from django.db import IntegrityError, transaction
# Create your tests here.

from django.test import TestCase
from django.utils import timezone
from datetime import timedelta

from events.models import Event


class EventModelTest(TestCase):

    def test_create_event_with_valid_details(self):
        event = Event.objects.create(
            event_code="EVT001",
            name="Python Developer Conference",
            venue="Hyderabad",
            category="conference",
            date_time=timezone.now() + timedelta(days=10),
            ticket_price=500,
            available_seats=100
        )

        self.assertEqual(event.name, "Python Developer Conference")
        self.assertEqual(event.event_code, "EVT001")
        self.assertEqual(event.available_seats, 100)
        self.assertEqual(float(event.ticket_price), 500.0)
    
    def test_event_code_must_be_unique(self):
        Event.objects.create(
            event_code="EVT001",
            name="Python Conference",
            venue="Hyderabad",
            category="conference",
            date_time=timezone.now() + timedelta(days=10),
            ticket_price=500,
            available_seats=100
        )

        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                Event.objects.create(
                    event_code="EVT001",
                    name="Java Conference",
                    venue="Bangalore",
                    category="conference",
                    date_time=timezone.now() + timedelta(days=15),
                    ticket_price=600,
                    available_seats=50
                )
