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
        st.subheader("⏱️ Start Focus Session", divider="blue")

        selected_label = st.selectbox(
            "Task to focus on",
            list(task_options),
            help="Which task will you work on?"
        )

        st.markdown("**Session duration**")
        duration_mode = st.segmented_control(
            "Choose a duration",
            ["Pomodoro · 25 min", "Deep focus · 50 min", "Custom"],
            default="Pomodoro · 25 min",
            key="duration_mode_select"
        )

        # Always render the slider, but show/hide based on selection
        custom_duration = st.slider(
            "Custom minutes",
            min_value=5,
            max_value=120,
            value=30,
            step=5,
            disabled=(duration_mode != "Custom"),
            key="custom_duration_slider"
        )

        st.markdown("**Settings**")
        col1, col2 = st.columns(2)

        with col1:
            break_minutes = st.slider(
                "Break after (minutes)",
                min_value=5,
                max_value=30,
                value=5,
                step=5,
                help="Time for a break after the focus session"
            )

        with col2:
            audio_choice = st.selectbox(
                "Background sound",
                ["None", "Rain", "Café", "White noise", "Forest", "Ocean waves"],
                help="Ambient sounds to maintain focus"
            )

        start = st.form_submit_button(
            "▶️ Start Focus Session",
            type="primary",
            use_container_width=True
        )
    if start:
        if duration_mode == "Pomodoro · 25 min":
            duration = 25
        elif duration_mode == "Deep focus · 50 min":
            duration = 50
        else:
            duration = custom_duration if custom_duration else 30
        selected_task = task_options[selected_label]
        st.session_state.focus_task_id = selected_task.id if selected_task else None
        st.session_state.focus_task_title = selected_task.title if selected_task else "General focus"
        st.session_state.focus_break_minutes = break_minutes
        st.session_state.focus_remaining = duration * 60
        st.session_state.focus_planned_seconds = duration * 60
        st.session_state.focus_last_tick = clock.time()
        st.session_state.focus_paused = False
        st.session_state.focus_audio = audio_choice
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

    # Phase 7: Enhanced timer display
    with st.container(border=True):
        col1, col2, col3 = st.columns([1, 2, 1], gap="large")

        with col2:
            st.caption(f"📝 {st.session_state.focus_task_title}")
            # Large timer display
            st.markdown(f"<h1 style='text-align: center; font-size: 72px;'>{minutes:02d}:{seconds:02d}</h1>", unsafe_allow_html=True)

            # Progress bar
            progress = max(0, (st.session_state.focus_planned_seconds - remaining) / st.session_state.focus_planned_seconds)
            st.progress(progress)

            state = "⏸️ Paused" if st.session_state.focus_paused else "▶️ In progress"
            st.caption(state)

            # Audio indicator
            if st.session_state.get("focus_audio") and st.session_state.focus_audio != "None":
                st.caption(f"🎵 {st.session_state.focus_audio} playing")

    # Control buttons
    col1, col2, col3 = st.columns(3, gap="small")

    with col1:
        if not st.session_state.focus_paused:
            if st.button("⏸️ Pause", key="focus_pause", use_container_width=True):
                st.session_state.focus_paused = True
        else:
            if st.button("▶️ Resume", key="focus_resume", use_container_width=True):
                st.session_state.focus_paused = False
                st.session_state.focus_last_tick = clock.time()

    with col2:
        complete = st.button(
            "✅ Complete",
            type="primary",
            key="focus_complete",
            use_container_width=True,
            icon=":material/check_circle:"
        )

    with col3:
        if st.button("❌ Stop", key="focus_stop", use_container_width=True):
            st.session_state.focus_active = False
            st.rerun()

    # Handle completion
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
