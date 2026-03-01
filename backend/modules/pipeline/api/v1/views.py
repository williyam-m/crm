"""Pipeline API Views."""
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from core.mixins import ServiceViewMixin
from core.permissions import IsTenantMember, HasModulePermission
from modules.pipeline.services import PipelineService, PipelineStageService
from modules.pipeline.api.v1.serializers import (
    PipelineListSerializer,
    PipelineDetailSerializer,
    PipelineCreateSerializer,
    PipelineStageSerializer,
    PipelineStageCreateSerializer,
    StageReorderSerializer,
)


class PipelineViewSet(ServiceViewMixin, viewsets.ModelViewSet):
    """
    Pipeline API — manage sales pipelines.

    Endpoints:
        GET     /api/v1/pipelines/                          — List pipelines
        POST    /api/v1/pipelines/                          — Create pipeline
        GET     /api/v1/pipelines/{id}/                     — Get pipeline detail (with stages)
        PUT     /api/v1/pipelines/{id}/                     — Update pipeline
        DELETE  /api/v1/pipelines/{id}/                     — Delete pipeline
        POST    /api/v1/pipelines/{id}/set-default/         — Set as default
        POST    /api/v1/pipelines/{id}/reorder-stages/      — Reorder stages
    """

    service_class = PipelineService
    module_name = "pipeline"
    permission_classes = [IsTenantMember, HasModulePermission]
    ordering = ["sort_order"]

    def get_serializer_class(self):
        if self.action == "list":
            return PipelineListSerializer
        if self.action == "create":
            return PipelineCreateSerializer
        return PipelineDetailSerializer

    def get_queryset(self):
        return self.get_service().list().prefetch_related("stages")

    def perform_create(self, serializer):
        data = serializer.validated_data
        data["organization_id"] = self.request.organization_id
        return self.get_service().create(data)

    def perform_destroy(self, instance):
        self.get_service().delete(instance.pk)

    @action(detail=True, methods=["post"], url_path="set-default")
    def set_default(self, request, pk=None):
        service = self.get_service()
        pipeline = service.set_default(pk)
        serializer = PipelineDetailSerializer(pipeline)
        return Response(
            {"success": True, "message": "Pipeline set as default.", "data": serializer.data, "meta": {}},
        )

    @action(detail=True, methods=["post"], url_path="reorder-stages")
    def reorder_stages(self, request, pk=None):
        ser = StageReorderSerializer(data=request.data)
        ser.is_valid(raise_exception=True)
        self.get_service().reorder_stages(pk, ser.validated_data["stage_order"])
        return Response(
            {"success": True, "message": "Stages reordered.", "data": None, "meta": {}},
        )


class PipelineStageViewSet(ServiceViewMixin, viewsets.ModelViewSet):
    """Pipeline Stage API — manage stages within pipelines."""
    service_class = PipelineStageService
    module_name = "pipeline"
    serializer_class = PipelineStageSerializer
    permission_classes = [IsTenantMember, HasModulePermission]
    ordering = ["sort_order"]

    def get_queryset(self):
        qs = self.get_service().list()
        pipeline_id = self.request.query_params.get("pipeline")
        if pipeline_id:
            qs = qs.filter(pipeline_id=pipeline_id)
        return qs

    def perform_create(self, serializer):
        return self.get_service().create(serializer.validated_data)

    def perform_destroy(self, instance):
        self.get_service().delete(instance.pk)
