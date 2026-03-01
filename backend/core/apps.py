"""
Core Django app configuration.
"""
from django.apps import AppConfig


class CoreConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "core"
    verbose_name = "CRM Core"

    def ready(self):
        # Register signals
        try:
            import shared.signals  # noqa: F401
        except ImportError:
            pass
