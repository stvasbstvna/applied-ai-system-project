"""Focus-session persistence and productivity metrics."""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from datetime import date, timedelta

from src.logger import logger
from src.models import FocusSession, FocusSessionCreate, Task, TaskStatus
from src.storage import TaskStorage


@dataclass(frozen=True)
class ProductivityInsights:
    tasks_completed: int
    completion_rate: float | None
    focus_minutes: int
    average_session_minutes: float | None
    most_productive_hour: int | None
    xp: int
    level: int
    streak_days: int
    achievements: tuple[str, ...]


class FocusService:
    def __init__(self, storage: TaskStorage) -> None:
        self.storage = storage

    def record_session(self, data: FocusSessionCreate) -> FocusSession:
        session = self.storage.create_focus_session(FocusSession(**data.model_dump()))
        logger.info("focus_session_recorded session_id=%s task_id=%s duration=%s", session.id, session.task_id, session.duration_minutes)
        return session

    def list_sessions(self) -> list[FocusSession]:
        return self.storage.list_focus_sessions()


def _streak_days(sessions: list[FocusSession], *, today: date | None = None) -> int:
    days = {session.created_at.date() for session in sessions if session.completed}
    cursor = today or date.today()
    if cursor not in days and cursor - timedelta(days=1) in days:
        cursor -= timedelta(days=1)
    streak = 0
    while cursor in days:
        streak += 1
        cursor -= timedelta(days=1)
    return streak


def calculate_insights(tasks: list[Task], sessions: list[FocusSession], *, today: date | None = None) -> ProductivityInsights:
    completed_tasks = [task for task in tasks if task.status is TaskStatus.COMPLETED]
    completed_sessions = [session for session in sessions if session.completed]
    focus_minutes = sum(session.duration_minutes for session in completed_sessions)
    completion_rate = len(completed_tasks) / len(tasks) if tasks else None
    average = focus_minutes / len(completed_sessions) if completed_sessions else None
    productive_hour = None
    if len(completed_sessions) >= 3:
        hour_counts = Counter(session.created_at.hour for session in completed_sessions)
        productive_hour = hour_counts.most_common(1)[0][0]
    streak = _streak_days(completed_sessions, today=today)
    xp = len(completed_tasks) * 10 + len(completed_sessions) * 15
    achievements: list[str] = []
    if completed_tasks:
        achievements.append("First task completed")
    if len(completed_tasks) >= 5:
        achievements.append("Five-task finish")
    if completed_sessions:
        achievements.append("First focus session")
    if any(session.duration_minutes >= 60 for session in completed_sessions):
        achievements.append("Deep focus")
    if streak >= 3:
        achievements.append("Three-day streak")
    return ProductivityInsights(
        tasks_completed=len(completed_tasks), completion_rate=completion_rate,
        focus_minutes=focus_minutes, average_session_minutes=average,
        most_productive_hour=productive_hour, xp=xp, level=1 + xp // 100,
        streak_days=streak, achievements=tuple(achievements),
    )
