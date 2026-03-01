"""Reporting API Serializers."""
from rest_framework import serializers
from modules.reporting.models import ReportDefinition


class ReportListSerializer(serializers.ModelSerializer):
    created_by_name = serializers.SerializerMethodField()

    class Meta:
        model = ReportDefinition
        fields = [
            "id", "name", "slug", "description", "module",
            "report_type", "is_public", "created_by", "created_by_name",
            "created_at",
        ]

    def get_created_by_name(self, obj):
        return obj.created_by.full_name if obj.created_by else None


class ReportDetailSerializer(serializers.ModelSerializer):
    class Meta:
        model = ReportDefinition
        fields = [
            "id", "organization", "name", "slug", "description", "module",
            "report_type", "filters", "columns", "grouping", "sorting",
            "aggregations", "chart_config", "is_public", "shared_with_roles",
            "is_active", "metadata", "created_by", "created_at", "updated_at",
        ]
        read_only_fields = ["id", "organization", "created_by", "created_at", "updated_at"]


class ReportCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = ReportDefinition
        fields = [
            "name", "description", "module", "report_type",
            "filters", "columns", "grouping", "sorting",
            "aggregations", "chart_config", "is_public",
            "shared_with_roles", "metadata",
        ]


class AdhocReportSerializer(serializers.Serializer):
    """Serializer for executing ad-hoc reports."""
    module = serializers.CharField(max_length=100)
    filters = serializers.JSONField(required=False, default=dict)
    columns = serializers.ListField(
        child=serializers.CharField(), required=False, default=list,
    )
    grouping = serializers.ListField(
        child=serializers.CharField(), required=False, default=list,
    )
    sorting = serializers.ListField(
        child=serializers.CharField(), required=False, default=list,
    )
    aggregations = serializers.ListField(
        child=serializers.JSONField(), required=False, default=list,
    )
