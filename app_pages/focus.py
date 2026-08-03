"""Focus timer and reflection workflow."""

import time as clock

import streamlit as st
from pydantic import ValidationError

from src.app_context import get_focus_service, get_services
from src.models import FocusSessionCreate


tasks, _ = get_services()
focus = get_focus_service()
available_tasks = tasks.list_tasks(include_completed=False)
task_options = {"General focus": None, **{task.title: task for task in available_tasks}}

st.title("Focus")
st.caption("Choose one task, protect the time, then record what actually happened.")

for key, value in {
    "focus_active": False,
    "focus_paused": False,
    "focus_remaining": 0,
    "focus_planned_seconds": 0,
    "focus_last_tick": None,
}.items():
    st.session_state.setdefault(key, value)

if not st.session_state.focus_active and "focus_reflection" not in st.session_state:
    with st.form("start_focus", border=True):
        selected_label = st.selectbox("Task", list(task_options))
        duration_mode = st.segmented_control("Session", ["Pomodoro · 25 min", "Deep focus · 50 min", "Custom"], default="Pomodoro · 25 min")
        custom_duration = st.slider("Custom minutes", 5, 120, 30, 5, disabled=duration_mode != "Custom")
        break_minutes = st.slider("Scheduled break", 5, 30, 5, 5)
        start = st.form_submit_button("Start focus session", type="primary", icon=":material/play_arrow:")
    if start:
        duration = 25 if duration_mode == "Pomodoro · 25 min" else 50 if duration_mode == "Deep focus · 50 min" else custom_duration
        selected_task = task_options[selected_label]
        st.session_state.focus_task_id = selected_task.id if selected_task else None
        st.session_state.focus_task_title = selected_task.title if selected_task else "General focus"
        st.session_state.focus_break_minutes = break_minutes
        st.session_state.focus_remaining = duration * 60
        st.session_state.focus_planned_seconds = duration * 60
        st.session_state.focus_last_tick = clock.time()
        st.session_state.focus_paused = False
        st.session_state.focus_active = True
        st.rerun()


@st.fragment(run_every=1)
def focus_timer():
    if not st.session_state.focus_active:
        return
    now = clock.time()
    if not st.session_state.focus_paused and st.session_state.focus_last_tick is not None:
        elapsed = max(0, int(now - st.session_state.focus_last_tick))
        st.session_state.focus_remaining = max(0, st.session_state.focus_remaining - elapsed)
    st.session_state.focus_last_tick = now
    remaining = st.session_state.focus_remaining
    minutes, seconds = divmod(remaining, 60)
    with st.container(border=True, horizontal_alignment="center"):
        st.caption(st.session_state.focus_task_title)
        st.title(f"{minutes:02d}:{seconds:02d}")
        state = "Paused" if st.session_state.focus_paused else "In progress"
        st.badge(state, color="orange" if st.session_state.focus_paused else "green")
        st.caption(f"A {st.session_state.focus_break_minutes}-minute break is scheduled afterward.")
        with st.container(horizontal=True, horizontal_alignment="center"):
            if not st.session_state.focus_paused:
                if st.button("Pause", icon=":material/pause:", key="focus_pause"):
                    st.session_state.focus_paused = True
            else:
                if st.button("Resume", icon=":material/play_arrow:", key="focus_resume"):
                    st.session_state.focus_paused = False
                    st.session_state.focus_last_tick = clock.time()
            complete = st.button("Complete session", type="primary", icon=":material/check:", key="focus_complete")
        if remaining == 0 or complete:
            elapsed_minutes = max(1, round((st.session_state.focus_planned_seconds - remaining) / 60))
            st.session_state.focus_reflection = {
                "task_id": st.session_state.focus_task_id,
                "task_title": st.session_state.focus_task_title,
                "duration_minutes": elapsed_minutes,
            }
            st.session_state.focus_active = False
            st.rerun()


focus_timer()

if "focus_reflection" in st.session_state:
    reflection = st.session_state.focus_reflection
    st.subheader("Session reflection")
    st.caption(f"{reflection['task_title']} · {reflection['duration_minutes']} minute(s)")
    with st.form("focus_reflection_form", border=True):
        rating = st.slider("How focused were you?", 1, 5, 3)
        distraction = st.text_area("What distracted you?", max_chars=1000, placeholder="Optional note")
        mark_task_complete = st.checkbox("Also mark the selected task complete", disabled=not reflection["task_id"])
        save = st.form_submit_button("Save reflection", type="primary", icon=":material/save:")
    if save:
        try:
            focus.record_session(FocusSessionCreate(
                task_id=reflection["task_id"], task_title=reflection["task_title"],
                duration_minutes=reflection["duration_minutes"], focus_rating=rating,
                distraction_note=distraction,
            ))
            if mark_task_complete and reflection["task_id"]:
                tasks.complete_task(reflection["task_id"])
            del st.session_state.focus_reflection
            st.toast("Focus session saved", icon=":material/check_circle:")
            st.rerun()
        except (ValidationError, KeyError) as error:
            st.error(str(error), icon=":material/error:")
