"""Deals Repository."""
from core.repositories.base import BaseRepository
from modules.deals.models import Deal


class DealRepository(BaseRepository):
    model = Deal
    cache_prefix = "deals"
    cache_ttl = 300

    def get_by_pipeline(self, pipeline_id):
        return self._base_queryset().filter(pipeline_id=pipeline_id)

    def get_by_stage(self, stage_id):
        return self._base_queryset().filter(stage_id=stage_id)

    def get_won(self):
        return self._base_queryset().filter(is_won=True)

    def get_lost(self):
        return self._base_queryset().filter(is_lost=True)
