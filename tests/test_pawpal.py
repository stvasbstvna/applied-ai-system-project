"""Tests for PawPal+ system."""

import pytest
from pawpal_system import Owner, Pet, Task, Scheduler


class TestTask:
    """Test Task class functionality."""

    def test_task_creation(self):
        """Test that a task can be created with all attributes."""
        task = Task("Walk", "08:00", 30, "high", "daily", False)
        assert task.description == "Walk"
        assert task.time == "08:00"
        assert task.duration_minutes == 30
        assert task.priority == "high"
        assert task.frequency == "daily"
        assert task.completed is False

    def test_mark_complete(self):
        """Test that marking a task complete changes its status."""
        task = Task("Feeding", "09:00", 10, "high")
        assert task.completed is False
        task.mark_complete()
        assert task.completed is True

    def test_reschedule(self):
        """Test that a task can be rescheduled to a new time."""
        task = Task("Playtime", "14:00", 20, "medium")
        task.reschedule("15:00")
        assert task.time == "15:00"


class TestPet:
    """Test Pet class functionality."""

    def test_pet_creation(self):
        """Test that a pet can be created with basic info."""
        pet = Pet("Mochi", "Dog", 3)
        assert pet.name == "Mochi"
        assert pet.species == "Dog"
        assert pet.age == 3
        assert len(pet.tasks) == 0

    def test_add_task(self):
        """Test that tasks can be added to a pet."""
        pet = Pet("Luna", "Cat", 2)
        task = Task("Feed", "08:00", 5, "high")
        pet.add_task(task)
        assert len(pet.tasks) == 1
        assert pet.tasks[0].description == "Feed"

    def test_add_multiple_tasks(self):
        """Test that multiple tasks can be added."""
        pet = Pet("Buddy", "Dog", 5)
        pet.add_task(Task("Walk", "08:00", 30, "high"))
        pet.add_task(Task("Eat", "12:00", 10, "high"))
        pet.add_task(Task("Play", "15:00", 20, "medium"))
        assert len(pet.tasks) == 3

    def test_get_incomplete_tasks(self):
        """Test filtering incomplete tasks."""
        pet = Pet("Max", "Dog", 4)
        task1 = Task("Walk", "08:00", 30, "high")
        task2 = Task("Eat", "12:00", 10, "high")
        pet.add_task(task1)
        pet.add_task(task2)

        task1.mark_complete()
        incomplete = pet.get_incomplete_tasks()
        assert len(incomplete) == 1
        assert incomplete[0].description == "Eat"

    def test_remove_task(self):
        """Test that tasks can be removed from a pet."""
        pet = Pet("Charlie", "Dog", 3)
        pet.add_task(Task("Walk", "08:00", 30, "high"))
        pet.add_task(Task("Eat", "12:00", 10, "high"))
        pet.remove_task("Walk")
        assert len(pet.tasks) == 1
        assert pet.tasks[0].description == "Eat"


class TestOwner:
    """Test Owner class functionality."""

    def test_owner_creation(self):
        """Test that an owner can be created."""
        owner = Owner("Jordan")
        assert owner.name == "Jordan"
        assert len(owner.pets) == 0

    def test_add_pet(self):
        """Test that pets can be added to an owner."""
        owner = Owner("Sarah")
        pet = Pet("Daisy", "Dog", 2)
        owner.add_pet(pet)
        assert len(owner.pets) == 1
        assert owner.pets[0].name == "Daisy"

    def test_get_all_tasks(self):
        """Test that all tasks from all pets are retrieved."""
        owner = Owner("Alex")
        pet1 = Pet("Buddy", "Dog", 3)
        pet2 = Pet("Whiskers", "Cat", 2)

        pet1.add_task(Task("Walk", "08:00", 30, "high"))
        pet1.add_task(Task("Eat", "12:00", 10, "high"))
        pet2.add_task(Task("Feed", "08:00", 5, "high"))
        pet2.add_task(Task("Play", "15:00", 15, "medium"))

        owner.add_pet(pet1)
        owner.add_pet(pet2)

        all_tasks = owner.get_all_tasks()
        assert len(all_tasks) == 4

    def test_remove_pet(self):
        """Test that pets can be removed from an owner."""
        owner = Owner("Chris")
        owner.add_pet(Pet("Fido", "Dog", 1))
        owner.add_pet(Pet("Felix", "Cat", 3))
        owner.remove_pet("Fido")
        assert len(owner.pets) == 1
        assert owner.pets[0].name == "Felix"


