
from django.urls import path

from events.views import (
    EventListCreateView,
    EventDetailView,
    AddSeatsView
)

urlpatterns = [
    path('', EventListCreateView.as_view(), name='event-list-create'),
    path('<int:pk>/', EventDetailView.as_view(), name='event-detail'),
    path('<int:pk>/add-seats/', AddSeatsView.as_view(), name='add-seats'),
]
