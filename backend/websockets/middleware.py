"""
WebSocket JWT Authentication Middleware.
Authenticates WebSocket connections using JWT token from query string.
"""
import logging
from channels.middleware import BaseMiddleware
from channels.db import database_sync_to_async
from django.contrib.auth.models import AnonymousUser

logger = logging.getLogger("crm")


@database_sync_to_async
def get_user_from_token(token_str):
    """Validate JWT token and return user."""
    try:
        from rest_framework_simplejwt.tokens import AccessToken
        from modules.users.models import User

        token = AccessToken(token_str)
        user_id = token["user_id"]
        user = User.objects.select_related("organization", "role").get(id=user_id)
        return user
    except Exception as e:
        logger.warning("WebSocket JWT auth failed: %s", e)
        return AnonymousUser()


class JWTAuthMiddleware(BaseMiddleware):
    """
    Custom middleware that authenticates WebSocket connections via JWT.
    Token is passed as a query parameter: ws://host/ws/path/?token=<jwt_token>
    """

    async def __call__(self, scope, receive, send):
        # Extract token from query string
        query_string = scope.get("query_string", b"").decode("utf-8")
        token = None
        for param in query_string.split("&"):
            if param.startswith("token="):
                token = param.split("=", 1)[1]
                break

        if token:
            scope["user"] = await get_user_from_token(token)
            # Attach organization info
            user = scope["user"]
            if hasattr(user, "organization") and user.organization:
                scope["organization_id"] = str(user.organization.id)
            else:
                scope["organization_id"] = None
        else:
            scope["user"] = AnonymousUser()
            scope["organization_id"] = None

        return await super().__call__(scope, receive, send)
