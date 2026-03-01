"""Email Integration API."""
from rest_framework import serializers, viewsets
from core.mixins import ServiceViewMixin
from core.permissions import IsTenantMember
from core.services.base import BaseService
from core.repositories.base import BaseRepository
from modules.email_integration.models import EmailMessage


class EmailMessageRepository(BaseRepository):
    model = EmailMessage
    cache_prefix = "emails"


class EmailService(BaseService):
    repository_class = EmailMessageRepository


class EmailMessageSerializer(serializers.ModelSerializer):
    class Meta:
        model = EmailMessage
        fields = "__all__"


class EmailMessageViewSet(ServiceViewMixin, viewsets.ModelViewSet):
    service_class = EmailService
    module_name = "emails"
    serializer_class = EmailMessageSerializer
    permission_classes = [IsTenantMember]
    ordering = ["-created_at"]

    def get_queryset(self):
        return self.get_service().list()

    def perform_create(self, serializer):
        data = serializer.validated_data
        data["organization_id"] = self.request.organization_id
        return self.get_service().create(data)
