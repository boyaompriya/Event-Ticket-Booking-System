from django.db import models

# Create your models here.

from django.db import models
from django.contrib.auth.models import User
from events.models import Event


class Booking(models.Model):

    STATUS_CHOICES = [
        ('confirmed', 'Confirmed'),
        ('cancelled', 'Cancelled'),
    ]

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='bookings'
    )

    event = models.ForeignKey(
        Event,
        on_delete=models.CASCADE,
        related_name='bookings'
    )

    ticket_count = models.PositiveIntegerField()

    price_at_booking = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    booking_datetime = models.DateTimeField(
        auto_now_add=True
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='confirmed'
    )

    def __str__(self):
        return f"{self.user.username} - {self.event.name}"
