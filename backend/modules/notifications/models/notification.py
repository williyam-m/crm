"""
Notifications module — realtime notifications via WebSocket.
"""
import uuid
from django.db import models
from core.models.base import UUIDModel, TimeStampedModel


class Notification(UUIDModel, TimeStampedModel):
    """Notification entity — delivered via WebSocket and stored in DB."""
    organization = models.ForeignKey(
        "organization.Organization",
        on_delete=models.CASCADE,
        related_name="notifications",
    )
    recipient = models.ForeignKey(
        "users.User",
        on_delete=models.CASCADE,
        related_name="notifications",
    )
    
    # Notification content
    title = models.CharField(max_length=255)
    message = models.TextField()
    notification_type = models.CharField(max_length=50, db_index=True)
    
    # Related entity
    entity_id = models.UUIDField(null=True, blank=True)
    entity_type = models.CharField(max_length=100, blank=True)
    action_url = models.CharField(max_length=500, blank=True)
    
    # State
    is_read = models.BooleanField(default=False, db_index=True)
    read_at = models.DateTimeField(null=True, blank=True)
    
    # Delivery
    is_delivered = models.BooleanField(default=False)
    delivered_at = models.DateTimeField(null=True, blank=True)
    
    metadata = models.JSONField(default=dict, blank=True)

    class Meta:
        app_label = "notifications"
        db_table = "crm_notifications"
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["recipient", "is_read"]),
            models.Index(fields=["organization", "notification_type"]),
        ]

    def __str__(self):
        return f"{self.title} → {self.recipient}"
