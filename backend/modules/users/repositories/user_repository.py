"""Users Repository."""
from core.repositories.base import BaseRepository
from modules.users.models import User


class UserRepository(BaseRepository):
    model = User
    cache_prefix = "users"
    cache_ttl = 300

    def get_by_email(self, email):
        return self._base_queryset().filter(email=email).first()

    def get_by_role(self, role_id):
        return self._base_queryset().filter(role_id=role_id)

    def get_active(self):
        return self._base_queryset().filter(is_active=True)
