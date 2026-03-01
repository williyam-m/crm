"""
Audit module — complete audit trail for all CRM operations.
"""
import uuid
from django.db import models
from core.models.base import UUIDModel, TimeStampedModel


class AuditLog(UUIDModel, TimeStampedModel):
    """Audit log entry — immutable record of a CRM operation."""
    organization = models.ForeignKey(
        "organization.Organization",
        on_delete=models.CASCADE,
        related_name="audit_logs",
    )
    user = models.ForeignKey(
        "users.User",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="audit_logs",
    )
    
    # Action
    action = models.CharField(max_length=50, db_index=True)  # create, update, delete, login, etc.
    module = models.CharField(max_length=100, db_index=True)
    
    # Target
    entity_id = models.UUIDField(null=True, blank=True, db_index=True)
    entity_type = models.CharField(max_length=100, blank=True)
    entity_name = models.CharField(max_length=255, blank=True)
    
    # Change details
    old_values = models.JSONField(default=dict, blank=True)
    new_values = models.JSONField(default=dict, blank=True)
    changes = models.JSONField(default=dict, blank=True)
    
    # Request info
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.TextField(blank=True)
    request_path = models.CharField(max_length=500, blank=True)
    request_method = models.CharField(max_length=10, blank=True)
    
    # Metadata
    metadata = models.JSONField(default=dict, blank=True)

    class Meta:
        app_label = "audit"
        db_table = "crm_audit_logs"
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["organization", "action"]),
            models.Index(fields=["organization", "module"]),
            models.Index(fields=["organization", "user"]),
            models.Index(fields=["organization", "created_at"]),
        ]

    def __str__(self):
        return f"{self.action} — {self.module} — {self.user}"
