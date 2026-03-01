"""Pipeline API URLs."""
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from modules.pipeline.api.v1.views import PipelineViewSet, PipelineStageViewSet

router = DefaultRouter()
router.register(r"stages", PipelineStageViewSet, basename="pipeline-stages")
router.register(r"", PipelineViewSet, basename="pipelines")

urlpatterns = [
    path("", include(router.urls)),
]
