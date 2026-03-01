"""
Reporting module — aggregation-ready reporting framework.
"""
import uuid
from django.db import models
from core.models.base import UUIDModel, TimeStampedModel


class ReportDefinition(UUIDModel, TimeStampedModel):
    """Saved report definitions — configurable per organization."""
    organization = models.ForeignKey(
        "organization.Organization",
        on_delete=models.CASCADE,
        related_name="reports",
    )
    created_by = models.ForeignKey(
        "users.User",
        on_delete=models.SET_NULL,
        null=True,
        related_name="created_reports",
    )
    
    name = models.CharField(max_length=255)
    slug = models.SlugField(max_length=255)
    description = models.TextField(blank=True)
    module = models.CharField(max_length=100)  # Which CRM module
    
    # Report config
    report_type = models.CharField(max_length=50)  # table, chart, summary, matrix
    filters = models.JSONField(default=dict, blank=True)
    columns = models.JSONField(default=list, blank=True)
    grouping = models.JSONField(default=list, blank=True)
    sorting = models.JSONField(default=list, blank=True)
    aggregations = models.JSONField(default=list, blank=True)
    chart_config = models.JSONField(default=dict, blank=True)
    
    # Sharing
    is_public = models.BooleanField(default=False)
    shared_with_roles = models.JSONField(default=list, blank=True)
    
    is_active = models.BooleanField(default=True)
    metadata = models.JSONField(default=dict, blank=True)

    class Meta:
        app_label = "reporting"
        db_table = "crm_report_definitions"
        unique_together = ["organization", "slug"]
        ordering = ["name"]

    def __str__(self):
        return self.name
