#!/usr/bin/env python
"""Simple verification script for Phase 1 fixes (no imports required).

This checks the source code directly to verify patches were applied correctly.
"""

import sys
from pathlib import Path


def test_1_function_definition_order():
    """Test 1: Verify _get_task_placement is defined before usage"""
    print("\n✓ TEST 1: Function definition order in tasks.py")

    with open("app_pages/tasks.py") as f:
        content = f.read()
        lines = content.split('\n')

    # Find line numbers
    def_line = None
    usage_line = None

    for i, line in enumerate(lines):
        if "def _get_task_placement(task)" in line:
            def_line = i
        if "_get_task_placement(new_task)" in line and usage_line is None:
            usage_line = i

    if def_line is None:
        print("  ❌ FAILED: Function definition not found")
        return False

    if usage_line is None:
        print("  ❌ FAILED: Function usage not found")
        return False

    if def_line < usage_line:
        print(f"  ✅ PASSED")
        print(f"     Definition at line {def_line + 1}")
        print(f"     Usage at line {usage_line + 1}")
        return True
    else:
        print(f"  ❌ FAILED: Definition at line {def_line + 1}, usage at line {usage_line + 1}")
        return False


def test_2_time_module_import():
    """Test 2: Verify time module is imported for idempotency"""
    print("\n✓ TEST 2: time module import in tasks.py")

    with open("app_pages/tasks.py") as f:
        content = f.read()

    if "import time as time_module" in content:
        print("  ✅ PASSED: time_module imported")
        return True
    else:
        print("  ❌ FAILED: time_module not imported")
        return False


def test_3_idempotency_guard_code():
    """Test 3: Verify idempotency guard is present"""
    print("\n✓ TEST 3: Idempotency guard code in tasks.py")

    with open("app_pages/tasks.py") as f:
        content = f.read()

    required = [
        "current_submission_id = f\"{title}_{deadline}_",
        "is_duplicate = (current_submission_id == st.session_state.last_task_submission_id)",
        "if not is_duplicate:",
        "st.session_state.last_task_submission_id = current_submission_id",
    ]

    all_found = True
    for requirement in required:
        if requirement in content:
            print(f"  ✅ Found: {requirement[:50]}...")
        else:
            print(f"  ❌ Missing: {requirement[:50]}...")
            all_found = False

    return all_found


def test_4_clear_on_submit_parameter():
    """Test 4: Verify clear_on_submit=True in goals.py"""
    print("\n✓ TEST 4: clear_on_submit parameter in goals.py")

    with open("app_pages/goals.py") as f:
        content = f.read()

    if 'with st.form("create_goal", border=True, clear_on_submit=True):' in content:
        print("  ✅ PASSED: clear_on_submit=True found")
        return True
    else:
        print("  ❌ FAILED: clear_on_submit=True not found")
        # Check if form exists at all
        if 'with st.form("create_goal"' in content:
            print("     Form exists but clear_on_submit parameter is missing")
        return False


def test_5_no_duplicate_function():
    """Test 5: Verify old duplicate function definition is removed"""
    print("\n✓ TEST 5: No duplicate function definition in tasks.py")

    with open("app_pages/tasks.py") as f:
        content = f.read()

    # Count occurrences of the function definition
    count = content.count("def _get_task_placement(task) -> str:")

    if count == 1:
        print(f"  ✅ PASSED: Function defined exactly once")
        return True
    elif count == 0:
        print(f"  ❌ FAILED: Function not defined")
        return False
    else:
        print(f"  ❌ FAILED: Function defined {count} times (should be 1)")
        return False


def test_6_session_state_initialization():
    """Test 6: Verify session state for idempotency is initialized"""
    print("\n✓ TEST 6: Session state initialization in tasks.py")

    with open("app_pages/tasks.py") as f:
        content = f.read()

    if 'st.session_state.last_task_submission_id' in content:
        print("  ✅ PASSED: last_task_submission_id initialization found")
        return True
    else:
        print("  ❌ FAILED: last_task_submission_id not initialized")
        return False


def main():
    """Run all verification tests."""
    print("=" * 70)
    print("PHASE 1 CRITICAL BUG FIXES - VERIFICATION REPORT")
    print("=" * 70)

    tests = [
        ("Function Definition Order", test_1_function_definition_order),
        ("Time Module Import", test_2_time_module_import),
        ("Idempotency Guard Code", test_3_idempotency_guard_code),
        ("Clear on Submit Parameter", test_4_clear_on_submit_parameter),
        ("No Duplicate Function", test_5_no_duplicate_function),
        ("Session State Initialization", test_6_session_state_initialization),
    ]

    results = []
    for name, test_func in tests:
        try:
            result = test_func()
            results.append((name, result))
        except Exception as e:
            print(f"  ❌ EXCEPTION: {e}")
            import traceback
            traceback.print_exc()
            results.append((name, False))

    # Summary
    print("\n" + "=" * 70)
    print("SUMMARY")
    print("=" * 70)

    passed = sum(1 for _, result in results if result)
    total = len(results)

    for name, result in results:
        status = "✅" if result else "❌"
        print(f"{status} {name}")

    print(f"\nTotal: {passed}/{total} checks passed ({100*passed//total}%)")

    if passed == total:
        print("\n🎉 ALL PHASE 1 FIXES VERIFIED SUCCESSFULLY!")
        print("\nNext steps:")
        print("1. Run the Streamlit app: streamlit run app.py")
        print("2. Create a task and verify success message appears")
        print("3. Create a goal and verify form clears")
        print("4. Test task creation, then rapid refresh (duplicate prevention)")
    else:
        print(f"\n⚠️  {total - passed} check(s) failed. Review the output above.")

    print("=" * 70)

    return 0 if passed == total else 1


if __name__ == "__main__":
    sys.exit(main())
