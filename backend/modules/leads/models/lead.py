"""
Leads module — the core CRM pipeline entry point.
Fully dynamic fields, configurable statuses, pipeline integration.
"""
import uuid
from django.db import models
from core.models.base import BaseModel


class Lead(BaseModel):
    """
    Lead entity — represents a potential customer/opportunity.
    """
    # Core fields
    first_name = models.CharField(max_length=150)
    last_name = models.CharField(max_length=150)
    email = models.EmailField(blank=True, db_index=True)
    phone = models.CharField(max_length=20, blank=True)
    mobile = models.CharField(max_length=20, blank=True)
    company = models.CharField(max_length=255, blank=True)
    title = models.CharField(max_length=255, blank=True)
    website = models.URLField(blank=True)

    # Dynamic status (DB-driven, not hardcoded)
    status = models.ForeignKey(
        "leads.LeadStatus",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="leads",
    )
    source = models.ForeignKey(
        "leads.LeadSource",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="leads",
    )
    rating = models.ForeignKey(
        "leads.LeadRating",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="leads",
    )

    # Assignment
    assigned_to = models.ForeignKey(
        "users.User",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="assigned_leads",
    )

    # Address
    street = models.CharField(max_length=255, blank=True)
    city = models.CharField(max_length=100, blank=True)
    state = models.CharField(max_length=100, blank=True)
    zip_code = models.CharField(max_length=20, blank=True)
    country = models.CharField(max_length=100, blank=True)

    # Financial
    annual_revenue = models.DecimalField(max_digits=15, decimal_places=2, null=True, blank=True)
    number_of_employees = models.IntegerField(null=True, blank=True)

    # Conversion
    is_converted = models.BooleanField(default=False, db_index=True)
    converted_at = models.DateTimeField(null=True, blank=True)
    converted_contact = models.ForeignKey(
        "contacts.Contact",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="converted_from_leads",
    )
    converted_account = models.ForeignKey(
        "accounts.Account",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="converted_from_leads",
    )
    converted_deal = models.ForeignKey(
        "deals.Deal",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="converted_from_leads",
    )

    # Score
    lead_score = models.IntegerField(default=0, db_index=True)

    # Description
    description = models.TextField(blank=True)

    # Custom fields storage
    custom_field_values = models.JSONField(default=dict, blank=True)

    class Meta:
        app_label = "leads"
        db_table = "crm_leads"
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["organization", "status"]),
            models.Index(fields=["organization", "assigned_to"]),
            models.Index(fields=["organization", "is_converted"]),
            models.Index(fields=["organization", "lead_score"]),
            models.Index(fields=["email"]),
        ]

    def __str__(self):
        return f"{self.first_name} {self.last_name}"

    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}".strip()


class LeadStatus(models.Model):
    """Dynamic lead statuses — configurable per organization."""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    organization = models.ForeignKey(
        "organization.Organization",
        on_delete=models.CASCADE,
        related_name="lead_statuses",
    )
    name = models.CharField(max_length=100)
    slug = models.SlugField(max_length=100)
    color = models.CharField(max_length=7, default="#808080")
    is_active = models.BooleanField(default=True)
    is_default = models.BooleanField(default=False)
    is_converted = models.BooleanField(default=False)
    sort_order = models.IntegerField(default=0)

    class Meta:
        app_label = "leads"
        db_table = "crm_lead_statuses"
        unique_together = ["organization", "slug"]
        ordering = ["sort_order"]

    def __str__(self):
        return self.name


class LeadSource(models.Model):
    """Dynamic lead sources — configurable per organization."""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    organization = models.ForeignKey(
        "organization.Organization",
        on_delete=models.CASCADE,
        related_name="lead_sources",
    )
    name = models.CharField(max_length=100)
    slug = models.SlugField(max_length=100)
    is_active = models.BooleanField(default=True)
    sort_order = models.IntegerField(default=0)

    class Meta:
        app_label = "leads"
        db_table = "crm_lead_sources"
        unique_together = ["organization", "slug"]
        ordering = ["sort_order"]

    def __str__(self):
        return self.name


class LeadRating(models.Model):
    """Dynamic lead ratings — configurable per organization."""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    organization = models.ForeignKey(
        "organization.Organization",
        on_delete=models.CASCADE,
        related_name="lead_ratings",
    )
    name = models.CharField(max_length=100)
    slug = models.SlugField(max_length=100)
    score = models.IntegerField(default=0)
    color = models.CharField(max_length=7, default="#808080")
    is_active = models.BooleanField(default=True)
    sort_order = models.IntegerField(default=0)

    class Meta:
        app_label = "leads"
        db_table = "crm_lead_ratings"
        unique_together = ["organization", "slug"]
        ordering = ["sort_order"]

    def __str__(self):
        return self.name
