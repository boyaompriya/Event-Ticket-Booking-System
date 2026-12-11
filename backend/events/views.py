
from django.utils import timezone

from rest_framework import generics, filters, status
from rest_framework.permissions import IsAdminUser
from rest_framework.response import Response
from rest_framework.views import APIView

from django_filters.rest_framework import DjangoFilterBackend

from events.models import Event
from events.serializers import EventSerializer
from events.permissions import IsAdminUserOrReadOnly


class EventListCreateView(generics.ListCreateAPIView):
    serializer_class = EventSerializer
    permission_classes = [IsAdminUserOrReadOnly]

    filter_backends = [filters.SearchFilter, DjangoFilterBackend]
    search_fields = ['name', 'venue', 'category']
    filterset_fields = ['category', 'venue']

    def get_queryset(self):
        return Event.objects.filter(
            date_time__gte=timezone.now()
        ).order_by('date_time')


class EventDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Event.objects.all()
    serializer_class = EventSerializer
    permission_classes = [IsAdminUser]


class AddSeatsView(APIView):
    permission_classes = [IsAdminUser]

    def post(self, request, pk):
        event = generics.get_object_or_404(Event, pk=pk)

        seats = request.data.get('seats')

        if (
            isinstance(seats, bool)
            or not isinstance(seats, int)
            or seats < 1
        ):
            return Response(
                {"error": "Seats must be a positive integer."},
                status=status.HTTP_400_BAD_REQUEST
            )

        event.available_seats += seats
        event.save(update_fields=['available_seats'])

        return Response(
            {
                "message": "Seats added successfully.",
                "available_seats": event.available_seats
            },
            status=status.HTTP_200_OK
        )
