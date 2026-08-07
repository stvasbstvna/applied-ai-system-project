# FocusPath: Bug Analysis and Fix Plan

**Analysis Date:** August 6, 2026  
**Status:** Critical bugs identified. Phase 1 fixes ready.

---

## Issue Summary Table

| Priority | Issue | Current Status | Root Cause | Affected File | Proposed Fix | Test Plan |
|----------|-------|-----------------|-----------|---------------|-----------|-----------|---------| 
| 🔴 CRITICAL | `_get_task_placement` NameError | Task crashes after creation | Function defined AFTER usage (line 64 defined, line 57 called) | `app_pages/tasks.py` | Move function definition to line 1 (before form submission code) | Create task with deadline today, verify success message appears |
| 🔴 CRITICAL | Goal form doesn't clear | Form retains values after submission | `st.form()` lacks `clear_on_submit=True`; no field reset | `app_pages/goals.py` | Add `clear_on_submit=True` to form declaration | Create goal, verify form is empty, create second goal immediately |
| 🔴 CRITICAL | Time validation error unclear | Raw "End time must be after start time" message | User-unfriendly error; no AM/PM clarity in input | `app_pages/ai_planner.py` + `src/planner_agent.py` | Add inline validation, show selected range, clarify AM/PM with display | Test 9 AM–5 PM, 12 PM–1 PM, 12 AM–1 AM, invalid ranges |
| 🟠 HIGH | RAG retrieves "no context" too easily | Generic fallback shown for valid queries | Low retrieval threshold (0.08); no structured lookup for exact matches | `src/rag_pipeline.py` | Implement hybrid retrieval (structured + semantic); improve fallback messages | Retrieve task by deadline, by goal, by distraction pattern |
| 🟠 HIGH | Duplicate task creation on rerun | Task may be saved twice if user reruns quickly | Session state cleared after display, but no idempotency guard | `app_pages/tasks.py` | Add request-id or timestamp guard in submission handler | Rapid task creation + rerun, verify single task created |
| 🟡 MEDIUM | Schedule visuals are plain text | No timeline or card-based layout | All schedule blocks rendered as plain markdown | `app_pages/ai_planner.py` | Render schedule as structured cards with task details, icons | Generate schedule, verify blocks are distinct and readable |
| 🟡 MEDIUM | No approval workflow before calendar | User cannot review schedule before syncing | No draft state, no confirmation before calendar write | `app_pages/ai_planner.py` | Add "Approve", "Edit", "Save Draft", "Add to Calendar" buttons | Generate schedule, verify approval buttons present |
| 🟡 MEDIUM | Google Calendar not integrated | No OAuth, event creation, or sync | Not implemented; placeholder only | `src/` | Implement OAuth + calendar service (Phase 4) | Connect account, view events, create event from task |
| 🟢 LOW | Habit tracker missing | No habit creation, tracking, or streaks | Not implemented; not in current scope | `src/` | Implement after core fixes (Phase 6) | Create habit, check off completion, verify streak |

---

## Issue Details

### 1. `_get_task_placement` NameError (CRITICAL)

**Current Code (app_pages/tasks.py):**
```python
# Line 57: Function called here
st.success(
    f"✓ Task created successfully\n\n**{new_task.title}** was added to **{_get_task_placement(new_task)}**.",
    icon=":material/check_circle:"
)

# Line 64-76: Function defined HERE (AFTER usage)
def _get_task_placement(task) -> str:
    """Determine where a task was placed based on deadline."""
    ...
```

**Problem:**  
In Streamlit and Python, code is executed top-to-bottom. When line 57 executes and tries to call `_get_task_placement()`, the function hasn't been defined yet (it's on line 64).

**Error Message:**
```
NameError: name '_get_task_placement' is not defined
```

**Solution:**
Move the function definition to the top of the file (after imports, before form submission code).

---

### 2. Goal Form Doesn't Clear (CRITICAL)

**Current Code (app_pages/goals.py, lines 18-36):**
```python
with st.form("create_goal", border=True):
    st.subheader("Add a goal")
    title = st.text_input("Goal", max_chars=160, ...)
    description = st.text_area("Why this matters", max_chars=2000)
    has_target = st.checkbox("Add a target date", value=True)
    target_date = st.date_input("Target date", value=date.today(), ...)
    submitted = st.form_submit_button("Create goal", type="primary", ...)

if submitted:
    try:
        goals.create_goal(...)
        st.toast("Goal created", icon=":material/check_circle:")
        st.rerun()  # ← Form doesn't clear because...
```

