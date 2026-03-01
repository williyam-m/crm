"""Activities Service."""
from core.services.base import BaseService
from modules.activities.repositories import ActivityRepository


class ActivityService(BaseService):
    repository_class = ActivityRepository
