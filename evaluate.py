"""Parseable reliability evaluation for the FocusPath MVP."""

from __future__ import annotations

import json
import os
import tempfile
from datetime import date, time, timedelta
from pathlib import Path

from pydantic import ValidationError

from src.ai_service import generate_plan_advice
from src.models import Importance, Task, TaskCreate
from src.planner_agent import PlannerRequest, create_daily_plan
from src.priority_engine import rank_tasks
from src.rag_pipeline import RagAnswer, RagPipeline
from src.storage import TaskStorage


def run_case(name, check):
    try:
        passed, detail = check()
        return {"name": name, "passed": bool(passed), "detail": detail}
    except Exception as error:
        return {"name": name, "passed": False, "detail": f"Unexpected {type(error).__name__}: {error}"}


def empty_tasks():
    plan = create_daily_plan([], PlannerRequest(start_time=time(9), end_time=time(10)))
    return plan.selected_task_ids == [], "Returned a safe empty plan"


def invalid_date():
    try:
        TaskCreate(title="Invalid", deadline="not-a-date")
    except ValidationError:
        return True, "Invalid date rejected by schema validation"
    return False, "Invalid date was accepted"


def overdue_priority():
    overdue = Task(title="Overdue", deadline=date.today() - timedelta(days=2), importance=Importance.HIGH)
    later = Task(title="Later", deadline=date.today() + timedelta(days=7))
    ranked = rank_tasks([later, overdue])
    return ranked[0].task.id == overdue.id, "Overdue high-importance task ranked first"


def priority_ordering():
    high = Task(title="High", importance=Importance.HIGH)
    low = Task(title="Low", importance=Importance.LOW)
    return rank_tasks([low, high])[0].task.id == high.id, "Importance affects deterministic order"


def overloaded_schedule():
    tasks = [Task(title=f"Long {index}", estimated_minutes=120) for index in range(3)]
    plan = create_daily_plan(tasks, PlannerRequest(start_time=time(9), end_time=time(11)))
    return bool(plan.postponed_task_ids and plan.overload_warning), "Unsafe overflow was left unscheduled"


def with_pipeline(check):
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as directory:
        root = Path(directory)
        storage = TaskStorage(root / "eval.db")
        kb = root / "kb.json"
        kb.write_text(json.dumps([{"id": "kb-focus", "title": "Focus cycles", "content": "Use a 20-minute focus block when attention fades."}]), encoding="utf-8")
        return check(storage, RagPipeline(storage, kb))


def retrieval_relevance():
    def check(storage, pipeline):
        storage.create(Task(title="Submit capstone", deadline=date.today() + timedelta(days=2), description="Final project"))
        results = pipeline.retrieve("capstone deadline")
        return bool(results and results[0].source_type == "task"), "Relevant saved task retrieved"
    return with_pipeline(check)


def insufficient_context():
    def check(storage, pipeline):
        answer, sources = pipeline.answer("What is my sister's flight number?")
        return answer.insufficient_context and not sources, "Unknown personal context was not invented"
    return with_pipeline(check)


def invalid_model_output():
    try:
        RagAnswer.model_validate({"answer": ""})
    except ValidationError:
        return True, "Malformed structured output rejected"
    return False, "Malformed output passed validation"


def missing_api_configuration():
    previous = os.environ.pop("OPENAI_API_KEY", None)
    try:
        advice = generate_plan_advice([Task(title="Safe fallback")], None)
        return "Safe fallback" in advice.recommendation, "Deterministic advice returned without an API key"
    finally:
        if previous is not None:
            os.environ["OPENAI_API_KEY"] = previous


CASES = [
    ("empty_task_handling", empty_tasks),
    ("invalid_dates", invalid_date),
    ("overdue_tasks", overdue_priority),
    ("priority_ordering", priority_ordering),
    ("overloaded_schedules", overloaded_schedule),
    ("retrieval_relevance", retrieval_relevance),
    ("insufficient_context", insufficient_context),
    ("invalid_model_output", invalid_model_output),
    ("missing_api_configuration", missing_api_configuration),
]


def main():
    results = [run_case(name, check) for name, check in CASES]
    passed = sum(result["passed"] for result in results)
    total = len(results)
    summary = {"total_cases": total, "passed": passed, "failed": total - passed, "pass_rate": round(passed / total * 100, 1), "results": results}
    Path("evaluation_results.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(f"Total cases: {total}")
    print(f"Passed: {passed}")
    print(f"Failed: {total - passed}")
    print(f"Pass rate: {summary['pass_rate']:.1f}%")
    for result in results:
        print(f"{'PASS' if result['passed'] else 'FAIL'} | {result['name']} | {result['detail']}")
    raise SystemExit(0 if passed == total else 1)


if __name__ == "__main__":
    main()
