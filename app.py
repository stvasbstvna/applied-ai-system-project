import streamlit as st
from pawpal_system import Owner, Pet, Task, Scheduler

st.set_page_config(page_title="PawPal+", page_icon=".", layout="wide")

st.title("PawPal+ - Pet Care Scheduler")

st.markdown(
    """
Welcome to **PawPal+**, your pet care planning assistant. Create pets, schedule care tasks,
and get an organized daily plan prioritized by importance and time.
"""
)

# Initialize session state
if "owner" not in st.session_state:
    st.session_state.owner = Owner("Pet Owner")
if "scheduler" not in st.session_state:
    st.session_state.scheduler = Scheduler(st.session_state.owner)

owner = st.session_state.owner
scheduler = st.session_state.scheduler

# Sidebar: Owner and Pet Management
st.sidebar.header("Owner & Pet Setup")
owner.name = st.sidebar.text_input("Owner name", value=owner.name)

st.sidebar.subheader("Add a Pet")
col1, col2, col3 = st.sidebar.columns([1, 1, 1])
with col1:
    pet_name = st.text_input("Pet name", key="pet_name_input")
with col2:
    species = st.selectbox("Species", ["dog", "cat", "rabbit", "bird", "other"], key="species_select")
with col3:
    age = st.number_input("Age", min_value=0, max_value=30, value=1, key="age_input")

if st.sidebar.button("Add Pet"):
    if pet_name:
        new_pet = Pet(pet_name, species, age)
        owner.add_pet(new_pet)
        st.sidebar.success(f"Added {pet_name}!")

# Display current pets
if owner.get_pets():
    st.sidebar.subheader("Your Pets")
    for pet in owner.get_pets():
        st.sidebar.write(f"- {pet.name} ({pet.species}, age {pet.age})")
else:
    st.sidebar.info("No pets yet. Add one above!")

# Main content: Task Management
st.header("Task Management")

if owner.get_pets():
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        selected_pet = st.selectbox(
            "Select a pet",
            [pet.name for pet in owner.get_pets()],
            key="pet_select"
        )

    with col2:
        task_desc = st.text_input("Task description", value="Morning walk", key="task_desc")

    with col3:
        task_time = st.text_input("Time (HH:MM)", value="08:00", key="task_time")

    with col4:
        task_priority = st.selectbox("Priority", ["low", "medium", "high"], key="task_priority")

    col1, col2, col3 = st.columns([1, 1, 4])
    with col1:
        duration = st.number_input("Duration (min)", min_value=1, max_value=240, value=30, key="duration")
    with col2:
        frequency = st.selectbox("Frequency", ["once", "daily", "weekly"], key="frequency")
    with col3:
        if st.button("Add Task to Pet"):
            pet = next((p for p in owner.get_pets() if p.name == selected_pet), None)
            if pet:
                new_task = Task(task_desc, task_time, duration, task_priority, frequency)
                pet.add_task(new_task)
                st.success(f"Added '{task_desc}' to {selected_pet}!")

else:
    st.info("Add a pet first to start creating tasks.")

st.divider()

# Display tasks and schedule
if owner.get_all_tasks():
    # Tabs for different views
    tab1, tab2, tab3, tab4 = st.tabs(["Schedule by Priority", "Schedule by Time", "By Pet", "Conflicts"])

    with tab1:
        st.subheader("Daily Schedule (Sorted by Priority)")
        tasks = scheduler.sort_by_priority(owner.get_all_tasks())
        for task in tasks:
            status_icon = "[DONE]" if task.completed else "[TODO]"
            col1, col2, col3, col4, col5 = st.columns([1, 1, 2, 2, 1])
            with col1:
                st.write(status_icon)
            with col2:
                st.write(f"**{task.time}**")
            with col3:
                st.write(task.description)
            with col4:
                st.write(f"Priority: {task.priority.upper()}")
            with col5:
                st.write(f"{task.duration_minutes}m")

    with tab2:
        st.subheader("Daily Schedule (Sorted by Time)")
        tasks = scheduler.sort_by_time(owner.get_all_tasks())
        task_display = []
        for task in tasks:
            status = "DONE" if task.completed else "TODO"
            task_display.append({
                "Status": status,
                "Time": task.time,
                "Task": task.description,
                "Duration": f"{task.duration_minutes}m",
                "Priority": task.priority.upper()
            })
        st.dataframe(task_display, use_container_width=True)

    with tab3:
        st.subheader("Tasks by Pet")
        for pet in owner.get_pets():
            with st.expander(f"{pet.name} ({len(pet.get_tasks())} tasks)", expanded=False):
                if pet.get_tasks():
                    pet_tasks = scheduler.sort_by_time(pet.get_tasks())
                    for task in pet_tasks:
                        col1, col2 = st.columns([3, 1])
                        with col1:
                            st.write(f"[{task.time}] {task.description} ({task.duration_minutes}m) - {task.priority}")
                        with col2:
                            if st.button("Complete", key=f"complete_{id(task)}"):
                                task.mark_complete()
                                st.rerun()
                else:
                    st.write("No tasks for this pet yet.")

    with tab4:
        st.subheader("Schedule Conflicts")
        conflicts = scheduler.detect_conflicts(owner.get_all_tasks())
        if conflicts:
            for conflict in conflicts:
                st.warning(conflict)
        else:
            st.success("No scheduling conflicts detected!")

else:
    st.info("Add tasks to see your schedule.")
