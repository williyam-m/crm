"""
Organization Service.
"""
import logging
from django.utils.text import slugify
from core.services.base import BaseService
from core.exceptions import ConflictError
from modules.organization.repositories import OrganizationRepository

logger = logging.getLogger("crm")


class OrganizationService(BaseService):
    repository_class = OrganizationRepository

    def create(self, data: dict):
        slug = slugify(data.get("name", ""))
        data["slug"] = slug
        if self.repository.get_by_slug(slug):
            raise ConflictError(f"Organization with slug '{slug}' already exists.")
        return super().create(data)

    def update_settings(self, org_id, key, value, category="general"):
        from modules.organization.models import OrganizationSettings
        setting, created = OrganizationSettings.objects.update_or_create(
            organization_id=org_id,
            key=key,
            defaults={"value": value, "category": category},
        )
        return setting

    def get_settings(self, org_id, category=None):
        from modules.organization.models import OrganizationSettings
        qs = OrganizationSettings.objects.filter(organization_id=org_id)
        if category:
            qs = qs.filter(category=category)
        return qs
