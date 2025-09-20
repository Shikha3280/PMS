import streamlit as st
import backend_pms

# Initialize the database and create tables
backend_pms.init_db()

st.set_page_config(
    page_title="Digital Ad Campaign Tracker",
    page_icon=":chart_with_upwards_trend:",
    layout="wide"
)

st.title("Digital Ad Campaign Tracker")
st.markdown("### Powered by Streamlit & PostgreSQL")

# Sidebar for navigation
st.sidebar.title("Navigation")
page = st.sidebar.radio("Go to", ["Goal Setting", "Progress Tracking", "Feedback", "Reporting", "Business Insights"])

if page == "Goal Setting":
    st.header("🎯 Goal & Task Setting")

    with st.expander("Create a New Goal"):
        with st.form("goal_form"):
            manager = st.text_input("Manager Name")
            employee = st.text_input("Employee Name")
            goal_description = st.text_area("Goal Description")
            due_date = st.date_input("Due Date")
            status = st.selectbox("Status", ["Draft", "In Progress", "Completed", "Cancelled"])
            submitted = st.form_submit_button("Add Goal")
            if submitted:
                backend_pms.create_goal(manager, employee, goal_description, due_date, status)
                st.success("Goal created successfully!")

    st.subheader("Existing Goals")
    goals = backend_pms.read_goals()
    if goals:
        for goal in goals:
            goal_id, manager, employee, description, due_date, status = goal
            st.write(f"**Goal ID:** {goal_id} | **Manager:** {manager} | **Employee:** {employee}")
            st.write(f"**Description:** {description}")
            st.write(f"**Due Date:** {due_date} | **Status:** {status}")
            
            with st.expander(f"Add/View Tasks for Goal ID {goal_id}"):
                with st.form(f"task_form_{goal_id}"):
                    task_description = st.text_area("Task Description")
                    task_due_date = st.date_input("Task Due Date")
                    submitted_task = st.form_submit_button("Add Task")
                    if submitted_task:
                        backend_pms.create_task(goal_id, task_description, task_due_date)
                        st.success("Task added successfully!")
                
                st.subheader("Current Tasks")
                tasks = backend_pms.read_tasks(goal_id)
                if tasks:
                    for task in tasks:
                        task_id, goal_id, description, due_date, status, approval = task
                        st.write(f"Task ID: {task_id} | Description: {description} | Due Date: {due_date} | Status: {status} | Approval: {approval}")
                else:
                    st.info("No tasks for this goal.")
            st.markdown("---")
    else:
        st.info("No goals found.")

elif page == "Progress Tracking":
    st.header("📈 Progress Tracking")
    st.subheader("Update Goal Status")
    
    goals = backend_pms.read_goals()
    if goals:
        goal_options = {f"Goal ID {g[0]} - {g[3][:30]}...": g[0] for g in goals}
        selected_goal_display = st.selectbox("Select Goal to Update", list(goal_options.keys()))
        selected_goal_id = goal_options[selected_goal_display]
        
        with st.form("update_goal_status_form"):
            new_status = st.selectbox("New Status", ["Draft", "In Progress", "Completed", "Cancelled"])
            submitted_update = st.form_submit_button("Update Status")
            if submitted_update:
                backend_pms.update_goal_status(selected_goal_id, new_status)
                st.success(f"Goal {selected_goal_id} status updated to {new_status}.")
    else:
        st.info("No goals to update.")
    
    st.subheader("View All Goals and Tasks")
    goals_with_tasks = backend_pms.read_all_goals_with_tasks()
    if goals_with_tasks:
        st.json(goals_with_tasks) # Display a nested JSON-like structure for clarity
    else:
        st.info("No goals and tasks to display.")
    
elif page == "Feedback":
    st.header("📝 Feedback")

    goals = backend_pms.read_goals()
    if goals:
        goal_options = {f"Goal ID {g[0]} - {g[3][:30]}...": g[0] for g in goals}
        selected_goal_display = st.selectbox("Select Goal to Provide Feedback", list(goal_options.keys()))
        selected_goal_id = goal_options[selected_goal_display]
        
        with st.form("feedback_form"):
            manager_name = st.text_input("Manager Name")
            feedback_text = st.text_area("Feedback")
            submitted_feedback = st.form_submit_button("Submit Feedback")
            if submitted_feedback:
                backend_pms.create_feedback(selected_goal_id, manager_name, feedback_text)
                st.success("Feedback submitted successfully!")
    
    st.subheader("Past Feedback")
    all_feedback = backend_pms.read_all_feedback()
    if all_feedback:
        for feedback in all_feedback:
            st.write(f"**Goal ID:** {feedback[1]} | **Manager:** {feedback[2]}")
            st.write(f"**Feedback:** {feedback[3]}")
            st.markdown("---")
    else:
        st.info("No feedback has been provided yet.")

elif page == "Reporting":
    st.header("📜 Performance Reporting")
    
    employees = backend_pms.get_distinct_employees()
    if employees:
        selected_employee = st.selectbox("Select an Employee", employees)
        st.subheader(f"Goals and Feedback for {selected_employee}")
        
        employee_performance = backend_pms.get_employee_performance(selected_employee)
        if employee_performance:
            st.json(employee_performance)
        else:
            st.info("No performance data found for this employee.")
    else:
        st.info("No employees found in the database.")
    
elif page == "Business Insights":
    st.header("📊 Business Insights")
    st.subheader("Key Metrics from Campaigns")

    # Insights using aggregate functions
    total_goals = backend_pms.get_total_goals()
    completed_goals = backend_pms.get_completed_goals()
    avg_tasks_per_goal = backend_pms.get_avg_tasks_per_goal()
    min_tasks_per_goal = backend_pms.get_min_tasks_per_goal()
    max_tasks_per_goal = backend_pms.get_max_tasks_per_goal()
    
    col1, col2, col3 = st.columns(3)
    col1.metric(label="Total Goals", value=total_goals)
    col2.metric(label="Completed Goals", value=completed_goals)
    col3.metric(label="Average Tasks per Goal", value=f"{avg_tasks_per_goal:.2f}")

    col4, col5, col6 = st.columns(3)
    col4.metric(label="Minimum Tasks per Goal", value=min_tasks_per_goal)
    col5.metric(label="Maximum Tasks per Goal", value=max_tasks_per_goal)