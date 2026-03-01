"""
Audit middleware — logs all write operations (POST/PUT/PATCH/DELETE)
for sensitive operations tracking.
"""
import logging
import json
from django.utils.deprecation import MiddlewareMixin

logger = logging.getLogger("crm")

AUDITABLE_METHODS = {"POST", "PUT", "PATCH", "DELETE"}


class AuditMiddleware(MiddlewareMixin):
    """Logs write requests for audit trail."""

    def process_request(self, request):
        if request.method in AUDITABLE_METHODS:
            request._audit_body = request.body

    def process_response(self, request, response):
        if request.method not in AUDITABLE_METHODS:
            return response

        user = getattr(request, "user", None)
        if user and user.is_authenticated:
            logger.info(
                "AUDIT | user=%s | method=%s | path=%s | status=%s | org=%s",
                user.id,
                request.method,
                request.path,
                response.status_code,
                getattr(request, "organization_id", None),
            )

        return response
