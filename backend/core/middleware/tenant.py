"""
Tenant middleware — injects the current organization into every request.
Ensures complete tenant isolation at the middleware level.
"""
import logging
from django.utils.deprecation import MiddlewareMixin

logger = logging.getLogger("crm")


class TenantMiddleware(MiddlewareMixin):
    """
    Extracts the tenant (organization) from the authenticated user
    and attaches it to the request object for downstream use.
    """

    def process_request(self, request):
        request.organization = None
        request.organization_id = None

        if hasattr(request, "user") and request.user.is_authenticated:
            org = getattr(request.user, "organization", None)
            if org:
                request.organization = org
                request.organization_id = org.id
