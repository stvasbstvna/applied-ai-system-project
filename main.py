"""Demo script showcasing PawPal+ system functionality."""

from pawpal_system import Owner, Pet, Task, Scheduler


def main():
    # Create owner
    owner = Owner("Jordan")
    print(f"[CREATED] {owner}\n")

    # Create pets
    mochi = Pet("Mochi", "Golden Retriever", 3)
    luna = Pet("Luna", "Cat", 2)
    owner.add_pet(mochi)
    owner.add_pet(luna)
    print(f"Pets: {', '.join(str(p) for p in owner.get_pets())}\n")

    # Add tasks to Mochi
    mochi.add_task(Task("Morning walk", "08:00", 30, "high", "daily"))
    mochi.add_task(Task("Breakfast", "08:30", 10, "high", "daily"))
    mochi.add_task(Task("Playtime", "10:00", 20, "medium", "daily"))
    mochi.add_task(Task("Afternoon walk", "14:00", 30, "high", "daily"))
    mochi.add_task(Task("Training session", "16:00", 15, "medium", "weekly"))
    mochi.add_task(Task("Dinner", "18:00", 10, "high", "daily"))

    # Add tasks to Luna
    luna.add_task(Task("Feeding", "08:00", 5, "high", "daily"))
    luna.add_task(Task("Litter box cleaning", "12:00", 5, "high", "daily"))
    luna.add_task(Task("Play session", "15:00", 15, "medium", "daily"))
    luna.add_task(Task("Feeding", "18:00", 5, "high", "daily"))

    # Create scheduler
    scheduler = Scheduler(owner)

    # Display all tasks (sorted by time)
    print("=" * 60)
    print("ALL TASKS (Sorted by Time):")
    print("=" * 60)
    for task in scheduler.sort_by_time(owner.get_all_tasks()):
        print(f"  {task}")
    print()

    # Display tasks sorted by priority
    print("=" * 60)
    print("TASKS SORTED BY PRIORITY (High > Medium > Low):")
    print("=" * 60)
    for task in scheduler.sort_by_priority(owner.get_all_tasks()):
        print(f"  {task}")
    print()

    # Display tasks by pet
    print("=" * 60)
    print("MOCHI'S TASKS:")
    print("=" * 60)
    for task in scheduler.sort_by_time(scheduler.filter_by_pet(owner.get_all_tasks(), "Mochi")):
        print(f"  {task}")
    print()

    print("=" * 60)
    print("LUNA'S TASKS:")
    print("=" * 60)
    for task in scheduler.sort_by_time(scheduler.filter_by_pet(owner.get_all_tasks(), "Luna")):
        print(f"  {task}")
    print()

    # Display incomplete tasks
    print("=" * 60)
    print("INCOMPLETE TASKS:")
    print("=" * 60)
    incomplete = scheduler.filter_by_status(owner.get_all_tasks(), False)
    for task in scheduler.sort_by_time(incomplete):
        print(f"  {task}")
    print()

    # Demonstrate task completion
    print("=" * 60)
    print("MARKING MOCHI'S MORNING WALK AS COMPLETE:")
    print("=" * 60)
    morning_walk = mochi.get_tasks()[0]
    print(f"  Before: {morning_walk}")
    morning_walk.mark_complete()
    print(f"  After:  {morning_walk}")
    print()

    # Check for conflicts (none in this case)
    print("=" * 60)
    print("CHECKING FOR TIME CONFLICTS:")
    print("=" * 60)
    conflicts = scheduler.detect_conflicts(owner.get_all_tasks())
    if conflicts:
        for conflict in conflicts:
            print(f"  {conflict}")
    else:
        print("  [OK] No conflicts detected!")
    print()

    # Demonstrate recurring task
    print("=" * 60)
    print("RECURRING TASK EXAMPLE:")
    print("=" * 60)
    daily_task = Task("Feeding", "08:00", 5, "high", "daily")
    print(f"  Original: {daily_task.time}")
    next_task = scheduler.handle_recurring(daily_task)
    print(f"  Next occurrence: {next_task.time}")
    print()

    # Generate daily plan
    print("=" * 60)
    print("DAILY PLAN:")
    print("=" * 60)
    print(scheduler.get_daily_plan())


if __name__ == "__main__":
    main()
