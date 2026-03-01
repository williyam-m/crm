from django.apps import AppConfig


class EmailIntegrationConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "modules.email_integration"
    label = "email_integration"
    verbose_name = "Email Integration"
