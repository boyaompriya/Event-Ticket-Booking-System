from django.test import TestCase

# Create your tests here.

from datetime import timedelta

from django.contrib.auth.models import User
from django.test import TestCase
from django.utils import timezone

from rest_framework.test import APITestCase
from rest_framework import status
from rest_framework_simplejwt.tokens import RefreshToken

from events.models import Event
from bookings.models import Booking


class BookingAPITest(APITestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username="ompriya",
            email="ompriya@example.com",
            password="StrongPass123!"
        )

        self.event = Event.objects.create(
            event_code="EVT100",
            name="Python Developer Conference",
            venue="Hyderabad",
            category="conference",
            date_time=timezone.now() + timedelta(days=10),
            ticket_price=500,
            available_seats=100
        )

        self.booking_url = "/api/bookings/"

        token = RefreshToken.for_user(self.user).access_token

        self.client.credentials(
            HTTP_AUTHORIZATION=f"Bearer {token}"
        )

    # Test 1: Book tickets successfully
    def test_user_can_book_tickets(self):
        data = {
            "event": self.event.id,
            "ticket_count": 2
        }

        response = self.client.post(
            self.booking_url,
            data,
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED
        )

        self.assertEqual(
            Booking.objects.count(),
            1
        )

        self.event.refresh_from_db()

        self.assertEqual(
            self.event.available_seats,
            98
        )

    # Test 2: Reject booking when seats are insufficient
    def test_reject_booking_when_seats_insufficient(self):
        self.event.available_seats = 1
        self.event.save()

        data = {
            "event": self.event.id,
            "ticket_count": 2
        }

        response = self.client.post(
            self.booking_url,
            data,
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

    # Test 3: Reject zero tickets
    def test_reject_zero_ticket_count(self):
        data = {
            "event": self.event.id,
            "ticket_count": 0
        }

        response = self.client.post(
            self.booking_url,
            data,
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

    # Test 4: Reject past event booking
    def test_reject_booking_for_past_event(self):
        self.event.date_time = timezone.now() - timedelta(days=1)
        self.event.save()

        data = {
            "event": self.event.id,
            "ticket_count": 1
        }

        response = self.client.post(
            self.booking_url,
            data,
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

    # Test 5: Save ticket price at booking time
    def test_save_price_at_booking_time(self):
        original_price = self.event.ticket_price

        data = {
            "event": self.event.id,
            "ticket_count": 2
        }

        response = self.client.post(
            self.booking_url,
            data,
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED
        )

        booking = Booking.objects.get()

        self.assertEqual(
            booking.price_at_booking,
            original_price
        )
    
    def create_existing_booking(self, user=None):
        booking_user = user or self.user

        self.event.available_seats = 98
        self.event.save()

        return Booking.objects.create(
            user=booking_user,
            event=self.event,
            ticket_count=2,
            price_at_booking=self.event.ticket_price
        )

    # Test 6: User can cancel their booking before the event starts
    def test_user_can_cancel_booking(self):
        booking = self.create_existing_booking()

        response = self.client.post(
            f"/api/bookings/{booking.id}/cancel/"
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        booking.refresh_from_db()
        self.event.refresh_from_db()

        self.assertEqual(booking.status, "cancelled")
        self.assertEqual(self.event.available_seats, 100)

    # Test 7: User cannot cancel another user's booking
    def test_user_cannot_cancel_another_users_booking(self):
        another_user = User.objects.create_user(
            username="anotheruser",
            password="StrongPass123!"
        )
        booking = self.create_existing_booking(user=another_user)

        response = self.client.post(
            f"/api/bookings/{booking.id}/cancel/"
        )

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

        booking.refresh_from_db()
        self.event.refresh_from_db()

        self.assertEqual(booking.status, "confirmed")
        self.assertEqual(self.event.available_seats, 98)

    # Test 8: Cannot cancel after the event has started
    def test_cannot_cancel_after_event_starts(self):
        booking = self.create_existing_booking()

        self.event.date_time = timezone.now() - timedelta(hours=1)
        self.event.save()

        response = self.client.post(
            f"/api/bookings/{booking.id}/cancel/"
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

        booking.refresh_from_db()
        self.assertEqual(booking.status, "confirmed")

    # Test 9: User cannot cancel the same booking twice
    def test_user_cannot_cancel_booking_twice(self):
        booking = self.create_existing_booking()
        cancel_url = f"/api/bookings/{booking.id}/cancel/"

        first_response = self.client.post(cancel_url)
        self.assertEqual(
            first_response.status_code,
            status.HTTP_200_OK
        )

        second_response = self.client.post(cancel_url)
        self.assertEqual(
            second_response.status_code,
            status.HTTP_400_BAD_REQUEST
        )