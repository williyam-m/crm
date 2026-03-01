"""
Settings module — global and per-org dynamic configuration.
CRM product name, branding, feature toggles — all configurable here.
"""
import uuid
from django.db import models
from core.models.base import UUIDModel, TimeStampedModel


class SystemSetting(UUIDModel, TimeStampedModel):
    """
    Global system settings — platform-wide config.
    Includes: CRM product name, default branding, system-level flags.
    """
    key = models.CharField(max_length=255, unique=True, db_index=True)
    value = models.JSONField(default=dict)
    category = models.CharField(max_length=100, db_index=True, default="general")
    description = models.TextField(blank=True)
    is_public = models.BooleanField(default=False)  # Exposed to frontend

    class Meta:
        app_label = "settings"
        db_table = "crm_system_settings"
        ordering = ["category", "key"]

    def __str__(self):
        return self.key


class ModuleConfiguration(UUIDModel, TimeStampedModel):
    """
    Per-organization module configuration.
    Enable/disable modules, configure module-specific settings.
    """
    organization = models.ForeignKey(
        "organization.Organization",
        on_delete=models.CASCADE,
        related_name="module_configs",
    )
    module = models.ForeignKey(
        "authentication.CRMModule",
        on_delete=models.CASCADE,
        related_name="org_configs",
    )
    is_enabled = models.BooleanField(default=True)
    settings = models.JSONField(default=dict, blank=True)
    display_name = models.CharField(max_length=255, blank=True)  # Override module name per org
    icon = models.CharField(max_length=50, blank=True)
    sort_order = models.IntegerField(default=0)

    class Meta:
        app_label = "settings"
        db_table = "crm_module_configurations"
        unique_together = ["organization", "module"]
        ordering = ["sort_order"]

    def __str__(self):
        return f"{self.organization.name} — {self.module.name}"
