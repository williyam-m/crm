"""Users Service."""
from core.services.base import BaseService
from modules.users.repositories import UserRepository


class UserService(BaseService):
    repository_class = UserRepository
