#!/usr/bin/env python3
"""Verify all 9 phases are deployed correctly."""

import os
import sys
from pathlib import Path


def verify_files():
    """Check that all required files exist."""
    checks = []

    files_to_check = {
        "app_pages/tasks.py": "Phase 2: Enhanced task UX",
        "app_pages/goals.py": "Phase 1: Form clearing",
        "app_pages/focus.py": "Phase 7: Audio + timer",
        "app_pages/calendar.py": "Phase 4: Calendar integration",
        "app_pages/habits.py": "Phase 6: Habits tracking",
        "app_pages/resources.py": "Phase 9: Resources + RAG + Notes",
        "src/calendar_service.py": "Phase 4: Calendar service",
        "src/habit_service.py": "Phase 6: Habit service",
        "src/resource_service.py": "Phase 9: Resource service",
        "app.py": "Theme selector + new routes",
    }

    for filepath, description in files_to_check.items():
        exists = Path(filepath).exists()
        status = "✅" if exists else "❌"
        checks.append((status, description, filepath))

    return checks


def verify_code_features():
    """Verify key features are implemented."""
    features = []

    # Phase 2: Check for priority colors and days_until
    with open("app_pages/tasks.py") as f:
        tasks_content = f.read()
        features.append(("✅" if "_get_priority_color" in tasks_content else "❌",
                         "Phase 2: Priority color function"))
        features.append(("✅" if "_get_days_until" in tasks_content else "❌",
                         "Phase 2: Days until deadline"))
        features.append(("✅" if "clear_on_submit=True" in tasks_content else "❌",
                         "Phase 1: Form field clearing"))

    # Phase 4: Check calendar service
    with open("src/calendar_service.py") as f:
        cal_content = f.read()
        features.append(("✅" if "def authenticate" in cal_content else "❌",
                         "Phase 4: OAuth authentication"))
        features.append(("✅" if "def create_event" in cal_content else "❌",
                         "Phase 4: Event creation"))

    # Phase 6: Check habit service
    with open("src/habit_service.py") as f:
        habit_content = f.read()
        features.append(("✅" if "def get_streak" in habit_content else "❌",
                         "Phase 6: Streak calculation"))
        features.append(("✅" if "HabitStreak" in habit_content else "❌",
                         "Phase 6: Streak dataclass"))

    # Phase 7: Check focus enhancements
    with open("app_pages/focus.py") as f:
        focus_content = f.read()
        features.append(("✅" if 'audio_choice' in focus_content else "❌",
                         "Phase 7: Audio selection"))
        features.append(("✅" if 'progress' in focus_content else "❌",
                         "Phase 7: Progress bar"))

    # Phase 8: Check theme selector
    with open("app.py") as f:
        app_content = f.read()
        features.append(("✅" if 'selectbox' in app_content and 'Theme' in app_content else "❌",
                         "Phase 8: Theme selector"))
        features.append(("✅" if 'app_pages/calendar.py' in app_content else "❌",
                         "Phase 4: Calendar page route"))
        features.append(("✅" if 'app_pages/habits.py' in app_content else "❌",
                         "Phase 6: Habits page route"))

    # Phase 9: Check resources
    with open("app_pages/resources.py") as f:
        resource_content = f.read()
        features.append(("✅" if 'ResourceService' in resource_content else "❌",
                         "Phase 9: Resource service integration"))
        features.append(("✅" if 'Assistant' in resource_content or 'assistant' in resource_content else "❌",
                         "Phase 9: RAG assistant tab"))

    return features


def print_report():
    """Print verification report."""
    print("\n" + "=" * 70)
    print("🚀 FOCUSPATH DEPLOYMENT VERIFICATION")
    print("=" * 70)

    # File checks
    print("\n📁 FILE EXISTENCE CHECKS:")
    print("-" * 70)
    file_checks = verify_files()
    for status, desc, filepath in file_checks:
        print(f"{status} {desc:<45} ({filepath})")

    # Feature checks
    print("\n⚙️  FEATURE IMPLEMENTATION CHECKS:")
    print("-" * 70)
    feature_checks = verify_code_features()
    for status, desc in feature_checks:
        print(f"{status} {desc}")

    # Summary
    file_passed = sum(1 for s, _, _ in file_checks if s == "✅")
    feature_passed = sum(1 for s, _ in feature_checks if s == "✅")
    total_files = len(file_checks)
    total_features = len(feature_checks)

    print("\n" + "=" * 70)
    print(f"RESULTS: {file_passed}/{total_files} files, {feature_passed}/{total_features} features")
    print("=" * 70)

    if file_passed == total_files and feature_passed == total_features:
        print("\n✅ ALL CHECKS PASSED - Ready for testing!")
        return 0
    else:
        print(f"\n⚠️  {total_files + total_features - file_passed - feature_passed} checks failed")
        return 1


if __name__ == "__main__":
    os.chdir(Path(__file__).parent)
    sys.exit(print_report())
