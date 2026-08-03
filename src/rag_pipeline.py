"""Multi-source retrieval and grounded-answer generation."""

from __future__ import annotations

import json
import math
import os
import re
from collections import Counter
from pathlib import Path

from openai import OpenAI
from pydantic import BaseModel, Field

from src.logger import logger
from src.storage import TaskStorage


class RetrievalDocument(BaseModel):
    id: str
    source_type: str
    title: str
    content: str


class RetrievedSource(RetrievalDocument):
    relevance: float = Field(ge=0, le=1)


class RagAnswer(BaseModel):
    answer: str = Field(min_length=1, max_length=2000)
    source_ids: list[str] = Field(default_factory=list)
    insufficient_context: bool = False
    mode: str = "offline grounded fallback"


def _tokens(text: str) -> list[str]:
    words = re.findall(r"[a-z0-9]+", text.lower())
    aliases = {"deadlines": "deadline", "tasks": "task", "distracts": "distraction", "distracted": "distraction"}
    return [aliases.get(word, word[:-1] if word.endswith("s") and len(word) > 4 else word) for word in words]


def _cosine(left: str, right: str) -> float:
    a, b = Counter(_tokens(left)), Counter(_tokens(right))
    if not a or not b:
        return 0.0
    dot = sum(value * b.get(key, 0) for key, value in a.items())
    denominator = math.sqrt(sum(value * value for value in a.values())) * math.sqrt(sum(value * value for value in b.values()))
    return dot / denominator if denominator else 0.0


class RagPipeline:
    def __init__(self, storage: TaskStorage, knowledge_path: str | Path = "data/productivity_knowledge.json") -> None:
        self.storage = storage
        self.knowledge_path = Path(knowledge_path)

    def documents(self) -> list[RetrievalDocument]:
        documents: list[RetrievalDocument] = []
        for task in self.storage.list():
            deadline = task.deadline.isoformat() if task.deadline else "no deadline"
            documents.append(RetrievalDocument(
                id=f"task:{task.id}", source_type="task", title=task.title,
                content=f"Task: {task.title}. Deadline: {deadline}. Status: {task.status.value}. Importance: {task.importance.value}. Goal ID: {task.goal_id or 'none'}. Notes: {task.description or 'none'}."
            ))
        for goal in self.storage.list_goals():
            documents.append(RetrievalDocument(
                id=f"goal:{goal.id}", source_type="goal", title=goal.title,
                content=f"Goal: {goal.title}. Target date: {goal.target_date or 'none'}. Completed: {goal.completed}. Description: {goal.description or 'none'}."
            ))
        for note in self.storage.list_notes():
            documents.append(RetrievalDocument(id=f"note:{note.id}", source_type="note", title=note.title, content=note.content))
        for row in self.storage.list_focus_session_rows():
            documents.append(RetrievalDocument(
                id=f"focus:{row['id']}", source_type="focus session", title=row["task_title"],
                content=f"Focus session for {row['task_title']}: {row['duration_minutes']} minutes. Rating: {row['focus_rating'] or 'not recorded'}. Distraction: {row['distraction_note'] or 'none'}."
            ))
        if self.knowledge_path.exists():
            for item in json.loads(self.knowledge_path.read_text(encoding="utf-8")):
                documents.append(RetrievalDocument(id=item["id"], source_type="productivity guide", title=item["title"], content=item["content"]))
        return documents

    def retrieve(self, query: str, *, limit: int = 5, threshold: float = 0.08) -> list[RetrievedSource]:
        if not query.strip():
            return []
        scored = []
        for document in self.documents():
            score = _cosine(query, f"{document.source_type} {document.title} {document.content}")
            if score >= threshold:
                scored.append(RetrievedSource(**document.model_dump(), relevance=min(score, 1.0)))
        results = sorted(scored, key=lambda item: -item.relevance)[:limit]
        logger.info("records_retrieved count=%s source_ids=%s", len(results), [item.id for item in results])
        return results

    def answer(self, query: str) -> tuple[RagAnswer, list[RetrievedSource]]:
        sources = self.retrieve(query)
        if not sources:
            return RagAnswer(answer="I don't have enough saved context to answer that yet. Add a relevant task, goal, note, or focus record and try again.", insufficient_context=True), []
        allowed_ids = {source.id for source in sources}
        context = "\n\n".join(f"[{source.id}] {source.title}: {source.content}" for source in sources)
        if os.getenv("OPENAI_API_KEY", "").strip():
            for attempt in range(2):
                try:
                    client = OpenAI(timeout=20.0, max_retries=2)
                    response = client.responses.parse(
                        model=os.getenv("OPENAI_MODEL", "gpt-5.6-terra"),
                        reasoning={"effort": "low"},
                        instructions="Answer only from supplied context. Cite source IDs. If context cannot answer, set insufficient_context true. Never invent tasks, dates, habits, or personal facts.",
                        input=f"Question: {query}\n\nContext:\n{context}",
                        text_format=RagAnswer,
                        max_output_tokens=1000,
                    )
                    parsed = response.output_parsed
                    if parsed is None or not set(parsed.source_ids).issubset(allowed_ids):
                        raise ValueError("Invalid or unknown source citation")
                    parsed.mode = "validated AI response"
                    logger.info("rag_answer_validated attempt=%s", attempt + 1)
                    return parsed, sources
                except Exception as error:
                    logger.warning("rag_model_attempt_failed attempt=%s error_type=%s", attempt + 1, type(error).__name__)
        top = sources[:3]
        answer = "Based on your saved context: " + " ".join(source.content for source in top)
        return RagAnswer(answer=answer, source_ids=[source.id for source in top]), sources
