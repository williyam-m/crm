"""Activities API Serializers."""
from rest_framework import serializers
from modules.activities.models import Activity


class ActivityListSerializer(serializers.ModelSerializer):
    type_name = serializers.SerializerMethodField()

    class Meta:
        model = Activity
        fields = ["id", "subject", "activity_type", "type_name", "status",
                  "priority", "start_datetime", "end_datetime", "due_date",
                  "assigned_to", "is_completed", "created_at"]

    def get_type_name(self, obj):
        return obj.activity_type.name if obj.activity_type else None


class ActivityDetailSerializer(serializers.ModelSerializer):
    class Meta:
        model = Activity
        fields = "__all__"
