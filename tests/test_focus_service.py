"""Focus persistence, insights, and gamification tests."""

from datetime import datetime, timezone

from src.focus_service import FocusService, calculate_insights
from src.models import FocusSession, FocusSessionCreate, Task, TaskStatus
from src.storage import TaskStorage


def test_focus_session_persists(tmp_path):
    service = FocusService(TaskStorage(tmp_path / "focus.db"))
    saved = service.record_session(FocusSessionCreate(
        task_title="Write report", duration_minutes=25, focus_rating=4,
        distraction_note="Phone notification",
    ))
    loaded = service.list_sessions()[0]
    assert loaded.id == saved.id
    assert loaded.focus_rating == 4
    assert loaded.distraction_note == "Phone notification"


def test_insights_avoid_unsupported_conclusions():
    insights = calculate_insights([], [])
    assert insights.completion_rate is None
    assert insights.average_session_minutes is None
    assert insights.most_productive_hour is None


def test_xp_level_and_achievements_are_deterministic():
    tasks = [Task(title=f"Task {index}", status=TaskStatus.COMPLETED) for index in range(5)]
    sessions = [
        FocusSession(
            task_title="Deep work", duration_minutes=60,
            created_at=datetime(2026, 8, day, 9, tzinfo=timezone.utc),
        )
        for day in (1, 2, 3)
    ]
    insights = calculate_insights(tasks, sessions, today=datetime(2026, 8, 3).date())
    assert insights.xp == 95
    assert insights.level == 1
    assert insights.streak_days == 3
    assert "Five-task finish" in insights.achievements
    assert "Deep focus" in insights.achievements
    assert "Three-day streak" in insights.achievements


def test_productive_hour_requires_three_sessions():
    two = [
        FocusSession(task_title="Study", duration_minutes=20, created_at=datetime(2026, 8, 1, 10, tzinfo=timezone.utc)),
        FocusSession(task_title="Study", duration_minutes=20, created_at=datetime(2026, 8, 2, 10, tzinfo=timezone.utc)),
    ]
    assert calculate_insights([], two).most_productive_hour is None
    three = two + [FocusSession(task_title="Study", duration_minutes=20, created_at=datetime(2026, 8, 3, 10, tzinfo=timezone.utc))]
    assert calculate_insights([], three).most_productive_hour == 10
