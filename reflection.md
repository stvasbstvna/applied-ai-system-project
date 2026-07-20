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

- What constraints does your scheduler consider (for example: time, priority, preferences)?
- How did you decide which constraints mattered most?

**b. Tradeoffs**

- Describe one tradeoff your scheduler makes.
- Why is that tradeoff reasonable for this scenario?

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

- What behaviors did you test?
- Why were these tests important?

**b. Confidence**

- How confident are you that your scheduler works correctly?
- What edge cases would you test next if you had more time?

---

## 5. Reflection

**a. What went well**

- What part of this project are you most satisfied with?

**b. What you would improve**

- If you had another iteration, what would you improve or redesign?

**c. Key takeaway**

- What is one important thing you learned about designing systems or working with AI on this project?
