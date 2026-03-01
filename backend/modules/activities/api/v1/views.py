"""Activities API Views."""
from rest_framework import viewsets
from core.mixins import ServiceViewMixin
from core.permissions import IsTenantMember, HasModulePermission
from modules.activities.services import ActivityService
from modules.activities.api.v1.serializers import ActivityListSerializer, ActivityDetailSerializer


class ActivityViewSet(ServiceViewMixin, viewsets.ModelViewSet):
    service_class = ActivityService
    module_name = "activities"
    permission_classes = [IsTenantMember, HasModulePermission]
    search_fields = ["subject"]
    ordering = ["-created_at"]

    def get_serializer_class(self):
        return ActivityListSerializer if self.action == "list" else ActivityDetailSerializer

    def get_queryset(self):
        return self.get_service().list().select_related("activity_type", "status", "priority", "assigned_to")

    def perform_create(self, serializer):
        data = serializer.validated_data
        data["organization_id"] = self.request.organization_id
        return self.get_service().create(data)

    def perform_destroy(self, instance):
        self.get_service().delete(instance.pk)
