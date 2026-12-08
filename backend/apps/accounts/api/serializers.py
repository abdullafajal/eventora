from rest_framework import serializers

from apps.accounts.models import Organization
from apps.core.validators import phone_validator


class OrganizationSerializer(serializers.ModelSerializer):
    email = serializers.EmailField(source="owner.email", read_only=True)

    class Meta:
        model = Organization
        fields = ["id", "name", "slug", "email", "phone", "description", "logo", "created_at"]
        read_only_fields = ["id", "slug", "created_at"]


class RegisterSerializer(serializers.Serializer):
    name = serializers.CharField(max_length=150)
    email = serializers.EmailField()
    phone = serializers.CharField(max_length=20, validators=[phone_validator])
    password = serializers.CharField(min_length=8, max_length=128, write_only=True)
    description = serializers.CharField(max_length=2000, required=False, allow_blank=True)
    logo = serializers.ImageField(required=False)


class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(max_length=128, write_only=True)
