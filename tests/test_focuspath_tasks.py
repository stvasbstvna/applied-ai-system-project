"""Phase 1 tests for validated, persistent task CRUD."""

from datetime import date

import pytest
from pydantic import ValidationError

from src.models import Importance, TaskCreate, TaskStatus, TaskUpdate
from src.storage import TaskStorage
from src.task_service import TaskService


@pytest.fixture
def service(tmp_path):
    return TaskService(TaskStorage(tmp_path / "focuspath-test.db"))


def test_task_input_rejects_blank_title():
    with pytest.raises(ValidationError):
        TaskCreate(title="   ")


def test_task_input_rejects_unrealistic_duration():
    with pytest.raises(ValidationError):
        TaskCreate(title="Study", estimated_minutes=0)


def test_create_and_reload_task(service):
    created = service.create_task(
        TaskCreate(
            title="Finish project outline",
            deadline=date(2026, 8, 5),
            estimated_minutes=45,
            importance=Importance.HIGH,
        )
    )
    loaded = service.get_task(created.id)
    assert loaded.title == "Finish project outline"
    assert loaded.deadline == date(2026, 8, 5)
    assert loaded.importance is Importance.HIGH


def test_edit_task(service):
    task = service.create_task(TaskCreate(title="Draft outline"))
    updated = service.update_task(
        task.id, TaskUpdate(title="Revise outline", estimated_minutes=60)
    )
    assert updated.title == "Revise outline"
    assert service.get_task(task.id).estimated_minutes == 60


def test_complete_task_records_completion(service):
    task = service.create_task(TaskCreate(title="Submit assignment"))
    completed = service.complete_task(task.id)
    assert completed.status is TaskStatus.COMPLETED
    assert completed.completed_at is not None
    assert service.list_tasks(include_completed=False) == []


def test_delete_task(service):
    task = service.create_task(TaskCreate(title="Temporary task"))
    service.delete_task(task.id)
    with pytest.raises(KeyError):
        service.get_task(task.id)


def test_unknown_task_changes_are_explicit(service):
    with pytest.raises(KeyError):
        service.complete_task("missing-task")
