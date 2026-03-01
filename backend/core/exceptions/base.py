"""
Custom exception classes for the CRM platform.
All exceptions are domain-specific and map to HTTP status codes.
"""
from rest_framework import status


class CRMBaseException(Exception):
    """Base exception for all CRM errors."""
    status_code = status.HTTP_500_INTERNAL_SERVER_ERROR
    default_message = "An unexpected error occurred."

    def __init__(self, message=None, details=None):
        self.message = message or self.default_message
        self.details = details or {}
        super().__init__(self.message)


class NotFoundError(CRMBaseException):
    status_code = status.HTTP_404_NOT_FOUND
    default_message = "Resource not found."


class ValidationError(CRMBaseException):
    status_code = status.HTTP_400_BAD_REQUEST
    default_message = "Validation failed."


class PermissionDeniedError(CRMBaseException):
    status_code = status.HTTP_403_FORBIDDEN
    default_message = "You do not have permission to perform this action."


class AuthenticationError(CRMBaseException):
    status_code = status.HTTP_401_UNAUTHORIZED
    default_message = "Authentication credentials were not provided or are invalid."


class ConflictError(CRMBaseException):
    status_code = status.HTTP_409_CONFLICT
    default_message = "Resource conflict."


class RateLimitError(CRMBaseException):
    status_code = status.HTTP_429_TOO_MANY_REQUESTS
    default_message = "Rate limit exceeded. Please try again later."


class TenantError(CRMBaseException):
    status_code = status.HTTP_403_FORBIDDEN
    default_message = "Tenant isolation violation."


class BusinessLogicError(CRMBaseException):
    status_code = status.HTTP_422_UNPROCESSABLE_ENTITY
    default_message = "Business rule violation."
