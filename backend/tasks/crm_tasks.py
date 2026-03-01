"""
Celery tasks — background operations for the CRM platform.
"""
import logging
from celery import shared_task
from django.utils import timezone

logger = logging.getLogger("crm")


# ---------------------------------------------------------------------------
# Notification Tasks
# ---------------------------------------------------------------------------

@shared_task(bind=True, max_retries=3, default_retry_delay=60)
def send_notification_task(self, recipient_id, title, message, notification_type,
                           entity_id=None, entity_type=None, action_url="",
                           organization_id=None, metadata=None):
    """Create a notification record and push via WebSocket."""
    try:
        from modules.notifications.models import Notification

        notification = Notification.objects.create(
            organization_id=organization_id,
            recipient_id=recipient_id,
            title=title,
            message=message,
            notification_type=notification_type,
            entity_id=entity_id,
            entity_type=entity_type,
            action_url=action_url,
            metadata=metadata or {},
        )

        # Push via WebSocket
        from websockets.dispatch import send_notification
        send_notification(str(recipient_id), {
            "id": str(notification.id),
            "title": title,
            "message": message,
            "type": notification_type,
            "entity_id": str(entity_id) if entity_id else None,
            "entity_type": entity_type,
            "action_url": action_url,
            "created_at": notification.created_at.isoformat(),
        })

        logger.info("Notification sent to user %s: %s", recipient_id, title)
        return str(notification.id)
    except Exception as exc:
        logger.exception("Failed to send notification")
        raise self.retry(exc=exc)


@shared_task
def send_bulk_notifications(recipient_ids, title, message, notification_type,
                            organization_id=None, **kwargs):
    """Send notifications to multiple users."""
    for recipient_id in recipient_ids:
        send_notification_task.delay(
            recipient_id=recipient_id,
            title=title,
            message=message,
            notification_type=notification_type,
            organization_id=organization_id,
            **kwargs,
        )


# ---------------------------------------------------------------------------
# Audit Tasks
# ---------------------------------------------------------------------------

@shared_task
def create_audit_log(organization_id, user_id, action, module,
                     entity_id=None, entity_type=None, entity_name=None,
                     old_values=None, new_values=None, changes=None,
                     ip_address=None, user_agent=None,
                     request_path=None, request_method=None, metadata=None):
    """Create an audit log entry asynchronously."""
    try:
        from modules.audit.models import AuditLog

        AuditLog.objects.create(
            organization_id=organization_id,
            user_id=user_id,
            action=action,
            module=module,
            entity_id=entity_id,
            entity_type=entity_type or "",
            entity_name=entity_name or "",
            old_values=old_values or {},
            new_values=new_values or {},
            changes=changes or {},
            ip_address=ip_address,
            user_agent=user_agent or "",
            request_path=request_path or "",
            request_method=request_method or "",
            metadata=metadata or {},
        )
    except Exception:
        logger.exception("Failed to create audit log")


# ---------------------------------------------------------------------------
# Email Tasks
# ---------------------------------------------------------------------------

@shared_task(bind=True, max_retries=3, default_retry_delay=120)
def send_email_task(self, to_emails, subject, body_html, body_text=None,
                    from_email=None, cc_emails=None, bcc_emails=None,
                    organization_id=None, related_entity=None):
    """Send an email via Django's email backend."""
    try:
        from django.core.mail import EmailMultiAlternatives
        from django.conf import settings

        from_addr = from_email or settings.DEFAULT_FROM_EMAIL

        email = EmailMultiAlternatives(
            subject=subject,
            body=body_text or "",
            from_email=from_addr,
            to=to_emails if isinstance(to_emails, list) else [to_emails],
            cc=cc_emails or [],
            bcc=bcc_emails or [],
        )
        if body_html:
            email.attach_alternative(body_html, "text/html")
        email.send()

        logger.info("Email sent: %s to %s", subject, to_emails)
    except Exception as exc:
        logger.exception("Failed to send email")
        raise self.retry(exc=exc)


