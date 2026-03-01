"""Audit Log API — read-only."""
from rest_framework import serializers, viewsets
from rest_framework.permissions import IsAuthenticated
from core.permissions import IsTenantMember
from modules.audit.models import AuditLog


class AuditLogSerializer(serializers.ModelSerializer):
    user_email = serializers.SerializerMethodField()

    class Meta:
        model = AuditLog
        fields = "__all__"

    def get_user_email(self, obj):
        return obj.user.email if obj.user else None


class AuditLogViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = AuditLogSerializer
    permission_classes = [IsAuthenticated, IsTenantMember]
    search_fields = ["action", "module", "entity_type"]
    ordering = ["-created_at"]

    def get_queryset(self):
        org_id = getattr(self.request, "organization_id", None)
        qs = AuditLog.objects.all()
        if org_id:
            qs = qs.filter(organization_id=org_id)
        return qs.select_related("user")
