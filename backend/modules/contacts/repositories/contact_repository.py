"""Contacts Repository."""
from core.repositories.base import BaseRepository
from modules.contacts.models import Contact


class ContactRepository(BaseRepository):
    model = Contact
    cache_prefix = "contacts"
    cache_ttl = 300

    def get_by_account(self, account_id):
        return self._base_queryset().filter(account_id=account_id)

    def get_by_email(self, email):
        return self._base_queryset().filter(email=email).first()
