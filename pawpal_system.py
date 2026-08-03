from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import List


@dataclass
class Task:
    """Represents a single pet care task."""
    description: str
    time: str  # "HH:MM" format
    duration_minutes: int
    priority: str  # "low", "medium", "high"
    frequency: str = "once"  # "once", "daily", "weekly"
    completed: bool = False

    def mark_complete(self) -> None:
        """Mark the task as completed."""
        self.completed = True

    def reschedule(self, new_time: str) -> None:
        """Reschedule the task to a new time (HH:MM format)."""
        self.time = new_time

    def __str__(self) -> str:
        status = "[X]" if self.completed else "[ ]"
        return f"{status} [{self.priority.upper()}] {self.time} - {self.description} ({self.duration_minutes}min)"


@dataclass
class Pet:
    """Represents a pet with a list of tasks."""
    name: str
    species: str
    age: int
    tasks: List[Task] = field(default_factory=list)

    def add_task(self, task: Task) -> None:
        """Add a task to the pet's task list."""
        self.tasks.append(task)

    def remove_task(self, task_description: str) -> None:
        """Remove a task by its description."""
        self.tasks = [t for t in self.tasks if t.description != task_description]

    def get_tasks(self) -> List[Task]:
        """Return all tasks for this pet."""
        return self.tasks

    def get_incomplete_tasks(self) -> List[Task]:
        """Return only incomplete tasks."""
        return [t for t in self.tasks if not t.completed]

    def __str__(self) -> str:
        return f"{self.name} ({self.species}, age {self.age})"


@dataclass
class Owner:
    """Manages pets and their schedules."""
    name: str
    pets: List[Pet] = field(default_factory=list)

    def add_pet(self, pet: Pet) -> None:
        """Add a pet to the owner's collection."""
        self.pets.append(pet)

    def remove_pet(self, pet_name: str) -> None:
        """Remove a pet by name."""
        self.pets = [p for p in self.pets if p.name != pet_name]

    def get_pets(self) -> List[Pet]:
        """Return all pets."""
        return self.pets

    def get_all_tasks(self) -> List[Task]:
        """Return all tasks from all pets."""
        all_tasks = []
        for pet in self.pets:
            all_tasks.extend(pet.get_tasks())
        return all_tasks

    def __str__(self) -> str:
        return f"Owner: {self.name} ({len(self.pets)} pets)"


class Scheduler:
    """Organizes and manages tasks for an owner's pets."""

    def __init__(self, owner: Owner):
        self.owner = owner

    def schedule_tasks(self) -> List[Task]:
        """Return all tasks sorted by time."""
        return self.sort_by_time(self.owner.get_all_tasks())

    def sort_by_time(self, tasks: List[Task]) -> List[Task]:
        """Sort tasks by time (HH:MM format) in chronological order."""
        return sorted(tasks, key=lambda t: t.time)

    def sort_by_priority(self, tasks: List[Task]) -> List[Task]:
        """Sort tasks by priority (high > medium > low), then by time."""
        priority_order = {"high": 0, "medium": 1, "low": 2}
        return sorted(tasks, key=lambda t: (priority_order.get(t.priority, 3), t.time))

    def filter_by_pet(self, tasks: List[Task], pet_name: str) -> List[Task]:
        """Filter tasks to only those belonging to a specific pet."""
        pet = next((p for p in self.owner.get_pets() if p.name == pet_name), None)
        if pet:
            return [t for t in tasks if t in pet.get_tasks()]
        return []

    def filter_by_status(self, tasks: List[Task], completed: bool) -> List[Task]:
        """Filter tasks by completion status."""
        return [t for t in tasks if t.completed == completed]

    def detect_conflicts(self, tasks: List[Task]) -> List[str]:
        """Detect tasks scheduled at the same time."""
        warnings = []
        time_slots = {}
        for task in tasks:
            if task.time in time_slots:
                warnings.append(
                    f"[CONFLICT] '{task.description}' and '{time_slots[task.time].description}' "
                    f"are both scheduled at {task.time}"
                )
            else:
                time_slots[task.time] = task
        return warnings

    def handle_recurring(self, task: Task) -> Task:
        """Create a new task for recurring tasks (daily/weekly)."""
        if task.frequency == "daily":
            new_time = (datetime.strptime(task.time, "%H:%M") + timedelta(days=1)).strftime("%H:%M")
            return Task(
                description=task.description,
                time=new_time,
                duration_minutes=task.duration_minutes,
                priority=task.priority,
                frequency=task.frequency,
                completed=False,
            )
        elif task.frequency == "weekly":
            new_time = (datetime.strptime(task.time, "%H:%M") + timedelta(weeks=1)).strftime("%H:%M")
            return Task(
                description=task.description,
                time=new_time,
                duration_minutes=task.duration_minutes,
                priority=task.priority,
                frequency=task.frequency,
                completed=False,
            )
        return task

    def get_daily_plan(self, date_str: str = None) -> str:
        """Return a formatted daily plan."""
        tasks = self.sort_by_priority(self.owner.get_all_tasks())
        plan = "DAILY SCHEDULE:\n"

        if not tasks:
            plan += "  No tasks scheduled.\n"
            return plan

        for task in tasks:
            plan += f"  {task}\n"

        return plan

    def calculate_task_score(self, task: Task) -> float:
        """Calculate a priority score for a task (higher = more urgent)."""
        score = 0.0
        priority_weights = {"high": 3.0, "medium": 2.0, "low": 1.0}
        score += priority_weights.get(task.priority, 1.0)

        if task.completed:
            score *= 0.5

        return score

    def get_optimized_schedule(self) -> List[Task]:
        """Return tasks sorted by calculated priority score, then by time."""
        tasks = self.owner.get_all_tasks()
        return sorted(tasks, key=lambda t: (-self.calculate_task_score(t), t.time))
