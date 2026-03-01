"""
Email Integration module — email tracking structure.
"""
import uuid
from django.db import models
from core.models.base import BaseModel


class EmailAccount(BaseModel):
    """Email account linked to a CRM user."""
    user = models.ForeignKey(
        "users.User",
        on_delete=models.CASCADE,
        related_name="email_accounts",
    )
    email_address = models.EmailField()
    provider = models.CharField(max_length=50)  # gmail, outlook, smtp
    is_active = models.BooleanField(default=True)
    is_default = models.BooleanField(default=False)
    settings = models.JSONField(default=dict, blank=True)

    class Meta:
        app_label = "email_integration"
        db_table = "crm_email_accounts"

    def __str__(self):
        return self.email_address


class EmailMessage(BaseModel):
    """Email message record — tracks sent/received emails."""
    email_account = models.ForeignKey(
        EmailAccount,
        on_delete=models.CASCADE,
        related_name="messages",
        null=True,
        blank=True,
    )
    subject = models.CharField(max_length=500)
    body_text = models.TextField(blank=True)
    body_html = models.TextField(blank=True)
    from_email = models.EmailField()
    to_emails = models.JSONField(default=list)
    cc_emails = models.JSONField(default=list, blank=True)
    bcc_emails = models.JSONField(default=list, blank=True)
    
    # Direction
    is_incoming = models.BooleanField(default=False)
    is_read = models.BooleanField(default=False)
    
    # Related entities
    related_lead = models.ForeignKey(
        "leads.Lead", on_delete=models.SET_NULL, null=True, blank=True, related_name="emails",
    )
    related_contact = models.ForeignKey(
        "contacts.Contact", on_delete=models.SET_NULL, null=True, blank=True, related_name="emails",
    )
    related_deal = models.ForeignKey(
        "deals.Deal", on_delete=models.SET_NULL, null=True, blank=True, related_name="emails",
    )
    
    sent_at = models.DateTimeField(null=True, blank=True)
    message_id = models.CharField(max_length=255, blank=True, db_index=True)
    thread_id = models.CharField(max_length=255, blank=True, db_index=True)
    
    metadata = models.JSONField(default=dict, blank=True)

    class Meta:
        app_label = "email_integration"
        db_table = "crm_email_messages"
        ordering = ["-created_at"]

    def __str__(self):
        return self.subject
