"""
Permission models — Module-level and field-level permissions.
All DB-driven, fully configurable per role.
"""
from django.db import models
from core.models.base import UUIDModel, TimeStampedModel


class CRMModule(UUIDModel, TimeStampedModel):
    """
    Represents a CRM module (Leads, Contacts, Deals, etc.).
    Modules are dynamic — new ones can be added via DB.
    """
    name = models.CharField(max_length=100)
    slug = models.SlugField(max_length=100, unique=True, db_index=True)
    description = models.TextField(blank=True)
    icon = models.CharField(max_length=50, blank=True)
    is_active = models.BooleanField(default=True, db_index=True)
    is_system = models.BooleanField(default=False)  # System modules can't be deleted
    sort_order = models.IntegerField(default=0)
    metadata = models.JSONField(default=dict, blank=True)

    class Meta:
        app_label = "authentication"
        db_table = "crm_modules"
        ordering = ["sort_order", "name"]

    def __str__(self):
        return self.name


class RoleModulePermission(UUIDModel, TimeStampedModel):
    """
    Maps Role → Module with CRUD permissions.
    Fully configurable per organization.
    """
    role = models.ForeignKey(
        "authentication.Role",
        on_delete=models.CASCADE,
        related_name="module_permissions",
    )
    module = models.ForeignKey(
        CRMModule,
        on_delete=models.CASCADE,
        related_name="role_permissions",
    )
    can_create = models.BooleanField(default=False)
    can_read = models.BooleanField(default=True)
    can_update = models.BooleanField(default=False)
    can_delete = models.BooleanField(default=False)
    can_export = models.BooleanField(default=False)
    can_import = models.BooleanField(default=False)
    can_bulk_update = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    metadata = models.JSONField(default=dict, blank=True)

    class Meta:
        app_label = "authentication"
        db_table = "crm_role_module_permissions"
        unique_together = ["role", "module"]

    def __str__(self):
        return f"{self.role.name} → {self.module.name}"


class FeatureFlag(UUIDModel, TimeStampedModel):
    """
    Feature flags — enable/disable features per organization.
    """
    organization = models.ForeignKey(
        "organization.Organization",
        on_delete=models.CASCADE,
        related_name="feature_flags",
        null=True,
        blank=True,
    )
    name = models.CharField(max_length=100)
    slug = models.SlugField(max_length=100, db_index=True)
    is_enabled = models.BooleanField(default=False)
    description = models.TextField(blank=True)
    metadata = models.JSONField(default=dict, blank=True)

    class Meta:
        app_label = "authentication"
        db_table = "crm_feature_flags"
        unique_together = ["organization", "slug"]

    def __str__(self):
        return f"{self.name} ({'ON' if self.is_enabled else 'OFF'})"
