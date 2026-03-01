"""
Custom Fields Engine — dynamic schema support.
Allows organizations to define custom fields per module without schema changes.
"""
import uuid
from django.db import models
from core.models.base import UUIDModel, TimeStampedModel


class CustomFieldDefinition(UUIDModel, TimeStampedModel):
    """
    Defines a custom field for a module. Schema-less extension.
    The actual values are stored as JSON in each entity's custom_field_values.
    """
    organization = models.ForeignKey(
        "organization.Organization",
        on_delete=models.CASCADE,
        related_name="custom_fields",
    )
    module = models.ForeignKey(
        "authentication.CRMModule",
        on_delete=models.CASCADE,
        related_name="custom_fields",
    )
    
    # Field definition
    field_name = models.CharField(max_length=100)
    field_slug = models.SlugField(max_length=100)
    field_type = models.CharField(max_length=50, db_index=True)  # text, number, date, select, multiselect, email, phone, url, boolean, currency, percentage, textarea, lookup
    
    # Display
    label = models.CharField(max_length=255)
    placeholder = models.CharField(max_length=255, blank=True)
    help_text = models.CharField(max_length=500, blank=True)
    
    # Validation
    is_required = models.BooleanField(default=False)
    is_unique = models.BooleanField(default=False)
    max_length = models.IntegerField(null=True, blank=True)
    min_value = models.DecimalField(max_digits=15, decimal_places=2, null=True, blank=True)
    max_value = models.DecimalField(max_digits=15, decimal_places=2, null=True, blank=True)
    default_value = models.JSONField(null=True, blank=True)
    
    # For select/multiselect
    options = models.JSONField(default=list, blank=True)
    
    # For lookup fields
    lookup_module = models.CharField(max_length=100, blank=True)
    
    # Visibility
    is_active = models.BooleanField(default=True, db_index=True)
    is_system = models.BooleanField(default=False)  # System fields can't be deleted
    show_in_list = models.BooleanField(default=False)
    show_in_detail = models.BooleanField(default=True)
    show_in_create = models.BooleanField(default=True)
    
    sort_order = models.IntegerField(default=0)
    section = models.CharField(max_length=100, default="default")
    metadata = models.JSONField(default=dict, blank=True)

    class Meta:
        app_label = "custom_fields"
        db_table = "crm_custom_field_definitions"
        unique_together = ["organization", "module", "field_slug"]
        ordering = ["sort_order"]

    def __str__(self):
        return f"{self.module.name}.{self.field_name}"
