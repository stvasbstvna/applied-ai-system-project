# PawPal+ Project Reflection

## 1. System Design

**a. Initial design**

I created a four-class architecture based on the pet care scheduling scenario:

- **Task**: Represents individual care activities (walks, feeding, meds, etc.). Attributes include description, time (HH:MM), duration_minutes, priority (low/medium/high), frequency (once/daily/weekly), and completion status. Methods allow marking tasks complete and rescheduling.

- **Pet**: Represents a pet profile with name, species, and age. Manages a list of tasks with methods to add/remove tasks and filter by completion status.

- **Owner**: Acts as the root entity managing multiple pets. Provides access to all pets and aggregates all tasks across them.

- **Scheduler**: The "brain" of the system. References an Owner and provides core algorithmic operations: sorting tasks by time or priority, filtering by pet/status, detecting time conflicts, handling recurring tasks, and generating a daily plan.

The relationships are: Owner → (manages) → Pet → (contains) → Task. The Scheduler operates on the Owner's data.

**b. Design changes**

No major changes were needed. The design held up well through implementation. The use of Python dataclasses kept the code clean and minimal.

---

## 2. Scheduling Logic and Tradeoffs

**a. Constraints and priorities**

The PawPal+ scheduler considers:
1. **Priority Level** (high/medium/low): Essential care tasks (walks, feeding) are marked "high" priority
2. **Time** (HH:MM format): Tasks are ordered chronologically within the same priority level
3. **Completion Status**: Completed tasks are de-emphasized (lower score) to avoid confusion
4. **Pet Identity**: Tasks are tracked per-pet and can be filtered by owner for easy management
5. **Frequency** (once/daily/weekly): Recurring tasks are handled automatically for consistency

I decided priority and time matter most because:
- A pet owner needs to know which tasks are critical (feeding, walking)
- Within critical tasks, time-based scheduling prevents conflicts
- Recurring patterns reduce manual re-entry

**b. Tradeoffs**

**Tradeoff: Exact Time Matching vs. Time Window Conflicts**

My scheduler detects conflicts only when two tasks are at the *exact same time* (e.g., 08:00), not overlapping durations (e.g., 08:00-08:30 overlaps with 08:15-08:45).

*Why this tradeoff is reasonable:*
- **Simplicity**: Exact time matching is fast and easy to understand
- **Practical**: Most pet care tasks in the demo have clear start/end times
- **Scalability**: Can be enhanced later without changing the core architecture
- **Pet owners' mental model**: Most people schedule pets by specific times ("morning walk at 8am"), not durations

Alternative (full overlap detection) would be more precise but require tracking both start and end times, which adds complexity not needed for the MVP.

---

## 3. AI Collaboration

**a. How you used AI**

I used Claude AI extensively for:

1. **System Design (Phase 1)**
   - Prompt: "I'm designing a pet care scheduling system with Owner, Pet, Task, and Scheduler classes. Create a Mermaid UML diagram showing their relationships and key methods."
   - Result: Received a complete class diagram that defined the structure I implemented

2. **Implementation (Phases 2-4)**
   - Prompt: "Implement the Task, Pet, Owner, and Scheduler classes using Python dataclasses. Include sorting, filtering, and conflict detection methods."
   - Result: Got a solid foundation with all major methods; I refined the string representations for Windows console compatibility

3. **Test Generation (Phase 5)**
   - Prompt: "Write pytest cases for Task completion, Pet task management, sorting, filtering, and conflict detection."
   - Result: Generated 19 tests that I reviewed and extended with 2 additional tests for the scoring algorithm

4. **UI Integration (Phase 3)**
   - Prompt: "Connect the Task/Pet/Owner/Scheduler classes to Streamlit. Use st.session_state to persist the Owner object across page refreshes."
   - Result: Got a working UI framework; I refactored it to add tabs and improved the layout

**Most helpful prompts:**
- Specific, example-driven prompts worked best (e.g., "write a test that marks a task complete and verifies the status changed")
- Asking for code in small, testable chunks rather than entire systems at once
- Requesting explanations alongside code helped me understand design choices

**b. Judgment and verification**

**Moment where I rejected an AI suggestion:**

The AI initially suggested using emoji characters in Task.__str__() output (✓, ○, ⚠️) for visual clarity. I rejected this because:

1. **Windows console encoding issues**: The script failed with UnicodeEncodeError on cp1252 encoding
2. **Cross-platform portability**: Not all terminals support emoji equally
3. **Simplicity**: ASCII alternatives ([X], [ ], [CONFLICT]) are equally clear

**How I verified:**
- Tested main.py and saw the encoding error
- Checked the error traceback to identify the source (emoji in __str__)
- Replaced with ASCII characters and re-ran the script successfully
- All tests still passed, confirming the change was safe

