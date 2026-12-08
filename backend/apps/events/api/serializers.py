from rest_framework import serializers

from apps.events.analytics import RANGES
from apps.events.models import Event, TicketCategory

EVENT_INPUT_FIELDS = [
    "name",
    "description",
    "category",
    "date",
    "start_time",
    "end_time",
    "mode",
    "venue",
    "online_url",
    "organizer_name",
    "contact_email",
    "contact_phone",
    "banner",
    "logo",
    "capacity",
    "registration_start",
    "registration_end",
]
EVENT_STATE_FIELDS = ["id", "slug", "status", "registrations_closed", "created_at"]


class EventSerializer(serializers.ModelSerializer):
    registration_count = serializers.IntegerField(read_only=True, default=0)

    class Meta:
        model = Event
        fields = EVENT_STATE_FIELDS + EVENT_INPUT_FIELDS + ["registration_count"]
        read_only_fields = EVENT_STATE_FIELDS


class TicketSerializer(serializers.ModelSerializer):
    quantity = serializers.IntegerField(min_value=1, max_value=1_000_000)
    sold = serializers.IntegerField(read_only=True, default=0)
    remaining = serializers.IntegerField(read_only=True, default=None, allow_null=True)

    class Meta:
        model = TicketCategory
        fields = ["id", "name", "description", "quantity", "sold", "remaining"]
        read_only_fields = ["id"]
        validators: list = []  # Uniqueness is enforced by the service and the database.


class RecentRegistrationSerializer(serializers.Serializer):
    code = serializers.CharField()
    full_name = serializers.CharField()
    event_id = serializers.IntegerField()
    event_name = serializers.CharField(source="event.name")
    ticket_name = serializers.CharField(source="ticket_category.name")
    created_at = serializers.DateTimeField()


class DashboardSerializer(serializers.Serializer):
    total_events = serializers.IntegerField()
    active_events = serializers.IntegerField()
    total_registrations = serializers.IntegerField()
    upcoming_events = EventSerializer(many=True)
    past_events = EventSerializer(many=True)
    recent_registrations = RecentRegistrationSerializer(many=True)


class AnalyticsQuerySerializer(serializers.Serializer):
    days = serializers.ChoiceField(choices=RANGES, default=30)
