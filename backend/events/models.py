
from django.db import models


class Event(models.Model):

    CATEGORY_CHOICES = [
        ('concert', 'Concert'),
        ('conference', 'Conference'),
        ('sports', 'Sports'),
        ('theatre', 'Theatre'),
    ]

    event_code = models.CharField(
        max_length=20,
        unique=True
    )

    name = models.CharField(max_length=200)

    venue = models.CharField(max_length=200)

    category = models.CharField(
        max_length=20,
        choices=CATEGORY_CHOICES
    )

    date_time = models.DateTimeField()

    ticket_price = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    available_seats = models.PositiveIntegerField()

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} ({self.event_code})"


# Create your models here.
