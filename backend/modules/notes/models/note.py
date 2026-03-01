"""
Notes module — universal notes attachable to any CRM entity.
"""
from django.db import models
from core.models.base import BaseModel


class Note(BaseModel):
    """Note entity — attachable to any CRM record."""
    title = models.CharField(max_length=255, blank=True)
    content = models.TextField()
    
    # Polymorphic relations to any entity
    related_lead = models.ForeignKey(
        "leads.Lead", on_delete=models.CASCADE, null=True, blank=True, related_name="notes",
    )
    related_contact = models.ForeignKey(
        "contacts.Contact", on_delete=models.CASCADE, null=True, blank=True, related_name="notes",
    )
    related_account = models.ForeignKey(
        "accounts.Account", on_delete=models.CASCADE, null=True, blank=True, related_name="notes",
    )
    related_deal = models.ForeignKey(
        "deals.Deal", on_delete=models.CASCADE, null=True, blank=True, related_name="notes",
    )
    
    # Visibility
    is_private = models.BooleanField(default=False)
    
    custom_field_values = models.JSONField(default=dict, blank=True)

    class Meta:
        app_label = "notes"
        db_table = "crm_notes"
        ordering = ["-created_at"]

    def __str__(self):
        return self.title or f"Note {self.id}"
