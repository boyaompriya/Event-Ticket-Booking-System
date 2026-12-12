
from django.db import transaction
from django.shortcuts import get_object_or_404
from django.utils import timezone

from rest_framework import generics, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from bookings.models import Booking
from bookings.serializers import BookingSerializer


class BookingListCreateView(generics.ListCreateAPIView):
    """
    GET: List bookings belonging to the logged-in user.
    POST: Create a new booking for the logged-in user.
    """

    serializer_class = BookingSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Booking.objects.filter(
            user=self.request.user
        ).select_related('event').order_by('-booking_datetime')

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class CancelBookingView(APIView):
    """
    POST: Cancel a booking and restore the event's available seats.
    """

    permission_classes = [IsAuthenticated]

    def post(self, request, pk):
        with transaction.atomic():

            booking = get_object_or_404(
                Booking.objects.select_for_update().select_related('event'),
                pk=pk,
                user=request.user
            )

            if booking.status == 'cancelled':
                return Response(
                    {"error": "This booking is already cancelled."},
                    status=status.HTTP_400_BAD_REQUEST
                )

            event = booking.event

            if event.date_time <= timezone.now():
                return Response(
                    {"error": "Cannot cancel after the event has started."},
                    status=status.HTTP_400_BAD_REQUEST
                )

            event = type(event).objects.select_for_update().get(
                pk=event.pk
            )

            event.available_seats += booking.ticket_count
            event.save(update_fields=['available_seats'])

            booking.status = 'cancelled'
            booking.save(update_fields=['status'])

        return Response(
            {"message": "Booking cancelled successfully."},
            status=status.HTTP_200_OK
        )
