"""
Role model — fully dynamic, DB-driven RBAC.
No hardcoded role names.
"""
from django.db import models
from core.models.base import UUIDModel, TimeStampedModel


class Role(UUIDModel, TimeStampedModel):
    """
    Dynamic role entity. Roles are created per organization.
    """
    organization = models.ForeignKey(
        "organization.Organization",
        on_delete=models.CASCADE,
        related_name="roles",
    )
    name = models.CharField(max_length=100)
    slug = models.SlugField(max_length=100, db_index=True)
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True, db_index=True)
    is_admin = models.BooleanField(default=False)
    is_manager = models.BooleanField(default=False)
    is_default = models.BooleanField(default=False)
    sort_order = models.IntegerField(default=0)
    metadata = models.JSONField(default=dict, blank=True)

    class Meta:
        app_label = "authentication"
        db_table = "crm_roles"
        unique_together = ["organization", "slug"]
        ordering = ["sort_order", "name"]

    def __str__(self):
        return f"{self.name} ({self.organization.name})"
