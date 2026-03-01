"""Custom Fields API URLs."""
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from modules.custom_fields.api.v1.views import CustomFieldViewSet

router = DefaultRouter()
router.register(r"", CustomFieldViewSet, basename="custom-fields")

urlpatterns = [
    path("", include(router.urls)),
]
