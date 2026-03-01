"""Pipeline Service — business logic for pipeline management."""
import logging
from core.services.base import BaseService
from core.exceptions import ValidationError, BusinessLogicError
from modules.pipeline.repositories import PipelineRepository, PipelineStageRepository

logger = logging.getLogger("crm")


class PipelineService(BaseService):
    repository_class = PipelineRepository

    def create(self, data: dict):
        """Create pipeline with validation."""
        from django.utils.text import slugify
        if "slug" not in data:
            data["slug"] = slugify(data.get("name", ""))

        if self.repository.exists(slug=data["slug"]):
            raise BusinessLogicError(f"Pipeline with slug '{data['slug']}' already exists.")

        return super().create(data)

    def set_default(self, pipeline_id):
        """Set a pipeline as the default (unset others)."""
        # Unset all current defaults
        from modules.pipeline.models import Pipeline
        Pipeline.objects.filter(
            organization_id=self.organization_id, is_default=True
        ).update(is_default=False)

        return self.update(pipeline_id, {"is_default": True})

    def get_with_stages(self, pipeline_id):
        """Get pipeline with all stages."""
        pipeline = self.get(pipeline_id)
        stage_repo = PipelineStageRepository()
        stages = stage_repo.get_by_pipeline(pipeline_id)
        return {"pipeline": pipeline, "stages": stages}

    def reorder_stages(self, pipeline_id, stage_order: list):
        """Reorder stages within a pipeline."""
        from modules.pipeline.models import PipelineStage
        for idx, stage_id in enumerate(stage_order):
            PipelineStage.objects.filter(pk=stage_id, pipeline_id=pipeline_id).update(
                sort_order=idx
            )
        logger.info("Pipeline %s stages reordered by %s", pipeline_id, self.user)


class PipelineStageService(BaseService):
    repository_class = PipelineStageRepository

    def create(self, data: dict):
        """Create stage with slug auto-generation."""
        from django.utils.text import slugify
        if "slug" not in data:
            data["slug"] = slugify(data.get("name", ""))
        return super().create(data)
