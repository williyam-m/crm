"""
Organization API Views.
"""
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from core.mixins import ServiceViewMixin
from core.permissions import IsTenantMember, IsOrganizationAdmin
from modules.organization.services import OrganizationService
from modules.organization.api.v1.serializers import (
    OrganizationSerializer,
    OrganizationSettingsSerializer,
)


class OrganizationViewSet(ServiceViewMixin, viewsets.ModelViewSet):
    service_class = OrganizationService
    serializer_class = OrganizationSerializer
    permission_classes = [IsTenantMember]

    def get_queryset(self):
        # Users can only see their own organization
        if self.request.organization:
            return type(self.request.organization).objects.filter(
                pk=self.request.organization_id
            )
        return type(self.request.organization).objects.none()

    @action(detail=True, methods=["get", "post"], url_path="settings",
            permission_classes=[IsOrganizationAdmin])
    def settings_action(self, request, pk=None):
        service = self.get_service()
        if request.method == "GET":
            settings = service.get_settings(pk, request.query_params.get("category"))
            serializer = OrganizationSettingsSerializer(settings, many=True)
            return Response(
                {"success": True, "message": "", "data": serializer.data, "meta": {}},
            )
        # POST
        setting = service.update_settings(
            pk, request.data["key"], request.data["value"],
            request.data.get("category", "general"),
        )
        serializer = OrganizationSettingsSerializer(setting)
        return Response(
            {"success": True, "message": "Setting updated.", "data": serializer.data, "meta": {}},
            status=status.HTTP_200_OK,
        )
