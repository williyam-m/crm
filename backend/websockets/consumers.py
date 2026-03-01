"""
WebSocket Consumers — real-time event handling.
Handles notifications, live updates, and presence.
"""
import json
import logging
from channels.generic.websocket import AsyncJsonWebsocketConsumer
from channels.db import database_sync_to_async
from django.contrib.auth.models import AnonymousUser

logger = logging.getLogger("crm")


class NotificationConsumer(AsyncJsonWebsocketConsumer):
    """
    WebSocket consumer for real-time notifications.
    Each authenticated user joins their personal notification channel
    and their organization's broadcast channel.

    Client connects to: ws://host/ws/notifications/?token=<jwt>
    """

    async def connect(self):
        self.user = self.scope.get("user", AnonymousUser())

        if isinstance(self.user, AnonymousUser) or not self.user.is_authenticated:
            await self.close(code=4001)
            return

        self.user_group = f"user_{self.user.id}"
        self.org_group = f"org_{self.scope.get('organization_id', 'none')}"

        # Join user-specific and org-wide groups
        await self.channel_layer.group_add(self.user_group, self.channel_name)
        await self.channel_layer.group_add(self.org_group, self.channel_name)

        await self.accept()

        # Send unread count on connect
        unread_count = await self._get_unread_count()
        await self.send_json({
            "type": "connection_established",
            "data": {
                "user_id": str(self.user.id),
                "unread_count": unread_count,
            },
        })

    async def disconnect(self, close_code):
        if hasattr(self, "user_group"):
            await self.channel_layer.group_discard(self.user_group, self.channel_name)
        if hasattr(self, "org_group"):
            await self.channel_layer.group_discard(self.org_group, self.channel_name)

    async def receive_json(self, content, **kwargs):
        """Handle incoming WebSocket messages from the client."""
        msg_type = content.get("type", "")

        if msg_type == "mark_read":
            notification_id = content.get("notification_id")
            if notification_id:
                await self._mark_notification_read(notification_id)
                await self.send_json({
                    "type": "notification_read",
                    "data": {"notification_id": notification_id},
                })

        elif msg_type == "mark_all_read":
            await self._mark_all_read()
            await self.send_json({
                "type": "all_notifications_read",
                "data": {},
            })

        elif msg_type == "ping":
            await self.send_json({"type": "pong"})

    # -----------------------------------------------------------------------
    # Event handlers — called when messages are sent to the group
    # -----------------------------------------------------------------------

    async def notification_new(self, event):
        """New notification event — pushed to user."""
        await self.send_json({
            "type": "notification",
            "data": event["data"],
        })

    async def crm_event(self, event):
        """Generic CRM event — entity created/updated/deleted."""
        await self.send_json({
            "type": "crm_event",
            "data": event["data"],
        })

    async def broadcast(self, event):
        """Organization-wide broadcast."""
        await self.send_json({
            "type": "broadcast",
            "data": event["data"],
        })

    # -----------------------------------------------------------------------
    # Database helpers
    # -----------------------------------------------------------------------

    @database_sync_to_async
    def _get_unread_count(self):
        from modules.notifications.models import Notification
        return Notification.objects.filter(
            recipient=self.user, is_read=False,
        ).count()

    @database_sync_to_async
    def _mark_notification_read(self, notification_id):
        from modules.notifications.models import Notification
        from django.utils import timezone
        Notification.objects.filter(
            pk=notification_id, recipient=self.user,
        ).update(is_read=True, read_at=timezone.now())

    @database_sync_to_async
    def _mark_all_read(self):
        from modules.notifications.models import Notification
        from django.utils import timezone
        Notification.objects.filter(
            recipient=self.user, is_read=False,
        ).update(is_read=True, read_at=timezone.now())


class ActivityFeedConsumer(AsyncJsonWebsocketConsumer):
    """
    WebSocket consumer for real-time activity feed / live updates.
    Users subscribe to updates for a specific entity.

    Client connects to: ws://host/ws/activity/?token=<jwt>
    """

    async def connect(self):
        self.user = self.scope.get("user", AnonymousUser())

        if isinstance(self.user, AnonymousUser) or not self.user.is_authenticated:
            await self.close(code=4001)
            return

        self.org_group = f"activity_org_{self.scope.get('organization_id', 'none')}"
        await self.channel_layer.group_add(self.org_group, self.channel_name)
        await self.accept()

    async def disconnect(self, close_code):
        if hasattr(self, "org_group"):
            await self.channel_layer.group_discard(self.org_group, self.channel_name)

    async def receive_json(self, content, **kwargs):
        msg_type = content.get("type", "")

        if msg_type == "subscribe":
            # Subscribe to a specific entity's updates
            entity_type = content.get("entity_type")
            entity_id = content.get("entity_id")
            if entity_type and entity_id:
                group = f"entity_{entity_type}_{entity_id}"
                await self.channel_layer.group_add(group, self.channel_name)
                await self.send_json({
                    "type": "subscribed",
                    "data": {"entity_type": entity_type, "entity_id": entity_id},
                })

        elif msg_type == "unsubscribe":
            entity_type = content.get("entity_type")
            entity_id = content.get("entity_id")
            if entity_type and entity_id:
                group = f"entity_{entity_type}_{entity_id}"
                await self.channel_layer.group_discard(group, self.channel_name)

    async def entity_updated(self, event):
        """Entity update event."""
        await self.send_json({
            "type": "entity_updated",
            "data": event["data"],
        })

    async def entity_created(self, event):
        """Entity created event."""
        await self.send_json({
            "type": "entity_created",
            "data": event["data"],
        })

    async def entity_deleted(self, event):
        """Entity deleted event."""
        await self.send_json({
            "type": "entity_deleted",
            "data": event["data"],
        })
