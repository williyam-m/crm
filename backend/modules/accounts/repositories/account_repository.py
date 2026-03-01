"""Accounts Repository."""
from core.repositories.base import BaseRepository
from modules.accounts.models import Account


class AccountRepository(BaseRepository):
    model = Account
    cache_prefix = "accounts"
    cache_ttl = 300
