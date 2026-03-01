"""
Custom DRF exception handler — maps all exceptions to the standard response format.
"""
import logging
from rest_framework.views import exception_handler
from rest_framework.response import Response
from rest_framework import status
from core.exceptions.base import CRMBaseException

logger = logging.getLogger("crm")


def custom_exception_handler(exc, context):
    """
    Central exception handler that returns:
    {
        "success": false,
        "message": "...",
        "data": null,
        "meta": {"errors": [...]}
    }
    """
    # Handle our custom CRM exceptions
    if isinstance(exc, CRMBaseException):
        logger.warning("CRM Exception: %s — %s", exc.__class__.__name__, exc.message)
        return Response(
            {
                "success": False,
                "message": exc.message,
                "data": None,
                "meta": {"errors": exc.details} if exc.details else {},
            },
            status=exc.status_code,
        )

    # Let DRF handle its own exceptions
    response = exception_handler(exc, context)

    if response is not None:
        errors = response.data
        if isinstance(errors, dict):
            message = errors.get("detail", "An error occurred.")
        elif isinstance(errors, list):
            message = errors[0] if errors else "An error occurred."
        else:
            message = str(errors)

        response.data = {
            "success": False,
            "message": str(message),
            "data": None,
            "meta": {"errors": errors} if not isinstance(errors, str) else {},
        }
        return response

    # Unhandled exception
    logger.exception("Unhandled exception: %s", exc)
    return Response(
        {
            "success": False,
            "message": "An unexpected server error occurred.",
            "data": None,
            "meta": {},
        },
        status=status.HTTP_500_INTERNAL_SERVER_ERROR,
    )
