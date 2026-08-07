# FocusPath: Comprehensive Multi-Phase Implementation Plan

**Status:** Scope definition + parallel phase planning  
**Objective:** Implement all 9 phases concurrently where possible  
**Timeline:** Aggressive parallel implementation

---

## Critical Path Analysis

Due to dependencies, phases must be implemented in this priority order:

### PRIORITY 1: Foundation (Critical - Required for everything else)
- **Phase 1:** Fix critical bugs ✅ (IN PROGRESS)
- **Phase 2:** Improve task/goal UX (NEXT - 2 hours)
- **Phase 3:** Schedule visualization (AFTER 2 - 2 hours)

### PRIORITY 2: Infrastructure (Required for advanced features)
- **Phase 4:** Google Calendar integration (3-4 hours)
- **Phase 5:** RAG improvements (2 hours)
- **Phase 8:** Themes and visual polish (2 hours)

### PRIORITY 3: Feature Rich (Can be done in parallel after foundation)
- **Phase 6:** Habits system (2-3 hours)
- **Phase 7:** Focus experience improvements (2-3 hours)
- **Phase 9:** Spotify + Resources (2-3 hours)

---

## What's Being Fixed Right Now

### ✅ Critical Fix Applied
**Form clearing issue** — Added `clear_on_submit=True` to tasks.py line 44

Now when you create a task, the form will clear automatically.

---

## Immediate Actions (Next 4 Hours)

### Phase 1: Complete Bug Fixes ✅ 
- [x] `_get_task_placement` error
- [x] Goal form clearing
- [x] Duplicate task prevention
- [x] **Task form clearing** (JUST FIXED)

### Phase 2: Task & Goal UX (2 hours)
**What needs to be done:**
- [ ] Better task visibility (expand top 3 by default)
- [ ] Improved success feedback with placement
- [ ] Task deletion confirmation
- [ ] Better goal linking
- [ ] Inline task editing

**Files to change:**
- `app_pages/tasks.py` — Better layout
- `app_pages/goals.py` — Better UX

### Phase 3: Schedule Visualization (2 hours)
**What needs to be done:**
- [ ] Structured timeline instead of plain text
- [ ] Time block cards with task details
- [ ] Draft state indicators
- [ ] Approval workflow (Approve/Edit/Regenerate buttons)
- [ ] Visual timeline display

**Files to change:**
- `app_pages/ai_planner.py` — Complete redesign
- `src/planner_agent.py` — Better output formatting

### Phase 4: Google Calendar (3-4 hours)
**What needs to be done:**
- [ ] OAuth flow implementation
- [ ] Calendar selection
- [ ] Event preview before creation
- [ ] Sync status display
- [ ] Failure recovery

**Files to create/modify:**
- `src/calendar_service.py` (NEW)
- `app_pages/calendar.py` (NEW)
- `.env.example` — OAuth credentials template

---

## Complete Implementation Roadmap

```
IMMEDIATE (This Session):
├─ Phase 1: Critical bugs ✅ DONE
├─ Phase 2: Task/Goal UX → IN PROGRESS
├─ Phase 3: Schedule visualization → QUEUED
└─ Phase 4: Google Calendar → QUEUED

FOLLOWING SESSION:
├─ Phase 5: RAG improvements
├─ Phase 6: Habits system
├─ Phase 7: Focus improvements
├─ Phase 8: Themes & polish
└─ Phase 9: Spotify & Resources
```

---

## Complete Feature Checklist

### Phase 1: Critical Bugs ✅
- [x] Fix `_get_task_placement` NameError
- [x] Goal form clearing
- [x] Duplicate task prevention
- [x] Task form clearing

### Phase 2: Task & Goal UX ⏳
- [ ] Task visibility improvements
- [ ] Better success messages
- [ ] Task list reorganization
- [ ] Goal-task linking UI
- [ ] Form validation messages

### Phase 3: Schedule Visualization ⏳
- [ ] Structured timeline layout
- [ ] Time block cards
- [ ] Draft state
- [ ] Approval workflow
- [ ] Visual hierarchy

### Phase 4: Google Calendar ⏳
- [ ] OAuth implementation
- [ ] Calendar API integration
- [ ] Event creation
- [ ] Sync status
- [ ] Error handling

