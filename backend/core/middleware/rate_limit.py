"""
Rate limiting middleware — uses Redis to track request counts per user/IP.
"""
import logging
import time
from django.conf import settings
from django.http import JsonResponse
from django.utils.deprecation import MiddlewareMixin

logger = logging.getLogger("crm")


class RateLimitMiddleware(MiddlewareMixin):
    """
    Redis-backed rate limiting middleware.
    Falls back to no-op if Redis is unavailable.
    """

    def process_request(self, request):
        # Skip rate limiting for safe methods in most cases
        if request.method in ("GET", "HEAD", "OPTIONS"):
            return None

        try:
            from django.core.cache import cache

            # Identify the requester
            if hasattr(request, "user") and request.user.is_authenticated:
                identifier = f"ratelimit:user:{request.user.id}"
                limit = 1000  # per hour for authenticated users
            else:
                ip = self._get_client_ip(request)
                identifier = f"ratelimit:anon:{ip}"
                limit = 100  # per hour for anonymous

            window = 3600  # 1 hour

            current = cache.get(identifier, 0)
            if current >= limit:
                logger.warning("Rate limit exceeded for %s", identifier)
                return JsonResponse(
                    {
                        "success": False,
                        "message": "Rate limit exceeded. Please try again later.",
                        "data": None,
                        "meta": {"retry_after": window},
                    },
                    status=429,
                )

            # Increment counter
            pipe_val = current + 1
            cache.set(identifier, pipe_val, window)

        except Exception:
            # If Redis is down, don't block requests
            pass

        return None

    def _get_client_ip(self, request):
        x_forwarded_for = request.META.get("HTTP_X_FORWARDED_FOR")
        if x_forwarded_for:
            return x_forwarded_for.split(",")[0].strip()
        return request.META.get("REMOTE_ADDR", "unknown")
