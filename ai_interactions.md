# AI interaction and action log

This file records concise development actions and decisions. It intentionally excludes hidden reasoning, secrets, and private user data.

| Phase | Requested outcome | AI-assisted actions | Human verification or decision |
|---|---|---|---|
| Inspection | Transform PawPal+ into FocusPath | Inspected archive, code, tests, Git history, and project rubric | Approved the FocusPath pivot and incremental plan |
| Persistence | Reliable task management | Added validated models, SQLite storage, CRUD services, and tests | Preserved PawPal+ history; verified original tests still passed |
| Priority | Explain what to do next | Implemented deterministic scoring and visible point reasons | Kept model explanation separate from factual scoring |
| Planning | Create realistic daily plans | Added capacity, breaks, buffers, overload warnings, and task splitting | Rejected schedules that filled every available minute |
| Goal workflow | Break goals into tasks | Added structured milestones and selection controls | Required explicit confirmation before saving steps |
| RAG | Answer from saved context | Added multi-source retrieval, grounded prompts, source validation, and display | Added explicit insufficient-context behavior |
| Focus | Record working sessions | Added countdown controls, reflection, persistence, and optional task completion | Kept operating-system blocking out of scope |
| Insights | Show defensible progress | Added evidence thresholds, XP, levels, streaks, and achievements | Suppressed productive-time claims below three sessions |
| Evaluation | Prove reliability | Added nine parseable cases and JSON output | Found and corrected a Windows temporary-file cleanup issue; reran all cases |
| Documentation | Prepare portfolio submission | Added architecture source, README, model card, evidence, and setup steps | Verified claims against implemented files and test output |

## Prompt comparison

| | Broad implementation prompt | Incremental phase prompt |
|---|---|---|
| Approach | Build every desired feature at once | Implement one tested service and UI slice at a time |
| Useful aspect | Exposed the complete product vision | Produced reviewable changes with clear stopping points |
| Problem | Encouraged excessive scope and unsupported claims | Required more iterations |
| Decision | Not used as the execution strategy | Used for the final implementation |

The incremental approach was selected because it preserved the working baseline and produced test evidence after each meaningful change.
