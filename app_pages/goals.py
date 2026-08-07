"""Goal creation and management page."""

from datetime import date

import streamlit as st
from pydantic import ValidationError

from src.app_context import get_services
from src.ai_service import GoalBreakdown, generate_goal_breakdown
from src.models import GoalCreate, Importance, TaskCreate


tasks, goals = get_services()

st.title("Goals")
st.caption("Connect daily work to a larger outcome. AI breakdown arrives after the core workflow is verified.")

with st.form("create_goal", border=True, clear_on_submit=True):
    st.subheader("Add a goal")
    title = st.text_input("Goal", max_chars=160, placeholder="Complete my applied AI certificate")
    description = st.text_area("Why this matters", max_chars=2000)
    has_target = st.checkbox("Add a target date", value=True)
    target_date = st.date_input("Target date", value=date.today(), disabled=not has_target)
    submitted = st.form_submit_button("Create goal", type="primary", icon=":material/add:")

if submitted:
    try:
        goals.create_goal(
            GoalCreate(
                title=title,
                description=description,
                target_date=target_date if has_target else None,
            )
        )
        st.toast("Goal created", icon=":material/check_circle:")
        st.rerun()
    except ValidationError as error:
        st.error(error.errors()[0]["msg"], icon=":material/error:")

records = goals.list_goals()
st.subheader("Your goals")
if not records:
    st.caption("No goals yet.")

all_tasks = tasks.list_tasks()
for goal in records:
    connected = [task for task in all_tasks if task.goal_id == goal.id]
    with st.container(border=True):
        st.markdown(f"### {goal.title}")
        if goal.description:
            st.write(goal.description)
        target = goal.target_date.strftime("%b %d, %Y") if goal.target_date else "No target date"
        st.caption(f"{target} · {len(connected)} connected task(s)")
        if goal.completed:
            st.badge("Completed", icon=":material/check:", color="green")
        else:
            if st.button("Mark complete", key=f"complete_goal_{goal.id}", icon=":material/check:"):
                goals.complete_goal(goal.id)
                st.rerun()
        confirm = st.checkbox("Confirm goal deletion", key=f"confirm_goal_{goal.id}")
        if st.button(
            "Delete goal", key=f"delete_goal_{goal.id}", icon=":material/delete:", disabled=not confirm
        ):
            goals.delete_goal(goal.id)
            st.toast("Goal deleted; connected tasks were kept and unlinked")
            st.rerun()

st.subheader("Break down a goal")
active_goals = [goal for goal in records if not goal.completed]
if not active_goals:
    st.caption("Create an active goal before generating steps.")
else:
    goal_by_title = {goal.title: goal for goal in active_goals}
    selected_title = st.selectbox("Goal to break down", list(goal_by_title))
    selected_goal = goal_by_title[selected_title]
    if st.button("Generate milestones", type="primary", icon=":material/auto_awesome:"):
        breakdown = generate_goal_breakdown(selected_goal)
        st.session_state.goal_breakdown = breakdown.model_dump(mode="json")
        st.session_state.goal_breakdown_goal_id = selected_goal.id

    if st.session_state.get("goal_breakdown_goal_id") == selected_goal.id:
        breakdown = GoalBreakdown.model_validate(st.session_state.goal_breakdown)
        st.caption(f"Source: {breakdown.source}. Review every step before saving.")
        selected_steps = []
        for milestone_index, milestone in enumerate(breakdown.milestones):
            with st.container(border=True):
                st.markdown(f"### {milestone.title}")
                for step_index, step in enumerate(milestone.steps):
                    key = f"save_step_{selected_goal.id}_{milestone_index}_{step_index}"
                    if st.checkbox(
                        f"{step.title} · {step.estimated_minutes} min",
                        key=key,
                    ):
                        selected_steps.append(step)
                    deadline = step.suggested_deadline.strftime("%b %d, %Y") if step.suggested_deadline else "No suggested deadline"
                    st.caption(f"{deadline} · Done when: {step.completion_criteria}")
                if milestone.possible_blockers:
                    st.caption("Possible blockers: " + "; ".join(milestone.possible_blockers))

        confirm_save = st.checkbox("I reviewed these steps and want to save the selected items as tasks")
        if st.button(
            "Save selected tasks", icon=":material/save:",
            disabled=not confirm_save or not selected_steps,
        ):
            for step in selected_steps:
                tasks.create_task(TaskCreate(
                    title=step.title,
                    deadline=step.suggested_deadline,
                    estimated_minutes=step.estimated_minutes,
                    importance=Importance.MEDIUM,
                    category="Goal",
                    goal_id=selected_goal.id,
                    description=f"Completion criteria: {step.completion_criteria}",
                ))
            st.session_state.pop("goal_breakdown", None)
            st.session_state.pop("goal_breakdown_goal_id", None)
            st.toast(f"Saved {len(selected_steps)} task(s)", icon=":material/check_circle:")
            st.rerun()
