"""Settings API Views."""
from rest_framework import status
from rest_framework.views import APIView
from rest_framework.response import Response
from core.permissions import IsTenantMember, IsOrganizationAdmin
from modules.settings.services import SystemSettingService, ModuleConfigService
from modules.settings.api.v1.serializers import (
    SystemSettingSerializer,
    SystemSettingUpdateSerializer,
    ModuleConfigSerializer,
    ModuleToggleSerializer,
    ModuleSettingsUpdateSerializer,
)


class SystemSettingsView(APIView):
    """
    System settings — global platform configuration.

    GET  /api/v1/settings/system/       — Get all system settings
    POST /api/v1/settings/system/       — Create/update a setting (admin only)
    """
    permission_classes = [IsTenantMember, IsOrganizationAdmin]

    def get(self, request):
        service = SystemSettingService(
            organization_id=getattr(request, "organization_id", None),
            user=request.user,
        )
        category = request.query_params.get("category")
        settings = service.get_all_settings(category=category)
        serializer = SystemSettingSerializer(settings, many=True)
        return Response(
            {"success": True, "message": "", "data": serializer.data, "meta": {}},
        )

    def post(self, request):
        serializer = SystemSettingUpdateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        service = SystemSettingService(
            organization_id=getattr(request, "organization_id", None),
            user=request.user,
        )
        setting = service.set_setting(**serializer.validated_data)
        return Response(
            {
                "success": True,
                "message": "Setting saved.",
                "data": SystemSettingSerializer(setting).data,
                "meta": {},
            },
            status=status.HTTP_200_OK,
        )


class PublicSettingsView(APIView):
    """Public settings exposed to frontend (no auth required)."""
    permission_classes = []

    def get(self, request):
        service = SystemSettingService()
        settings = service.get_public_settings()
        serializer = SystemSettingSerializer(settings, many=True)
        return Response(
            {"success": True, "message": "", "data": serializer.data, "meta": {}},
        )


class ModuleConfigView(APIView):
    """
    Module configuration — enable/disable modules per organization.

    GET  /api/v1/settings/modules/       — Get module configs
    POST /api/v1/settings/modules/toggle/ — Toggle module
    """
    permission_classes = [IsTenantMember, IsOrganizationAdmin]

    def get(self, request):
        service = ModuleConfigService(
            organization_id=getattr(request, "organization_id", None),
            user=request.user,
        )
        configs = service.get_enabled_modules()
        serializer = ModuleConfigSerializer(configs, many=True)
        return Response(
            {"success": True, "message": "", "data": serializer.data, "meta": {}},
        )


class ModuleToggleView(APIView):
    """Toggle a module on/off for the organization."""
    permission_classes = [IsTenantMember, IsOrganizationAdmin]

    def post(self, request):
        serializer = ModuleToggleSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        service = ModuleConfigService(
            organization_id=getattr(request, "organization_id", None),
            user=request.user,
        )
        config = service.toggle_module(
            serializer.validated_data["module_id"],
            serializer.validated_data["enabled"],
        )
        return Response(
            {
                "success": True,
                "message": f"Module {'enabled' if config.is_enabled else 'disabled'}.",
                "data": ModuleConfigSerializer(config).data,
                "meta": {},
            },
        )


class ModuleSettingsUpdateView(APIView):
    """Update module-specific settings."""
    permission_classes = [IsTenantMember, IsOrganizationAdmin]

    def post(self, request):
        serializer = ModuleSettingsUpdateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        service = ModuleConfigService(
            organization_id=getattr(request, "organization_id", None),
            user=request.user,
        )
        config = service.update_module_settings(
            serializer.validated_data["module_id"],
            serializer.validated_data["settings"],
        )
        return Response(
            {
                "success": True,
                "message": "Module settings updated.",
                "data": ModuleConfigSerializer(config).data,
                "meta": {},
            },
        )
