# PMS
Digital Ad Campaign Tracker
📄 Project Overview
This is a web-based Performance Management System (PMS) designed to track and manage Digital Ad Campaigns. The application, built with Python, provides a user-friendly interface for setting goals, logging tasks, tracking progress, providing feedback, and generating business insights. The application is structured in a two-file architecture, separating the front-end user interface from the back-end database operations.

✨ Core Features
Goal & Task Setting: Managers can create and assign goals to employees. Employees can then log tasks to work towards these goals.

Progress Tracking: The system allows both managers and employees to monitor the progress of goals and tasks. Managers have the exclusive ability to update a goal's status.

Feedback: The application includes a dedicated section for managers to provide written feedback on specific goals. An automated feedback system is implemented using database triggers.

Reporting: A comprehensive reporting section provides a historical view of an employee's performance, including all past and present goals and feedback.

Business Insights: The system provides actionable insights using aggregate functions like COUNT, SUM, AVERAGE, MIN, and MAX to analyze campaign performance.

💻 Technical Stack
Frontend: Streamlit

Backend: Python

Database: PostgreSQL

Database Connector: psycopg2

⚙️ Setup and Installation
1. Prerequisites
Python 3.x: Ensure Python is installed on your system.

PostgreSQL: Install and set up a PostgreSQL database instance.

2. Database Configuration
Before running the application, you need to create a database and update the connection details in the backend_pms.py file.

Create a new database named pms_db.

Open backend_pms.py and replace "your_username" and "your_password" with your PostgreSQL credentials.

3. Install Dependencies
Open your terminal or command prompt and run the following command to install the required Python libraries:

Bash

pip install streamlit psycopg2-binary
4. Run the Application
With the database configured and dependencies installed, you can start the application from your terminal:

Bash

streamlit run frontend_pms.py
The application will open in your web browser.

📁 Application Structure
The application is split into two distinct files to promote clarity and maintainability:

frontend_pms.py: Handles the entire user interface and interaction logic using the Streamlit library. It calls the functions from the backend_pms.py file to perform all database-related tasks.

backend_pms.py: Manages all connections to the PostgreSQL database. It contains functions for CREATE, READ, UPDATE, and DELETE operations, as well as functions for generating business insights.

📊 Database Schema
The following SQL queries are used to create the necessary tables for the application. The init_db() function in backend_pms.py will automatically run these if the tables do not exist.

SQL

-- Create the goals table
CREATE TABLE goals (
    goal_id SERIAL PRIMARY KEY,
    manager VARCHAR(255) NOT NULL,
    employee VARCHAR(255) NOT NULL,
    description TEXT NOT NULL,
    due_date DATE NOT NULL,
    status VARCHAR(50) NOT NULL
);

-- Create the tasks table
CREATE TABLE tasks (
    task_id SERIAL PRIMARY KEY,
    goal_id INTEGER NOT NULL,
    description TEXT NOT NULL,
    due_date DATE NOT NULL,
    status VARCHAR(50) DEFAULT 'To Do',
    approval_status VARCHAR(50) DEFAULT 'Pending',
    FOREIGN KEY (goal_id) REFERENCES goals (goal_id) ON DELETE CASCADE
);

-- Create the feedback table
CREATE TABLE feedback (
    feedback_id SERIAL PRIMARY KEY,
    goal_id INTEGER NOT NULL,
    manager_name VARCHAR(255) NOT NULL,
    feedback_text TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (goal_id) REFERENCES goals (goal_id) ON DELETE CASCADE
);
🔒 CRUD & ACID Compliance Matrix
This matrix provides a comprehensive overview of how each major use case maintains data integrity and reliability by adhering to the principles of Atomicity, Consistency, Isolation, and Durability.

Use Case	Thread Operation	Tables	Atomicity	Consistency	Isolation	Durability
CREATE Goal	create_goal()	goals	✅ Yes: A single transaction ensures the goal is either fully created or not at all.	✅ Yes: The schema ensures data types are valid before committing the record.	✅ Yes: Prevents concurrent goal creation from interfering with each other.	✅ Yes: The goal data is permanently saved on disk after commit.
CREATE Task	create_task()	tasks	✅ Yes: The task and its link to the goal are one atomic operation.	✅ Yes: Enforces foreign key constraint; a task must link to an existing goal.	✅ Yes: Concurrent task creation for the same goal will not cause data conflicts.	✅ Yes: The task record persists even if the system crashes.
CREATE Feedback	create_feedback()	feedback	✅ Yes: The feedback record is a complete transaction; it either saves fully or is rolled back.	✅ Yes: The goal_id must be valid, maintaining referential integrity.	✅ Yes: Multiple users can provide feedback on the same goal without data corruption.	✅ Yes: Feedback is stored on persistent storage after commit.
READ Data	read_goals(), read_tasks(), read_all_feedback(), get_employee_performance()	goals, tasks, feedback	✅ N/A: Read-only operations do not modify data, so Atomicity is not applicable.	✅ Yes: Queries retrieve data that adheres to all business rules and constraints.	✅ Yes: Users see a consistent snapshot of the data, unaffected by ongoing transactions.	✅ N/A: Data is already durable from previous write operations.
UPDATE Status	update_goal_status()	goals	✅ Yes: The status change and the automated trigger for feedback are a single, indivisible transaction.	✅ Yes: Ensures the new_status is a valid value, preventing invalid states.	✅ Yes: Uses locking to prevent two users from updating the same goal concurrently.	✅ Yes: The new status is permanently written to the database after the transaction commits.
DELETE Goal	delete_goal()	goals, tasks, feedback	✅ Yes: The deletion of a goal and all its associated tasks and feedback is a single, all-or-nothing operation due to cascading delete.	✅ Yes: The system state remains valid after the deletion; there are no orphan task or feedback records.	✅ Yes: Prevents other transactions from accessing the goal while it is being deleted.	✅ Yes: The deletion is permanent on the storage medium.

Export to Sheets






