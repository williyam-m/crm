"""
WebSocket event dispatcher — sends events to WebSocket consumers.
Used by services and signal handlers to push real-time updates.
"""
import logging
from channels.layers import get_channel_layer
from asgiref.sync import async_to_sync

logger = logging.getLogger("crm")


def send_notification(user_id, notification_data: dict):
    """Send a notification to a specific user via WebSocket."""
    channel_layer = get_channel_layer()
    group_name = f"user_{user_id}"
    try:
        async_to_sync(channel_layer.group_send)(
            group_name,
            {
                "type": "notification_new",
                "data": notification_data,
            },
        )
    except Exception:
        logger.warning("Failed to send WebSocket notification to user %s", user_id)


def send_org_broadcast(organization_id, event_data: dict):
    """Send a broadcast to all users in an organization."""
    channel_layer = get_channel_layer()
    group_name = f"org_{organization_id}"
    try:
        async_to_sync(channel_layer.group_send)(
            group_name,
            {
                "type": "broadcast",
                "data": event_data,
            },
        )
    except Exception:
        logger.warning("Failed to send org broadcast to %s", organization_id)


def send_entity_event(entity_type, entity_id, event_type, data: dict):
    """Send an entity-level event (created/updated/deleted)."""
    channel_layer = get_channel_layer()
    group_name = f"entity_{entity_type}_{entity_id}"
    try:
        async_to_sync(channel_layer.group_send)(
            group_name,
            {
                "type": f"entity_{event_type}",
                "data": {
                    "entity_type": entity_type,
                    "entity_id": str(entity_id),
                    **data,
                },
            },
        )
    except Exception:
        logger.warning("Failed to send entity event for %s %s", entity_type, entity_id)


def send_crm_event(organization_id, event_data: dict):
    """Send a generic CRM event to all org users."""
    channel_layer = get_channel_layer()
    group_name = f"activity_org_{organization_id}"
    try:
        async_to_sync(channel_layer.group_send)(
            group_name,
            {
                "type": "entity_created",
                "data": event_data,
            },
        )
    except Exception:
        logger.warning("Failed to send CRM event to org %s", organization_id)
