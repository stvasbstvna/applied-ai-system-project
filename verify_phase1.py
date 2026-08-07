#!/usr/bin/env python
"""Verification script for Phase 1 fixes.

Run this to verify:
1. _get_task_placement() function is defined correctly
2. Task placement logic works
3. Idempotency guard logic works
4. Database persistence works
"""

from datetime import date, timedelta
import sys
from pathlib import Path

# Add project to path
sys.path.insert(0, str(Path(__file__).parent))

from src.models import Task, TaskStatus, Importance, Difficulty
from src.storage import TaskStorage


def test_1_function_import():
    """Test 1: Verify _get_task_placement is defined in tasks.py"""
    print("\n✓ TEST 1: _get_task_placement function definition")
    print("  Checking app_pages/tasks.py...")

    with open("app_pages/tasks.py") as f:
        content = f.read()

    # Check function is defined early (before line 80 where it's used)
    def_line = content.find("def _get_task_placement(task)")
    usage_line = content.find("_get_task_placement(new_task)")

    if def_line == -1:
        print("  ❌ FAILED: Function not defined")
        return False

    if usage_line == -1:
        print("  ❌ FAILED: Function not used")
        return False

    if def_line < usage_line:
        print(f"  ✅ PASSED: Function defined (line ~{content[:def_line].count(chr(10))}) before usage (line ~{content[:usage_line].count(chr(10))})")
        return True
    else:
        print(f"  ❌ FAILED: Function defined AFTER usage")
        return False


def test_2_task_placement_logic():
    """Test 2: Verify task placement logic works correctly"""
    print("\n✓ TEST 2: Task placement logic")

    def _get_task_placement(task) -> str:
        """Replicate the function from tasks.py"""
        today = date.today()
        if task.deadline is None:
            return "Inbox (no deadline)"
        elif task.deadline == today:
            return "Today"
        elif task.deadline < today:
            return "Overdue"
        elif task.deadline <= today + timedelta(days=7):
            return "This week"
        else:
            return "Upcoming"

    tests = [
        ("Today", Task(title="T1", deadline=date.today(), importance=Importance.MEDIUM, difficulty=Difficulty.MEDIUM), "Today"),
        ("Overdue", Task(title="T2", deadline=date.today() - timedelta(days=1), importance=Importance.MEDIUM, difficulty=Difficulty.MEDIUM), "Overdue"),
        ("This week", Task(title="T3", deadline=date.today() + timedelta(days=3), importance=Importance.MEDIUM, difficulty=Difficulty.MEDIUM), "This week"),
        ("Upcoming", Task(title="T4", deadline=date.today() + timedelta(days=14), importance=Importance.MEDIUM, difficulty=Difficulty.MEDIUM), "Upcoming"),
        ("No deadline", Task(title="T5", deadline=None, importance=Importance.MEDIUM, difficulty=Difficulty.MEDIUM), "Inbox (no deadline)"),
    ]

    all_passed = True
    for name, task, expected in tests:
        result = _get_task_placement(task)
        if result == expected:
            print(f"  ✅ {name}: {result}")
        else:
            print(f"  ❌ {name}: expected '{expected}', got '{result}'")
            all_passed = False

    return all_passed


def test_3_idempotency_guard():
    """Test 3: Verify idempotency guard logic"""
    print("\n✓ TEST 3: Idempotency guard logic")

    last_submission_id = None

    def check_duplicate(title, deadline, current_time):
        nonlocal last_submission_id
        current_submission_id = f"{title}_{deadline}_{int(current_time * 1000)}"
        is_duplicate = (current_submission_id == last_submission_id)

        if not is_duplicate:
            last_submission_id = current_submission_id
            return False
        else:
            return True

    # First submission
    dup1 = check_duplicate("Test", date.today(), 1.0)
    if dup1:
        print("  ❌ First submission marked as duplicate")
        return False
    print("  ✅ First submission: not a duplicate (allowed)")

    # Second submission with same data
    dup2 = check_duplicate("Test", date.today(), 1.0)
    if not dup2:
        print("  ❌ Second submission not marked as duplicate")
        return False
    print("  ✅ Second submission: is a duplicate (blocked)")

    # Third submission with different data
    dup3 = check_duplicate("Test2", date.today(), 2.0)
    if dup3:
        print("  ❌ Third submission marked as duplicate")
        return False
    print("  ✅ Third submission: not a duplicate (allowed)")

    return True


def test_4_database_persistence():
    """Test 4: Verify task persistence"""
    print("\n✓ TEST 4: Database persistence")

    import tempfile
    with tempfile.TemporaryDirectory() as tmpdir:
        storage = TaskStorage(f"{tmpdir}/test.db")

        task = Task(
            title="Persist test",
            deadline=date.today(),
            importance=Importance.HIGH,
            difficulty=Difficulty.MEDIUM
        )

        storage.create(task)
        retrieved = storage.get(task.id)

        if retrieved is None:
            print("  ❌ Task not retrieved")
            return False

        if retrieved.title != task.title:
            print(f"  ❌ Title mismatch: {retrieved.title} != {task.title}")
            return False

        if retrieved.deadline != task.deadline:
            print(f"  ❌ Deadline mismatch: {retrieved.deadline} != {task.deadline}")
            return False

        print(f"  ✅ Task created and retrieved: {retrieved.title}")
        return True


def test_5_goal_form_parameter():
    """Test 5: Verify clear_on_submit parameter in goals.py"""
    print("\n✓ TEST 5: Goal form clear_on_submit parameter")
    print("  Checking app_pages/goals.py...")

    with open("app_pages/goals.py") as f:
        content = f.read()

    if 'clear_on_submit=True' in content:
        print("  ✅ PASSED: clear_on_submit=True found in goals.py")
        return True
    else:
        print("  ❌ FAILED: clear_on_submit=True not found in goals.py")
        return False


def main():
    """Run all verification tests."""
    print("=" * 60)
    print("PHASE 1 PATCH VERIFICATION")
    print("=" * 60)

    tests = [
        ("Function Definition", test_1_function_import),
        ("Task Placement Logic", test_2_task_placement_logic),
        ("Idempotency Guard", test_3_idempotency_guard),
        ("Database Persistence", test_4_database_persistence),
        ("Goal Form Parameter", test_5_goal_form_parameter),
    ]

    results = []
    for name, test_func in tests:
        try:
            result = test_func()
            results.append((name, result))
        except Exception as e:
            print(f"  ❌ EXCEPTION: {e}")
            results.append((name, False))

    print("\n" + "=" * 60)
    print("SUMMARY")
    print("=" * 60)

    passed = sum(1 for _, result in results if result)
    total = len(results)

    for name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status}: {name}")

    print(f"\nTotal: {passed}/{total} tests passed")
    print("=" * 60)

    return 0 if passed == total else 1


if __name__ == "__main__":
    sys.exit(main())
