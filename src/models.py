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


# ============= PHASE 4: GOOGLE CALENDAR FIELDS =============
class CalendarSyncStatus(str, Enum):
    NOT_SYNCED = "not_synced"
    SYNCED = "synced"
    MODIFIED_LOCALLY = "modified_locally"
    SYNC_FAILED = "sync_failed"


# Update Task to support calendar fields (Phase 4)
class TaskWithCalendar(BaseModel):
    """Task extended with calendar integration fields."""
    calendar_event_id: str | None = Field(default=None, max_length=256)
    calendar_id: str | None = Field(default=None, max_length=256)
    calendar_sync_status: CalendarSyncStatus = CalendarSyncStatus.NOT_SYNCED


# ============= PHASE 6: HABITS =============
class Frequency(str, Enum):
    DAILY = "daily"
    WEEKDAYS = "weekdays"
    WEEKENDS = "weekends"
    WEEKLY = "weekly"


class HabitCreate(BaseModel):
    """Habit creation model."""
    model_config = ConfigDict(str_strip_whitespace=True)

    name: str = Field(min_length=1, max_length=160)
    description: str = Field(default="", max_length=2000)
    goal_id: str | None = Field(default=None, max_length=64)
    frequency: Frequency = Frequency.DAILY
    preferred_time: str | None = Field(default=None, max_length=10)  # HH:MM format
    minimum_version: str = Field(default="", max_length=500)
    start_date: date = Field(default_factory=date.today)
    end_date: date | None = None


class Habit(HabitCreate):
    """Persisted habit record."""
    id: str = Field(default_factory=lambda: uuid4().hex)
    created_at: datetime = Field(default_factory=utc_now)
    updated_at: datetime = Field(default_factory=utc_now)
    current_streak: int = 0
    longest_streak: int = 0


class HabitCompletion(BaseModel):
    """Daily habit completion record."""
    id: str = Field(default_factory=lambda: uuid4().hex)
    habit_id: str = Field(max_length=64)
    completion_date: date = Field(default_factory=date.today)
    status: bool = True  # True = completed
    note: str = Field(default="", max_length=1000)
    created_at: datetime = Field(default_factory=utc_now)


# ============= PHASE 3: SCHEDULE DRAFTS =============
class ScheduleBlockType(str, Enum):
    FOCUS = "focus"
    BREAK = "break"
    MEETING = "meeting"
    BUFFER = "buffer"
    PERSONAL = "personal"


class ScheduleBlockCreate(BaseModel):
    """Schedule block (time slot in a daily plan)."""
    model_config = ConfigDict(str_strip_whitespace=True)

    task_id: str | None = Field(default=None, max_length=64)
    title: str = Field(min_length=1, max_length=160)
    block_type: ScheduleBlockType = ScheduleBlockType.FOCUS
    start_time: str = Field(max_length=10)  # HH:MM format
    end_time: str = Field(max_length=10)
    priority: int = 0
    reason: str = Field(default="", max_length=500)


class ScheduleBlock(ScheduleBlockCreate):
    """Persisted schedule block."""
    id: str = Field(default_factory=lambda: uuid4().hex)
    schedule_id: str = Field(max_length=64)
    calendar_event_id: str | None = Field(default=None, max_length=256)
    sync_status: CalendarSyncStatus = CalendarSyncStatus.NOT_SYNCED


class ScheduleDraftStatus(str, Enum):
    DRAFT = "draft"
    APPROVED = "approved"
    SYNCED = "synced"


class ScheduleDraftCreate(BaseModel):
    """Daily schedule draft."""
    scheduled_date: date = Field(default_factory=date.today)
    blocks: list[ScheduleBlockCreate] = Field(default_factory=list)


class ScheduleDraft(BaseModel):
    """Persisted schedule draft."""
    id: str = Field(default_factory=lambda: uuid4().hex)
    scheduled_date: date
    blocks: list[ScheduleBlock] = Field(default_factory=list)
    draft_status: ScheduleDraftStatus = ScheduleDraftStatus.DRAFT
    created_at: datetime = Field(default_factory=utc_now)
    approved_at: datetime | None = None
    calendar_sync_status: CalendarSyncStatus = CalendarSyncStatus.NOT_SYNCED


# ============= PHASE 8: THEME SETTINGS =============
class Theme(str, Enum):
    LIGHT = "light"
    DARK = "dark"
    SYSTEM = "system"


class AccentColor(str, Enum):
    INDIGO = "indigo"
    BLUE = "blue"
    LAVENDER = "lavender"
    SLATE = "slate"
    ROSE = "rose"


class UserPreferences(BaseModel):
    """User theme and appearance preferences."""
    id: str = Field(default_factory=lambda: uuid4().hex)
    theme: Theme = Theme.SYSTEM
    accent_color: AccentColor = AccentColor.INDIGO
    reduce_motion: bool = False
    time_format: str = "12h"  # 12h or 24h
    created_at: datetime = Field(default_factory=utc_now)
    updated_at: datetime = Field(default_factory=utc_now)


# ============= PHASE 9: RESOURCES =============
class ResourceType(str, Enum):
    BOOK = "book"
    PODCAST = "podcast"
    ARTICLE = "article"
    WEBSITE = "website"
    TOOL = "tool"
    VIDEO = "video"


class ResourceCategory(str, Enum):
    PRODUCTIVITY = "productivity"
    TIME_MANAGEMENT = "time_management"
    FOCUS = "focus"
    STUDY_SKILLS = "study_skills"
    GOAL_SETTING = "goal_setting"
    HABITS = "habits"
    SLEEP = "sleep"
    BREAKS = "breaks"
    CAREER = "career"
    MENTAL_HEALTH = "mental_health"


class ResourceCreate(BaseModel):
    """Learning resource."""
    model_config = ConfigDict(str_strip_whitespace=True)

    title: str = Field(min_length=1, max_length=200)
    description: str = Field(default="", max_length=2000)
    resource_type: ResourceType
    category: ResourceCategory
    source_url: str = Field(max_length=500)
    source_creator: str = Field(default="", max_length=200)
    estimated_time_minutes: int | None = Field(default=None, ge=1, le=10000)
    why_helpful: str = Field(default="", max_length=1000)


class Resource(ResourceCreate):
    """Persisted resource."""
    id: str = Field(default_factory=lambda: uuid4().hex)
    created_at: datetime = Field(default_factory=utc_now)
