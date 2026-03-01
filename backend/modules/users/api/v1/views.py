"""Users API Views."""
from rest_framework import viewsets
from core.mixins import ServiceViewMixin
from core.permissions import IsTenantMember, HasModulePermission
from modules.users.services import UserService
from modules.users.api.v1.serializers import UserListSerializer, UserDetailSerializer


class UserViewSet(ServiceViewMixin, viewsets.ModelViewSet):
    service_class = UserService
    module_name = "users"
    permission_classes = [IsTenantMember, HasModulePermission]

    def get_serializer_class(self):
        if self.action == "list":
            return UserListSerializer
        return UserDetailSerializer

    def get_queryset(self):
        service = self.get_service()
        return service.list().select_related("role")
