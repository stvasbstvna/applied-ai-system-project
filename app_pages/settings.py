"""Read-only configuration and privacy overview."""

import os
from pathlib import Path

import streamlit as st


st.title("Settings")
st.caption("Review local configuration without exposing secret values.")

with st.container(border=True):
    st.subheader("AI configuration")
    configured = bool(os.getenv("OPENAI_API_KEY", "").strip())
    if configured:
        st.badge("API key configured", icon=":material/check:", color="green")
    else:
        st.badge("Offline fallback mode", icon=":material/offline_bolt:", color="orange")
    st.write(f"Model: `{os.getenv('OPENAI_MODEL', 'gpt-5.6-terra')}`")
    st.caption("FocusPath never displays or logs the API key.")

with st.container(border=True):
    st.subheader("Local data")
    database_path = Path(os.getenv("FOCUSPATH_DATABASE_PATH", "data/focuspath.db"))
    st.write(f"Database: `{database_path}`")
    st.write("Tasks, goals, notes, and focus sessions are stored locally in SQLite.")
    st.caption("Important records are changed only through explicit UI actions and confirmation controls.")

with st.container(border=True):
    st.subheader("Appearance")
    st.write("Light and dark themes are available from Streamlit’s application menu.")
    st.caption("The interface uses a neutral palette with one calm teal accent.")