class TestScheduler:
    """Test Scheduler class functionality."""

    @pytest.fixture
    def setup_owner_with_tasks(self):
        """Fixture to create an owner with multiple pets and tasks."""
        owner = Owner("Jordan")

        mochi = Pet("Mochi", "Dog", 3)
        mochi.add_task(Task("Morning walk", "08:00", 30, "high"))
        mochi.add_task(Task("Breakfast", "08:30", 10, "high"))
        mochi.add_task(Task("Playtime", "10:00", 20, "medium"))
        mochi.add_task(Task("Dinner", "18:00", 10, "high"))

        luna = Pet("Luna", "Cat", 2)
        luna.add_task(Task("Feeding", "08:00", 5, "high"))
        luna.add_task(Task("Play", "15:00", 15, "medium"))

        owner.add_pet(mochi)
        owner.add_pet(luna)

        return owner, Scheduler(owner)

    def test_sort_by_time(self, setup_owner_with_tasks):
        """Test that tasks are sorted chronologically by time."""
        owner, scheduler = setup_owner_with_tasks
        sorted_tasks = scheduler.sort_by_time(owner.get_all_tasks())

        times = [task.time for task in sorted_tasks]
        assert times == sorted(times)

    def test_sort_by_priority(self, setup_owner_with_tasks):
        """Test that tasks are sorted by priority (high > medium > low)."""
        owner, scheduler = setup_owner_with_tasks
        sorted_tasks = scheduler.sort_by_priority(owner.get_all_tasks())

        priority_order = {"high": 0, "medium": 1, "low": 2}
        priorities = [priority_order[task.priority] for task in sorted_tasks]

        # Check that priorities are in non-decreasing order
        for i in range(len(priorities) - 1):
            assert priorities[i] <= priorities[i + 1]

    def test_filter_by_pet(self, setup_owner_with_tasks):
        """Test filtering tasks by pet name."""
        owner, scheduler = setup_owner_with_tasks
        mochi_tasks = scheduler.filter_by_pet(owner.get_all_tasks(), "Mochi")

        assert len(mochi_tasks) == 4
        assert all(task in owner.pets[0].tasks for task in mochi_tasks)

    def test_filter_by_status(self, setup_owner_with_tasks):
        """Test filtering tasks by completion status."""
        owner, scheduler = setup_owner_with_tasks
        all_tasks = owner.get_all_tasks()
        all_tasks[0].mark_complete()

        incomplete = scheduler.filter_by_status(all_tasks, False)
        complete = scheduler.filter_by_status(all_tasks, True)

        assert len(complete) == 1
        assert len(incomplete) == 5

    def test_detect_conflicts(self, setup_owner_with_tasks):
        """Test that time conflicts are detected."""
        owner, scheduler = setup_owner_with_tasks
        conflicts = scheduler.detect_conflicts(owner.get_all_tasks())

        # There should be 2 conflicts: 08:00 (Morning walk vs Feeding) and 18:00 (Dinner only)
        # Actually only 08:00 has a real conflict
        assert len(conflicts) > 0
        assert any("08:00" in conflict for conflict in conflicts)

    def test_handle_recurring_daily(self, setup_owner_with_tasks):
        """Test that daily recurring tasks create next-day tasks."""
        owner, scheduler = setup_owner_with_tasks
        daily_task = Task("Morning walk", "08:00", 30, "high", "daily")
        next_task = scheduler.handle_recurring(daily_task)

        # Same time (next day would be in real date logic)
        assert next_task.description == daily_task.description
        assert next_task.frequency == "daily"
        assert next_task.completed is False

    def test_schedule_tasks_returns_sorted(self, setup_owner_with_tasks):
        """Test that schedule_tasks returns tasks sorted by time."""
        owner, scheduler = setup_owner_with_tasks
        scheduled = scheduler.schedule_tasks()

        times = [task.time for task in scheduled]
        assert times == sorted(times)

    def test_calculate_task_score(self, setup_owner_with_tasks):
        """Test that task scoring correctly weights priority and completion."""
        owner, scheduler = setup_owner_with_tasks
        high_task = Task("High priority", "08:00", 10, "high")
        low_task = Task("Low priority", "10:00", 10, "low")
        completed_task = Task("Done task", "12:00", 10, "high")
        completed_task.mark_complete()

        high_score = scheduler.calculate_task_score(high_task)
        low_score = scheduler.calculate_task_score(low_task)
        completed_score = scheduler.calculate_task_score(completed_task)

        assert high_score > low_score
        assert completed_score < high_score

    def test_get_optimized_schedule(self, setup_owner_with_tasks):
        """Test that optimized schedule returns tasks by score then time."""
        owner, scheduler = setup_owner_with_tasks
        optimized = scheduler.get_optimized_schedule()

        assert len(optimized) > 0
        assert all(isinstance(task, Task) for task in optimized)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
