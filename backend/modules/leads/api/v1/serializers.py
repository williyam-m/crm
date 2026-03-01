"""
Lead API Serializers — presentation layer.
Serializers handle ONLY serialization/deserialization.
Business logic is in the service layer, NOT here.
"""
from rest_framework import serializers
from modules.leads.models import Lead, LeadStatus, LeadSource, LeadRating


class LeadStatusSerializer(serializers.ModelSerializer):
    class Meta:
        model = LeadStatus
        fields = ["id", "name", "slug", "color", "is_default", "is_converted", "sort_order"]


class LeadSourceSerializer(serializers.ModelSerializer):
    class Meta:
        model = LeadSource
        fields = ["id", "name", "slug", "sort_order"]


class LeadRatingSerializer(serializers.ModelSerializer):
    class Meta:
        model = LeadRating
        fields = ["id", "name", "slug", "score", "color", "sort_order"]


class LeadListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for list views."""
    status = LeadStatusSerializer(read_only=True)
    source = LeadSourceSerializer(read_only=True)
    rating = LeadRatingSerializer(read_only=True)
    full_name = serializers.CharField(read_only=True)
    assigned_to_name = serializers.SerializerMethodField()

    class Meta:
        model = Lead
        fields = [
            "id", "first_name", "last_name", "full_name", "email", "phone",
            "company", "title", "status", "source", "rating",
            "assigned_to", "assigned_to_name", "lead_score",
            "is_converted", "created_at", "updated_at",
        ]

    def get_assigned_to_name(self, obj):
        if obj.assigned_to:
            return obj.assigned_to.full_name
        return None


class LeadDetailSerializer(serializers.ModelSerializer):
    """Full serializer for detail views."""
    status = LeadStatusSerializer(read_only=True)
    source = LeadSourceSerializer(read_only=True)
    rating = LeadRatingSerializer(read_only=True)
    full_name = serializers.CharField(read_only=True)
    assigned_to_name = serializers.SerializerMethodField()
    created_by_name = serializers.SerializerMethodField()

    class Meta:
        model = Lead
        fields = [
            "id", "first_name", "last_name", "full_name", "email", "phone",
            "mobile", "company", "title", "website",
            "status", "source", "rating",
            "assigned_to", "assigned_to_name",
            "street", "city", "state", "zip_code", "country",
            "annual_revenue", "number_of_employees",
            "is_converted", "converted_at",
            "converted_contact", "converted_account", "converted_deal",
            "lead_score", "description",
            "custom_field_values",
            "created_by", "created_by_name", "created_at", "updated_at",
        ]

    def get_assigned_to_name(self, obj):
        if obj.assigned_to:
            return obj.assigned_to.full_name
        return None

    def get_created_by_name(self, obj):
        if obj.created_by:
            return obj.created_by.full_name
        return None


class LeadCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating leads via API."""
    class Meta:
        model = Lead
        fields = [
            "first_name", "last_name", "email", "phone", "mobile",
            "company", "title", "website",
            "status", "source", "rating", "assigned_to",
            "street", "city", "state", "zip_code", "country",
            "annual_revenue", "number_of_employees",
            "description", "lead_score", "custom_field_values",
        ]

    def validate(self, attrs):
        # DTO validation
        from modules.leads.dto import LeadCreateDTO
        dto = LeadCreateDTO(data=self.initial_data)
        dto.is_valid(raise_exception=True)
        return attrs


class LeadUpdateSerializer(serializers.ModelSerializer):
    """Serializer for updating leads via API."""
    class Meta:
        model = Lead
        fields = [
            "first_name", "last_name", "email", "phone", "mobile",
            "company", "title", "website",
            "status", "source", "rating", "assigned_to",
            "street", "city", "state", "zip_code", "country",
            "annual_revenue", "number_of_employees",
            "description", "lead_score", "custom_field_values",
        ]
        extra_kwargs = {field: {"required": False} for field in fields}
