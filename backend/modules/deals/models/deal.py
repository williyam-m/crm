"""
Deals module — sales pipeline management.
"""
import uuid
from django.db import models
from core.models.base import BaseModel


class Deal(BaseModel):
    """Deal entity — a sales opportunity in the pipeline."""
    name = models.CharField(max_length=255, db_index=True)
    amount = models.DecimalField(max_digits=15, decimal_places=2, null=True, blank=True)
    closing_date = models.DateField(null=True, blank=True)
    probability = models.IntegerField(default=0)  # 0-100%
    
    # Pipeline (configurable)
    pipeline = models.ForeignKey(
        "pipeline.Pipeline",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="deals",
    )
    stage = models.ForeignKey(
        "pipeline.PipelineStage",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="deals",
    )
    
    # Relationships
    account = models.ForeignKey(
        "accounts.Account",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="deals",
    )
    contact = models.ForeignKey(
        "contacts.Contact",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="deals",
    )
    assigned_to = models.ForeignKey(
        "users.User",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="assigned_deals",
    )
    
    # Type (dynamic)
    deal_type = models.CharField(max_length=100, blank=True)
    
    # Win/Loss
    is_won = models.BooleanField(default=False)
    is_lost = models.BooleanField(default=False)
    lost_reason = models.TextField(blank=True)
    won_at = models.DateTimeField(null=True, blank=True)
    lost_at = models.DateTimeField(null=True, blank=True)
    
    description = models.TextField(blank=True)
    custom_field_values = models.JSONField(default=dict, blank=True)

    class Meta:
        app_label = "deals"
        db_table = "crm_deals"
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["organization", "pipeline", "stage"]),
            models.Index(fields=["organization", "assigned_to"]),
            models.Index(fields=["organization", "closing_date"]),
            models.Index(fields=["organization", "is_won"]),
        ]

    def __str__(self):
        return self.name
