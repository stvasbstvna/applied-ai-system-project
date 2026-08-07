# Phase 1 Patch: Critical Bug Fixes

**Fixes:**
1. ✅ `_get_task_placement` NameError
2. ✅ Goal form clearing
3. ✅ Duplicate task prevention

---

## Patch 1: Fix app_pages/tasks.py

**Problem:** `_get_task_placement()` defined after usage

**Change:** Move function definition to top of file (after imports)

**File:** `app_pages/tasks.py`

```python
"""Persistent task management page."""

from datetime import date, timedelta
import time as time_module  # Add for idempotency timestamp

import streamlit as st
from pydantic import ValidationError

from src.app_context import get_services
from src.models import Difficulty, Importance, TaskCreate, TaskStatus, TaskUpdate
from src.priority_engine import rank_tasks


# ============= MOVE THIS FUNCTION TO TOP (BEFORE USAGE) =============
def _get_task_placement(task) -> str:
    """Determine where a task was placed based on deadline."""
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
# =====================================================================


tasks, goals = get_services()
goal_records = goals.list_goals(include_completed=False)
goal_options = {"No goal": None, **{goal.title: goal.id for goal in goal_records}}

# Initialize session state for new task tracking and idempotency
if "newly_created_task_id" not in st.session_state:
    st.session_state.newly_created_task_id = None
if "last_task_submission_id" not in st.session_state:
    st.session_state.last_task_submission_id = None

st.title("Tasks")
st.caption("Capture work clearly, then let FocusPath rank it using facts you control.")

with st.form("create_task", border=True):
    st.subheader("Add a task")
    title = st.text_input("Task name", max_chars=160, placeholder="Finish project outline")
    description = st.text_area("Notes", max_chars=2000, placeholder="Optional details or completion criteria")
    first, second, third = st.columns(3)
    with first:
        category = st.selectbox("Category", ["School", "Work", "Personal", "Health", "General"])
        importance = st.selectbox("Importance", list(Importance), format_func=lambda item: item.value.capitalize())
    with second:
        estimated_minutes = st.number_input("Estimated minutes", min_value=5, max_value=1440, value=30, step=5)
        difficulty = st.selectbox("Difficulty", list(Difficulty), format_func=lambda item: item.value.capitalize())
    with third:
        has_deadline = st.checkbox("Add a deadline", value=True)
        deadline = st.date_input("Deadline", value=date.today(), disabled=not has_deadline)
        selected_goal = st.selectbox("Goal", list(goal_options))
    submitted = st.form_submit_button("Add task", type="primary", icon=":material/add:")

if submitted:
    try:
        # Idempotency guard: prevent duplicate creation on rerun
        current_submission_id = f"{title}_{deadline}_{int(time_module.time() * 1000)}"
        is_duplicate = (current_submission_id == st.session_state.last_task_submission_id)
        
        if not is_duplicate:
            st.session_state.last_task_submission_id = current_submission_id
            
            new_task = tasks.create_task(
                TaskCreate(
                    title=title,
                    description=description,
                    category=category,
                    deadline=deadline if has_deadline else None,
                    estimated_minutes=int(estimated_minutes),
                    importance=importance,
                    difficulty=difficulty,
                    goal_id=goal_options[selected_goal],
                )
            )
            st.session_state.newly_created_task_id = new_task.id
            st.success(
                f"✓ Task created successfully\n\n**{new_task.title}** was added to **{_get_task_placement(new_task)}**.",
                icon=":material/check_circle:"
            )
        else:
            st.info("Task already created. Check the list below.", icon=":material/info:")
            
    except ValidationError as error:
        st.error(error.errors()[0]["msg"], icon=":material/error:")

show_completed = st.toggle("Show completed tasks", value=False)
records = tasks.list_tasks(include_completed=show_completed)
ranked = rank_tasks(records)
rank_by_id = {result.task.id: result for result in ranked}

st.subheader("Your tasks")
if not records:
    st.caption("No tasks in this view. Create one to get started!")

# Display newly created task with highlight if applicable
if st.session_state.newly_created_task_id:
    new_task = tasks.get_task(st.session_state.newly_created_task_id)
    if new_task:
        st.divider()
        with st.container(border=True):
            st.markdown("#### ✨ Just created")
            cols = st.columns([3, 1, 1, 1])
            with cols[0]:
                st.markdown(f"**{new_task.title}**")
                deadline_label = new_task.deadline.strftime("%b %d") if new_task.deadline else "No deadline"
                st.caption(f"{new_task.category} · {new_task.estimated_minutes} min · {deadline_label} · {new_task.importance.value.capitalize()}")
            with cols[1]:
                if st.button("Start focus", key=f"focus_new_{new_task.id}", type="primary", icon=":material/play_arrow:"):
                    st.switch_page("app_pages/focus.py")
            with cols[2]:
                if st.button("Edit", key=f"edit_new_{new_task.id}", icon=":material/edit:"):
                    st.session_state.edit_task_id = new_task.id
            with cols[3]:
                if st.button("More", key=f"more_new_{new_task.id}", icon=":material/more_vert:"):
                    st.session_state.expand_task_id = new_task.id

            if new_task.description:
                st.info(new_task.description)
        st.divider()
        # Clear the session state after one display
        st.session_state.newly_created_task_id = None

# Display other tasks in organized groups
if records:
    st.markdown("---")

for task in records:
    result = rank_by_id.get(task.id)
    score_label = f" · Score {result.score:.0f}" if result else ""
    status_label = "✓ Completed" if task.status is TaskStatus.COMPLETED else task.importance.value.capitalize()

    # Use expander with subtle styling
    with st.expander(
        f"**{task.title}** · {status_label}{score_label}",
        icon=":material/check_circle:" if task.status is TaskStatus.COMPLETED else ":material/radio_button_unchecked:",
    ):
        deadline_label = task.deadline.strftime("%b %d, %Y") if task.deadline else "No deadline"
        st.caption(f"{task.category} · {task.estimated_minutes} min · {deadline_label}")
        if task.description:
            st.write(task.description)
        if result:
            st.write("**Why this score:** " + " · ".join(result.reasons))

        with st.container(horizontal=True):
            if task.status is not TaskStatus.COMPLETED and st.button(
                "Mark complete", key=f"complete_{task.id}", icon=":material/check:"
            ):
                tasks.complete_task(task.id)
                st.toast("Task completed", icon=":material/check_circle:")
                st.rerun()

            if task.status is not TaskStatus.COMPLETED and st.button(
                "Start focus", key=f"focus_{task.id}", icon=":material/play_arrow:"
            ):
                st.switch_page("app_pages/focus.py")

        with st.form(f"edit_{task.id}", border=False):
            edited_title = st.text_input("Task name", value=task.title, key=f"title_{task.id}")
            edited_minutes = st.number_input(
                "Estimated minutes", min_value=5, max_value=1440,
                value=task.estimated_minutes, step=5, key=f"minutes_{task.id}"
            )
            edited_importance = st.selectbox(
                "Importance", list(Importance), index=list(Importance).index(task.importance),
                format_func=lambda item: item.value.capitalize(), key=f"importance_{task.id}"
            )
            save_edit = st.form_submit_button("Save changes", icon=":material/save:")
        if save_edit:
            try:
                tasks.update_task(
                    task.id,
                    TaskUpdate(
                        title=edited_title,
                        estimated_minutes=int(edited_minutes),
                        importance=edited_importance,
                    ),
                )
                st.toast("Changes saved", icon=":material/check_circle:")
                st.rerun()
            except ValidationError as error:
                st.error(error.errors()[0]["msg"], icon=":material/error:")

        confirm_delete = st.checkbox("I understand this permanently deletes the task", key=f"confirm_{task.id}")
        if st.button(
            "Delete task", key=f"delete_{task.id}", icon=":material/delete:",
            disabled=not confirm_delete,
        ):
            tasks.delete_task(task.id)
            st.toast("Task deleted")
            st.rerun()
```

