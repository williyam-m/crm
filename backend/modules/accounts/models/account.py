"""
Accounts module — represents companies/organizations in the CRM.
"""
from django.db import models
from core.models.base import BaseModel


class Account(BaseModel):
    """Account entity — a company or organization."""
    name = models.CharField(max_length=255, db_index=True)
    website = models.URLField(blank=True)
    phone = models.CharField(max_length=20, blank=True)
    fax = models.CharField(max_length=20, blank=True)
    
    industry = models.ForeignKey(
        "accounts.Industry",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="accounts",
    )
    account_type = models.ForeignKey(
        "accounts.AccountType",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="accounts",
    )
    
    assigned_to = models.ForeignKey(
        "users.User",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="assigned_accounts",
    )
    parent_account = models.ForeignKey(
        "self",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="sub_accounts",
    )
    
    # Address
    billing_street = models.CharField(max_length=255, blank=True)
    billing_city = models.CharField(max_length=100, blank=True)
    billing_state = models.CharField(max_length=100, blank=True)
    billing_zip = models.CharField(max_length=20, blank=True)
    billing_country = models.CharField(max_length=100, blank=True)
    
    shipping_street = models.CharField(max_length=255, blank=True)
    shipping_city = models.CharField(max_length=100, blank=True)
    shipping_state = models.CharField(max_length=100, blank=True)
    shipping_zip = models.CharField(max_length=20, blank=True)
    shipping_country = models.CharField(max_length=100, blank=True)
    
    annual_revenue = models.DecimalField(max_digits=15, decimal_places=2, null=True, blank=True)
    number_of_employees = models.IntegerField(null=True, blank=True)
    description = models.TextField(blank=True)
    
    custom_field_values = models.JSONField(default=dict, blank=True)

    class Meta:
        app_label = "accounts"
        db_table = "crm_accounts"
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["organization", "assigned_to"]),
            models.Index(fields=["organization", "industry"]),
        ]

    def __str__(self):
        return self.name


class Industry(models.Model):
    """Dynamic industry types."""
    id = models.UUIDField(primary_key=True, default=__import__("uuid").uuid4, editable=False)
    organization = models.ForeignKey(
        "organization.Organization", on_delete=models.CASCADE, related_name="industries",
    )
    name = models.CharField(max_length=100)
    slug = models.SlugField(max_length=100)
    is_active = models.BooleanField(default=True)
    sort_order = models.IntegerField(default=0)

    class Meta:
        app_label = "accounts"
        db_table = "crm_industries"
        unique_together = ["organization", "slug"]
        ordering = ["sort_order"]

    def __str__(self):
        return self.name


class AccountType(models.Model):
    """Dynamic account types."""
    id = models.UUIDField(primary_key=True, default=__import__("uuid").uuid4, editable=False)
    organization = models.ForeignKey(
        "organization.Organization", on_delete=models.CASCADE, related_name="account_types",
    )
    name = models.CharField(max_length=100)
    slug = models.SlugField(max_length=100)
    is_active = models.BooleanField(default=True)
    sort_order = models.IntegerField(default=0)

    class Meta:
        app_label = "accounts"
        db_table = "crm_account_types"
        unique_together = ["organization", "slug"]
        ordering = ["sort_order"]

    def __str__(self):
        return self.name
