"""Phase 9: Resources, RAG assistant, and notes."""

import os

import streamlit as st
from pydantic import ValidationError

from src.app_context import get_note_service, get_services
from src.models import NoteCreate
from src.rag_pipeline import RagPipeline
from src.resource_service import ResourceService


tasks, _ = get_services()
notes = get_note_service()
pipeline = RagPipeline(tasks.storage)
resources = ResourceService()

st.title("📚 Resources & Assistant")
st.caption("Curated content and AI-grounded answers to support your productivity journey.")

# Main tabs
resources_tab, assistant_tab, notes_tab = st.tabs(["Resources", "Assistant", "Notes"])

# ============= RESOURCES TAB =============
with resources_tab:
    st.subheader("🔍 Discover Resources", divider="blue")

    # Filters
    col1, col2, col3 = st.columns(3)

    with col1:
        filter_type = st.multiselect(
            "Resource Type",
            options=resources.get_types(),
            default=None
        )

    with col2:
        filter_category = st.multiselect(
            "Category",
            options=resources.get_categories(),
            default=None
        )

    with col3:
        search_query = st.text_input("Search", placeholder="Find resources...")

    # Apply filters
    filtered = resources.get_all_resources()

    if search_query:
        filtered = resources.search(search_query)

    if filter_type:
        filtered = [r for r in filtered if r.get('type') in filter_type]

    if filter_category:
        filtered = [r for r in filtered if r.get('category') in filter_category]

    # Display
    if not filtered:
        st.info("No resources match your search.", icon=":material/search_off:")
    else:
        st.caption(f"Showing {len(filtered)} resource(s)")

        for resource in filtered:
            with st.container(border=True):
                col1, col2 = st.columns([3, 1])

                with col1:
                    st.markdown(f"### {resource.get('title')}")
                    if resource.get('author'):
                        st.caption(f"By {resource.get('author')}")
                    st.markdown(resource.get('description', ''))
                    if resource.get('why_helpful'):
                        st.info(f"💡 {resource.get('why_helpful')}", icon=":material/lightbulb:")

                with col2:
                    st.caption(f"📌 {resource.get('type').title()}")
                    if resource.get('url'):
                        st.link_button("Open", resource['url'], use_container_width=True)

# ============= ASSISTANT TAB =============
with assistant_tab:
    if not os.getenv("OPENAI_API_KEY", "").strip():
        st.caption("Offline mode: Add an API key for synthesized responses.")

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
                with st.expander("Sources", icon=":material/source:"):
                    for source in message["sources"]:
                        st.markdown(f"**{source['title']}** · {source['source_type']}")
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
            st.caption(f"*{answer.mode}*")
            source_data = [source.model_dump() for source in sources if source.id in answer.source_ids]
            if source_data:
                with st.expander("Sources", icon=":material/source:"):
                    for source in source_data:
                        st.markdown(f"**{source['title']}**")
                        st.caption(source["content"])
        st.session_state.rag_messages.append({"role": "assistant", "content": answer.answer, "sources": source_data})

# ============= NOTES TAB =============
with notes_tab:
    st.subheader("✍️ Your Notes", divider="blue")

    with st.form("add_note", border=True, clear_on_submit=True):
        note_title = st.text_input("Note title", max_chars=160, placeholder="Study reflection")
        note_content = st.text_area("Content", max_chars=5000, placeholder="Document your insights...")
        save_note = st.form_submit_button("Save Note", type="primary", use_container_width=True, icon=":material/save:")

    if save_note and note_title.strip():
        try:
            notes.create_note(NoteCreate(title=note_title, content=note_content))
            st.toast("✅ Note saved!", icon=":material/check_circle:")
        except ValidationError as error:
            st.error(f"Error: {error.errors()[0]['msg']}", icon=":material/error:")

    st.divider()
    note_list = notes.list_notes()

    if not note_list:
        st.info("No notes yet. Create your first note above!", icon=":material/lightbulb:")
    else:
        for note in note_list:
            with st.container(border=True):
                st.markdown(f"### {note.title}")
                st.write(note.content)
                if st.button("Delete", key=f"delete_note_{note.id}", type="secondary", icon=":material/delete:"):
                    notes.delete_note(note.id)
                    st.toast("Note deleted", icon=":material/delete:")
                    st.rerun()
