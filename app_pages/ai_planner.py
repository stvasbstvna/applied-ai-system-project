"""Capacity-aware daily planning UI."""

from datetime import time

import streamlit as st
from pydantic import ValidationError

from src.ai_service import generate_plan_advice
from src.app_context import get_services
from src.logger import logger
from src.planner_agent import DailyPlan, EnergyLevel, PlannerRequest, create_daily_plan


tasks, _ = get_services()

st.title("AI daily planner")
st.caption("Build a realistic plan with breaks and buffer time. Nothing is changed or saved automatically.")

with st.form("planner_preferences", border=True):
    first, second = st.columns(2)
    with first:
        start_time = st.time_input("Available from", value=time(9, 0))
        end_time = st.time_input("Available until", value=time(17, 0))
        energy = st.segmented_control(
            "Current energy", list(EnergyLevel), default=EnergyLevel.MEDIUM,
            format_func=lambda item: item.value.capitalize(),
        )
    with second:
        focus_minutes = st.slider("Focus-session length", 15, 120, 25, 5)
        break_minutes = st.slider("Break length", 5, 30, 5, 5)
    generate = st.form_submit_button("Build my plan", type="primary", icon=":material/auto_awesome:")

if generate:
    try:
        request = PlannerRequest(
            start_time=start_time,
            end_time=end_time,
            energy=energy or EnergyLevel.MEDIUM,
            focus_minutes=focus_minutes,
            break_minutes=break_minutes,
        )
        incomplete = tasks.list_tasks(include_completed=False)
        plan = create_daily_plan(incomplete, request)
        selected = [task for task in incomplete if task.id in plan.selected_task_ids]
        advice = generate_plan_advice(selected, plan.overload_warning)
        st.session_state.planner_plan = plan.model_dump(mode="json")
        st.session_state.planner_advice = advice.model_dump()
        logger.info(
            "daily_plan_generated selected=%s postponed=%s available_minutes=%s",
            len(plan.selected_task_ids), len(plan.postponed_task_ids), plan.available_minutes,
        )
    except ValidationError as error:
        st.error(error.errors()[0]["msg"], icon=":material/error:")

if "planner_plan" in st.session_state:
    plan = DailyPlan.model_validate(st.session_state.planner_plan)
    advice = st.session_state.planner_advice
    with st.container(horizontal=True):
        st.metric("Available", f"{plan.available_minutes} min", border=True)
        st.metric("Focus scheduled", f"{plan.scheduled_focus_minutes} min", border=True)
        st.metric("Tasks selected", len(plan.selected_task_ids), border=True)

    if plan.overload_warning:
        st.warning(plan.overload_warning, icon=":material/warning:")

    with st.container(border=True):
        st.subheader("Recommendation")
        st.write(advice["recommendation"])
        st.caption("Validated AI response when configured; deterministic fallback otherwise.")

    st.subheader("Time-blocked schedule")
    for block in plan.blocks:
        icon = {
            "focus": ":material/center_focus_strong:",
            "break": ":material/coffee:",
            "buffer": ":material/hourglass_empty:",
        }.get(block.kind, ":material/schedule:")
        with st.container(border=True):
            st.markdown(f"{icon} **{block.start_time.strftime('%I:%M %p')}–{block.end_time.strftime('%I:%M %p')}** · {block.title}")
