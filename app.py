"""FocusPath Streamlit entry point."""

import streamlit as st

st.set_page_config(
    page_title="FocusPath",
    page_icon=":material/checklist:",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Initialize theme preference
if "theme" not in st.session_state:
    st.session_state.theme = "system"

pages = [
    st.Page("app_pages/dashboard.py", title="Dashboard", icon=":material/dashboard:", default=True),
    st.Page("app_pages/tasks.py", title="Tasks", icon=":material/checklist:"),
    st.Page("app_pages/goals.py", title="Goals", icon=":material/flag:"),
    st.Page("app_pages/focus.py", title="Focus", icon=":material/timer:"),
    st.Page("app_pages/ai_planner.py", title="AI Planner", icon=":material/calendar_month:"),
    st.Page("app_pages/calendar.py", title="Calendar", icon=":material/event_note:"),
    st.Page("app_pages/habits.py", title="Habits", icon=":material/favorite:"),
    st.Page("app_pages/insights.py", title="Insights", icon=":material/insights:"),
    st.Page("app_pages/resources.py", title="Resources", icon=":material/menu_book:"),
    st.Page("app_pages/settings.py", title="Settings", icon=":material/settings:"),
]

page = st.navigation(pages, position="sidebar")

with st.sidebar:
    st.divider()
    st.caption("FocusPath · Local-first productivity planning")

    # Theme selector (Phase 8)
    st.divider()
    st.subheader("⚙️ Preferences", divider="blue")
    theme = st.selectbox(
        "Theme",
        ["System", "Light", "Dark"],
        index=["System", "Light", "Dark"].index(st.session_state.theme.title()) if st.session_state.theme != "system" else 0,
        help="Visual appearance preference",
        label_visibility="collapsed",
        key="theme_selector"
    )
    st.session_state.theme = theme.lower()

page.run()
