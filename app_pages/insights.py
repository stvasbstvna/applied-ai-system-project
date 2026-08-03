"""Evidence-based productivity insights and lightweight gamification."""

import pandas as pd
import streamlit as st

from src.app_context import get_focus_service, get_services
from src.focus_service import calculate_insights
from src.models import TaskStatus


tasks, goals = get_services()
focus = get_focus_service()
all_tasks = tasks.list_tasks()
sessions = focus.list_sessions()
insights = calculate_insights(all_tasks, sessions)

st.title("Insights")
st.caption("Statistics appear only when there is enough recorded activity to support them.")

with st.container(horizontal=True):
    st.metric("Tasks completed", insights.tasks_completed, border=True)
    st.metric("Focus minutes", insights.focus_minutes, border=True)
    st.metric("Level", insights.level, border=True)
    st.metric("Current streak", f"{insights.streak_days} day(s)", border=True)

left, right = st.columns(2, gap="large")
with left:
    with st.container(border=True):
        st.subheader("Completion")
        if insights.completion_rate is None:
            st.caption("Add tasks to calculate a completion rate.")
        else:
            st.progress(insights.completion_rate, text=f"{insights.completion_rate:.0%} of saved tasks completed")

    with st.container(border=True):
        st.subheader("Focus patterns")
        if insights.average_session_minutes is None:
            st.caption("Complete a focus session to see your average.")
        else:
            st.metric("Average session", f"{insights.average_session_minutes:.0f} min")
        if insights.most_productive_hour is None:
            st.caption("At least three completed sessions are needed to identify a productive time.")
        else:
            label = pd.Timestamp(hour=insights.most_productive_hour, year=2000, month=1, day=1).strftime("%I %p")
            st.metric("Most productive time", label)

with right:
    with st.container(border=True):
        st.subheader("Progress")
        st.progress((insights.xp % 100) / 100, text=f"{insights.xp} XP · {100 - insights.xp % 100} XP to next level")
        st.caption("10 XP per completed task · 15 XP per completed focus session")

    with st.container(border=True):
        st.subheader("Achievements")
        if insights.achievements:
            for achievement in insights.achievements:
                st.badge(achievement, icon=":material/verified:", color="green")
        else:
            st.caption("Your first achievement will appear after completing a task or focus session.")

st.subheader("Goal progress")
goal_records = goals.list_goals()
if not goal_records:
    st.caption("Create a goal and connect tasks to see progress.")
for goal in goal_records:
    connected = [task for task in all_tasks if task.goal_id == goal.id]
    with st.container(border=True):
        st.markdown(f"**{goal.title}**")
        if not connected:
            st.caption("No connected tasks yet; progress cannot be calculated.")
        else:
            completed = sum(task.status is TaskStatus.COMPLETED for task in connected)
            st.progress(completed / len(connected), text=f"{completed} of {len(connected)} connected tasks completed")

if sessions:
    st.subheader("Recent focus sessions")
    frame = pd.DataFrame([{
        "Task": session.task_title,
        "Minutes": session.duration_minutes,
        "Focus rating": session.focus_rating,
        "Recorded": session.created_at,
    } for session in sessions])
    st.dataframe(
        frame,
        hide_index=True,
        column_config={"Recorded": st.column_config.DatetimeColumn(format="MMM DD, YYYY · h:mm a")},
    )
