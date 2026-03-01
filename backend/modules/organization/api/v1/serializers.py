"""
Organization API Serializers.
"""
from rest_framework import serializers
from modules.organization.models import Organization, OrganizationSettings


class OrganizationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Organization
        fields = [
            "id", "name", "slug", "domain", "logo",
            "primary_color", "secondary_color", "accent_color",
            "timezone", "date_format", "currency", "language",
            "plan", "max_users", "max_records",
            "is_active", "is_verified",
            "email", "phone", "address", "website",
            "metadata", "created_at", "updated_at",
        ]
        read_only_fields = ["id", "slug", "created_at", "updated_at"]


class OrganizationSettingsSerializer(serializers.ModelSerializer):
    class Meta:
        model = OrganizationSettings
        fields = ["id", "key", "value", "category", "description"]
