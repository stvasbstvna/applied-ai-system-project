"""Persistent goal behavior."""

from datetime import date

from src.goal_service import GoalService
from src.models import GoalCreate, TaskCreate
from src.storage import TaskStorage
from src.task_service import TaskService


def test_goal_lifecycle_and_task_connection(tmp_path):
    storage = TaskStorage(tmp_path / "goals.db")
    goals = GoalService(storage)
    tasks = TaskService(storage)
    goal = goals.create_goal(
        GoalCreate(title="Earn internship", target_date=date(2026, 12, 1))
    )
    task = tasks.create_task(TaskCreate(title="Update resume", goal_id=goal.id))
    assert goals.list_goals()[0].title == "Earn internship"
    assert tasks.get_task(task.id).goal_id == goal.id
    assert goals.complete_goal(goal.id).completed is True


def test_deleting_goal_unlinks_tasks(tmp_path):
    storage = TaskStorage(tmp_path / "goals.db")
    goals = GoalService(storage)
    tasks = TaskService(storage)
    goal = goals.create_goal(GoalCreate(title="Finish course"))
    task = tasks.create_task(TaskCreate(title="Finish project", goal_id=goal.id))
    goals.delete_goal(goal.id)
    assert tasks.get_task(task.id).goal_id is None
