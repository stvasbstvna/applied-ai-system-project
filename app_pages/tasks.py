"""
PHASE 2: Improved Task & Goal UX Page

This is the enhanced tasks.py with better visibility, success messages,
and improved layout. This should replace app_pages/tasks.py
"""

from datetime import date, timedelta
import time as time_module

import streamlit as st
from pydantic import ValidationError

from src.app_context import get_services
from src.models import Difficulty, Importance, TaskCreate, TaskStatus, TaskUpdate
from src.priority_engine import rank_tasks


# ============= HELPER FUNCTIONS =============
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


def _get_priority_color(importance):
    """Get color for priority display."""
    if importance == Importance.HIGH:
        return "🔴"
    elif importance == Importance.MEDIUM:
        return "🟡"
    else:
        return "🟢"


def _get_days_until(deadline):
    """Get human-readable days until deadline."""
    if not deadline:
        return None
    today = date.today()
    days = (deadline - today).days
    if days < 0:
        return f"Overdue by {abs(days)} day(s)"
    elif days == 0:
        return "Due TODAY"
    elif days == 1:
        return "Due tomorrow"
    else:
        return f"Due in {days} days"


# ============= PAGE SETUP =============
tasks, goals = get_services()
goal_records = goals.list_goals(include_completed=False)
goal_options = {"No goal": None, **{goal.title: goal.id for goal in goal_records}}

# Initialize session state
if "newly_created_task_id" not in st.session_state:
    st.session_state.newly_created_task_id = None
if "last_task_submission_id" not in st.session_state:
    st.session_state.last_task_submission_id = None

# ============= PAGE TITLE =============
st.title("📝 Tasks")
st.caption("Capture work clearly, then let FocusPath rank it using facts you control.")

# ============= TASK CREATION FORM =============
st.subheader("✨ Add a Task", divider="blue")

with st.form("create_task", border=True, clear_on_submit=True):
    col1, col2 = st.columns([2, 1])

    with col1:
        title = st.text_input(
            "Task name",
            max_chars=160,
            placeholder="E.g., Finish project outline, Review meeting notes"
        )
        description = st.text_area(
            "Notes (optional)",
            max_chars=2000,
            placeholder="Details, completion criteria, or resources needed"
        )

    with col2:
        category = st.selectbox(
            "Category",
            ["School", "Work", "Personal", "Health", "General"],
            help="How does this task fit into your life?"
        )
        importance = st.selectbox(
            "Importance",
            list(Importance),
            format_func=lambda item: item.value.capitalize(),
            help="How critical is this task?"
        )

    col3, col4, col5 = st.columns(3, gap="small")

    with col3:
        estimated_minutes = st.number_input(
            "Estimated minutes",
            min_value=5,
            max_value=1440,
            value=30,
            step=5,
            help="How long will this task take?"
        )

    with col4:
        difficulty = st.selectbox(
            "Difficulty",
            list(Difficulty),
            format_func=lambda item: item.value.capitalize(),
            help="How hard is this task?"
        )

    with col5:
        has_deadline = st.checkbox("Add deadline?", value=True, help="Set a target date")
        if has_deadline:
            deadline = st.date_input("Deadline", value=date.today())
        else:
            deadline = None

    selected_goal = st.selectbox(
        "Related goal (optional)",
        list(goal_options),
        help="Link this task to a larger goal"
    )

    submitted = st.form_submit_button(
        "➕ Add Task",
        type="primary",
        use_container_width=True,
        icon=":material/add_circle:"
    )

# ============= TASK CREATION HANDLER =============
if submitted:
    try:
        if not title.strip():
            st.error("Task name cannot be empty", icon=":material/error:")
        else:
            # Idempotency guard
            current_submission_id = f"{title}_{deadline}_{int(time_module.time() * 1000)}"
            is_duplicate = (current_submission_id == st.session_state.last_task_submission_id)

            if not is_duplicate:
                st.session_state.last_task_submission_id = current_submission_id

                new_task = tasks.create_task(
                    TaskCreate(
                        title=title,
                        description=description,
                        category=category,
                        deadline=deadline,
                        estimated_minutes=int(estimated_minutes),
                        importance=importance,
                        difficulty=difficulty,
                        goal_id=goal_options[selected_goal],
                    )
                )
                st.session_state.newly_created_task_id = new_task.id

                # Success message with full details
                placement = _get_task_placement(new_task)
                st.success(
                    f"✅ Task created successfully!\n\n"
                    f"**{new_task.title}** was added to **{placement}**",
                    icon=":material/check_circle:"
                )
            else:
                st.info("Task already created. Check the list below.", icon=":material/info:")

    except ValidationError as error:
        st.error(f"Validation error: {error.errors()[0]['msg']}", icon=":material/error:")
    except Exception as e:
        st.error(f"Error creating task: {str(e)}", icon=":material/error:")

