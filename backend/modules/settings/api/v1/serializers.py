"""Settings API Serializers."""
from rest_framework import serializers
from modules.settings.models import SystemSetting, ModuleConfiguration


class SystemSettingSerializer(serializers.ModelSerializer):
    class Meta:
        model = SystemSetting
        fields = ["id", "key", "value", "category", "description", "is_public", "created_at", "updated_at"]
        read_only_fields = ["id", "created_at", "updated_at"]


class SystemSettingUpdateSerializer(serializers.Serializer):
    key = serializers.CharField(max_length=255)
    value = serializers.JSONField()
    category = serializers.CharField(max_length=100, required=False, default="general")
    description = serializers.CharField(required=False, allow_blank=True, default="")


class ModuleConfigSerializer(serializers.ModelSerializer):
    module_name = serializers.SerializerMethodField()
    module_slug = serializers.SerializerMethodField()

    class Meta:
        model = ModuleConfiguration
        fields = [
            "id", "organization", "module", "module_name", "module_slug",
            "is_enabled", "settings", "display_name", "icon", "sort_order",
            "created_at", "updated_at",
        ]
        read_only_fields = ["id", "organization", "created_at", "updated_at"]

    def get_module_name(self, obj):
        return obj.module.name if obj.module else None

    def get_module_slug(self, obj):
        return obj.module.slug if obj.module else None


class ModuleToggleSerializer(serializers.Serializer):
    module_id = serializers.UUIDField()
    enabled = serializers.BooleanField()


class ModuleSettingsUpdateSerializer(serializers.Serializer):
    module_id = serializers.UUIDField()
    settings = serializers.JSONField()