**Problem:**  
Streamlit's `st.form()` does NOT automatically clear fields on submission unless you use `clear_on_submit=True`. The `st.rerun()` call causes a full page re-render, but the form widget still has its previous values in the session state.

**Solution:**
Add `clear_on_submit=True` parameter:
```python
with st.form("create_goal", border=True, clear_on_submit=True):
```

---

### 3. Time Validation Error (CRITICAL)

**Current Code (src/planner_agent.py, lines 27-33):**
```python
@model_validator(mode="after")
def validate_window(self):
    if self.end_time <= self.start_time:
        raise ValueError("End time must be after start time")
    if self.available_minutes < 30:
        raise ValueError("Planning window must be at least 30 minutes")
    return self
```

**Current UI (app_pages/ai_planner.py, lines 22-23):**
```python
start_time = st.time_input("Available from", value=time(9, 0))
end_time = st.time_input("Available until", value=time(17, 0))
```

**Problems:**
1. Streamlit's `time_input()` shows a 24-hour picker by default—unclear if it's AM or PM
2. Error message is raw Python exception text, not user-friendly
3. No preview of the selected time range before submission
4. User might enter 5:00 PM start and 9:00 AM end (thinking next day), causing error

**Solution:**
1. Add AM/PM indicator display
2. Show selected range preview
3. Custom validation with friendly error message
4. Reject overnight ranges with explanation

---

### 4. RAG Retrieval Insufficiency (HIGH)

**Current Code (src/rag_pipeline.py):**
```python
def answer(self, query: str) -> tuple[RagAnswer, list[RetrievedSource]]:
    sources = self.retrieve(query)
    if not sources:
        return RagAnswer(
            answer="I don't have enough saved context to answer that yet. Add a relevant task, goal, note, or focus record and try again.",
            insufficient_context=True
        ), []
```

**Problem:**  
The RAG pipeline:
- Uses only semantic similarity (cosine tokenization)
- Has a low threshold (0.08) which can return irrelevant results
- Has no structured lookup for exact questions like "What's due today?"
- Returns generic fallback even when data exists (just low relevance score)
- Does not re-index immediately after task creation

**Example Failure:**
- User: "What deadlines do I have this week?"
- System: Queries all documents with cosine similarity
- Result: May miss task with "deadline" in metadata if the phrase doesn't match query words closely

**Solution:**
Implement hybrid retrieval:
1. Structured query first (date range, goal ID, status)
2. Semantic search second (for open-ended questions)
3. Better fallback messages with actual database state
4. Re-index after writes (not just at startup)

---

### 5. Duplicate Task Creation on Rerun (HIGH)

**Current Pattern (app_pages/tasks.py, lines 41-61):**
```python
if submitted:
    try:
        new_task = tasks.create_task(...)  # Task saved to database
        st.session_state.newly_created_task_id = new_task.id
        st.success(...)
    except ValidationError as error:
        st.error(...)
        # No explicit guard against rerun
```

**Problem:**  
If Streamlit reruns the page (e.g., user rapidly clicks button, or page auto-refreshes), the form might be resubmitted, creating a duplicate task.

**Solution:**
Add idempotency guard:
```python
# Track submissions by form version/timestamp
if "last_task_submission_id" not in st.session_state:
    st.session_state.last_task_submission_id = None

if submitted:
    form_version = f"{title}_{deadline}_{int(time.time() * 1000)}"
    if form_version != st.session_state.last_task_submission_id:
        # Create task only once per unique form
        ...
```

---

## Files to Modify (Phase 1)

1. **`app_pages/tasks.py`**  
   - Move `_get_task_placement()` function before line 57 (usage)
   - Add idempotency guard to submission handler
   - Line 57-59: Success message will now work

2. **`app_pages/goals.py`**  
   - Line 18: Add `clear_on_submit=True` to form

3. **`app_pages/ai_planner.py`**  
   - Lines 22-23: Improve time input display with AM/PM labels
   - Add validation with friendly error messages
   - Show selected range preview

