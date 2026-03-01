"""
Organization module — Multi-tenant foundation.
Each organization is a separate tenant with complete data isolation.
"""
from django.db import models
from core.models.base import UUIDModel, TimeStampedModel


class Organization(UUIDModel, TimeStampedModel):
    """
    The root tenant entity. All CRM data belongs to an organization.
    """
    name = models.CharField(max_length=255)
    slug = models.SlugField(max_length=255, unique=True, db_index=True)
    domain = models.CharField(max_length=255, blank=True, null=True, unique=True)
    logo = models.ImageField(upload_to="org_logos/", blank=True, null=True)
    
    # Branding (all configurable)
    primary_color = models.CharField(max_length=7, default="#1976D2")
    secondary_color = models.CharField(max_length=7, default="#424242")
    accent_color = models.CharField(max_length=7, default="#FF5722")
    
    # Configuration
    timezone = models.CharField(max_length=50, default="UTC")
    date_format = models.CharField(max_length=20, default="YYYY-MM-DD")
    currency = models.CharField(max_length=3, default="USD")
    language = models.CharField(max_length=10, default="en")
    
    # Subscription / Limits
    plan = models.CharField(max_length=50, default="free")
    max_users = models.IntegerField(default=5)
    max_records = models.IntegerField(default=10000)
    
    # Status
    is_active = models.BooleanField(default=True, db_index=True)
    is_verified = models.BooleanField(default=False)
    
    # Contact
    email = models.EmailField(blank=True)
    phone = models.CharField(max_length=20, blank=True)
    address = models.TextField(blank=True)
    website = models.URLField(blank=True)
    
    # Metadata
    metadata = models.JSONField(default=dict, blank=True)

    class Meta:
        app_label = "organization"
        db_table = "crm_organizations"
        ordering = ["name"]

    def __str__(self):
        return self.name


class OrganizationSettings(UUIDModel, TimeStampedModel):
    """
    Dynamic settings for each organization — fully configurable.
    Stored as key-value pairs.
    """
    organization = models.ForeignKey(
        Organization,
        on_delete=models.CASCADE,
        related_name="settings",
    )
    key = models.CharField(max_length=255, db_index=True)
    value = models.JSONField(default=dict)
    category = models.CharField(max_length=100, db_index=True, default="general")
    description = models.TextField(blank=True)

    class Meta:
        app_label = "organization"
        db_table = "crm_organization_settings"
        unique_together = ["organization", "key"]

    def __str__(self):
        return f"{self.organization.name} — {self.key}"
