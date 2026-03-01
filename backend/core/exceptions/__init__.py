from core.exceptions.base import (
    CRMBaseException,
    NotFoundError,
    ValidationError,
    PermissionDeniedError,
    AuthenticationError,
    ConflictError,
    RateLimitError,
    TenantError,
    BusinessLogicError,
)

__all__ = [
    "CRMBaseException",
    "NotFoundError",
    "ValidationError",
    "PermissionDeniedError",
    "AuthenticationError",
    "ConflictError",
    "RateLimitError",
    "TenantError",
    "BusinessLogicError",
]