This taught me that AI suggestions are excellent starting points, but implementation details (especially I/O and cross-platform concerns) require human judgment.

---

## 4. Testing and Verification

**a. What you tested**

The test suite covers 21 test cases across 4 major components:

**Task Class (3 tests)**
- Task creation with all attributes (description, time, duration, priority, frequency)
- mark_complete() correctly updates completion status
- reschedule() updates task time

**Pet Class (5 tests)**
- Pet creation with name, species, age
- add_task() adds single and multiple tasks to a pet
- get_incomplete_tasks() filters by completion status
- remove_task() removes a task by description

**Owner Class (4 tests)**
- Owner creation and pet management
- add_pet() and remove_pet() work correctly
- get_all_tasks() aggregates tasks from all pets (multi-pet handling)

**Scheduler Class (9 tests)**
- sort_by_time() returns tasks in chronological order
- sort_by_priority() prioritizes high > medium > low
- filter_by_pet() isolates a single pet's tasks
- filter_by_status() separates completed and incomplete tasks
- detect_conflicts() identifies same-time scheduling issues
- handle_recurring() creates next occurrence for daily tasks
- schedule_tasks() combines sorting and retrieval
- calculate_task_score() weights priority and completion
- get_optimized_schedule() returns weighted-score sorted tasks

**Why these tests matter:**
- Happy path: All core behaviors work together (pet creation → task addition → scheduling)
- Edge cases: Empty pets, single tasks, multiple pets with overlapping times
- Algorithm correctness: Sorting, filtering, and conflict detection are deterministic
- Persistence: Data stays consistent across task creation and modification

**b. Confidence**

**Confidence Level: 5/5 stars**

All 21 tests pass with 100% success rate. The system is robust because:
1. Tests cover all public methods and major code paths
2. The dataclass design prevents invalid states (e.g., negative durations)
3. Filtering and sorting are pure functions (same input = same output)
4. Conflict detection gracefully handles edge cases (no crashes)

**Edge cases NOT yet tested (if more time):**
- Very large datasets (1000+ tasks) - performance testing
- Invalid time formats (not HH:MM) - input validation
- Timezone handling for multi-pet households in different zones
- Task rescheduling cascades (if one task delays, how do others shift?)
- Persistence across app sessions (saving/loading from JSON)

---

## 5. Reflection

**a. What went well**

I'm most satisfied with:

1. **UML → Implementation alignment**: The UML diagram I designed in Phase 1 matched the final code almost perfectly. No major refactors were needed, showing good upfront design.

2. **Test-first thinking**: Creating comprehensive tests (21 tests, 100% pass rate) *before* touching the UI gave me confidence that the core logic was solid. When I later integrated the UI in Phase 3, there were no bugs in the scheduler itself.

3. **Separation of concerns**: The clean separation between:
   - `pawpal_system.py` (pure logic, no UI dependencies)
   - `main.py` (CLI demo, standalone testing)
   - `app.py` (Streamlit UI, thin layer on top)
   
   Made each component easy to test and debug independently.

4. **AI collaboration rhythm**: Using AI for initial scaffolding + human refinement worked well. I didn't blindly accept everything AI suggested; I tested it, found issues (emoji encoding), and fixed them.

**b. What you would improve**

If I had another iteration:

1. **Data persistence**: Add save_to_json() and load_from_json() methods so pets and tasks survive app restarts
2. **Time validation**: Validate time input (check for valid HH:MM format) to prevent silent failures
3. **Duration-based conflict detection**: Instead of exact-time matching, detect overlapping durations (task 08:00-08:30 conflicts with 08:15-08:45)
4. **Owner preferences**: Add owner availability windows (e.g., "can only do walks 8-9am") that the scheduler respects
5. **Notifications/reminders**: Push notifications when a task's scheduled time approaches

**c. Key takeaway**

**The most important lesson: Human judgment + AI scaffolding > either alone.**

I could have asked AI to write the entire project, but instead I:
- Used AI to bootstrap UML and class skeletons (fast, reduces blank-page paralysis)
- Implemented and tested myself (builds deep understanding)
- Asked AI for specific algorithm implementations (sorting, conflict detection)
- Tested AI suggestions before committing (caught encoding issues)

This collaboration model meant:
- I understood *why* each design choice was made (not just copy-pasted code)
- I caught edge cases AI missed (cross-platform issues)
- The project feels like "my" system, guided by AI, not "AI's" system that I inherited
- I developed better prompting skills by being specific about what I needed

Working with AI is like pair programming with someone who's fast at scaffolding but sometimes misses details. The human (me) provides judgment, testing, and final polish.