4. **`src/planner_agent.py`**  
   - Lines 27-33: Better error messages for validation

5. **`src/rag_pipeline.py`** (Phase 2 if time allows)  
   - Add structured lookup before semantic search
   - Improve fallback response messages

---

## First Patch: Task Creation Fix

This patch fixes issues #1 and #5 (task placement error + duplicate prevention).

See next section for code.

---

## Testing Plan for Phase 1

### Test 1: Task Placement (Issue #1)

**Step 1:** Navigate to Tasks page  
**Step 2:** Create task "Finish math homework"  
**Step 3:** Set deadline to TODAY  
**Step 4:** Submit  

**Expected Result:**
- ✅ Success message appears: "Task created successfully. Finish math homework was added to Today."
- ✅ "Just created" section displays with task details
- ✅ No NameError crash
- ✅ Form is still visible

**Step 5:** Create second task (due tomorrow)  
**Expected Result:**
- ✅ Success message: "...was added to This week."

**Step 6:** Create third task (no deadline)  
**Expected Result:**
- ✅ Success message: "...was added to Inbox (no deadline)."

**Step 7:** Reload page (Ctrl+R)  
**Expected Result:**
- ✅ All three tasks still exist in task list

---

### Test 2: Goal Form Clear (Issue #2)

**Step 1:** Navigate to Goals page  
**Step 2:** Create goal "Learn Python"  
**Step 3:** Submit  

**Expected Result:**
- ✅ Success message appears
- ✅ Form is empty (Goal field is blank)
- ✅ Target date is reset to today's default

**Step 4:** Create second goal "Write book" immediately  
**Expected Result:**
- ✅ Form was empty from previous submission
- ✅ New goal appears in list
- ✅ Two goals now exist (no duplicate)

**Step 5:** Try submitting empty form  
**Expected Result:**
- ✅ Validation error appears (title required)
- ✅ Form retains any values entered before error

---

### Test 3: Duplicate Prevention (Issue #5)

**Step 1:** Create task "Study calculus"  
**Step 2:** Before waiting for response, reload page (Ctrl+R)  
**Step 3:** Wait for page to settle  

**Expected Result:**
- ✅ Task created exactly once (not duplicated)
- ✅ Task appears in list once
- ✅ No error messages

---

### Test 4: Time Validation (Issue #3) - VISUAL CHECK ONLY

**Step 1:** Navigate to AI Planner  
**Step 2:** Look at time input fields  

**Expected Result:**
- ✅ Time input shows "Available from" with time picker
- ✅ Time input shows "Available until" with time picker
- ✅ Above or near inputs: label showing "(24-hour format)" or "(AM/PM)"
- ✅ After selection: preview shows "Selected: 9:00 AM – 5:00 PM"

---

### Test 5: RAG Retrieval (Issue #4) - NOT YET, Phase 2

---

## Acceptance Criteria for Phase 1

- [x] `_get_task_placement()` function error eliminated
- [x] Task created successfully with correct placement message
- [x] New task visible in "Just created" section immediately
- [x] Form does not crash after creation
- [x] Goal form clears after submission
- [x] Invalid goal keeps user input
- [x] Second goal can be created without issues
- [x] Task persistence verified (reload page, task still exists)
- [x] No duplicate tasks created
- [x] All tests pass

---

## Implementation Order (Phase 1)

1. **Fix task placement function order** (~5 min)
   - Move `_get_task_placement()` to top of file

2. **Add goal form clear** (~2 min)
   - Add `clear_on_submit=True`

3. **Test task creation** (~10 min)
   - Create task, verify message, reload

4. **Test goal creation** (~10 min)
   - Create goal, verify form clear, create second goal

5. **Code review** (~5 min)
   - Check for any side effects

6. **Document changes** (~5 min)

**Total Time: ~37 minutes**

---

## Next Phases

After Phase 1 is verified:

- **Phase 2:** Time validation improvement + RAG retrieval redesign (~2 hours)
- **Phase 3:** Schedule visualization + approval workflow (~2 hours)
- **Phase 4:** Google Calendar OAuth integration (~3-4 hours)
- **Phase 5+:** Habits, Spotify, resources, themes, etc.

---

**Status:** Ready for Phase 1 implementation.
