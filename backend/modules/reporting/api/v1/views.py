"""Reporting API Views."""
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from core.mixins import ServiceViewMixin
from core.permissions import IsTenantMember, HasModulePermission
from modules.reporting.services import ReportService
from modules.reporting.api.v1.serializers import (
    ReportListSerializer,
    ReportDetailSerializer,
    ReportCreateSerializer,
    AdhocReportSerializer,
)


class ReportViewSet(ServiceViewMixin, viewsets.ModelViewSet):
    """
    Reporting API — saved reports and ad-hoc queries.

    Endpoints:
        GET     /api/v1/reports/                    — List saved reports
        POST    /api/v1/reports/                    — Create saved report
        GET     /api/v1/reports/{id}/               — Get report detail
        PUT     /api/v1/reports/{id}/               — Update report
        DELETE  /api/v1/reports/{id}/               — Delete report
        POST    /api/v1/reports/{id}/execute/        — Execute saved report
        POST    /api/v1/reports/adhoc/               — Execute ad-hoc report
        GET     /api/v1/reports/dashboard/           — Dashboard stats
    """

    service_class = ReportService
    module_name = "reports"
    permission_classes = [IsTenantMember, HasModulePermission]
    ordering = ["name"]

    def get_serializer_class(self):
        if self.action == "list":
            return ReportListSerializer
        if self.action == "create":
            return ReportCreateSerializer
        return ReportDetailSerializer

    def get_queryset(self):
        return self.get_service().list()

    def perform_create(self, serializer):
        data = serializer.validated_data
        data["organization_id"] = self.request.organization_id
        data["created_by"] = self.request.user
        return self.get_service().create(data)

    def perform_destroy(self, instance):
        self.get_service().delete(instance.pk)

    @action(detail=True, methods=["post"], url_path="execute")
    def execute(self, request, pk=None):
        """Execute a saved report."""
        service = self.get_service()
        results = service.execute_report(pk)
        return Response(
            {
                "success": True,
                "message": "Report executed.",
                "data": results,
                "meta": {"count": len(results) if isinstance(results, list) else 0},
            },
        )

    @action(detail=False, methods=["post"], url_path="adhoc")
    def adhoc(self, request):
        """Execute an ad-hoc report."""
        serializer = AdhocReportSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        service = self.get_service()
        results = service.execute_adhoc(serializer.validated_data)
        return Response(
            {
                "success": True,
                "message": "Ad-hoc report executed.",
                "data": results,
                "meta": {"count": len(results) if isinstance(results, list) else 0},
            },
        )

    @action(detail=False, methods=["get"], url_path="dashboard")
    def dashboard(self, request):
        """Get dashboard statistics."""
        service = self.get_service()
        stats = service.get_dashboard_stats()
        return Response(
            {"success": True, "message": "", "data": stats, "meta": {}},
        )
