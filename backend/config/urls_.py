"""
URL Configuration — API-first, versioned routing.
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

api_v1_patterns = [
    path("auth/", include("modules.authentication.api.v1.urls")),
    path("organizations/", include("modules.organization.api.v1.urls")),
    path("users/", include("modules.users.api.v1.urls")),
    path("leads/", include("modules.leads.api.v1.urls")),
    path("contacts/", include("modules.contacts.api.v1.urls")),
    path("accounts/", include("modules.accounts.api.v1.urls")),
    path("deals/", include("modules.deals.api.v1.urls")),
    path("activities/", include("modules.activities.api.v1.urls")),
    path("notes/", include("modules.notes.api.v1.urls")),
    path("emails/", include("modules.email_integration.api.v1.urls")),
    path("audit/", include("modules.audit.api.v1.urls")),
    path("notifications/", include("modules.notifications.api.v1.urls")),
    path("custom-fields/", include("modules.custom_fields.api.v1.urls")),
    path("pipelines/", include("modules.pipeline.api.v1.urls")),
    path("reports/", include("modules.reporting.api.v1.urls")),
    path("settings/", include("modules.settings.api.v1.urls")),
]

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/v1/", include((api_v1_patterns, "api_v1"))),
    # Allauth URLs for browser-based OAuth callbacks
    path("accounts/", include("allauth.urls")),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
