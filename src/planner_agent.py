"""Deterministic planning workflow with realistic capacity constraints."""

from __future__ import annotations

from datetime import date, datetime, time, timedelta
from enum import Enum

from pydantic import BaseModel, Field, model_validator

from src.models import Difficulty, Task
from src.priority_engine import rank_tasks


class EnergyLevel(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


class PlannerRequest(BaseModel):
    start_time: time
    end_time: time
    energy: EnergyLevel = EnergyLevel.MEDIUM
    focus_minutes: int = Field(default=25, ge=15, le=120)
    break_minutes: int = Field(default=5, ge=5, le=30)

    @model_validator(mode="after")
    def validate_window(self):
        if self.end_time <= self.start_time:
            raise ValueError("End time must be after start time")
        if self.available_minutes < 30:
            raise ValueError("Planning window must be at least 30 minutes")
        return self

    @property
    def available_minutes(self) -> int:
        start = datetime.combine(date.today(), self.start_time)
        end = datetime.combine(date.today(), self.end_time)
        return int((end - start).total_seconds() // 60)


class PlanBlock(BaseModel):
    start_time: time
    end_time: time
    kind: str
    title: str
    task_id: str | None = None


class DailyPlan(BaseModel):
    blocks: list[PlanBlock]
    selected_task_ids: list[str]
    postponed_task_ids: list[str]
    required_minutes: int
    available_minutes: int
    scheduled_focus_minutes: int
    overload_warning: str | None = None
    recommendation: str


def _segments(task: Task, focus_minutes: int) -> list[tuple[str, int]]:
    remaining = task.estimated_minutes
    segments: list[tuple[str, int]] = []
    number = 1
    while remaining > 0:
        duration = min(focus_minutes, remaining)
        title = task.title
        if task.difficulty is Difficulty.HARD and task.estimated_minutes > focus_minutes:
            title = f"{task.title} · step {number}"
        segments.append((title, duration))
        remaining -= duration
        number += 1
    return segments


def create_daily_plan(tasks: list[Task], request: PlannerRequest, *, today: date | None = None) -> DailyPlan:
    ranked = rank_tasks(tasks, today=today)
    required = sum(result.task.estimated_minutes for result in ranked)
    capacity = int(request.available_minutes * 0.85)
    if request.energy is EnergyLevel.LOW:
        capacity = int(capacity * 0.75)
    elif request.energy is EnergyLevel.HIGH:
        capacity = min(request.available_minutes - 10, int(capacity * 1.05))

    current = datetime.combine(date.today(), request.start_time)
    window_end = datetime.combine(date.today(), request.end_time)
    blocks: list[PlanBlock] = []
    selected: list[str] = []
    scheduled_focus = 0

    for result in ranked:
        task = result.task
        task_blocks: list[PlanBlock] = []
        trial_time = current
        trial_focus = 0
        for index, (title, minutes) in enumerate(_segments(task, request.focus_minutes)):
            end = trial_time + timedelta(minutes=minutes)
            task_blocks.append(PlanBlock(start_time=trial_time.time(), end_time=end.time(), kind="focus", title=title, task_id=task.id))
            trial_time = end
            trial_focus += minutes
            if index < len(_segments(task, request.focus_minutes)) - 1:
                break_end = trial_time + timedelta(minutes=request.break_minutes)
                task_blocks.append(PlanBlock(start_time=trial_time.time(), end_time=break_end.time(), kind="break", title="Short break"))
                trial_time = break_end

        needs_break = bool(blocks) and blocks[-1].kind == "focus"
        intertask_minutes = request.break_minutes if needs_break else 0
        if scheduled_focus + trial_focus > capacity or trial_time + timedelta(minutes=intertask_minutes) > window_end:
            continue
        if needs_break:
            break_end = current + timedelta(minutes=request.break_minutes)
            blocks.append(PlanBlock(start_time=current.time(), end_time=break_end.time(), kind="break", title="Reset break"))
            shift = break_end - current
            task_blocks = [block.model_copy(update={
                "start_time": (datetime.combine(date.today(), block.start_time) + shift).time(),
                "end_time": (datetime.combine(date.today(), block.end_time) + shift).time(),
            }) for block in task_blocks]
            trial_time += shift
        blocks.extend(task_blocks)
        current = trial_time
        selected.append(task.id)
        scheduled_focus += trial_focus

    if current < window_end:
        blocks.append(PlanBlock(start_time=current.time(), end_time=window_end.time(), kind="buffer", title="Buffer and transition time"))

    postponed = [result.task.id for result in ranked if result.task.id not in selected]
    warning = None
    if postponed:
        warning = f"{len(postponed)} task(s) do not fit safely in this window. They were left unscheduled."
    recommendation = "Start with the highest-ranked task and protect the first focus block."
    if not ranked:
        recommendation = "No incomplete tasks are available to schedule."
    return DailyPlan(
        blocks=blocks,
        selected_task_ids=selected,
        postponed_task_ids=postponed,
        required_minutes=required,
        available_minutes=request.available_minutes,
        scheduled_focus_minutes=scheduled_focus,
        overload_warning=warning,
        recommendation=recommendation,
    )
