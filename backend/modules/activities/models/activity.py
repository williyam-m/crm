"""
Activities module — Calls, Meetings, Tasks.
All activity types are configurable via DB.
"""
import uuid
from django.db import models
from core.models.base import BaseModel


class Activity(BaseModel):
    """
    Activity entity — represents a call, meeting, task, or any custom activity type.
    Activity types are NOT hardcoded — they are DB-driven.
    """
    subject = models.CharField(max_length=255)
    
    # Activity type (dynamic, from DB)
    activity_type = models.ForeignKey(
        "activities.ActivityType",
        on_delete=models.SET_NULL,
        null=True,
        related_name="activities",
    )
    
    # Status (dynamic)
    status = models.ForeignKey(
        "activities.ActivityStatus",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="activities",
    )
    
    # Priority (dynamic)
    priority = models.ForeignKey(
        "activities.ActivityPriority",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="activities",
    )
    
    # Scheduling
    start_datetime = models.DateTimeField(null=True, blank=True)
    end_datetime = models.DateTimeField(null=True, blank=True)
    due_date = models.DateField(null=True, blank=True, db_index=True)
    is_all_day = models.BooleanField(default=False)
    
    # Assignment
    assigned_to = models.ForeignKey(
        "users.User",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="assigned_activities",
    )
    
    # Related entities (polymorphic relations via GenericForeignKey alternative)
    related_lead = models.ForeignKey(
        "leads.Lead", on_delete=models.SET_NULL, null=True, blank=True, related_name="activities",
    )
    related_contact = models.ForeignKey(
        "contacts.Contact", on_delete=models.SET_NULL, null=True, blank=True, related_name="activities",
    )
    related_account = models.ForeignKey(
        "accounts.Account", on_delete=models.SET_NULL, null=True, blank=True, related_name="activities",
    )
    related_deal = models.ForeignKey(
        "deals.Deal", on_delete=models.SET_NULL, null=True, blank=True, related_name="activities",
    )
    
    # Call-specific
    call_duration = models.IntegerField(null=True, blank=True)  # in seconds
    call_result = models.CharField(max_length=100, blank=True)
    
    # Meeting-specific
    location = models.CharField(max_length=255, blank=True)
    meeting_url = models.URLField(blank=True)
    
    # Completion
    is_completed = models.BooleanField(default=False, db_index=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    
    # Reminder
    reminder_at = models.DateTimeField(null=True, blank=True)
    
    description = models.TextField(blank=True)
    custom_field_values = models.JSONField(default=dict, blank=True)

    class Meta:
        app_label = "activities"
        db_table = "crm_activities"
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["organization", "activity_type"]),
            models.Index(fields=["organization", "assigned_to"]),
            models.Index(fields=["organization", "due_date"]),
            models.Index(fields=["organization", "is_completed"]),
        ]

    def __str__(self):
        return self.subject


class ActivityType(models.Model):
    """Dynamic activity types (Call, Meeting, Task, etc.)."""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    organization = models.ForeignKey(
        "organization.Organization", on_delete=models.CASCADE, related_name="activity_types",
    )
    name = models.CharField(max_length=100)
    slug = models.SlugField(max_length=100)
    icon = models.CharField(max_length=50, blank=True)
    color = models.CharField(max_length=7, default="#1976D2")
    is_active = models.BooleanField(default=True)
    sort_order = models.IntegerField(default=0)

    class Meta:
        app_label = "activities"
        db_table = "crm_activity_types"
        unique_together = ["organization", "slug"]
        ordering = ["sort_order"]

    def __str__(self):
        return self.name


class ActivityStatus(models.Model):
    """Dynamic activity statuses."""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    organization = models.ForeignKey(
        "organization.Organization", on_delete=models.CASCADE, related_name="activity_statuses",
    )
    name = models.CharField(max_length=100)
    slug = models.SlugField(max_length=100)
    is_active = models.BooleanField(default=True)
    is_completed = models.BooleanField(default=False)
    sort_order = models.IntegerField(default=0)

    class Meta:
        app_label = "activities"
        db_table = "crm_activity_statuses"
        unique_together = ["organization", "slug"]
        ordering = ["sort_order"]

    def __str__(self):
        return self.name


class ActivityPriority(models.Model):
    """Dynamic activity priorities."""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    organization = models.ForeignKey(
        "organization.Organization", on_delete=models.CASCADE, related_name="activity_priorities",
    )
    name = models.CharField(max_length=100)
    slug = models.SlugField(max_length=100)
    color = models.CharField(max_length=7, default="#808080")
    is_active = models.BooleanField(default=True)
    sort_order = models.IntegerField(default=0)

    class Meta:
        app_label = "activities"
        db_table = "crm_activity_priorities"
        unique_together = ["organization", "slug"]
        ordering = ["sort_order"]

    def __str__(self):
        return self.name
