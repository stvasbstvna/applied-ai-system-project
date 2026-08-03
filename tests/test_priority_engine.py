"""Deterministic priority behavior and explanations."""

from datetime import date, timedelta

from src.models import Importance, Task, TaskStatus
from src.priority_engine import rank_tasks, score_task


TODAY = date(2026, 8, 2)


def make_task(title: str, **changes) -> Task:
    values = {"title": title, "estimated_minutes": 30}
    values.update(changes)
    return Task(**values)


def test_overdue_high_importance_task_ranks_first():
    overdue = make_task(
        "Submit final",
        importance=Importance.HIGH,
        deadline=TODAY - timedelta(days=1),
    )
    later = make_task(
        "Read chapter",
        importance=Importance.MEDIUM,
        deadline=TODAY + timedelta(days=7),
    )
    assert rank_tasks([later, overdue], today=TODAY)[0].task.id == overdue.id


def test_completed_tasks_are_excluded_from_ranking():
    completed = make_task("Done", status=TaskStatus.COMPLETED)
    assert rank_tasks([completed], today=TODAY) == []


def test_goal_connection_changes_score():
    base = make_task("Portfolio task")
    connected = make_task("Portfolio task", goal_id="goal-1")
    assert score_task(connected, today=TODAY).score - score_task(base, today=TODAY).score == 15


def test_priority_explanation_uses_only_known_fields():
    task = make_task("Plan study session", importance=Importance.HIGH)
    result = score_task(task, today=TODAY)
    explanation = " ".join(result.reasons)
    assert "High importance" in explanation
    assert "No deadline" in explanation
    assert "30-minute effort" in explanation
