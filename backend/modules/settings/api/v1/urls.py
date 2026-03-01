"""Settings API URLs."""
from django.urls import path
from modules.settings.api.v1.views import (
    SystemSettingsView,
    PublicSettingsView,
    ModuleConfigView,
    ModuleToggleView,
    ModuleSettingsUpdateView,
)

urlpatterns = [
    path("system/", SystemSettingsView.as_view(), name="system-settings"),
    path("public/", PublicSettingsView.as_view(), name="public-settings"),
    path("modules/", ModuleConfigView.as_view(), name="module-configs"),
    path("modules/toggle/", ModuleToggleView.as_view(), name="module-toggle"),
    path("modules/settings/", ModuleSettingsUpdateView.as_view(), name="module-settings-update"),
]
