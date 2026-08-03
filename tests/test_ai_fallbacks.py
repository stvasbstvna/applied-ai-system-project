"""AI reliability behavior without external configuration."""

from src.ai_service import fallback_goal_breakdown, generate_goal_breakdown, generate_plan_advice
from src.models import Goal, Task


def test_goal_breakdown_fallback_is_structured():
    result = fallback_goal_breakdown(Goal(title="Finish portfolio"))
    assert result.source == "deterministic fallback"
    assert len(result.milestones) == 3
    assert all(milestone.steps for milestone in result.milestones)


def test_plan_advice_works_without_api_key(monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    result = generate_plan_advice([Task(title="Submit project")], "One task does not fit")
    assert "Submit project" in result.recommendation
    assert result.overload_summary == "One task does not fit"


def test_invalid_model_output_uses_safe_fallback(monkeypatch):
    class FakeResponses:
        def parse(self, **kwargs):
            return type("Response", (), {"output_parsed": None})()

    class FakeClient:
        responses = FakeResponses()

    monkeypatch.setenv("OPENAI_API_KEY", "test-key")
    monkeypatch.setattr("src.ai_service.OpenAI", lambda **kwargs: FakeClient())
    result = generate_goal_breakdown(Goal(title="Finish capstone"))
    assert result.source == "deterministic fallback"
