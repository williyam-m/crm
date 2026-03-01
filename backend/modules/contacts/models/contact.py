"""
Contacts module — represents converted leads / known contacts.
"""
import uuid
from django.db import models
from core.models.base import BaseModel


class Contact(BaseModel):
    """Contact entity — a person associated with an account."""
    first_name = models.CharField(max_length=150)
    last_name = models.CharField(max_length=150)
    email = models.EmailField(blank=True, db_index=True)
    phone = models.CharField(max_length=20, blank=True)
    mobile = models.CharField(max_length=20, blank=True)
    title = models.CharField(max_length=255, blank=True)
    department = models.CharField(max_length=255, blank=True)
    
    account = models.ForeignKey(
        "accounts.Account",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="contacts",
    )
    assigned_to = models.ForeignKey(
        "users.User",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="assigned_contacts",
    )
    
    # Address
    street = models.CharField(max_length=255, blank=True)
    city = models.CharField(max_length=100, blank=True)
    state = models.CharField(max_length=100, blank=True)
    zip_code = models.CharField(max_length=20, blank=True)
    country = models.CharField(max_length=100, blank=True)
    
    date_of_birth = models.DateField(null=True, blank=True)
    description = models.TextField(blank=True)
    
    # Social
    linkedin = models.URLField(blank=True)
    twitter = models.CharField(max_length=100, blank=True)
    
    # Opt-in
    email_opt_out = models.BooleanField(default=False)
    
    custom_field_values = models.JSONField(default=dict, blank=True)

    class Meta:
        app_label = "contacts"
        db_table = "crm_contacts"
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["organization", "account"]),
            models.Index(fields=["organization", "assigned_to"]),
            models.Index(fields=["email"]),
        ]

    def __str__(self):
        return f"{self.first_name} {self.last_name}"

    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}".strip()
