"""
Shared constants — centralized, config-driven values.
No hardcoded product names — all from DB/env.
"""
import os

# Default pagination
DEFAULT_PAGE_SIZE = 25
MAX_PAGE_SIZE = 100

# Cache TTL defaults (seconds)
CACHE_TTL_SHORT = 60
CACHE_TTL_MEDIUM = 300
CACHE_TTL_LONG = 3600

# Rate limits
ANON_RATE_LIMIT = 100  # per hour
USER_RATE_LIMIT = 1000  # per hour

# File upload limits
MAX_UPLOAD_SIZE_MB = 10
ALLOWED_IMAGE_EXTENSIONS = [".jpg", ".jpeg", ".png", ".gif", ".webp"]
ALLOWED_DOCUMENT_EXTENSIONS = [".pdf", ".doc", ".docx", ".xls", ".xlsx", ".csv", ".txt"]

# Notification types
NOTIFICATION_TYPES = {
    "LEAD_ASSIGNED": "lead_assigned",
    "DEAL_WON": "deal_won",
    "DEAL_LOST": "deal_lost",
    "DEAL_STAGE_CHANGED": "deal_stage_changed",
    "ACTIVITY_REMINDER": "activity_reminder",
    "ACTIVITY_DUE": "activity_due",
    "MENTION": "mention",
    "SYSTEM": "system",
    "DIGEST": "digest",
}

# Audit actions
AUDIT_ACTIONS = {
    "CREATE": "create",
    "UPDATE": "update",
    "DELETE": "delete",
    "RESTORE": "restore",
    "LOGIN": "login",
    "LOGOUT": "logout",
    "EXPORT": "export",
    "IMPORT": "import",
    "CONVERT": "convert",
    "ASSIGN": "assign",
    "BULK_UPDATE": "bulk_update",
    "BULK_DELETE": "bulk_delete",
}

# Custom field types
CUSTOM_FIELD_TYPES = [
    ("text", "Text"),
    ("textarea", "Text Area"),
    ("number", "Number"),
    ("decimal", "Decimal"),
    ("currency", "Currency"),
    ("percentage", "Percentage"),
    ("date", "Date"),
    ("datetime", "Date & Time"),
    ("boolean", "Boolean"),
    ("select", "Single Select"),
    ("multiselect", "Multi Select"),
    ("email", "Email"),
    ("phone", "Phone"),
    ("url", "URL"),
    ("lookup", "Lookup"),
]
