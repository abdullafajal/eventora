from rest_framework import serializers

from apps.formbuilder.models import FormField


class RulesSerializer(serializers.Serializer):
    min_length = serializers.IntegerField(min_value=0, max_value=2000, required=False)
    max_length = serializers.IntegerField(min_value=1, max_value=2000, required=False)
    min = serializers.FloatField(required=False)
    max = serializers.FloatField(required=False)


class FormFieldSerializer(serializers.ModelSerializer):
    options = serializers.ListField(
        child=serializers.CharField(max_length=100), max_length=50, required=False
    )
    rules = RulesSerializer(required=False)
    is_locked = serializers.BooleanField(read_only=True)

    class Meta:
        model = FormField
        fields = [
            "id",
            "key",
            "label",
            "field_type",
            "required",
            "options",
            "rules",
            "role",
            "position",
            "is_locked",
        ]
        read_only_fields = ["id", "key", "role", "position"]
        validators: list = []
