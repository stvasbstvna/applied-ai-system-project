"""SQLite persistence for FocusPath tasks."""

from __future__ import annotations

import sqlite3
from pathlib import Path

from src.models import FocusSession, Goal, Note, Task


class TaskStorage:
    """Repository layer with explicit, parameterized SQL operations."""

    def __init__(self, database_path: str | Path = "data/focuspath.db") -> None:
        self.database_path = Path(database_path)
        if str(self.database_path) != ":memory:":
            self.database_path.parent.mkdir(parents=True, exist_ok=True)
        self.initialize()

    def connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(str(self.database_path))
        connection.row_factory = sqlite3.Row
        return connection

    def initialize(self) -> None:
        with self.connect() as connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS tasks (
                    id TEXT PRIMARY KEY,
                    title TEXT NOT NULL,
                    description TEXT NOT NULL,
                    category TEXT NOT NULL,
                    deadline TEXT,
                    estimated_minutes INTEGER NOT NULL,
                    importance TEXT NOT NULL,
                    difficulty TEXT NOT NULL,
                    goal_id TEXT,
                    status TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL,
                    completed_at TEXT
                )
                """
            )
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS notes (
                    id TEXT PRIMARY KEY,
                    title TEXT NOT NULL,
                    content TEXT NOT NULL,
                    created_at TEXT NOT NULL
                )
                """
            )
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS focus_sessions (
                    id TEXT PRIMARY KEY,
                    task_id TEXT,
                    task_title TEXT NOT NULL,
                    duration_minutes INTEGER NOT NULL,
                    completed INTEGER NOT NULL,
                    focus_rating INTEGER,
                    distraction_note TEXT NOT NULL DEFAULT '',
                    created_at TEXT NOT NULL
                )
                """
            )
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS goals (
                    id TEXT PRIMARY KEY,
                    title TEXT NOT NULL,
                    description TEXT NOT NULL,
                    target_date TEXT,
                    created_at TEXT NOT NULL,
                    completed INTEGER NOT NULL DEFAULT 0
                )
                """
            )

    @staticmethod
    def _values(task: Task) -> tuple[object, ...]:
        return (
            task.id,
            task.title,
            task.description,
            task.category,
            task.deadline.isoformat() if task.deadline else None,
            task.estimated_minutes,
            task.importance.value,
            task.difficulty.value,
            task.goal_id,
            task.status.value,
            task.created_at.isoformat(),
            task.updated_at.isoformat(),
            task.completed_at.isoformat() if task.completed_at else None,
        )

    @staticmethod
    def _from_row(row: sqlite3.Row) -> Task:
        return Task.model_validate(dict(row))

    def create(self, task: Task) -> Task:
        with self.connect() as connection:
            connection.execute(
                "INSERT INTO tasks VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                self._values(task),
            )
        return task

    def get(self, task_id: str) -> Task | None:
        with self.connect() as connection:
            row = connection.execute(
                "SELECT * FROM tasks WHERE id = ?", (task_id,)
            ).fetchone()
        return self._from_row(row) if row else None

    def list(self, *, include_completed: bool = True) -> list[Task]:
        query = "SELECT * FROM tasks"
        params: tuple[object, ...] = ()
        if not include_completed:
            query += " WHERE status != ?"
            params = ("completed",)
        query += " ORDER BY deadline IS NULL, deadline, created_at"
        with self.connect() as connection:
            rows = connection.execute(query, params).fetchall()
        return [self._from_row(row) for row in rows]

    def update(self, task: Task) -> Task:
        with self.connect() as connection:
            cursor = connection.execute(
                """
                UPDATE tasks SET
                    title = ?, description = ?, category = ?, deadline = ?,
                    estimated_minutes = ?, importance = ?, difficulty = ?,
                    goal_id = ?, status = ?, created_at = ?, updated_at = ?,
                    completed_at = ?
                WHERE id = ?
                """,
                self._values(task)[1:] + (task.id,),
            )
        if cursor.rowcount == 0:
            raise KeyError(f"Task not found: {task.id}")
        return task

    def delete(self, task_id: str) -> bool:
        with self.connect() as connection:
            cursor = connection.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
        return cursor.rowcount > 0

    def create_goal(self, goal: Goal) -> Goal:
        with self.connect() as connection:
            connection.execute(
                "INSERT INTO goals VALUES (?, ?, ?, ?, ?, ?)",
                (
                    goal.id,
                    goal.title,
                    goal.description,
                    goal.target_date.isoformat() if goal.target_date else None,
                    goal.created_at.isoformat(),
                    int(goal.completed),
                ),
            )
        return goal

    def get_goal(self, goal_id: str) -> Goal | None:
        with self.connect() as connection:
            row = connection.execute(
                "SELECT * FROM goals WHERE id = ?", (goal_id,)
            ).fetchone()
        return Goal.model_validate(dict(row)) if row else None

    def list_goals(self, *, include_completed: bool = True) -> list[Goal]:
        query = "SELECT * FROM goals"
        params: tuple[object, ...] = ()
        if not include_completed:
            query += " WHERE completed = ?"
            params = (0,)
        query += " ORDER BY target_date IS NULL, target_date, created_at"
        with self.connect() as connection:
            rows = connection.execute(query, params).fetchall()
        return [Goal.model_validate(dict(row)) for row in rows]

    def set_goal_completed(self, goal_id: str, completed: bool) -> Goal:
        with self.connect() as connection:
            cursor = connection.execute(
                "UPDATE goals SET completed = ? WHERE id = ?",
                (int(completed), goal_id),
            )
        if cursor.rowcount == 0:
            raise KeyError(f"Goal not found: {goal_id}")
        goal = self.get_goal(goal_id)
        if goal is None:  # Defensive: the update above guarantees this record exists.
            raise KeyError(f"Goal not found: {goal_id}")
        return goal

    def delete_goal(self, goal_id: str) -> bool:
        with self.connect() as connection:
            connection.execute("UPDATE tasks SET goal_id = NULL WHERE goal_id = ?", (goal_id,))
            cursor = connection.execute("DELETE FROM goals WHERE id = ?", (goal_id,))
        return cursor.rowcount > 0

    def create_note(self, note: Note) -> Note:
        with self.connect() as connection:
            connection.execute(
                "INSERT INTO notes VALUES (?, ?, ?, ?)",
                (note.id, note.title, note.content, note.created_at.isoformat()),
            )
        return note

    def list_notes(self) -> list[Note]:
        with self.connect() as connection:
            rows = connection.execute("SELECT * FROM notes ORDER BY created_at DESC").fetchall()
        return [Note.model_validate(dict(row)) for row in rows]

    def delete_note(self, note_id: str) -> bool:
        with self.connect() as connection:
            cursor = connection.execute("DELETE FROM notes WHERE id = ?", (note_id,))
        return cursor.rowcount > 0

    def list_focus_session_rows(self) -> list[sqlite3.Row]:
        with self.connect() as connection:
            return connection.execute("SELECT * FROM focus_sessions ORDER BY created_at DESC").fetchall()

    def create_focus_session(self, session: FocusSession) -> FocusSession:
        with self.connect() as connection:
            connection.execute(
                "INSERT INTO focus_sessions VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                (
                    session.id, session.task_id, session.task_title,
                    session.duration_minutes, int(session.completed),
                    session.focus_rating, session.distraction_note,
                    session.created_at.isoformat(),
                ),
            )
        return session

    def list_focus_sessions(self) -> list[FocusSession]:
        return [FocusSession.model_validate(dict(row)) for row in self.list_focus_session_rows()]
