# 🔌 WebSocket & Real-Time Architecture

## Overview

The CRM platform uses Django Channels with Redis Channel Layer for real-time features including notifications, live activity feeds, and collaborative updates.

## Architecture

```
┌─────────────────┐     ┌──────────────────┐     ┌──────────────┐
│  React Client   │────▶│  Daphne (ASGI)   │────▶│  Redis       │
│  WebSocket API  │◀────│  Channels        │◀────│  Channel     │
│                 │     │  Consumer         │     │  Layer       │
└─────────────────┘     └──────────────────┘     └──────────────┘
                               ▲                        ▲
                               │                        │
                        ┌──────┴──────┐          ┌──────┴──────┐
                        │ Middleware  │          │  Celery     │
                        │ JWT Auth    │          │  Worker     │
                        └─────────────┘          └─────────────┘
```

## WebSocket Endpoints

### Notifications Channel
```
ws://localhost:8000/ws/notifications/?token=<jwt_access_token>
```

Receives real-time notifications for the authenticated user:
- New lead assigned
- Deal stage changed
- Task overdue
- Mentions
- System alerts

### Activity Feed Channel
```
ws://localhost:8000/ws/activity-feed/?token=<jwt_access_token>
```

Receives real-time activity updates for the organization:
- Entity created/updated/deleted
- Lead converted
- Pipeline stage changes
- User activity

## Message Format

### Server → Client (Notification)
```json
{
  "type": "new_notification",
  "data": {
    "id": "uuid",
    "title": "New Lead Assigned",
    "message": "John Doe has been assigned to you",
    "type": "lead_assigned",
    "entity_type": "lead",
    "entity_id": "uuid",
    "created_at": "2024-01-01T00:00:00Z"
  }
}
```

### Server → Client (Activity)
```json
{
  "type": "new_activity",
  "data": {
    "action": "created",
    "entity_type": "lead",
    "entity_id": "uuid",
    "entity_name": "John Doe",
    "user": {
      "id": "uuid",
      "name": "Jane Smith"
    },
    "timestamp": "2024-01-01T00:00:00Z"
  }
}
```

## Authentication

WebSocket connections use JWT authentication via query parameter:
```
ws://host/ws/notifications/?token=<access_token>
```

The `JWTAuthMiddleware` validates the token and attaches the user to the scope.

## Event Dispatch

### From Celery Tasks
```python
from websockets.dispatch import dispatch_notification

dispatch_notification(
    user_id=user.id,
    event_type="lead_assigned",
    data={"lead_id": str(lead.id), "lead_name": lead.full_name}
)
```

### From Signal Handlers
```python
from websockets.dispatch import dispatch_activity

dispatch_activity(
    organization_id=org.id,
    action="created",
    entity_type="lead",
    entity_id=str(lead.id),
    entity_name=lead.full_name,
    user=request.user
)
```

## Frontend Usage

```javascript
import { useWebSocket } from '@/shared/hooks';

function NotificationBell() {
  const { lastMessage, isConnected } = useWebSocket('/ws/notifications/');

  useEffect(() => {
    if (lastMessage?.type === 'new_notification') {
      // Show notification toast
      toast(lastMessage.data.title);
      // Update notification store
      addNotification(lastMessage.data);
    }
  }, [lastMessage]);
}
```

## Redis Channel Groups

| Group Pattern | Description |
|---------------|-------------|
| `user_{user_id}` | Per-user notification channel |
| `org_{org_id}` | Per-organization activity feed |

## Scaling

- Redis Channel Layer handles pub/sub across multiple Django instances
- Each Daphne worker can handle thousands of concurrent WebSocket connections
- Redis Cluster for high availability in production
