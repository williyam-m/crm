"""Reporting Repository."""
from core.repositories.base import BaseRepository
from modules.reporting.models import ReportDefinition


class ReportRepository(BaseRepository):
    model = ReportDefinition
    cache_prefix = "reports"
    cache_ttl = 300

    def get_by_module(self, module_name):
        return self._base_queryset().filter(module=module_name)

    def get_public(self):
        return self._base_queryset().filter(is_public=True)

    def get_by_user(self, user_id):
        return self._base_queryset().filter(created_by_id=user_id)

    def _base_queryset(self):
        """ReportDefinition uses organization FK directly."""
        qs = self.model.objects.filter(is_active=True)
        if self.organization_id:
            qs = qs.filter(organization_id=self.organization_id)
        return qs