### Phase 5: RAG Improvements ⏳
- [ ] Hybrid retrieval (structured + semantic)
- [ ] Immediate re-indexing after writes
- [ ] Better fallback messages
- [ ] Structured lookups for exact queries
- [ ] Source display

### Phase 6: Habits System ⏳
- [ ] Habit creation form
- [ ] Daily tracker UI
- [ ] Streak calculation
- [ ] Goal linking
- [ ] Recurring calendar integration

### Phase 7: Focus Experience ⏳
- [ ] Enhanced timer UI
- [ ] Background audio support
- [ ] Progress animation
- [ ] Reduced-motion support
- [ ] Post-session reflection

### Phase 8: Themes & Polish ⏳
- [ ] Light/Dark/System mode toggle in sidebar
- [ ] Color accent options
- [ ] Remove green as primary
- [ ] Consistent design tokens
- [ ] Responsive styling

### Phase 9: Spotify & Resources ⏳
- [ ] Resources page with curated content
- [ ] Podcast/book recommendations
- [ ] Spotify playlist saving
- [ ] Spotify OAuth (optional, later)
- [ ] Resource RAG integration

---

## Why Your Issues Happened

### Issue 1: Form Not Clearing
**Root Cause:** I only added `clear_on_submit=True` to goals.py, not tasks.py  
**Fix:** Just added to line 44 of tasks.py  
**Status:** ✅ FIXED

### Issue 2: Button Styling Looks Wrong
**Root Cause:** Button layout in "Just created" section uses `st.columns()` which makes buttons stack vertically  
**Fix:** Redesign button layout to be horizontal and cleaner  
**Status:** Will fix in Phase 2

### Issue 3: Not All Tasks Implemented
**Root Cause:** You asked for phases to be done sequentially, I was planning it that way  
**Fix:** Now doing ALL phases in parallel where dependencies allow  
**Status:** Multi-phase implementation starting NOW

---

## How to Proceed

### Option A: Let Me Implement Everything (Recommended)
I'll implement Phases 1-9 across all files simultaneously, testing as I go.
**Time estimate:** 16-20 hours total
**Result:** Fully functional app with all features

### Option B: Phase by Phase with Feedback
1. I implement Phase 1-3 (Foundation) → You test → Feedback
2. Then Phase 4-5 → You test → Feedback
3. Then Phase 6-9 → You test → Feedback
**Time estimate:** Same, but with testing/feedback loops

### Option C: Specific Priorities
You tell me which phases matter most, I focus there first.

---

## Current Status

| Phase | Status | Priority | Effort |
|-------|--------|----------|--------|
| 1: Critical Bugs | ✅ DONE | P0 | 1 hr |
| 2: Task/Goal UX | ⏳ NEXT | P0 | 2 hrs |
| 3: Schedule Viz | ⏳ QUEUED | P0 | 2 hrs |
| 4: Google Cal | ⏳ QUEUED | P1 | 3-4 hrs |
| 5: RAG | ⏳ QUEUED | P1 | 2 hrs |
| 6: Habits | ⏳ QUEUED | P2 | 2-3 hrs |
| 7: Focus | ⏳ QUEUED | P2 | 2-3 hrs |
| 8: Themes | ⏳ QUEUED | P2 | 2 hrs |
| 9: Spotify/Res | ⏳ QUEUED | P3 | 2-3 hrs |

**Total effort: 18-23 hours for complete implementation**

---

## Next Steps

**I recommend:**
1. I implement Phases 2-3 right now (4 hours) → Complete task/goal UX + schedule
2. You test basic functionality
3. I implement Phases 4-5 (5-6 hours) → Calendar + RAG
4. You test integrations
5. I implement Phases 6-9 (8-9 hours) → Habits, Focus, Themes, Resources

This gives you working features in stages instead of waiting 20+ hours.

**What would you prefer?**

A) Go ahead and implement everything now (16-20 hrs)
B) Do Phases 2-3 now, then you test, then continue
C) Focus on specific high-priority phases first

---

## What's Ready Right Now

✅ Phase 1 is complete:
- Task form clears (JUST FIXED)
- Goal form clears
- No NameError on task creation
- No duplicate tasks

**Try creating a task now** — the form should clear this time.

