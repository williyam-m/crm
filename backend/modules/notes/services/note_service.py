"""Notes Service."""
from core.services.base import BaseService
from modules.notes.repositories import NoteRepository


class NoteService(BaseService):
    repository_class = NoteRepository
