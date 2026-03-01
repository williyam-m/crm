from django.urls import path, include
from rest_framework.routers import DefaultRouter
from modules.accounts.api.v1.views import AccountViewSet

router = DefaultRouter()
router.register(r"", AccountViewSet, basename="accounts")
urlpatterns = [path("", include(router.urls))]
