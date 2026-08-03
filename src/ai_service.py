"""Validated OpenAI integration with explicit offline fallbacks."""

from __future__ import annotations

import os
from datetime import date, timedelta

from openai import OpenAI
from pydantic import BaseModel, Field

from src.logger import logger
from src.models import Goal, Task


class GoalStep(BaseModel):
    title: str = Field(min_length=1, max_length=160)
    estimated_minutes: int = Field(ge=5, le=480)
    suggested_deadline: date | None = None
    completion_criteria: str = Field(min_length=1, max_length=500)


class GoalMilestone(BaseModel):
    title: str = Field(min_length=1, max_length=160)
    steps: list[GoalStep] = Field(min_length=1, max_length=5)
    possible_blockers: list[str] = Field(default_factory=list, max_length=5)


class GoalBreakdown(BaseModel):
    milestones: list[GoalMilestone] = Field(min_length=1, max_length=5)
    source: str = "ai"


class PlanAdvice(BaseModel):
    recommendation: str = Field(min_length=1, max_length=500)
    overload_summary: str | None = Field(default=None, max_length=500)


def api_configured() -> bool:
    return bool(os.getenv("OPENAI_API_KEY", "").strip())


def fallback_goal_breakdown(goal: Goal) -> GoalBreakdown:
    target = goal.target_date or date.today() + timedelta(days=30)
    offsets = [21, 14, 7]
    names = ["Define the outcome", "Build and review", "Finish and verify"]
    steps = [
        (f"Write success criteria for {goal.title}", 30, "A written checklist defines what done means."),
        (f"Complete the main work for {goal.title}", 90, "A reviewable first version exists."),
        (f"Review and finalize {goal.title}", 45, "The result passes the success checklist."),
    ]
    milestones = []
    for name, offset, step in zip(names, offsets, steps):
        milestones.append(GoalMilestone(
            title=name,
            steps=[GoalStep(title=step[0], estimated_minutes=step[1], suggested_deadline=target - timedelta(days=offset), completion_criteria=step[2])],
            possible_blockers=["Insufficient time or missing information"],
        ))
    return GoalBreakdown(milestones=milestones, source="deterministic fallback")


def generate_goal_breakdown(goal: Goal) -> GoalBreakdown:
    if not api_configured():
        logger.info("goal_breakdown_fallback reason=missing_api_key goal_id=%s", goal.id)
        return fallback_goal_breakdown(goal)
    prompt = {
        "goal": goal.model_dump(mode="json"),
        "constraints": "Use only the provided goal. Return 2-4 practical milestones with small steps. Do not invent personal facts."
    }
    try:
        client = OpenAI(timeout=20.0, max_retries=2)
        response = client.responses.parse(
            model=os.getenv("OPENAI_MODEL", "gpt-5.6-terra"),
            reasoning={"effort": "low"},
            instructions="Break down the supplied goal into realistic, confirmable steps. Never save or modify data.",
            input=str(prompt),
            text_format=GoalBreakdown,
            max_output_tokens=1800,
        )
        parsed = response.output_parsed
        if parsed is None:
            raise ValueError("Model returned no parsed output")
        logger.info("goal_breakdown_validated goal_id=%s", goal.id)
        return parsed
    except Exception as error:
        logger.warning("goal_breakdown_fallback reason=model_failure error_type=%s", type(error).__name__)
        return fallback_goal_breakdown(goal)


def generate_plan_advice(tasks: list[Task], overload_warning: str | None) -> PlanAdvice:
    if not tasks:
        return PlanAdvice(recommendation="No incomplete tasks are available to plan.")
    if not api_configured():
        return PlanAdvice(
            recommendation=f"Begin with {tasks[0].title}; it is the highest-ranked task that fits.",
            overload_summary=overload_warning,
        )
    safe_tasks = [{"id": task.id, "title": task.title, "deadline": task.deadline, "minutes": task.estimated_minutes} for task in tasks[:5]]
    try:
        client = OpenAI(timeout=20.0, max_retries=2)
        response = client.responses.parse(
            model=os.getenv("OPENAI_MODEL", "gpt-5.6-terra"),
            reasoning={"effort": "low"},
            instructions="Give one concise, actionable planning recommendation using only supplied tasks. Do not invent facts.",
            input=str({"tasks": safe_tasks, "overload_warning": overload_warning}),
            text_format=PlanAdvice,
            max_output_tokens=500,
        )
        if response.output_parsed is None:
            raise ValueError("Model returned no parsed output")
        return response.output_parsed
    except Exception as error:
        logger.warning("plan_advice_fallback error_type=%s", type(error).__name__)
        return PlanAdvice(recommendation=f"Begin with {tasks[0].title}; it is the highest-ranked task that fits.", overload_summary=overload_warning)
