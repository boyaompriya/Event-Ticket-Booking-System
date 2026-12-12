from django.contrib import admin

# Register your models here.
from django.contrib import admin
from events.models import Event

@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display = (
        'event_code',
        'name',
        'category',
        'venue',
        'date_time',
        'ticket_price',
        'available_seats',
    )
    search_fields = ('name', 'event_code', 'venue')
    list_filter = ('category',)