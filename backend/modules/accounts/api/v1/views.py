"""Accounts API Views."""
from rest_framework import viewsets
from core.mixins import ServiceViewMixin
from core.permissions import IsTenantMember, HasModulePermission
from modules.accounts.services import AccountService
from modules.accounts.api.v1.serializers import AccountListSerializer, AccountDetailSerializer


class AccountViewSet(ServiceViewMixin, viewsets.ModelViewSet):
    service_class = AccountService
    module_name = "accounts"
    permission_classes = [IsTenantMember, HasModulePermission]
    search_fields = ["name", "phone", "website"]
    ordering_fields = ["created_at", "name", "annual_revenue"]
    ordering = ["-created_at"]

    def get_serializer_class(self):
        return AccountListSerializer if self.action == "list" else AccountDetailSerializer

    def get_queryset(self):
        return self.get_service().list().select_related("industry", "account_type", "assigned_to")

    def perform_create(self, serializer):
        data = serializer.validated_data
        data["organization_id"] = self.request.organization_id
        return self.get_service().create(data)

    def perform_destroy(self, instance):
        self.get_service().delete(instance.pk)
