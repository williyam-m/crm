"""Notes API."""
from rest_framework import serializers, viewsets
from core.mixins import ServiceViewMixin
from core.permissions import IsTenantMember, HasModulePermission
from modules.notes.models import Note
from modules.notes.services import NoteService


class NoteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Note
        fields = "__all__"


class NoteViewSet(ServiceViewMixin, viewsets.ModelViewSet):
    service_class = NoteService
    module_name = "notes"
    serializer_class = NoteSerializer
    permission_classes = [IsTenantMember, HasModulePermission]
    ordering = ["-created_at"]

    def get_queryset(self):
        qs = self.get_service().list()
        # Filter by related entity
        for param in ["related_lead", "related_contact", "related_account", "related_deal"]:
            val = self.request.query_params.get(param)
            if val:
                qs = qs.filter(**{param: val})
        return qs

    def perform_create(self, serializer):
        data = serializer.validated_data
        data["organization_id"] = self.request.organization_id
        return self.get_service().create(data)

    def perform_destroy(self, instance):
        self.get_service().delete(instance.pk)