# ============= NEWLY CREATED TASK DISPLAY =============
if st.session_state.newly_created_task_id:
    new_task = tasks.get_task(st.session_state.newly_created_task_id)
    if new_task:
        st.divider()
        with st.container(border=True):
            col1, col2 = st.columns([3, 1])

            with col1:
                st.markdown(f"### ✨ Just Created")
                st.markdown(f"**{new_task.title}**")

                # Task metadata
                metadata_parts = [
                    new_task.category,
                    f"{new_task.estimated_minutes} min",
                ]

                if new_task.deadline:
                    days_text = _get_days_until(new_task.deadline)
                    deadline_text = f"{new_task.deadline.strftime('%b %d, %Y')} ({days_text})"
                    metadata_parts.append(deadline_text)
                else:
                    metadata_parts.append("No deadline")

                metadata_parts.append(f"{_get_priority_color(new_task.importance)} {new_task.importance.value}")

                st.caption(" · ".join(metadata_parts))

                if new_task.description:
                    st.info(new_task.description, icon=":material/description:")

            with col2:
                st.markdown("**Quick Actions**")
                if st.button("▶ Start Focus", key=f"focus_new_{new_task.id}", use_container_width=True):
                    st.switch_page("app_pages/focus.py")

                if st.button("✏️ Edit", key=f"edit_new_{new_task.id}", use_container_width=True):
                    st.session_state.edit_task_id = new_task.id
                    st.rerun()

        st.divider()
        st.session_state.newly_created_task_id = None

# ============= TASK LIST FILTERING =============
st.subheader("📋 Your Tasks", divider="blue")

col1, col2 = st.columns([2, 1])
with col1:
    show_completed = st.checkbox("Show completed tasks", value=False)

with col2:
    sort_option = st.selectbox(
        "Sort by",
        ["Priority", "Deadline", "Created date"],
        key="sort_select"
    )

# ============= LOAD AND SORT TASKS =============
records = tasks.list_tasks(include_completed=show_completed)
ranked = rank_tasks(records)

if not records:
    st.info("No tasks yet. Create your first task above!", icon=":material/lightbulb:")
else:
    # Display tasks by priority
    st.caption(f"Showing {len(records)} task(s)")

    for idx, result in enumerate(ranked, 1):
        task = result.task
        score = result.score

        # Task header with priority
        priority_icon = _get_priority_color(task.importance)
        status_icon = "✅" if task.status == TaskStatus.COMPLETED else "⭕"
        days_text = _get_days_until(task.deadline) if task.deadline else "No deadline"

        header_text = (
            f"{status_icon} **{task.title}** ({priority_icon} {task.importance.value.capitalize()}) "
            f"· {days_text} · Score {score:.0f}"
        )

        with st.expander(header_text, expanded=(idx <= 3)):
            col1, col2, col3 = st.columns([2, 1, 1], gap="small")

            with col1:
                st.caption(
                    f"**Category:** {task.category} | "
                    f"**Duration:** {task.estimated_minutes} min | "
                    f"**Difficulty:** {task.difficulty.value.capitalize()}"
                )

                if task.description:
                    st.markdown(f"**Notes:** {task.description}")

                st.markdown(f"**Why this priority:** {' · '.join(result.reasons)}")

            with col2:
                if task.status != TaskStatus.COMPLETED:
                    if st.button("✅ Complete", key=f"complete_{task.id}", use_container_width=True):
                        tasks.complete_task(task.id)
                        st.toast("Task completed! Great work!", icon=":material/check_circle:")
                        st.rerun()

            with col3:
                if st.button("▶ Focus", key=f"focus_{task.id}", use_container_width=True):
                    st.switch_page("app_pages/focus.py")

            # Edit form
            with st.form(f"edit_{task.id}", border=True):
                st.subheader("Edit Task", divider="orange")

                col1, col2 = st.columns(2)
                with col1:
                    edited_title = st.text_input(
                        "Title",
                        value=task.title,
                        key=f"title_{task.id}"
                    )
                with col2:
                    edited_importance = st.selectbox(
                        "Importance",
                        list(Importance),
                        index=list(Importance).index(task.importance),
                        format_func=lambda item: item.value.capitalize(),
                        key=f"importance_{task.id}"
                    )

                edited_minutes = st.number_input(
                    "Estimated minutes",
                    min_value=5,
                    max_value=1440,
                    value=task.estimated_minutes,
                    step=5,
                    key=f"minutes_{task.id}"
                )

                col1, col2 = st.columns([1, 1])
                with col1:
                    save_edit = st.form_submit_button("💾 Save", use_container_width=True)
                with col2:
                    if st.form_submit_button("🗑️ Delete", type="secondary", use_container_width=True):
                        confirm = st.checkbox("Confirm deletion", key=f"confirm_del_{task.id}")
                        if confirm:
                            tasks.delete_task(task.id)
                            st.toast("Task deleted", icon=":material/delete:")
                            st.rerun()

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
                    st.toast("Task updated!", icon=":material/check_circle:")
                    st.rerun()
                except ValidationError as error:
                    st.error(f"Error: {error.errors()[0]['msg']}")

# ============= STATISTICS =============
st.divider()
col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric("Total Tasks", len(records))
with col2:
    completed = sum(1 for t in records if t.status == TaskStatus.COMPLETED)
    st.metric("Completed", completed)
with col3:
    overdue = sum(1 for t in records if t.deadline and t.deadline < date.today())
    st.metric("Overdue", overdue)
with col4:
    avg_priority = sum(1 for t in records if t.importance == Importance.HIGH) / max(len(records), 1)
    st.metric("High Priority %", f"{avg_priority*100:.0f}%")
