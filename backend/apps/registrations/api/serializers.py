from rest_framework import serializers

from apps.events.models import Event
from apps.registrations.models import Registration


class ParticipantSerializer(serializers.ModelSerializer):
    ticket_name = serializers.CharField(source="ticket_category.name")

    class Meta:
        model = Registration
        fields = ["id", "code", "full_name", "email", "phone", "ticket_name", "created_at"]


class ParticipantDetailSerializer(ParticipantSerializer):
    class Meta(ParticipantSerializer.Meta):
        fields = [*ParticipantSerializer.Meta.fields, "answers"]


class ParticipantFilterSerializer(serializers.Serializer):
    search = serializers.CharField(max_length=100, required=False)
    ticket_id = serializers.IntegerField(required=False)
    date_from = serializers.DateField(required=False)
    date_to = serializers.DateField(required=False)


class RegisterSerializer(serializers.Serializer):
    ticket_category = serializers.IntegerField()
    answers = serializers.DictField()


class ConfirmationSerializer(serializers.ModelSerializer):
    ticket_name = serializers.CharField(source="ticket_category.name")
    event_name = serializers.CharField(source="event.name")
    event_slug = serializers.CharField(source="event.slug")
    date = serializers.DateField(source="event.date")
    start_time = serializers.TimeField(source="event.start_time")
    venue = serializers.CharField(source="event.venue")
    mode = serializers.ChoiceField(source="event.mode", choices=Event.Mode.choices)

    class Meta:
        model = Registration
        fields = [
            "code",
            "full_name",
            "ticket_name",
            "event_name",
            "event_slug",
            "date",
            "start_time",
            "venue",
            "mode",
        ]
