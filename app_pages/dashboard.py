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
due_today = [task for task in incomplete if task.deadline == today]
upcoming = [
    task for task in incomplete
    if task.deadline and today < task.deadline <= today + timedelta(days=7)
]

with st.container(horizontal=True):
    st.metric("Due today", len(due_today), border=True)
    st.metric("Completed", completed_count, border=True)
    st.metric("Upcoming", len(upcoming), border=True)
    st.metric("Focus minutes", insights.focus_minutes, border=True)

left, right = st.columns([1.4, 1], gap="large")
with left:
    with st.container(border=True):
        st.subheader("Top priority")
        if ranked:
            top = ranked[0]
            st.markdown(f"### {top.task.title}")
            deadline = top.task.deadline.strftime("%b %d") if top.task.deadline else "No deadline"
            st.caption(f"{top.task.estimated_minutes} minutes · {deadline} · Score {top.score:.0f}")
            st.write(" · ".join(top.reasons))
            if st.button("Start focus session", type="primary", icon=":material/play_arrow:"):
                st.switch_page("app_pages/focus.py")
        else:
            st.write("No active tasks yet. Add one to get a recommendation.")
            if st.button("Add your first task", type="primary", icon=":material/add:"):
                st.switch_page("app_pages/tasks.py")

    with st.container(border=True):
        st.subheader("Today")
        if due_today:
            for task in rank_tasks(due_today):
                st.checkbox(
                    f"{task.task.title} · {task.task.estimated_minutes} min",
                    value=False,
                    disabled=True,
                    key=f"today_{task.task.id}",
                )
        else:
            st.caption("Nothing is due today.")

with right:
    with st.container(border=True):
        st.subheader("AI recommendation")
        if ranked:
            st.write(
                f"Start with **{ranked[0].task.title}**. Its score is based on your saved "
                "deadline, importance, goal connection, and estimated effort."
            )
        else:
            st.caption("A grounded recommendation will appear after you add tasks.")
        st.caption("Deterministic fallback active · no model call required")

    with st.container(border=True):
        st.subheader("Active goal")
        if active_goals:
            goal = active_goals[0]
            st.markdown(f"**{goal.title}**")
            if goal.target_date:
                st.caption(f"Target {goal.target_date.strftime('%b %d, %Y')}")
            connected = [task for task in all_tasks if task.goal_id == goal.id]
            st.progress(
                0 if not connected else sum(t.status is TaskStatus.COMPLETED for t in connected) / len(connected),
                text=f"{sum(t.status is TaskStatus.COMPLETED for t in connected)} of {len(connected)} connected tasks completed",
            )
        else:
            st.caption("No active goal yet.")
