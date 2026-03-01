"""Contacts Service."""
from core.services.base import BaseService
from modules.contacts.repositories import ContactRepository


class ContactService(BaseService):
    repository_class = ContactRepository