# ---------------------------------------------------------------------------
# Data Maintenance Tasks
# ---------------------------------------------------------------------------

@shared_task
def cleanup_soft_deleted_records(days_old=90):
    """Permanently delete records that were soft-deleted more than N days ago."""
    from django.apps import apps
    cutoff = timezone.now() - timezone.timedelta(days=days_old)
    total_deleted = 0

    for model in apps.get_models():
        if hasattr(model, "is_deleted") and hasattr(model, "deleted_at"):
            try:
                count, _ = model.all_objects.filter(
                    is_deleted=True, deleted_at__lt=cutoff,
                ).delete()
                total_deleted += count
            except Exception:
                pass

    logger.info("Cleanup: permanently deleted %d records older than %d days", total_deleted, days_old)
    return total_deleted


@shared_task
def cleanup_old_audit_logs(days_old=365):
    """Remove audit logs older than N days."""
    from modules.audit.models import AuditLog
    cutoff = timezone.now() - timezone.timedelta(days=days_old)
    count, _ = AuditLog.objects.filter(created_at__lt=cutoff).delete()
    logger.info("Cleanup: deleted %d old audit logs", count)
    return count


@shared_task
def cleanup_old_notifications(days_old=90):
    """Remove read notifications older than N days."""
    from modules.notifications.models import Notification
    cutoff = timezone.now() - timezone.timedelta(days=days_old)
    count, _ = Notification.objects.filter(
        is_read=True, created_at__lt=cutoff,
    ).delete()
    logger.info("Cleanup: deleted %d old notifications", count)
    return count


# ---------------------------------------------------------------------------
# Lead Scoring / Analytics Tasks
# ---------------------------------------------------------------------------

@shared_task
def recalculate_lead_scores(organization_id):
    """Recalculate lead scores based on activity and engagement."""
    from modules.leads.models import Lead

    leads = Lead.objects.filter(organization_id=organization_id, is_converted=False)
    updated = 0

    for lead in leads:
        score = 0
        # Base scoring factors
        if lead.email:
            score += 10
        if lead.phone:
            score += 5
        if lead.company:
            score += 5

        # Activity-based scoring
        activity_count = lead.activities.count()
        score += min(activity_count * 5, 30)

        # Note engagement
        note_count = lead.notes.count()
        score += min(note_count * 3, 15)

        # Email engagement
        email_count = lead.emails.count()
        score += min(email_count * 5, 25)

        # Cap at 100
        score = min(score, 100)

        if lead.lead_score != score:
            lead.lead_score = score
            lead.save(update_fields=["lead_score"])
            updated += 1

    logger.info("Recalculated lead scores for org %s: %d updated", organization_id, updated)
    return updated


@shared_task
def generate_daily_digest(organization_id):
    """Generate and send daily activity digest to org users."""
    from modules.users.models import User
    from modules.activities.models import Activity
    from modules.deals.models import Deal
    from modules.leads.models import Lead

    today = timezone.now().date()

    # Gather stats
    new_leads = Lead.objects.filter(
        organization_id=organization_id,
        created_at__date=today,
    ).count()

    activities_due = Activity.objects.filter(
        organization_id=organization_id,
        due_date=today,
        is_completed=False,
    ).count()

    deals_closing = Deal.objects.filter(
        organization_id=organization_id,
        closing_date=today,
        is_won=False,
        is_lost=False,
    ).count()

    # Send notification to all active users
    users = User.objects.filter(organization_id=organization_id, is_active=True)
    for user in users:
        send_notification_task.delay(
            recipient_id=str(user.id),
            title="Daily Digest",
            message=f"Today: {new_leads} new leads, {activities_due} activities due, {deals_closing} deals closing.",
            notification_type="digest",
            organization_id=str(organization_id),
        )

    logger.info("Daily digest sent for org %s", organization_id)
