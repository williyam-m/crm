"""Deals API Serializers."""
from rest_framework import serializers
from modules.deals.models import Deal


class DealListSerializer(serializers.ModelSerializer):
    stage_name = serializers.SerializerMethodField()
    pipeline_name = serializers.SerializerMethodField()

    class Meta:
        model = Deal
        fields = ["id", "name", "amount", "closing_date", "probability",
                  "pipeline", "pipeline_name", "stage", "stage_name",
                  "account", "contact", "assigned_to",
                  "is_won", "is_lost", "created_at"]

    def get_stage_name(self, obj):
        return obj.stage.name if obj.stage else None

    def get_pipeline_name(self, obj):
        return obj.pipeline.name if obj.pipeline else None


class DealDetailSerializer(serializers.ModelSerializer):
    class Meta:
        model = Deal
        fields = "__all__"
