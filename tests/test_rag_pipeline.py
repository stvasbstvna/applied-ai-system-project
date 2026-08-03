"""Multi-source retrieval and grounding tests."""

import json

from src.models import Goal, Note, Task
from src.rag_pipeline import RagPipeline
from src.storage import TaskStorage


def pipeline(tmp_path):
    storage = TaskStorage(tmp_path / "rag.db")
    kb = tmp_path / "knowledge.json"
    kb.write_text(json.dumps([
        {"id": "kb-focus", "title": "Short focus cycles", "content": "Use a 20-minute focus block and a 5-minute break when attention fades."}
    ]), encoding="utf-8")
    return storage, RagPipeline(storage, kb)


def test_retrieves_relevant_task_deadline(tmp_path):
    storage, rag = pipeline(tmp_path)
    storage.create(Task(title="Submit capstone", deadline="2026-08-05", description="Final project deadline"))
    results = rag.retrieve("What is my capstone deadline?")
    assert results[0].source_type == "task"
    assert "2026-08-05" in results[0].content


def test_retrieves_across_notes_goals_and_knowledge(tmp_path):
    storage, rag = pipeline(tmp_path)
    storage.create_goal(Goal(title="Earn internship", description="Build a strong portfolio"))
    storage.create_note(Note(title="Distraction pattern", content="Phone notifications distract me while studying"))
    assert any(item.source_type == "goal" for item in rag.retrieve("internship portfolio goal"))
    assert any(item.source_type == "note" for item in rag.retrieve("what distraction affects studying"))
    assert any(item.source_type == "productivity guide" for item in rag.retrieve("focus after 20 minutes"))


def test_insufficient_context_is_explicit(tmp_path):
    _, rag = pipeline(tmp_path)
    answer, sources = rag.answer("What is my sister's travel itinerary?")
    assert answer.insufficient_context is True
    assert sources == []


def test_answer_citations_match_retrieved_sources(tmp_path, monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    storage, rag = pipeline(tmp_path)
    storage.create(Task(title="Submit capstone", description="Due for school"))
    answer, sources = rag.answer("What capstone task do I have?")
    retrieved_ids = {source.id for source in sources}
    assert set(answer.source_ids).issubset(retrieved_ids)
