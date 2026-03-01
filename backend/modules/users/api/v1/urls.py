from django.urls import path, include
from rest_framework.routers import DefaultRouter
from modules.users.api.v1.views import UserViewSet

router = DefaultRouter()
router.register(r"", UserViewSet, basename="users")
urlpatterns = [path("", include(router.urls))]
