"""
Mixin for API views — provides standard CRUD with service layer integration.
"""
from rest_framework import status
from rest_framework.response import Response
from core.permissions import IsTenantMember, HasModulePermission


class ServiceViewMixin:
    """
    Mixin that wires views to the service layer.
    Views become thin — they only handle HTTP concerns.
    """

    service_class = None
    module_name = None
    permission_classes = [IsTenantMember, HasModulePermission]

    def get_service(self):
        return self.service_class(
            organization_id=getattr(self.request, "organization_id", None),
            user=self.request.user,
        )


class BulkOperationMixin:
    """Mixin for bulk create/update/delete endpoints."""

    def bulk_create(self, request, *args, **kwargs):
        service = self.get_service()
        dto_class = getattr(self, "bulk_create_dto_class", None)
        if dto_class:
            dto = dto_class(data=request.data, many=True)
            dto.is_valid(raise_exception=True)
            items = dto.validated_data
        else:
            items = request.data

        results = service.bulk_create(items)
        serializer = self.get_serializer(results, many=True)
        return Response(
            {
                "success": True,
                "message": f"{len(results)} records created.",
                "data": serializer.data,
                "meta": {},
            },
            status=status.HTTP_201_CREATED,
        )

    def bulk_delete(self, request, *args, **kwargs):
        from core.dto import BulkOperationDTO

        dto = BulkOperationDTO(data=request.data)
        dto.is_valid(raise_exception=True)
        pks = dto.validated_data["ids"]

        service = self.get_service()
        service.bulk_delete(pks)

        return Response(
            {
                "success": True,
                "message": f"{len(pks)} records deleted.",
                "data": None,
                "meta": {},
            },
            status=status.HTTP_200_OK,
        )
