"""Transparent deterministic task prioritization."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date

from src.models import Importance, Task, TaskStatus


@dataclass(frozen=True)
class PriorityResult:
    task: Task
    score: float
    reasons: tuple[str, ...]


def score_task(task: Task, *, today: date | None = None) -> PriorityResult:
    """Score a task using only persisted facts; never infer missing details."""
    current_date = today or date.today()
    if task.status is TaskStatus.COMPLETED:
        return PriorityResult(task, 0.0, ("Already completed",))

    score = 0.0
    reasons: list[str] = []

    importance_points = {
        Importance.LOW: 10.0,
        Importance.MEDIUM: 20.0,
        Importance.HIGH: 30.0,
    }[task.importance]
    score += importance_points
    reasons.append(f"{task.importance.value.capitalize()} importance (+{importance_points:.0f})")

    if task.deadline:
        days_left = (task.deadline - current_date).days
        if days_left < 0:
            deadline_points, label = 40.0, f"Overdue by {abs(days_left)} day(s)"
        elif days_left == 0:
            deadline_points, label = 35.0, "Due today"
        elif days_left <= 2:
            deadline_points, label = 28.0, f"Due in {days_left} day(s)"
        elif days_left <= 7:
            deadline_points, label = 18.0, f"Due in {days_left} days"
        elif days_left <= 14:
            deadline_points, label = 10.0, f"Due in {days_left} days"
        else:
            deadline_points, label = 2.0, f"Due in {days_left} days"
        score += deadline_points
        reasons.append(f"{label} (+{deadline_points:.0f})")
    else:
        reasons.append("No deadline (+0)")

    if task.goal_id:
        score += 15.0
        reasons.append("Connected to an active goal (+15)")

    if task.estimated_minutes <= 25:
        duration_points = 8.0
    elif task.estimated_minutes <= 60:
        duration_points = 5.0
    elif task.estimated_minutes <= 120:
        duration_points = 2.0
    else:
        duration_points = 0.0
    score += duration_points
    reasons.append(f"{task.estimated_minutes}-minute effort (+{duration_points:.0f})")

    if task.status is TaskStatus.IN_PROGRESS:
        score += 5.0
        reasons.append("Already in progress (+5)")

    return PriorityResult(task, score, tuple(reasons))


def rank_tasks(tasks: list[Task], *, today: date | None = None) -> list[PriorityResult]:
    """Rank incomplete tasks by score, then deadline and creation time."""
    results = [score_task(task, today=today) for task in tasks]
    incomplete = [result for result in results if result.task.status is not TaskStatus.COMPLETED]
    return sorted(
        incomplete,
        key=lambda result: (
            -result.score,
            result.task.deadline is None,
            result.task.deadline or date.max,
            result.task.created_at,
        ),
    )
