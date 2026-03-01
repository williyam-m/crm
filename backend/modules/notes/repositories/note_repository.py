"""Notes Repository."""
from core.repositories.base import BaseRepository
from modules.notes.models import Note


class NoteRepository(BaseRepository):
    model = Note
    cache_prefix = "notes"
    cache_ttl = 300
