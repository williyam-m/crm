"""Deals API Views."""
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from core.mixins import ServiceViewMixin
from core.permissions import IsTenantMember, HasModulePermission
from modules.deals.services import DealService
from modules.deals.api.v1.serializers import DealListSerializer, DealDetailSerializer


class DealViewSet(ServiceViewMixin, viewsets.ModelViewSet):
    service_class = DealService
    module_name = "deals"
    permission_classes = [IsTenantMember, HasModulePermission]
    search_fields = ["name"]
    ordering_fields = ["created_at", "amount", "closing_date"]
    ordering = ["-created_at"]

    def get_serializer_class(self):
        return DealListSerializer if self.action == "list" else DealDetailSerializer

    def get_queryset(self):
        return self.get_service().list().select_related(
            "pipeline", "stage", "account", "contact", "assigned_to"
        )

    def perform_create(self, serializer):
        data = serializer.validated_data
        data["organization_id"] = self.request.organization_id
        return self.get_service().create(data)

    def perform_destroy(self, instance):
        self.get_service().delete(instance.pk)

    @action(detail=True, methods=["post"], url_path="move-stage")
    def move_stage(self, request, pk=None):
        stage_id = request.data.get("stage_id")
        if not stage_id:
            return Response(
                {"success": False, "message": "stage_id is required.", "data": None, "meta": {}},
                status=status.HTTP_400_BAD_REQUEST,
            )
        service = self.get_service()
        deal = service.move_stage(pk, stage_id)
        serializer = DealDetailSerializer(deal)
        return Response(
            {"success": True, "message": "Deal stage updated.", "data": serializer.data, "meta": {}},
        )

    @action(detail=False, methods=["get"], url_path="pipeline-summary/(?P<pipeline_id>[^/.]+)")
    def pipeline_summary(self, request, pipeline_id=None):
        service = self.get_service()
        data = list(service.get_pipeline_summary(pipeline_id))
        return Response(
            {"success": True, "message": "", "data": data, "meta": {}},
        )
