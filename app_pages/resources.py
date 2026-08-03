"""RAG productivity assistant and persistent notes."""

import os

import streamlit as st
from pydantic import ValidationError

from src.app_context import get_note_service, get_services
from src.models import NoteCreate
from src.rag_pipeline import RagPipeline


tasks, _ = get_services()
notes = get_note_service()
pipeline = RagPipeline(tasks.storage)

st.title("Resources and assistant")
st.caption("Ask questions grounded in your tasks, goals, notes, focus history, and the curated productivity guide.")

assistant_tab, notes_tab = st.tabs(["Assistant", "Notes"])

with assistant_tab:
    if not os.getenv("OPENAI_API_KEY", "").strip():
        st.caption("Offline grounded mode is active. Add an API key for synthesized model responses.")
    st.session_state.setdefault("rag_messages", [])
    suggestions = {
        "Deadlines this week": "What deadlines do I have this week?",
        "What to prioritize": "What should I prioritize before Friday?",
        "Focus support": "How should I study if I lose focus after 20 minutes?",
    }
    pending_prompt = None
    if not st.session_state.rag_messages:
        selection = st.pills("Try asking", list(suggestions), label_visibility="collapsed")
        if selection:
            pending_prompt = suggestions[selection]

    for message in st.session_state.rag_messages:
        with st.chat_message(message["role"]):
            st.write(message["content"])
            if message.get("sources"):
                with st.expander("Sources used", icon=":material/source:"):
                    for source in message["sources"]:
                        st.markdown(f"**{source['title']}** · {source['source_type']} · relevance {source['relevance']:.2f}")
                        st.caption(source["content"])

    prompt = st.chat_input("Ask about your work or focus habits", submit_mode="disable")
    prompt = pending_prompt or prompt
    if prompt:
        st.session_state.rag_messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.write(prompt)
        with st.chat_message("assistant"):
            answer, sources = pipeline.answer(prompt)
            if answer.insufficient_context:
                st.info(answer.answer, icon=":material/info:")
            else:
                st.write(answer.answer)
            st.caption(answer.mode)
            source_data = [source.model_dump() for source in sources if source.id in answer.source_ids]
            if source_data:
                with st.expander("Sources used", icon=":material/source:"):
                    for source in source_data:
                        st.markdown(f"**{source['title']}** · {source['source_type']} · relevance {source['relevance']:.2f}")
                        st.caption(source["content"])
        st.session_state.rag_messages.append({"role": "assistant", "content": answer.answer, "sources": source_data})

with notes_tab:
    with st.form("add_note", border=True):
        st.subheader("Add a note")
        note_title = st.text_input("Title", max_chars=160, placeholder="Study reflection")
        note_content = st.text_area("Note", max_chars=5000, placeholder="I lose focus when notifications are visible…")
        save_note = st.form_submit_button("Save note", type="primary", icon=":material/save:")
    if save_note:
        try:
            notes.create_note(NoteCreate(title=note_title, content=note_content))
            st.toast("Note saved", icon=":material/check_circle:")
            st.rerun()
        except ValidationError as error:
            st.error(error.errors()[0]["msg"], icon=":material/error:")

    for note in notes.list_notes():
        with st.container(border=True):
            st.markdown(f"**{note.title}**")
            st.write(note.content)
            confirm = st.checkbox("Confirm deletion", key=f"confirm_note_{note.id}")
            if st.button("Delete note", key=f"delete_note_{note.id}", disabled=not confirm, icon=":material/delete:"):
                notes.delete_note(note.id)
                st.rerun()
