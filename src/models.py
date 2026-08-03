"""Validated domain models for the FocusPath MVP."""

from __future__ import annotations

from datetime import date, datetime, timezone
from enum import Enum
from uuid import uuid4

from pydantic import BaseModel, ConfigDict, Field, field_validator


def utc_now() -> datetime:
    """Return a timezone-aware UTC timestamp."""
    return datetime.now(timezone.utc)


class TaskStatus(str, Enum):
    TODO = "todo"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"


class Importance(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


class Difficulty(str, Enum):
    EASY = "easy"
    MEDIUM = "medium"
    HARD = "hard"


class TaskCreate(BaseModel):
    """Fields accepted when a user creates a task."""

    model_config = ConfigDict(str_strip_whitespace=True)

    title: str = Field(min_length=1, max_length=160)
    description: str = Field(default="", max_length=2000)
    category: str = Field(default="General", min_length=1, max_length=60)
    deadline: date | None = None
    estimated_minutes: int = Field(default=30, ge=5, le=1440)
    importance: Importance = Importance.MEDIUM
    difficulty: Difficulty = Difficulty.MEDIUM
    goal_id: str | None = Field(default=None, max_length=64)

    @field_validator("goal_id", mode="before")
    @classmethod
    def normalize_optional_text(cls, value: object) -> object:
        if isinstance(value, str) and not value.strip():
            return None
        return value


class TaskUpdate(BaseModel):
    """Editable task fields; omitted values remain unchanged."""

    model_config = ConfigDict(str_strip_whitespace=True)

    title: str | None = Field(default=None, min_length=1, max_length=160)
    description: str | None = Field(default=None, max_length=2000)
    category: str | None = Field(default=None, min_length=1, max_length=60)
    deadline: date | None = None
    estimated_minutes: int | None = Field(default=None, ge=5, le=1440)
    importance: Importance | None = None
    difficulty: Difficulty | None = None
    goal_id: str | None = Field(default=None, max_length=64)
    status: TaskStatus | None = None


class Task(TaskCreate):
    """Persisted task record."""

    id: str = Field(default_factory=lambda: uuid4().hex)
    status: TaskStatus = TaskStatus.TODO
    created_at: datetime = Field(default_factory=utc_now)
    updated_at: datetime = Field(default_factory=utc_now)
    completed_at: datetime | None = None


class GoalCreate(BaseModel):
    """Minimal goal model used to connect tasks to a larger outcome."""

    model_config = ConfigDict(str_strip_whitespace=True)

    title: str = Field(min_length=1, max_length=160)
    description: str = Field(default="", max_length=2000)
    target_date: date | None = None


class Goal(GoalCreate):
    id: str = Field(default_factory=lambda: uuid4().hex)
    created_at: datetime = Field(default_factory=utc_now)
    completed: bool = False


class NoteCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)
    title: str = Field(min_length=1, max_length=160)
    content: str = Field(min_length=1, max_length=5000)


class Note(NoteCreate):
    id: str = Field(default_factory=lambda: uuid4().hex)
    created_at: datetime = Field(default_factory=utc_now)


class FocusSessionCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)
    task_id: str | None = Field(default=None, max_length=64)
    task_title: str = Field(min_length=1, max_length=160)
    duration_minutes: int = Field(ge=1, le=480)
    completed: bool = True
    focus_rating: int | None = Field(default=None, ge=1, le=5)
    distraction_note: str = Field(default="", max_length=1000)


class FocusSession(FocusSessionCreate):
    id: str = Field(default_factory=lambda: uuid4().hex)
    created_at: datetime = Field(default_factory=utc_now)
