"""
Organization Repository.
"""
from core.repositories.base import BaseRepository
from modules.organization.models import Organization, OrganizationSettings


class OrganizationRepository(BaseRepository):
    model = Organization
    cache_prefix = "organizations"
    cache_ttl = 600

    def _base_queryset(self):
        """Organization repo is NOT tenant-scoped (it IS the tenant)."""
        return self.model.objects.filter(is_active=True)

    def get_by_slug(self, slug):
        return self._base_queryset().filter(slug=slug).first()

    def get_by_domain(self, domain):
        return self._base_queryset().filter(domain=domain).first()


class OrganizationSettingsRepository(BaseRepository):
    model = OrganizationSettings
    cache_prefix = "org_settings"
    cache_ttl = 600

    def get_by_key(self, key):
        return self._base_queryset().filter(key=key).first()

    def get_by_category(self, category):
        return self._base_queryset().filter(category=category)
