"""
Django signals — post-save / post-delete hooks for CRM events.
Used to trigger notifications, audit logs, WebSocket updates, and cache invalidation.
"""
import logging
from django.db.models.signals import post_save, post_delete
from django.dispatch import receiver

logger = logging.getLogger("crm")


@receiver(post_save, sender="leads.Lead")
def lead_post_save(sender, instance, created, **kwargs):
    """Trigger events when a lead is created or updated."""
    if created:
        _trigger_crm_event(instance, "lead", "created")
        # Notify assigned user
        if instance.assigned_to_id:
            _notify_assignment(
                instance.assigned_to_id,
                "lead",
                instance.pk,
                f"New lead assigned: {instance.full_name}",
                instance.organization_id,
            )
    else:
        _trigger_crm_event(instance, "lead", "updated")


@receiver(post_save, sender="deals.Deal")
def deal_post_save(sender, instance, created, **kwargs):
    """Trigger events when a deal is created or updated."""
    if created:
        _trigger_crm_event(instance, "deal", "created")
        if instance.assigned_to_id:
            _notify_assignment(
                instance.assigned_to_id,
                "deal",
                instance.pk,
                f"New deal assigned: {instance.name}",
                instance.organization_id,
            )
    else:
        _trigger_crm_event(instance, "deal", "updated")

        # Notify on deal won/lost
        if instance.is_won and instance.assigned_to_id:
            _send_notification(
                instance.assigned_to_id,
                "Deal Won! 🎉",
                f"Deal '{instance.name}' has been won!",
                "deal_won",
                instance.organization_id,
            )
        elif instance.is_lost and instance.assigned_to_id:
            _send_notification(
                instance.assigned_to_id,
                "Deal Lost",
                f"Deal '{instance.name}' has been lost.",
                "deal_lost",
                instance.organization_id,
            )


@receiver(post_save, sender="activities.Activity")
def activity_post_save(sender, instance, created, **kwargs):
    """Trigger events when an activity is created."""
    if created:
        _trigger_crm_event(instance, "activity", "created")


@receiver(post_save, sender="contacts.Contact")
def contact_post_save(sender, instance, created, **kwargs):
    """Trigger events when a contact is created."""
    if created:
        _trigger_crm_event(instance, "contact", "created")


@receiver(post_save, sender="notifications.Notification")
def notification_post_save(sender, instance, created, **kwargs):
    """Push new notifications via WebSocket."""
    if created:
        try:
            from websockets.dispatch import send_notification
            send_notification(str(instance.recipient_id), {
                "id": str(instance.id),
                "title": instance.title,
                "message": instance.message,
                "type": instance.notification_type,
                "entity_id": str(instance.entity_id) if instance.entity_id else None,
                "entity_type": instance.entity_type,
                "action_url": instance.action_url,
                "created_at": instance.created_at.isoformat(),
            })
        except Exception:
            logger.warning("Failed to push notification via WebSocket")


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _trigger_crm_event(instance, entity_type, action):
    """Send a CRM event to WebSocket."""
    try:
        from websockets.dispatch import send_crm_event
        org_id = getattr(instance, "organization_id", None)
        if org_id:
            send_crm_event(str(org_id), {
                "entity_type": entity_type,
                "entity_id": str(instance.pk),
                "action": action,
                "name": str(instance),
            })
    except Exception:
        pass


def _notify_assignment(user_id, entity_type, entity_id, message, organization_id):
    """Create an assignment notification asynchronously."""
    try:
        from tasks.crm_tasks import send_notification_task
        send_notification_task.delay(
            recipient_id=str(user_id),
            title=f"New {entity_type.title()} Assignment",
            message=message,
            notification_type=f"{entity_type}_assigned",
            entity_id=str(entity_id),
            entity_type=entity_type,
            organization_id=str(organization_id) if organization_id else None,
        )
    except Exception:
        logger.warning("Failed to send assignment notification")


def _send_notification(user_id, title, message, notification_type, organization_id):
    """Send a notification asynchronously."""
    try:
        from tasks.crm_tasks import send_notification_task
        send_notification_task.delay(
            recipient_id=str(user_id),
            title=title,
            message=message,
            notification_type=notification_type,
            organization_id=str(organization_id) if organization_id else None,
        )
    except Exception:
        logger.warning("Failed to send notification")
