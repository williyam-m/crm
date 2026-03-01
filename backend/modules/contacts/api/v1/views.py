"""Contacts API Views."""
from rest_framework import viewsets
from core.mixins import ServiceViewMixin
from core.permissions import IsTenantMember, HasModulePermission
from modules.contacts.services import ContactService
from modules.contacts.api.v1.serializers import ContactListSerializer, ContactDetailSerializer


class ContactViewSet(ServiceViewMixin, viewsets.ModelViewSet):
    service_class = ContactService
    module_name = "contacts"
    permission_classes = [IsTenantMember, HasModulePermission]
    search_fields = ["first_name", "last_name", "email", "phone"]
    ordering_fields = ["created_at", "first_name"]
    ordering = ["-created_at"]

    def get_serializer_class(self):
        if self.action == "list":
            return ContactListSerializer
        return ContactDetailSerializer

    def get_queryset(self):
        return self.get_service().list().select_related("account", "assigned_to")

    def perform_create(self, serializer):
        service = self.get_service()
        data = serializer.validated_data
        data["organization_id"] = self.request.organization_id
        return service.create(data)

    def perform_destroy(self, instance):
        self.get_service().delete(instance.pk)
