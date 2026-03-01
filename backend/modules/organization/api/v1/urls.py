from django.urls import path, include
from rest_framework.routers import DefaultRouter
from modules.organization.api.v1.views import OrganizationViewSet

router = DefaultRouter()
router.register(r"", OrganizationViewSet, basename="organizations")

urlpatterns = [
    path("", include(router.urls)),
]
