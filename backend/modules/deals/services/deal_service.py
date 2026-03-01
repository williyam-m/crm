"""Deals Service."""
import logging
from django.utils import timezone
from core.services.base import BaseService
from core.exceptions import BusinessLogicError
from modules.deals.repositories import DealRepository

logger = logging.getLogger("crm")


class DealService(BaseService):
    repository_class = DealRepository

    def move_stage(self, deal_id, stage_id):
        """Move deal to a different pipeline stage."""
        from modules.pipeline.models import PipelineStage
        try:
            stage = PipelineStage.objects.get(pk=stage_id)
        except PipelineStage.DoesNotExist:
            raise BusinessLogicError("Pipeline stage not found.")

        update_data = {"stage": stage, "probability": stage.probability}

        if stage.is_won:
            update_data["is_won"] = True
            update_data["is_lost"] = False
            update_data["won_at"] = timezone.now()
        elif stage.is_lost:
            update_data["is_lost"] = True
            update_data["is_won"] = False
            update_data["lost_at"] = timezone.now()

        deal = self.update(deal_id, update_data)
        logger.info("Deal %s moved to stage %s", deal_id, stage.name)
        return deal

    def get_pipeline_summary(self, pipeline_id):
        """Get deal counts and amounts per stage."""
        from django.db.models import Count, Sum
        return (
            self.repository.get_by_pipeline(pipeline_id)
            .values("stage__name", "stage__sort_order", "stage__color")
            .annotate(count=Count("id"), total_amount=Sum("amount"))
            .order_by("stage__sort_order")
        )
