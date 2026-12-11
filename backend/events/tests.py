
from datetime import timedelta

from django.test import TestCase
from django.utils import timezone
from django.contrib.auth.models import User
from django.db import IntegrityError, transaction

from rest_framework.test import APITestCase
from rest_framework import status

from rest_framework_simplejwt.tokens import RefreshToken

from events.models import Event


class EventModelTest(TestCase):

    # Test 1: Create event with valid details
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

    # Test 2: Duplicate event code is not allowed
    def test_duplicate_event_code_not_allowed(self):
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
                    name="Django Conference",
                    venue="Bengaluru",
                    category="conference",
                    date_time=timezone.now() + timedelta(days=15),
                    ticket_price=700,
                    available_seats=50
                )


class EventAPITest(APITestCase):

    def setUp(self):
        self.admin = User.objects.create_superuser(
            username="admin",
            email="admin@example.com",
            password="AdminPass123!"
        )

        self.normal_user = User.objects.create_user(
            username="ompriya",
            email="ompriya@example.com",
            password="StrongPass123!"
        )

        self.event_data = {
            "event_code": "EVT002",
            "name": "Django Developer Meetup",
            "venue": "Hyderabad",
            "category": "conference",
            "date_time": (
                timezone.now() + timedelta(days=10)
            ).isoformat(),
            "ticket_price": "500.00",
            "available_seats": 100
        }

    def create_event(self):
        return Event.objects.create(
            event_code="EVT100",
            name="Python Conference",
            venue="Hyderabad",
            category="conference",
            date_time=timezone.now() + timedelta(days=10),
            ticket_price=500,
            available_seats=100
        )

    # Test 3: Admin can create an event
    def test_admin_can_create_event(self):
        token = RefreshToken.for_user(self.admin).access_token
        self.client.credentials(
            HTTP_AUTHORIZATION=f"Bearer {token}"
        )

        response = self.client.post(
            "/api/events/",
            self.event_data,
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED
        )

    # Test 4: Normal user cannot create an event
    def test_normal_user_cannot_create_event(self):
        token = RefreshToken.for_user(
            self.normal_user
        ).access_token

        self.client.credentials(
            HTTP_AUTHORIZATION=f"Bearer {token}"
        )

        response = self.client.post(
            "/api/events/",
            self.event_data,
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN
        )

    # Test 5: Everyone can view upcoming events
    def test_upcoming_events_are_public(self):
        Event.objects.create(
            event_code="EVT003",
            name="Python Workshop",
            venue="Hyderabad",
            category="conference",
            date_time=timezone.now() + timedelta(days=5),
            ticket_price=300,
            available_seats=50
        )

        response = self.client.get("/api/events/")

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

    # Test 6: Search events by name
    def test_search_events_by_name(self):
        Event.objects.create(
            event_code="EVT004",
            name="Python Workshop",
            venue="Hyderabad",
            category="conference",
            date_time=timezone.now() + timedelta(days=5),
            ticket_price=300,
            available_seats=50
        )

        Event.objects.create(
            event_code="EVT005",
            name="Music Concert",
            venue="Bengaluru",
            category="concert",
            date_time=timezone.now() + timedelta(days=8),
            ticket_price=1000,
            available_seats=200
        )

        response = self.client.get(
            "/api/events/?search=Python"
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(
            response.data[0]["name"],
            "Python Workshop"
        )

    # Test 7: Filter events by category
    def test_filter_events_by_category(self):
        Event.objects.create(
            event_code="EVT006",
            name="Python Conference",
            venue="Hyderabad",
            category="conference",
            date_time=timezone.now() + timedelta(days=5),
            ticket_price=500,
            available_seats=100
        )

        Event.objects.create(
            event_code="EVT007",
            name="Music Show",
            venue="Bengaluru",
            category="concert",
            date_time=timezone.now() + timedelta(days=8),
            ticket_price=1000,
            available_seats=200
        )

        response = self.client.get(
            "/api/events/?category=conference"
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(
            response.data[0]["category"],
            "conference"
        )

    # Test 8: Admin can update an event
    def test_admin_can_update_event(self):
        event = self.create_event()

        token = RefreshToken.for_user(self.admin).access_token
        self.client.credentials(
            HTTP_AUTHORIZATION=f"Bearer {token}"
        )

        response = self.client.patch(
            f"/api/events/{event.id}/",
            {"name": "Updated Python Conference"},
            format="json"
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        event.refresh_from_db()
        self.assertEqual(event.name, "Updated Python Conference")

    # Test 9: Normal user cannot update an event
    def test_normal_user_cannot_update_event(self):
        event = self.create_event()

        token = RefreshToken.for_user(
            self.normal_user
        ).access_token

        self.client.credentials(
            HTTP_AUTHORIZATION=f"Bearer {token}"
        )

        response = self.client.patch(
            f"/api/events/{event.id}/",
            {"name": "Unauthorized Update"},
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN
        )

    # Test 10: Admin can delete an event
    def test_admin_can_delete_event(self):
        event = self.create_event()

        token = RefreshToken.for_user(self.admin).access_token
        self.client.credentials(
            HTTP_AUTHORIZATION=f"Bearer {token}"
        )

        response = self.client.delete(
            f"/api/events/{event.id}/"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_204_NO_CONTENT
        )

        self.assertFalse(
            Event.objects.filter(id=event.id).exists()
        )

    # Test 11: Normal user cannot delete an event
    def test_normal_user_cannot_delete_event(self):
        event = self.create_event()

        token = RefreshToken.for_user(
            self.normal_user
        ).access_token

        self.client.credentials(
            HTTP_AUTHORIZATION=f"Bearer {token}"
        )

        response = self.client.delete(
            f"/api/events/{event.id}/"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN
        )

    # Test 12: Admin can add seats
    def test_admin_can_add_seats(self):
        event = self.create_event()

        token = RefreshToken.for_user(self.admin).access_token
        self.client.credentials(
            HTTP_AUTHORIZATION=f"Bearer {token}"
        )

        response = self.client.post(
            f"/api/events/{event.id}/add-seats/",
            {"seats": 50},
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        event.refresh_from_db()
        self.assertEqual(event.available_seats, 150)

    # Test 13: Normal user cannot add seats
    def test_normal_user_cannot_add_seats(self):
        event = self.create_event()

        token = RefreshToken.for_user(
            self.normal_user
        ).access_token

        self.client.credentials(
            HTTP_AUTHORIZATION=f"Bearer {token}"
        )

        response = self.client.post(
            f"/api/events/{event.id}/add-seats/",
            {"seats": 50},
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN
        )
