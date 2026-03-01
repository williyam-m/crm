"""
Core validators — reusable validation functions.
"""
import re
from core.exceptions import ValidationError


def validate_phone(value):
    """Validate phone number format."""
    pattern = r"^\+?[1-9]\d{1,14}$"
    if not re.match(pattern, value):
        raise ValidationError(f"Invalid phone number: {value}")
    return value


def validate_email_format(value):
    """Validate email format."""
    pattern = r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"
    if not re.match(pattern, value):
        raise ValidationError(f"Invalid email format: {value}")
    return value


def validate_url(value):
    """Validate URL format."""
    pattern = r"^https?:\/\/(www\.)?[-a-zA-Z0-9@:%._\+~#=]{1,256}\.[a-zA-Z0-9()]{1,6}\b([-a-zA-Z0-9()@:%_\+.~#?&//=]*)$"
    if not re.match(pattern, value):
        raise ValidationError(f"Invalid URL: {value}")
    return value


def validate_currency_amount(value):
    """Validate currency amount is non-negative."""
    if value < 0:
        raise ValidationError("Currency amount cannot be negative.")
    return value


def validate_percentage(value):
    """Validate percentage is between 0 and 100."""
    if not 0 <= value <= 100:
        raise ValidationError("Percentage must be between 0 and 100.")
    return value
