"""
Lead API URLs — versioned routing.
"""
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from modules.leads.api.v1.views import LeadViewSet

router = DefaultRouter()
router.register(r"", LeadViewSet, basename="leads")

urlpatterns = [
    path("", include(router.urls)),
]
