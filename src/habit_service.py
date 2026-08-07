"""Habit tracking service for Phase 6."""

from datetime import datetime, date, timedelta
from typing import List, Optional
from dataclasses import dataclass
import json
import sqlite3


@dataclass
class HabitStreak:
    """Habit streak information."""
    current: int
    longest: int
    last_completed: Optional[date]
    completion_rate: float


class HabitService:
    """Manage habits and streaks."""

    def __init__(self, db_path: str):
        self.db_path = db_path
        self._init_db()

    def _init_db(self):
        """Initialize habit tables."""
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()

        c.execute("""
            CREATE TABLE IF NOT EXISTS habits (
                id TEXT PRIMARY KEY,
                title TEXT NOT NULL,
                description TEXT,
                frequency TEXT,
                preferred_time TEXT,
                goal_id TEXT,
                start_date DATE,
                end_date DATE,
                created_at TIMESTAMP,
                updated_at TIMESTAMP
            )
        """)

        c.execute("""
            CREATE TABLE IF NOT EXISTS habit_completions (
                id TEXT PRIMARY KEY,
                habit_id TEXT,
                date DATE,
                completed BOOLEAN,
                notes TEXT,
                created_at TIMESTAMP,
                FOREIGN KEY (habit_id) REFERENCES habits(id)
            )
        """)

        conn.commit()
        conn.close()

    def create_habit(self, title: str, description: str = "", frequency: str = "daily",
                     preferred_time: str = "09:00", goal_id: Optional[str] = None) -> dict:
        """Create a new habit."""
        from uuid import uuid4
        habit_id = str(uuid4())
        now = datetime.now()

        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()

        c.execute("""
            INSERT INTO habits (id, title, description, frequency, preferred_time, goal_id, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (habit_id, title, description, frequency, preferred_time, goal_id, now, now))

        conn.commit()
        conn.close()

        return {
            "id": habit_id,
            "title": title,
            "description": description,
            "frequency": frequency,
            "preferred_time": preferred_time,
            "goal_id": goal_id,
        }

    def mark_completed(self, habit_id: str, completion_date: Optional[date] = None,
                      notes: str = "") -> bool:
        """Mark habit as completed for a day."""
        from uuid import uuid4
        if completion_date is None:
            completion_date = date.today()

        completion_id = str(uuid4())
        now = datetime.now()

        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()

        c.execute("""
            INSERT INTO habit_completions (id, habit_id, date, completed, notes, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (completion_id, habit_id, completion_date, True, notes, now))

        conn.commit()
        conn.close()

        return True

    def get_today_habits(self) -> List[dict]:
        """Get all habits for today."""
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()

        today = date.today()

        c.execute("""
            SELECT h.*,
                   COALESCE(hc.completed, 0) as completed_today
            FROM habits h
            LEFT JOIN habit_completions hc ON h.id = hc.habit_id AND hc.date = ?
            WHERE h.start_date IS NULL OR h.start_date <= ?
            AND (h.end_date IS NULL OR h.end_date >= ?)
            ORDER BY h.preferred_time
        """, (today, today, today))

        rows = c.fetchall()
        conn.close()

        return [dict(zip([description[0] for description in c.description], row)) for row in rows] if rows else []

    def get_streak(self, habit_id: str) -> HabitStreak:
        """Calculate current and longest streak."""
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()

        c.execute("""
            SELECT date, completed
            FROM habit_completions
            WHERE habit_id = ?
            ORDER BY date DESC
        """, (habit_id,))

        rows = c.fetchall()
        conn.close()

        if not rows:
            return HabitStreak(current=0, longest=0, last_completed=None, completion_rate=0.0)

        # Calculate current streak
        today = date.today()
        current_streak = 0
        longest_streak = 0
        temp_streak = 0
        last_completed = None

        for row_date, completed in rows:
            if completed:
                temp_streak += 1
                if last_completed is None:
                    last_completed = row_date
                longest_streak = max(longest_streak, temp_streak)
            else:
                temp_streak = 0

        # Current streak (only if completed today or yesterday)
        c.execute("""
            SELECT date, completed
            FROM habit_completions
            WHERE habit_id = ?
            ORDER BY date DESC
            LIMIT 30
        """, (habit_id,))

        recent = c.fetchall()

        current_streak = 0
        for check_date, completed in recent:
            expected_date = today - timedelta(days=current_streak)
            if check_date == expected_date and completed:
                current_streak += 1
            else:
                break

        # Completion rate
        total = len(rows)
        completed_count = sum(1 for _, c in rows if c)
        completion_rate = (completed_count / total * 100) if total > 0 else 0.0

        return HabitStreak(
            current=current_streak,
            longest=longest_streak,
            last_completed=last_completed,
            completion_rate=completion_rate
        )

    def get_habit(self, habit_id: str) -> Optional[dict]:
        """Get habit details."""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        c = conn.cursor()

        c.execute("SELECT * FROM habits WHERE id = ?", (habit_id,))
        row = c.fetchone()
        conn.close()

        return dict(row) if row else None

    def list_habits(self) -> List[dict]:
        """List all active habits."""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        c = conn.cursor()

        today = date.today()
        c.execute("""
            SELECT * FROM habits
            WHERE (start_date IS NULL OR start_date <= ?)
            AND (end_date IS NULL OR end_date >= ?)
            ORDER BY preferred_time
        """, (today, today))

        rows = c.fetchall()
        conn.close()

        return [dict(row) for row in rows]

    def delete_habit(self, habit_id: str) -> bool:
        """Archive a habit."""
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()

        c.execute("UPDATE habits SET end_date = ? WHERE id = ?",
                 (date.today(), habit_id))

        conn.commit()
        conn.close()

        return True
