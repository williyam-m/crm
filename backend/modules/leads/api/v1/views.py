"""
Lead API Views — thin controllers.
All business logic is in LeadService. Views handle HTTP only.
"""
from rest_framework import viewsets, status, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend

from core.mixins import ServiceViewMixin, BulkOperationMixin
from core.permissions import IsTenantMember, HasModulePermission, HasObjectPermission
from modules.leads.services import LeadService
from modules.leads.api.v1.serializers import (
    LeadListSerializer,
    LeadDetailSerializer,
    LeadCreateSerializer,
    LeadUpdateSerializer,
)
from modules.leads.api.v1.filters import LeadFilter


class LeadViewSet(ServiceViewMixin, BulkOperationMixin, viewsets.ModelViewSet):
    """
    Lead API — full CRUD + conversion + bulk operations.
    
    Endpoints:
        GET     /api/v1/leads/              — List leads
        POST    /api/v1/leads/              — Create lead
        GET     /api/v1/leads/{id}/         — Get lead detail
        PUT     /api/v1/leads/{id}/         — Full update
        PATCH   /api/v1/leads/{id}/         — Partial update
        DELETE  /api/v1/leads/{id}/         — Soft delete
        POST    /api/v1/leads/{id}/convert/ — Convert lead
        POST    /api/v1/leads/{id}/assign/  — Assign lead
        GET     /api/v1/leads/stats/        — Lead stats
        POST    /api/v1/leads/bulk-delete/  — Bulk delete
    """

    service_class = LeadService
    module_name = "leads"
    permission_classes = [IsTenantMember, HasModulePermission]
    filterset_class = LeadFilter
    search_fields = ["first_name", "last_name", "email", "company"]
    ordering_fields = ["created_at", "lead_score", "first_name", "company"]
    ordering = ["-created_at"]

    def get_serializer_class(self):
        if self.action == "list":
            return LeadListSerializer
        if self.action in ("create",):
            return LeadCreateSerializer
        if self.action in ("update", "partial_update"):
            return LeadUpdateSerializer
        return LeadDetailSerializer

    def get_queryset(self):
        service = self.get_service()
        return service.list().select_related("status", "source", "rating", "assigned_to", "created_by")

    def perform_create(self, serializer):
        service = self.get_service()
        data = serializer.validated_data
        data["organization_id"] = self.request.organization_id
        return service.create(data)

    def perform_update(self, serializer):
        service = self.get_service()
        return service.update(self.kwargs["pk"], serializer.validated_data)

    def perform_destroy(self, instance):
        service = self.get_service()
        service.delete(instance.pk)

    @action(detail=True, methods=["post"], url_path="convert")
    def convert(self, request, pk=None):
        """Convert a lead to Contact + Account + Deal."""
        from modules.leads.dto import LeadConvertDTO

        dto = LeadConvertDTO(data=request.data)
        dto.is_valid(raise_exception=True)

        service = self.get_service()
        result = service.convert(pk, dto.validated_data)

        return Response(
            {
                "success": True,
                "message": "Lead converted successfully.",
                "data": {
                    "contact_id": str(result["contact"].id) if result["contact"] else None,
                    "account_id": str(result["account"].id) if result["account"] else None,
                    "deal_id": str(result["deal"].id) if result["deal"] else None,
                },
                "meta": {},
            },
            status=status.HTTP_200_OK,
        )

    @action(detail=True, methods=["post"], url_path="assign")
    def assign(self, request, pk=None):
        """Assign lead to a user."""
        user_id = request.data.get("user_id")
        if not user_id:
            return Response(
                {"success": False, "message": "user_id is required.", "data": None, "meta": {}},
                status=status.HTTP_400_BAD_REQUEST,
            )

        service = self.get_service()
        lead = service.assign(pk, user_id)
        serializer = LeadDetailSerializer(lead)

        return Response(
            {"success": True, "message": "Lead assigned.", "data": serializer.data, "meta": {}},
            status=status.HTTP_200_OK,
        )

    @action(detail=False, methods=["get"], url_path="stats")
    def stats(self, request):
        """Get lead statistics."""
        service = self.get_service()
        data = service.get_stats()
        return Response(
            {"success": True, "message": "", "data": data, "meta": {}},
            status=status.HTTP_200_OK,
        )

    @action(detail=False, methods=["post"], url_path="bulk-delete")
    def bulk_delete_action(self, request):
        """Bulk delete leads."""
        return self.bulk_delete(request)
