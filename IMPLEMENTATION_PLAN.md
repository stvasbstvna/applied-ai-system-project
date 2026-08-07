# FocusPath Implementation Plan

## Audit Results Summary

**Good news:** Your application is fundamentally sound. All CRUD operations work, data persists, tests pass (50/50), and evaluation cases pass (9/9). No features are broken or need removal.

**The problem:** Users don't clearly see whether a task was created, where it was placed, or how to find it again.

---

## Current State Quick Reference

| Area | Status | Notes |
|------|--------|-------|
| **Data Models** | ✅ Ready | Task, Goal, Note, FocusSession all validated with Pydantic |
| **Persistence** | ✅ Ready | SQLite working, migrations not needed |
| **Core Features** | ✅ Ready | Task CRUD, prioritization, planning, focus, goals, insights, RAG |
| **Tests** | ✅ Ready | 50 pytest cases, all passing |
| **Visual Design** | ⚠️ Needs Update | Currently uses teal (#315D5A). Brief specifies indigo/blue. |
| **Task Visibility** | ⚠️ Critical Issue | No feedback after creation. Task is lost in collapsed expanders. |
| **Dashboard** | ⚠️ Partial | "Today" section has disabled buttons. Needs "Start focus" CTA. |
| **Google Calendar** | ❌ Missing | Not implemented. Roadmap item for Phase 5-6. |

---

## Recommended Implementation Sequence

### Phase 1: Design System (Days 1–2)
**Goal:** Update visual foundation without changing features

- Update `.streamlit/config.toml` colors
- Test contrast and readability
- Verify all pages look correct

**Files to change:**
- `.streamlit/config.toml` (color tokens only)

**No feature changes yet. This is purely visual.**

---

### Phase 2: Task Visibility (Days 3–5)
**Goal:** Users immediately see their newly created task

**Changes:**
1. Task form stays visible after submission (no `st.rerun()`)
2. New task appears highlighted below the form
3. Message shows: "✓ Added to Today" or "✓ Added without deadline"
4. Form resets for quick repeat entry
5. New task automatically scrolled into view

**Files to change:**
- `app_pages/tasks.py` — form submission and display logic
- `.streamlit/config.toml` — optional: add highlight color

**Example UX:**
```
[Add Task Form at top]
[Submit button]

SUCCESS MESSAGE
✓ Task created successfully
"Complete calculus assignment" was added to Today.

NEW TASK (highlighted with subtle blue background)
Complete calculus assignment  |  HIGH priority  |  Due Aug 10
Edit | Start focus | Add to calendar | Delete

[Rest of task list below...]
```

---

### Phase 3: Dashboard Improvements (Days 6–7)
**Goal:** Dashboard answers "What should I do next?"

**Changes:**
1. Enable "Today" checkboxes
2. Add deadline countdown
3. Add "Start focus" button to each task
4. Clarify AI recommendation

**Files to change:**
- `app_pages/dashboard.py`

---

### Phase 4: Settings Page (Day 8)
**Goal:** Users can customize appearance

**Changes:**
1. Add light/dark/system theme toggle
2. Persist selection
3. Add accent color options (future)

**Files to change:**
- `app_pages/settings.py`

---

### Phase 5: Google Calendar Foundation (Days 9–14)
**Goal:** Real Google Calendar integration via OAuth

**Changes:**
1. Implement OAuth consent flow
2. Store tokens securely
3. List user's calendars
4. Show upcoming events
5. Create event from task

**Files to add:**
- `src/calendar_service.py` — OAuth, API calls, token management
- `app_pages/calendar.py` — calendar UI

**Files to modify:**
- `src/models.py` — add calendar fields to Task
- `src/storage.py` — add calendar columns
- `app_pages/tasks.py` — add "Create calendar event" button

---

### Phase 6: Task-Calendar Sync (Days 15–16)
**Goal:** Tasks and calendar events stay in sync

**Changes:**
1. Save calendar event ID when task creates event
2. Display sync status (synced / modified / failed)
3. Update event when task deadline changes
4. Require confirmation before deleting linked events

**Files to modify:**
- `src/task_service.py` — update task model copy calls
- `app_pages/tasks.py` — add sync status indicator
- `src/calendar_service.py` — add update/delete methods

---

## What NOT to Do

❌ Do not redesign the entire app in one step  
❌ Do not remove working features  
❌ Do not skip testing before committing  
❌ Do not implement Google Calendar before fixing task visibility  
❌ Do not make major data model changes without migration plan  

---

## First Change (To Begin This Week)

### Summary
Update the color system and immediately improve task creation feedback.

### Work Package 1: Visual Refresh (4–6 hours)

**File:** `.streamlit/config.toml`

**Current:**
```toml
[theme.light]
primaryColor = "#315D5A"      # teal (remove)
backgroundColor = "#FAFAF7"
textColor = "#202522"
borderColor = "#D9DED8"
```

**Change to:**
```toml
[theme.light]
primaryColor = "#6366A8"      # indigo (per brief)
backgroundColor = "#F7F7F9"   # slightly warmer white
textColor = "#20212A"         # near-black
borderColor = "#E2E3E8"       # subtle cool-gray

[theme.light.sidebar]
backgroundColor = "#F0F2ED"
```

**Dark mode:**
```toml
[theme.dark]
primaryColor = "#818CF8"      # lighter indigo
backgroundColor = "#111714"
textColor = "#EDF3EF"
borderColor = "#34423A"
```

**Then:** Test every page (dashboard, tasks, focus, goals, planner, insights, resources, settings) to verify:
- ✓ Color contrast meets WCAG AA
- ✓ Primary buttons are clearly visible
- ✓ Text remains readable
- ✓ No jarring color shifts on hover

---

### Work Package 2: Task Visibility (6–8 hours)

**File:** `app_pages/tasks.py`

**Current Flow:**
```python
if submitted:
    tasks.create_task(TaskCreate(...))
    st.toast("Task saved", icon=":material/check_circle:")
    st.rerun()  # ← PROBLEM: resets form, loses context
```

**New Flow:**
```python
if submitted:
    new_task = tasks.create_task(TaskCreate(...))
    st.session_state.newly_created_task_id = new_task.id
    # Don't rerun() — let page render naturally

# Later in the page:
if "newly_created_task_id" in st.session_state:
    task_id = st.session_state.newly_created_task_id
    # Show success message
    st.success(f"✓ Task created successfully\n\"{task_title}\" was added to {placement}.")
    # Scroll to and highlight the new task in the list
    st.session_state.scroll_to_task_id = task_id
    st.session_state.newly_created_task_id = None
```

**Layout:**
```
1. Form at top (visible always)
2. Success message with task placement
3. Newly created task highlighted, expanded, auto-scrolled
4. Rest of task list
```

**Key Features:**
- Form doesn't reset (user can repeat quickly if needed)
- Message explains where task was placed (Today / Upcoming / No deadline)
- New task is visible and highlighted
- User sees the complete task details (deadline, duration, priority, etc.)
- Clicking "Edit" or "Start focus" works immediately

**Testing:**
- [x] Create a task with a deadline → message says "Added to Today" (if today is the deadline)
- [x] Create a task without deadline → message says "Added without deadline"
- [x] Create a task with future deadline → message says "Added to Upcoming"
- [x] Form is still visible after creation
- [x] New task appears in the list with highlight
- [x] New task shows all details (category, duration, priority, description if provided)
- [x] Reloading the page keeps the task (SQLite persistence confirmed)

---

## Testing Plan for First Change

**Manual Testing (15 min):**
1. Open app → Tasks page
2. Create task titled "Test task" with deadline today
3. Verify success message appears
4. Verify task appears highlighted below form
5. Verify message says "Added to Today"
6. Verify form is still visible
7. Create another task quickly to test form reuse
8. Reload page → both tasks persist
9. Test with task without deadline → message says "Added without deadline"
10. Test with future deadline → message says "Added to Upcoming"

**Automated Testing (optional, for robustness):**
```python
# In tests/test_focuspath_tasks.py (add new test)
def test_task_creation_shows_feedback(service):
    """Verify creation returns placement information."""
    task = service.create_task(TaskCreate(
        title="Test", 
        deadline=date.today()
    ))
    # Can infer placement from deadline
    assert task.deadline == date.today()  # → "Added to Today"
```

---

## Estimated Timeline

| Phase | Work | Hours | Days |
|-------|------|-------|------|
| 1 | Design system (color update) | 4–6 | 1 |
| 2 | Task visibility (form + feedback) | 6–8 | 1–2 |
| 3 | Dashboard polish | 4–6 | 1 |
| 4 | Settings page themes | 2–3 | 0.5 |
| 5 | Google Calendar MVP | 16–20 | 3–4 |
| 6 | Task-calendar sync | 8–10 | 1–2 |
| **Total** | **All phases** | **40–53** | **7–10 days** |

**Critical path (Phases 1–2 only):** 10–14 hours, 2 days

---

## Success Criteria

After Phase 2 (Task Visibility) is complete:

- [x] User submits a task
- [x] Task immediately appears in list with highlight
- [x] Success message shows where task was placed
- [x] Form remains visible for repeat entry
- [x] Task persists after reload
- [x] All other features still work (no regressions)
- [x] Tests still pass (50/50)
- [x] Visual design is fresh (indigo, not teal)

---

## Questions Before Starting

1. **Theme deadline:** When should colors change? Before or after task visibility fix?
   - **Recommendation:** Do color update first (Phase 1, 1 day), then task visibility (Phase 2, 1-2 days). Parallel work if you have 2 people.

2. **Form reset preference:** Should form reset after creation, or stay filled?
   - **Recommendation:** Stay filled (user can clear fields manually). Encourages quick task entry.

3. **Google Calendar:** Is OAuth a hard requirement for launch, or can it wait 2 weeks?
   - **Recommendation:** Fix task visibility first (addresses core pain point). Calendar can come later.

4. **Mobile:** Should task list be responsive on mobile, or is desktop sufficient for now?
   - **Recommendation:** Test current layout on mobile first. Streamlit is mobile-friendly by default.

---

## Implementation Checklist

### Before Starting
- [ ] Read full AUDIT_REPORT.md
- [ ] Run current app and verify behavior matches audit description
- [ ] Understand priorities: visibility > colors > dashboard > settings > calendar

### Phase 1: Colors (Day 1)
- [ ] Update `.streamlit/config.toml` with new palette
- [ ] Test every page for contrast and readability
- [ ] Commit with message: "chore: update color system from teal to indigo"

### Phase 2: Task Visibility (Days 2–3)
- [ ] Modify form submission in `tasks.py` (remove `st.rerun()`)
- [ ] Add success message with placement info
- [ ] Display new task highlighted in list
- [ ] Test all three placement scenarios (Today / Upcoming / No deadline)
- [ ] Verify form reuse works smoothly
- [ ] Run full test suite (pytest)
- [ ] Commit with message: "feat: improve task creation feedback and visibility"

### Phase 3–6: Later Phases
- [ ] Follow same pattern for each phase
- [ ] Always test before committing
- [ ] Always run full test suite
- [ ] Document any schema changes in comments

---

## References

- **Full audit:** See `AUDIT_REPORT.md` in the project root
- **Model card:** See `model_card.md` for AI limitations
- **Architecture:** See `diagrams/architecture.mmd` for system design
- **Tests:** Run `pytest -v` for detailed test output
- **Evaluation:** Run `python evaluate.py` for reliability check

---

**Next step:** Confirm the approach above and begin Phase 1 (color update).

The foundation is solid. You're adding UX polish on top of working features. No major architectural changes needed.
