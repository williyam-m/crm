"""Pipeline Repository."""
from core.repositories.base import BaseRepository
from modules.pipeline.models import Pipeline, PipelineStage


class PipelineRepository(BaseRepository):
    model = Pipeline
    cache_prefix = "pipelines"
    cache_ttl = 600

    def get_by_slug(self, slug):
        return self._base_queryset().filter(slug=slug).first()

    def get_default(self):
        return self._base_queryset().filter(is_default=True).first()

    def get_active(self):
        return self._base_queryset().filter(is_active=True)


class PipelineStageRepository(BaseRepository):
    model = PipelineStage
    cache_prefix = "pipeline_stages"
    cache_ttl = 600

    def get_by_pipeline(self, pipeline_id):
        return self._base_queryset().filter(pipeline_id=pipeline_id).order_by("sort_order")

    def get_won_stage(self, pipeline_id):
        return self._base_queryset().filter(pipeline_id=pipeline_id, is_won=True).first()

    def get_lost_stage(self, pipeline_id):
        return self._base_queryset().filter(pipeline_id=pipeline_id, is_lost=True).first()

    def _base_queryset(self):
        """PipelineStage doesn't have organization directly — filter via pipeline."""
        return self.model.objects.all()
