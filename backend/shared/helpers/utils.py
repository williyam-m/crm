"""
Shared helper functions — utilities used across modules.
"""
import re
import uuid
from datetime import datetime, date
from decimal import Decimal
from django.utils.text import slugify


def generate_slug(name, model_class=None, organization_id=None):
    """Generate a unique slug, checking for conflicts if model provided."""
    base_slug = slugify(name)
    slug = base_slug

    if model_class:
        counter = 1
        filters = {"slug": slug}
        if organization_id and hasattr(model_class, "organization_id"):
            filters["organization_id"] = organization_id

        while model_class.objects.filter(**filters).exists():
            slug = f"{base_slug}-{counter}"
            filters["slug"] = slug
            counter += 1

    return slug


def format_currency(amount, currency="USD"):
    """Format a decimal amount as currency."""
    if amount is None:
        return None
    symbols = {"USD": "$", "EUR": "€", "GBP": "£", "INR": "₹", "JPY": "¥"}
    symbol = symbols.get(currency, currency + " ")
    return f"{symbol}{amount:,.2f}"


def clean_phone(phone):
    """Clean phone number — keep only digits and leading +."""
    if not phone:
        return ""
    cleaned = re.sub(r"[^\d+]", "", phone)
    return cleaned


def mask_email(email):
    """Mask email for privacy: j***@example.com."""
    if not email or "@" not in email:
        return email
    local, domain = email.split("@", 1)
    if len(local) <= 1:
        return f"{local}***@{domain}"
    return f"{local[0]}***@{domain}"


def truncate(text, max_length=100, suffix="..."):
    """Truncate text to max_length with suffix."""
    if not text or len(text) <= max_length:
        return text
    return text[:max_length - len(suffix)] + suffix


def safe_json_serializable(obj):
    """Convert non-serializable objects for JSON."""
    if isinstance(obj, (datetime, date)):
        return obj.isoformat()
    if isinstance(obj, Decimal):
        return float(obj)
    if isinstance(obj, uuid.UUID):
        return str(obj)
    return obj


def dict_diff(old_dict, new_dict):
    """Return the differences between two dictionaries."""
    changes = {}
    all_keys = set(list(old_dict.keys()) + list(new_dict.keys()))
    for key in all_keys:
        old_val = old_dict.get(key)
        new_val = new_dict.get(key)
        if old_val != new_val:
            changes[key] = {"old": old_val, "new": new_val}
    return changes
