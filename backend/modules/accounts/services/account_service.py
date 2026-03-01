"""Accounts Service."""
from core.services.base import BaseService
from modules.accounts.repositories import AccountRepository


class AccountService(BaseService):
    repository_class = AccountRepository
