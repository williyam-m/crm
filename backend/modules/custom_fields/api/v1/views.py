"""Custom Fields API."""
from rest_framework import serializers, viewsets
from core.permissions import IsTenantMember, IsOrganizationAdmin
from modules.custom_fields.models import CustomFieldDefinition


class CustomFieldSerializer(serializers.ModelSerializer):
    class Meta:
        model = CustomFieldDefinition
        fields = "__all__"


class CustomFieldViewSet(viewsets.ModelViewSet):
    serializer_class = CustomFieldSerializer
    permission_classes = [IsTenantMember, IsOrganizationAdmin]
    ordering = ["module", "sort_order"]

    def get_queryset(self):
        org_id = getattr(self.request, "organization_id", None)
        qs = CustomFieldDefinition.objects.filter(is_active=True)
        if org_id:
            qs = qs.filter(organization_id=org_id)
        module = self.request.query_params.get("module")
        if module:
            qs = qs.filter(module__slug=module)
        return qs
