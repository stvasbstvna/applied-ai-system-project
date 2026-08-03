"""Planner capacity, overload, and input-validation tests."""

from datetime import date, time

import pytest
from pydantic import ValidationError

from src.models import Difficulty, Importance, Task
from src.planner_agent import EnergyLevel, PlannerRequest, create_daily_plan


def test_invalid_time_window_is_rejected():
    with pytest.raises(ValidationError):
        PlannerRequest(start_time=time(17), end_time=time(9))


def test_empty_tasks_returns_buffer_only():
    request = PlannerRequest(start_time=time(9), end_time=time(10))
    plan = create_daily_plan([], request, today=date(2026, 8, 2))
    assert plan.selected_task_ids == []
    assert plan.overload_warning is None
    assert plan.blocks[0].kind == "buffer"


def test_overloaded_schedule_leaves_tasks_unscheduled():
    tasks = [
        Task(title=f"Task {number}", estimated_minutes=120, importance=Importance.HIGH)
        for number in range(3)
    ]
    request = PlannerRequest(start_time=time(9), end_time=time(11), focus_minutes=25, break_minutes=5)
    plan = create_daily_plan(tasks, request, today=date(2026, 8, 2))
    assert plan.postponed_task_ids
    assert plan.overload_warning is not None
    assert plan.scheduled_focus_minutes <= int(plan.available_minutes * 0.85)


def test_hard_task_is_split_into_named_steps():
    task = Task(title="Write report", estimated_minutes=60, difficulty=Difficulty.HARD)
    request = PlannerRequest(start_time=time(9), end_time=time(11), focus_minutes=25, break_minutes=5)
    plan = create_daily_plan([task], request, today=date(2026, 8, 2))
    focus_blocks = [block for block in plan.blocks if block.kind == "focus"]
    assert len(focus_blocks) == 3
    assert focus_blocks[0].title.endswith("step 1")


def test_low_energy_reduces_safe_capacity():
    tasks = [Task(title="Deep work", estimated_minutes=90)]
    normal = create_daily_plan(tasks, PlannerRequest(start_time=time(9), end_time=time(11), energy=EnergyLevel.MEDIUM), today=date(2026, 8, 2))
    low = create_daily_plan(tasks, PlannerRequest(start_time=time(9), end_time=time(11), energy=EnergyLevel.LOW), today=date(2026, 8, 2))
    assert low.scheduled_focus_minutes <= normal.scheduled_focus_minutes
