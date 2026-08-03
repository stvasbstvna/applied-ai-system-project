"""Persistent task management page."""

from datetime import date

import streamlit as st
from pydantic import ValidationError

from src.app_context import get_services
from src.models import Difficulty, Importance, TaskCreate, TaskStatus, TaskUpdate
from src.priority_engine import rank_tasks


tasks, goals = get_services()
goal_records = goals.list_goals(include_completed=False)
goal_options = {"No goal": None, **{goal.title: goal.id for goal in goal_records}}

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
        tasks.create_task(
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
        st.toast("Task saved", icon=":material/check_circle:")
        st.rerun()
    except ValidationError as error:
        st.error(error.errors()[0]["msg"], icon=":material/error:")

show_completed = st.toggle("Show completed tasks", value=False)
records = tasks.list_tasks(include_completed=show_completed)
ranked = rank_tasks(records)
rank_by_id = {result.task.id: result for result in ranked}

st.subheader("Prioritized tasks")
if not records:
    st.caption("No tasks in this view.")

for task in records:
    result = rank_by_id.get(task.id)
    score_label = f" · Score {result.score:.0f}" if result else ""
    status_label = "Completed" if task.status is TaskStatus.COMPLETED else task.importance.value.capitalize()
    with st.expander(
        f"{task.title} · {status_label}{score_label}",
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
