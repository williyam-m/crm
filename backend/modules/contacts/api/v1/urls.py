from django.urls import path, include
from rest_framework.routers import DefaultRouter
from modules.contacts.api.v1.views import ContactViewSet

router = DefaultRouter()
router.register(r"", ContactViewSet, basename="contacts")
urlpatterns = [path("", include(router.urls))]
