# FocusPath

FocusPath is a local-first applied AI productivity system for people who have many responsibilities but do not know what to work on next. It turns saved tasks and goals into transparent priorities, realistic time-blocked plans, grounded answers, and measurable focus history without silently changing user data.

## Problem and target users

Task lists capture work but rarely help a person choose a realistic next action. FocusPath is designed for students, early-career professionals, and anyone who feels overwhelmed by deadlines, goals, or competing obligations.

## Original base project

This project extends **PawPal+**, the Module 2 pet-care scheduler in this repository's Git history. PawPal+ let an owner create pets and care tasks, sort tasks by time or a manually selected priority, mark tasks complete, and detect exact-time conflicts. FocusPath preserves its separation of UI, domain logic, command-line evidence, and tests while replacing the pet-specific in-memory model with a persistent applied AI planning system.

## What changed

- SQLite persistence for tasks, goals, notes, and focus sessions.
- Validated task CRUD with deadlines, duration, importance, difficulty, category, and goal connections.
- Deterministic priority scoring with a visible point-by-point explanation.
- Capacity-aware daily planning with breaks, buffers, overload warnings, and difficult-task splitting.
- Structured goal breakdown with human confirmation before steps become tasks.
- Multi-source RAG over user records and a curated productivity knowledge base.
- Optional structured OpenAI responses with retries, timeouts, validation, and offline fallbacks.
- Focus timer, reflection records, insights, XP, levels, streaks, and restrained achievements.
- Privacy-conscious logging and a nine-case reliability evaluation.

## Architecture

The Streamlit UI calls tested service modules rather than accessing SQLite or model APIs directly. Deterministic scoring and planning happen before optional model explanation. The RAG pipeline converts tasks, goals, notes, sessions, and knowledge articles into token vectors, retrieves relevant records, passes only that context to the model, validates source IDs, and falls back safely when configuration or output is invalid.

The implementation-matched Mermaid source is in [`diagrams/architecture.mmd`](diagrams/architecture.mmd).

## Technology

- Python 3.10+
- Streamlit 1.57+
- SQLite from the Python standard library
- Pydantic 2
- OpenAI Python SDK and Responses API (optional)
- Pytest

## Project structure

```text
app.py                     Streamlit entry point and navigation
app_pages/                 Dashboard, tasks, goals, focus, planner, insights, resources, settings
src/                       Models, persistence, services, scoring, planning, AI and RAG logic
data/                      Curated knowledge; runtime database is ignored
diagrams/architecture.mmd  Required Mermaid architecture source
tests/                     Automated test suite
evaluate.py                Nine-case reliability harness
evaluation_results.json    Latest parseable evaluation output
model_card.md              Responsible AI reflection and limitations
ai_interactions.md         Concise development/action trace
```

## Installation

1. Clone the repository and enter it.
2. Create a virtual environment.
3. Activate it.
4. Install the declared dependencies.

Windows PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

macOS or Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

## Environment variables

FocusPath works without a model API key. Copy `.env.example` as a reference and set variables in your shell or deployment environment:

```text
OPENAI_API_KEY=your_key_here
OPENAI_MODEL=gpt-5.6-terra
FOCUSPATH_DATABASE_PATH=data/focuspath.db
```

Never commit a real key. Without `OPENAI_API_KEY`, validated deterministic fallbacks remain available and the Settings page clearly displays offline mode.

## Run

```bash
streamlit run app.py
```

Open the local address printed by Streamlit. Create a goal and tasks first, then inspect the dashboard, generate a daily plan, run a focus session, or ask the Resources assistant about saved information.

## Test and evaluate

```bash
python -m pytest -q
python evaluate.py
```

Latest verified results:

```text
Pytest: 50 passed
Total cases: 9
Passed: 9
Failed: 0
Pass rate: 100.0%
```

The evaluation covers empty tasks, invalid dates, overdue work, priority ordering, overloaded schedules, retrieval relevance, insufficient context, malformed structured output, and missing API configuration.

## Sample interactions

### 1. Explain a priority

```text
Input task:
  Submit final project
  Importance: High
  Deadline: overdue by 2 days
  Estimate: 45 minutes

Output:
  Score 75
  High importance (+30) · Overdue by 2 day(s) (+40) · 45-minute effort (+5)
```

### 2. Plan an overloaded morning

```text
Input:
  Available: 9:00 AM–11:00 AM
  Energy: Medium
  Focus block: 25 minutes
  Break: 5 minutes
  Saved work: three 120-minute tasks

Output:
  Available: 120 minutes
  Safe focus capacity: no more than 102 minutes
  Warning: 3 task(s) do not fit safely in this window. They were left unscheduled.
```

### 3. Ground a focus question

```text
Input:
  How should I study if I lose focus after 20 minutes?

Retrieved source:
  Short focus cycles · productivity guide

Output:
  Use a 20-minute focus block followed by a 5-minute break. Define one visible
  outcome before starting and remove unrelated materials from view.
```

### 4. Reject an unsupported question

```text
Input:
  What is my sister's flight number?

Output:
  I don't have enough saved context to answer that yet. Add a relevant task,
  goal, note, or focus record and try again.
```

Additional reproducible evidence is recorded in [`demo_evidence.md`](demo_evidence.md).

## Design decisions

- **Deterministic before generative:** deadlines and scores are calculated in code so the model cannot rewrite facts.
- **Local-first persistence:** SQLite provides reproducibility without requiring a hosted database.
- **Grounded RAG:** retrieved context materially determines the response, and used sources are displayed.
- **Human approval:** generated goal steps are saved only after individual selection and explicit confirmation.
- **Graceful degradation:** every core workflow remains functional without a paid API.
- **Calm UI:** native Streamlit components, one primary accent, accessible labels, limited metrics, and no decorative animation.

## Trade-offs

- Lexical token-vector retrieval is transparent and dependency-light but less semantic than an embedding model.
- The single-user local database is appropriate for an educational MVP but not multi-user deployment.
- The browser timer records sessions while the Streamlit session is open; it is not an operating-system service.
- Gamification is intentionally simple so it supports rather than competes with productivity.

## Testing summary

Automated tests cover validation, persistence, CRUD, priority scoring, planner capacity, overload behavior, AI fallbacks, goal confirmation data, RAG relevance, citation grounding, focus records, insights thresholds, and gamification. During evaluation, a Windows temporary-database cleanup lock was discovered in the harness; cleanup handling was corrected and all nine cases were rerun successfully.

## Known limitations

- No authentication, cloud synchronization, or multi-user isolation.
- No calendar or email integration.
- The optional live model path requires the user's API access and may incur usage cost.
- A live paid model request is not included in the committed automated tests.
- Retrieval uses words rather than hosted embeddings and may miss distant synonyms.
- Most-productive-time conclusions require at least three focus records and remain a simple frequency estimate.
- FocusPath is a productivity aid, not medical, mental-health, or diagnostic software.

## Future roadmap

After the MVP is evaluated with real users: optional semantic embeddings, Google Calendar read-only import, cloud backup, accessibility testing, mobile-responsive refinements, and a larger human-rated evaluation set. Gmail modification, automatic event cancellation, website blocking, application blocking, Spotify, complex avatars, health diagnosis, and sleep recommendations remain explicitly out of scope.

## Reflection

This project demonstrated that the most reliable AI product design often puts deterministic rules, schemas, retrieval, and confirmation around a smaller generative step. The important engineering work was not merely producing text; it was controlling what context the model receives, validating what returns, and preserving useful behavior when the model is unavailable. The required responsible-AI collaboration reflection is in [`model_card.md`](model_card.md).
