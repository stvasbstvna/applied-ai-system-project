"""Shared service construction for Streamlit page scripts."""

import os

from src.goal_service import GoalService
from src.focus_service import FocusService
from src.note_service import NoteService
from src.storage import TaskStorage
from src.task_service import TaskService


def get_services() -> tuple[TaskService, GoalService]:
    database_path = os.getenv("FOCUSPATH_DATABASE_PATH", "data/focuspath.db")
    storage = TaskStorage(database_path)
    return TaskService(storage), GoalService(storage)


def get_note_service() -> NoteService:
    database_path = os.getenv("FOCUSPATH_DATABASE_PATH", "data/focuspath.db")
    return NoteService(TaskStorage(database_path))


def get_focus_service() -> FocusService:
    database_path = os.getenv("FOCUSPATH_DATABASE_PATH", "data/focuspath.db")
    return FocusService(TaskStorage(database_path))