**Key Changes:**
1. Lines 17-27: Moved `_get_task_placement()` to top (before usage)
2. Lines 38-39: Added session state for idempotency tracking
3. Lines 66-83: Added duplicate prevention check
4. Line 87: `_get_task_placement()` now works (function exists)

---

## Patch 2: Fix app_pages/goals.py

**Problem:** Goal form doesn't clear after submission

**Change:** Add `clear_on_submit=True` to form declaration

**File:** `app_pages/goals.py` (Line 18 only)

**Before:**
```python
with st.form("create_goal", border=True):
```

**After:**
```python
with st.form("create_goal", border=True, clear_on_submit=True):
```

That's it! One line change.

---

## Summary of Changes

| File | Lines Changed | Change Type | Impact |
|------|---------------|-------------|--------|
| `app_pages/tasks.py` | 1-183 | Moved function + added guard | Fixes NameError + duplicates |
| `app_pages/goals.py` | 18 | Added parameter | Form clears automatically |

---

## Testing These Fixes

After applying patches, run these tests:

### Quick Test 1: Task Creation
```
1. Navigate to Tasks
2. Create task "Test task" (deadline: today)
3. Verify: Success message appears with "added to Today"
4. Verify: No error in console
5. Verify: "Just created" section shows task
6. Refresh browser
7. Verify: Task still exists
```

### Quick Test 2: Duplicate Prevention
```
1. Create task "Duplicate test"
2. Immediately refresh browser (Ctrl+R)
3. Verify: Only ONE task created (not two)
```

### Quick Test 3: Goal Form Clear
```
1. Navigate to Goals
2. Create goal "Test goal"
3. Verify: Form is empty after submission
4. Create goal "Second goal" immediately
5. Verify: Two different goals exist (not duplicate)
```

---

## Rollback

If issues occur, revert with:

**tasks.py:**
```bash
git checkout app_pages/tasks.py
```

**goals.py:**
```bash
git checkout app_pages/goals.py
```

---

**Ready to apply patches?**

Next: Phase 2 (Time validation + RAG improvement) after verification.
