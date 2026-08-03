"""Task use cases kept independent from Streamlit."""

from __future__ import annotations

from src.logger import logger
from src.models import Task, TaskCreate, TaskStatus, TaskUpdate, utc_now
from src.storage import TaskStorage


class TaskService:
    def __init__(self, storage: TaskStorage) -> None:
        self.storage = storage

    def create_task(self, data: TaskCreate) -> Task:
        task = self.storage.create(Task(**data.model_dump()))
        logger.info("task_created task_id=%s", task.id)
        return task

    def get_task(self, task_id: str) -> Task:
        task = self.storage.get(task_id)
        if task is None:
            raise KeyError(f"Task not found: {task_id}")
        return task

    def list_tasks(self, *, include_completed: bool = True) -> list[Task]:
        return self.storage.list(include_completed=include_completed)

    def update_task(self, task_id: str, data: TaskUpdate) -> Task:
        task = self.get_task(task_id)
        changes = data.model_dump(exclude_unset=True)
        updated = task.model_copy(update={**changes, "updated_at": utc_now()})
        saved = self.storage.update(Task.model_validate(updated))
        logger.info("task_updated task_id=%s fields=%s", task_id, sorted(changes))
        return saved

    def complete_task(self, task_id: str) -> Task:
        task = self.get_task(task_id)
        now = utc_now()
        completed = task.model_copy(
            update={
                "status": TaskStatus.COMPLETED,
                "completed_at": now,
                "updated_at": now,
            }
        )
        saved = self.storage.update(Task.model_validate(completed))
        logger.info("task_completed task_id=%s", task_id)
        return saved

    def delete_task(self, task_id: str) -> None:
        if not self.storage.delete(task_id):
            raise KeyError(f"Task not found: {task_id}")
        logger.info("task_deleted task_id=%s", task_id)
