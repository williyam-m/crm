"""Pipeline API Serializers."""
from rest_framework import serializers
from modules.pipeline.models import Pipeline, PipelineStage


class PipelineStageSerializer(serializers.ModelSerializer):
    class Meta:
        model = PipelineStage
        fields = [
            "id", "pipeline", "name", "slug", "probability", "color",
            "is_active", "is_won", "is_lost", "sort_order", "metadata",
            "created_at", "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]


class PipelineListSerializer(serializers.ModelSerializer):
    stage_count = serializers.SerializerMethodField()

    class Meta:
        model = Pipeline
        fields = [
            "id", "name", "slug", "description", "is_active",
            "is_default", "sort_order", "stage_count", "created_at",
        ]

    def get_stage_count(self, obj):
        return obj.stages.filter(is_active=True).count()


class PipelineDetailSerializer(serializers.ModelSerializer):
    stages = PipelineStageSerializer(many=True, read_only=True)

    class Meta:
        model = Pipeline
        fields = [
            "id", "organization", "name", "slug", "description",
            "is_active", "is_default", "sort_order", "metadata",
            "stages", "created_at", "updated_at",
        ]
        read_only_fields = ["id", "organization", "created_at", "updated_at"]


class PipelineCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Pipeline
        fields = ["name", "description", "is_active", "is_default", "sort_order", "metadata"]


class PipelineStageCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = PipelineStage
        fields = [
            "pipeline", "name", "probability", "color",
            "is_active", "is_won", "is_lost", "sort_order", "metadata",
        ]


class StageReorderSerializer(serializers.Serializer):
    stage_order = serializers.ListField(
        child=serializers.UUIDField(), min_length=1,
    )
