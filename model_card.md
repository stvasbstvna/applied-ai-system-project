# FocusPath model card

## Intended use and users

FocusPath helps students and professionals prioritize saved tasks, construct realistic work plans, break goals into reviewable steps, and ask questions grounded in their own productivity records. It is intended as decision support, not as an autonomous manager or health-advice system.

## Models and AI features

The application optionally uses an OpenAI model configured through `OPENAI_MODEL` (default: `gpt-5.6-terra`) through the Responses API. Pydantic validates structured goal breakdowns, plan advice, and RAG answers. Deterministic priority scoring, scheduling, and offline responses remain available without a model.

## Data sources

- User-created tasks and goals.
- User-created notes.
- Focus-session records and voluntary distraction reflections.
- Four curated local productivity resources in `data/productivity_knowledge.json`.

The system does not retrieve private email, calendar, browser, or device data.

## RAG behavior

Records are converted into token-frequency vectors and ranked with cosine similarity. Up to five relevant records are passed as grounded context. The response may cite only retrieved IDs; unknown citations cause validation failure and retry/fallback. No retrieved match produces an explicit insufficient-context response.

## Guardrails and reliability

- Pydantic input and output schemas.
- Parameterized SQLite queries.
- Deterministic, inspectable priority scores.
- 85% schedule capacity with additional low-energy reduction.
- Timeouts and two retries for model requests.
- Safe missing-key and malformed-output fallbacks.
- Source display for RAG.
- Human confirmation before generated steps are persisted.
- Delete confirmations for tasks, goals, and notes.
- Logs contain record IDs and operation names, not API keys or full user text.

## Evaluation results

The automated test suite currently reports 50 passing tests. `evaluate.py` reports 9 of 9 passing reliability cases, including insufficient context, overload, invalid dates, malformed output, and missing API configuration. These tests demonstrate expected engineering behavior; they do not establish universal productivity improvement.

## Biases and risks

Priority weights represent a design choice and may overvalue deadlines or short tasks relative to emotionally difficult or long-term work. User-entered importance can also reproduce the user's own biases. Curated advice assumes conventional desk or study work and may not fit caregiving, disability, shift work, or unpredictable environments. A fluent model explanation can sound more authoritative than the underlying evidence warrants.

## Privacy

Runtime records are stored in a local SQLite database ignored by Git. Users should avoid placing secrets, medical details, or third-party personal information in notes. When a model key is configured, retrieved context needed for the question is sent to the configured API provider. FocusPath does not currently provide encryption, accounts, deletion auditing, or organizational retention controls.

## Limitations

- Single-user local MVP.
- Lexical retrieval can miss semantically related wording.
- No external calendar awareness.
- No guarantee that generated milestones are complete or correctly estimated.
- Timer continuity depends on the running browser session.
- Insights from small datasets are unstable; the UI suppresses some conclusions until minimum evidence exists.
- Not appropriate for medical diagnosis, crisis support, employment decisions, or other high-stakes decisions.

## How AI was used during development

I collaborated with AI to inspect the PawPal+ base project, propose an incremental migration, scaffold tested service boundaries, review Streamlit patterns, create evaluation cases, and identify reliability requirements. I treated generated code and documentation as proposals: each slice was inspected and followed by automated tests and page-level smoke tests.

## One helpful AI suggestion

The most helpful suggestion was to separate deterministic priority scoring from model explanation. This made ranking reproducible, allowed meaningful tests, and ensured the application still answers “what should I work on next?” without an API key.

## One flawed AI suggestion

An early planner implementation used a temporary SQLite database without accounting for a Windows file-lock during test cleanup. The product behavior passed, but the evaluation harness incorrectly reported a failure during directory removal.

## What I changed after reviewing AI output

I changed temporary evaluation directories to tolerate Windows cleanup timing, reran all nine cases, and saved the new 100% result. I also preserved human confirmation for generated tasks, exposed scoring reasons and RAG sources, and kept unsupported integrations out of the MVP rather than accepting an overly broad implementation plan.
