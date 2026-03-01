from django.urls import path, include
from rest_framework.routers import DefaultRouter
from modules.email_integration.api.v1.views import EmailMessageViewSet

router = DefaultRouter()
router.register(r"", EmailMessageViewSet, basename="emails")
urlpatterns = [path("", include(router.urls))]
