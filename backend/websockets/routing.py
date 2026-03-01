"""
WebSocket URL routing.
"""
from django.urls import path
from websockets.consumers import NotificationConsumer, ActivityFeedConsumer

websocket_urlpatterns = [
    path("ws/notifications/", NotificationConsumer.as_asgi()),
    path("ws/activity/", ActivityFeedConsumer.as_asgi()),
]
