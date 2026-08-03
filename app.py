"""FocusPath Streamlit entry point."""

import streamlit as st

st.set_page_config(
    page_title="FocusPath",
    page_icon=":material/checklist:",
    layout="wide",
    initial_sidebar_state="expanded",
)

pages = [
    st.Page("app_pages/dashboard.py", title="Dashboard", icon=":material/dashboard:", default=True),
    st.Page("app_pages/tasks.py", title="Tasks", icon=":material/checklist:"),
    st.Page("app_pages/goals.py", title="Goals", icon=":material/flag:"),
    st.Page("app_pages/focus.py", title="Focus", icon=":material/timer:"),
    st.Page("app_pages/ai_planner.py", title="AI planner", icon=":material/calendar_month:"),
    st.Page("app_pages/insights.py", title="Insights", icon=":material/insights:"),
    st.Page("app_pages/resources.py", title="Resources", icon=":material/menu_book:"),
    st.Page("app_pages/settings.py", title="Settings", icon=":material/settings:"),
]

page = st.navigation(pages, position="sidebar")

with st.sidebar:
    st.caption("FocusPath MVP · Local-first productivity planning")

page.run()
