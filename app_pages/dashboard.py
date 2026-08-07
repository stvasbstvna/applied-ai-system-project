"""FocusPath dashboard."""

from datetime import date, timedelta

import streamlit as st

from src.app_context import get_focus_service, get_services
from src.focus_service import calculate_insights
from src.models import TaskStatus
from src.priority_engine import rank_tasks


tasks, goals = get_services()
focus = get_focus_service()
all_tasks = tasks.list_tasks()
incomplete = [task for task in all_tasks if task.status is not TaskStatus.COMPLETED]
ranked = rank_tasks(incomplete)
active_goals = goals.list_goals(include_completed=False)
today = date.today()
insights = calculate_insights(all_tasks, focus.list_sessions())

st.title("Your next clear step")
st.caption("A calm overview of what deserves attention today.")

completed_count = sum(task.status is TaskStatus.COMPLETED for task in all_tasks)
overdue = [task for task in incomplete if task.deadline and task.deadline < today]
due_today = [task for task in incomplete if task.deadline == today]
upcoming = [
    task for task in incomplete
    if task.deadline and today < task.deadline <= today + timedelta(days=7)
]

# Status metrics
with st.container(horizontal=True):
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Due today", len(due_today), border=True)
    with col2:
        st.metric("Overdue", len(overdue), border=True)
    with col3:
        st.metric("Completed", completed_count, border=True)
    with col4:
        st.metric("Focus minutes", insights.focus_minutes, border=True)

left, right = st.columns([1.5, 1], gap="large")

with left:
    # Top priority card (most prominent)
    with st.container(border=True):
        st.markdown("#### 🎯 Top Priority")
        if ranked:
            top = ranked[0]
            st.markdown(f"### {top.task.title}")
            deadline = top.task.deadline.strftime("%b %d") if top.task.deadline else "No deadline"
            days_left = (top.task.deadline - today).days if top.task.deadline else None

            # Show deadline with urgency indicator
            deadline_info = deadline
            if days_left is not None:
                if days_left < 0:
                    deadline_info += f" · ⚠️ Overdue by {abs(days_left)} day(s)"
                elif days_left == 0:
                    deadline_info += " · 🔥 Due TODAY"
                elif days_left <= 2:
                    deadline_info += f" · ⏰ {days_left} day(s) left"

            st.caption(f"{top.task.estimated_minutes} minutes · {deadline_info}")
            st.write("**Why this is first:** " + " · ".join(top.reasons[:2]))

            col1, col2 = st.columns(2)
            with col1:
                if st.button("▶ Start focus", type="primary", key="start_focus_top", use_container_width=True, icon=":material/play_arrow:"):
                    st.switch_page("app_pages/focus.py")
            with col2:
                if st.button("→ Go to Tasks", key="go_tasks", use_container_width=True, icon=":material/checklist:"):
                    st.switch_page("app_pages/tasks.py")
        else:
            st.write("No active tasks yet. Let's add one to get started.")
            if st.button("➕ Add your first task", type="primary", key="add_first", use_container_width=True, icon=":material/add:"):
                st.switch_page("app_pages/tasks.py")

    # Today's section
    with st.container(border=True):
        st.markdown("#### 📅 Today")
        if due_today or overdue:
            today_tasks = overdue + rank_tasks(due_today)
            for task_result in today_tasks:
                task = task_result.task
                cols = st.columns([0.5, 3.5, 1, 1])
                with cols[0]:
                    if st.checkbox("", value=False, key=f"today_check_{task.id}", label_visibility="collapsed"):
                        tasks.complete_task(task.id)
                        st.toast(f"✓ {task.title} completed!", icon=":material/check_circle:")
                        st.rerun()
                with cols[1]:
                    st.caption(f"**{task.title}** · {task.estimated_minutes} min")
                with cols[2]:
                    if st.button("Focus", key=f"focus_today_{task.id}", icon=":material/play_arrow:", help="Start a focus session"):
                        st.switch_page("app_pages/focus.py")
                with cols[3]:
                    if st.button("Edit", key=f"edit_today_{task.id}", icon=":material/edit:", help="Edit this task"):
                        st.switch_page("app_pages/tasks.py")
        else:
            st.caption("✨ Nothing due today! You're clear.")

with right:
    # AI recommendation
    with st.container(border=True):
        st.markdown("#### 💡 Recommendation")
        if ranked:
            top = ranked[0]
            st.write(
                f"Focus on **{top.task.title}** next. The score reflects your deadline, "
                "importance level, goal alignment, and effort estimate."
            )
        else:
            st.caption("Add tasks to get a personalized recommendation.")
        st.caption("✓ Deterministic scoring (no API calls)")

    # Active goal progress
    with st.container(border=True):
        st.markdown("#### 🎯 Active Goal")
        if active_goals:
            goal = active_goals[0]
            st.markdown(f"**{goal.title}**")
            if goal.target_date:
                days_to_target = (goal.target_date - today).days
                if days_to_target > 0:
                    st.caption(f"Target: {goal.target_date.strftime('%b %d')} ({days_to_target} days)")
                else:
                    st.caption(f"Target: {goal.target_date.strftime('%b %d')} (overdue)")

            connected = [task for task in all_tasks if task.goal_id == goal.id]
            if connected:
                completed = sum(t.status is TaskStatus.COMPLETED for t in connected)
                st.progress(
                    completed / len(connected),
                    text=f"{completed}/{len(connected)} tasks done",
                )
            else:
                st.caption("No tasks connected yet.")
                if st.button("Add task for this goal", key="add_goal_task", use_container_width=True):
                    st.switch_page("app_pages/tasks.py")
        else:
            st.caption("Create a goal to see progress here.")
            if st.button("Create a goal", key="create_goal", use_container_width=True):
                st.switch_page("app_pages/goals.py")
