"""Activities Repository."""
from core.repositories.base import BaseRepository
from modules.activities.models import Activity


class ActivityRepository(BaseRepository):
    model = Activity
    cache_prefix = "activities"
    cache_ttl = 300
