"""Persistent user notes for retrieval."""

from src.logger import logger
from src.models import Note, NoteCreate
from src.storage import TaskStorage


class NoteService:
    def __init__(self, storage: TaskStorage) -> None:
        self.storage = storage

    def create_note(self, data: NoteCreate) -> Note:
        note = self.storage.create_note(Note(**data.model_dump()))
        logger.info("note_created note_id=%s", note.id)
        return note

    def list_notes(self) -> list[Note]:
        return self.storage.list_notes()

    def delete_note(self, note_id: str) -> None:
        if not self.storage.delete_note(note_id):
            raise KeyError(f"Note not found: {note_id}")
        logger.info("note_deleted note_id=%s", note_id)
