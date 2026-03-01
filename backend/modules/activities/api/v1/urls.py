from django.urls import path, include
from rest_framework.routers import DefaultRouter
from modules.activities.api.v1.views import ActivityViewSet

router = DefaultRouter()
router.register(r"", ActivityViewSet, basename="activities")
urlpatterns = [path("", include(router.urls))]
