"""Phase 6: Habits tracking page."""

from datetime import date, timedelta
import streamlit as st

from src.app_context import get_services


def get_habits_service():
    """Get habits service from context."""
    try:
        from src.habit_service import HabitService
        return HabitService("focuspath.db")
    except:
        return None


st.title("🎯 Habits")
st.caption("Build momentum with consistent daily practices.")

habits_service = get_habits_service()

if not habits_service:
    st.error("Habits service unavailable", icon=":material/error:")
    st.stop()

# Create new habit
st.subheader("➕ New Habit", divider="green")

with st.form("create_habit", border=True, clear_on_submit=True):
    col1, col2 = st.columns([2, 1])

    with col1:
        title = st.text_input(
            "Habit name",
            max_chars=100,
            placeholder="E.g., Morning meditation, Read, Exercise"
        )
        description = st.text_area(
            "Why this matters (optional)",
            max_chars=500,
            placeholder="Connect this habit to your goals"
        )

    with col2:
        frequency = st.selectbox(
            "Frequency",
            ["Daily", "Weekly", "Every other day"]
        )
        preferred_time = st.time_input("Preferred time", value="09:00")

    submitted = st.form_submit_button(
        "Add Habit",
        type="primary",
        use_container_width=True,
        icon=":material/add_circle:"
    )

if submitted and title.strip():
    new_habit = habits_service.create_habit(
        title=title,
        description=description,
        frequency=frequency.lower(),
        preferred_time=str(preferred_time)
    )
    st.success(f"✅ Habit '{new_habit['title']}' created!", icon=":material/check_circle:")
    st.rerun()

# Today's habits
st.subheader("📋 Today's Habits", divider="green")

habits = habits_service.list_habits()
today = date.today()

if not habits:
    st.info("No habits yet. Create your first habit above!", icon=":material/lightbulb:")
else:
    for habit in habits:
        habit_id = habit['id']
        streak = habits_service.get_streak(habit_id)

        with st.container(border=True):
            col1, col2, col3 = st.columns([2, 1, 1])

            with col1:
                st.markdown(f"### {habit['title']}")
                st.caption(f"⏰ {habit['preferred_time']}")

                if habit['description']:
                    st.markdown(f"*{habit['description']}*")

            with col2:
                st.metric("Current Streak", f"{streak.current} days")

            with col3:
                st.metric("Best Streak", f"{streak.longest} days")

            # Quick complete button
            col1, col2, col3 = st.columns(3)

            with col1:
                if st.button("✅ Complete", key=f"complete_{habit_id}", use_container_width=True):
                    habits_service.mark_completed(habit_id)
                    st.toast(f"✅ {habit['title']} completed!", icon=":material/check_circle:")
                    st.rerun()

            with col2:
                if st.button("Skip", key=f"skip_{habit_id}", use_container_width=True):
                    st.toast("Skipped. Keep the next one!", icon=":material/skip_next:")

            with col3:
                if st.button("Delete", key=f"del_{habit_id}", use_container_width=True):
                    habits_service.delete_habit(habit_id)
                    st.toast("Habit archived", icon=":material/delete:")
                    st.rerun()

# Statistics
st.divider()
st.subheader("📊 Weekly Summary", divider="green")

if habits:
    col1, col2, col3, col4 = st.columns(4)

    total_habits = len(habits)
    avg_completion = sum(habits_service.get_streak(h['id']).completion_rate for h in habits) / max(total_habits, 1)

    with col1:
        st.metric("Active Habits", total_habits)
    with col2:
        st.metric("Avg Completion", f"{avg_completion:.0f}%")
    with col3:
        current_streaks = sum(1 for h in habits if habits_service.get_streak(h['id']).current > 0)
        st.metric("On Streak", current_streaks)
    with col4:
        longest = max((habits_service.get_streak(h['id']).longest for h in habits), default=0)
        st.metric("Best Record", f"{longest} days")
