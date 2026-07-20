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

- How did you use AI tools during this project (for example: design brainstorming, debugging, refactoring)?
- What kinds of prompts or questions were most helpful?

**b. Judgment and verification**

- Describe one moment where you did not accept an AI suggestion as-is.
- How did you evaluate or verify what the AI suggested?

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

- What part of this project are you most satisfied with?

**b. What you would improve**

- If you had another iteration, what would you improve or redesign?

**c. Key takeaway**

- What is one important thing you learned about designing systems or working with AI on this project?
