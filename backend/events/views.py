
from django.utils import timezone
from rest_framework import generics, filters
from django_filters.rest_framework import DjangoFilterBackend

from events.models import Event
from events.serializers import EventSerializer
from events.permissions import IsAdminUserOrReadOnly


class EventListCreateView(generics.ListCreateAPIView):

    serializer_class = EventSerializer
    permission_classes = [IsAdminUserOrReadOnly]

    filter_backends = [
        filters.SearchFilter,
        DjangoFilterBackend
    ]

    search_fields = ['name', 'venue', 'category']
    filterset_fields = ['category', 'venue']

    def get_queryset(self):
        return Event.objects.filter(
            date_time__gte=timezone.now()
        ).order_by('date_time')
