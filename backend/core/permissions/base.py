"""
Permission classes — RBAC + Object-level + Tenant isolation.
All permissions are DB-driven, not hardcoded.
"""
from rest_framework.permissions import BasePermission
import logging

logger = logging.getLogger("crm")


class IsTenantMember(BasePermission):
    """Ensures the user belongs to the same organization as the resource."""
    message = "You do not have access to this organization's resources."

    def has_permission(self, request, view):
        return (
            request.user
            and request.user.is_authenticated
            and hasattr(request, "organization_id")
            and request.organization_id is not None
        )

    def has_object_permission(self, request, view, obj):
        if hasattr(obj, "organization_id"):
            return str(obj.organization_id) == str(request.organization_id)
        return True


class HasModulePermission(BasePermission):
    """
    Check if user has permission for the specific CRM module.
    Module permissions are stored in DB (Role → ModulePermission).
    """
    message = "You do not have permission to access this module."

    def has_permission(self, request, view):
        module_name = getattr(view, "module_name", None)
        if not module_name:
            return True

        user = request.user
        if not user or not user.is_authenticated:
            return False

        # Superadmin bypass
        if user.is_superuser:
            return True

        # Check role-based module permission
        return self._check_module_permission(user, module_name, request.method)

    def _check_module_permission(self, user, module_name, method):
        """Query DB for user's role → module permissions."""
        try:
            from modules.authentication.models.permissions import RoleModulePermission

            action_map = {
                "GET": "read",
                "HEAD": "read",
                "OPTIONS": "read",
                "POST": "create",
                "PUT": "update",
                "PATCH": "update",
                "DELETE": "delete",
            }
            action = action_map.get(method, "read")

            role = getattr(user, "role", None)
            if not role:
                return False

            return RoleModulePermission.objects.filter(
                role=role,
                module__slug=module_name,
                **{f"can_{action}": True},
                is_active=True,
            ).exists()
        except Exception:
            logger.exception("Permission check failed")
            return False


class HasObjectPermission(BasePermission):
    """
    Object-level permission — checks ownership or explicit grants.
    """
    message = "You do not have permission on this specific resource."

    def has_object_permission(self, request, view, obj):
        user = request.user
        if user.is_superuser:
            return True

        # Owner always has access
        if hasattr(obj, "created_by_id") and obj.created_by_id == user.id:
            return True

        # Check assigned_to
        if hasattr(obj, "assigned_to_id") and obj.assigned_to_id == user.id:
            return True

        # Check team-based access via role hierarchy
        return self._check_role_hierarchy(user, obj)

    def _check_role_hierarchy(self, user, obj):
        """
        Managers can access records of their subordinates.
        This is extensible — add more rules as needed.
        """
        role = getattr(user, "role", None)
        if role and getattr(role, "is_manager", False):
            return True
        return False


class IsOrganizationAdmin(BasePermission):
    """Only organization admins can access."""
    message = "Only organization admins can perform this action."

    def has_permission(self, request, view):
        user = request.user
        if not user or not user.is_authenticated:
            return False
        if user.is_superuser:
            return True
        role = getattr(user, "role", None)
        return role and getattr(role, "is_admin", False)
