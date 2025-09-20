import psycopg2
import os

# Database connection details
DB_NAME = "pms"
DB_USER = "postgres"  # Replace with your PostgreSQL username
DB_PASS = "Shikha#03"  # Replace with your PostgreSQL password
DB_HOST = "localhost"
DB_PORT = "5432"

def get_db_connection():
    """Establishes a connection to the PostgreSQL database."""
    conn = None
    try:
        conn = psycopg2.connect(
            dbname=DB_NAME,
            user=DB_USER,
            password=DB_PASS,
            host=DB_HOST,
            port=DB_PORT
        )
        return conn
    except psycopg2.OperationalError as e:
        print(f"Error connecting to database: {e}")
        return None

def init_db():
    """Initializes the database by creating necessary tables if they don't exist."""
    conn = get_db_connection()
    if conn:
        cursor = conn.cursor()
        try:
            # Create goals table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS goals (
                    goal_id SERIAL PRIMARY KEY,
                    manager VARCHAR(255) NOT NULL,
                    employee VARCHAR(255) NOT NULL,
                    description TEXT NOT NULL,
                    due_date DATE NOT NULL,
                    status VARCHAR(50) NOT NULL
                );
            """)

            # Create tasks table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS tasks (
                    task_id SERIAL PRIMARY KEY,
                    goal_id INTEGER NOT NULL,
                    description TEXT NOT NULL,
                    due_date DATE NOT NULL,
                    status VARCHAR(50) DEFAULT 'To Do',
                    approval_status VARCHAR(50) DEFAULT 'Pending',
                    FOREIGN KEY (goal_id) REFERENCES goals (goal_id) ON DELETE CASCADE
                );
            """)

            # Create feedback table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS feedback (
                    feedback_id SERIAL PRIMARY KEY,
                    goal_id INTEGER NOT NULL,
                    manager_name VARCHAR(255) NOT NULL,
                    feedback_text TEXT NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (goal_id) REFERENCES goals (goal_id) ON DELETE CASCADE
                );
            """)

            # Automated feedback trigger (example)
            # This is a basic example. In a real application, triggers would be more complex.
            # To create a trigger, a function is needed first.
            cursor.execute("""
                CREATE OR REPLACE FUNCTION automated_feedback()
                RETURNS TRIGGER AS $$
                BEGIN
                    IF NEW.status = 'Completed' THEN
                        INSERT INTO feedback (goal_id, manager_name, feedback_text)
                        VALUES (NEW.goal_id, 'System', 'Goal has been marked as Completed. Great job!');
                    END IF;
                    RETURN NEW;
                END;
                $$ LANGUAGE plpgsql;
            """)

            cursor.execute("""
                DO $$
                BEGIN
                    IF NOT EXISTS (SELECT 1 FROM pg_trigger WHERE tgname = 'trg_automated_feedback') THEN
                        CREATE TRIGGER trg_automated_feedback
                        AFTER UPDATE OF status ON goals
                        FOR EACH ROW
                        EXECUTE FUNCTION automated_feedback();
                    END IF;
                END
                $$;
            """)
            
            conn.commit()
            print("Database initialized successfully!")
        except psycopg2.Error as e:
            print(f"Error during database initialization: {e}")
            conn.rollback()
        finally:
            cursor.close()
            conn.close()

# CRUD Operations for Goals
# ==============================================================================

def create_goal(manager, employee, description, due_date, status):
    """Creates a new goal record."""
    conn = get_db_connection()
    if conn:
        cursor = conn.cursor()
        try:
            cursor.execute("""
                INSERT INTO goals (manager, employee, description, due_date, status)
                VALUES (%s, %s, %s, %s, %s);
            """, (manager, employee, description, due_date, status))
            conn.commit()
        except psycopg2.Error as e:
            print(f"Error creating goal: {e}")
            conn.rollback()
        finally:
            cursor.close()
            conn.close()

def read_goals():
    """Retrieves all goals from the database."""
    conn = get_db_connection()
    if conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM goals ORDER BY goal_id;")
        goals = cursor.fetchall()
        cursor.close()
        conn.close()
        return goals
    return []

def update_goal_status(goal_id, new_status):
    """Updates the status of a specific goal."""
    conn = get_db_connection()
    if conn:
        cursor = conn.cursor()
        try:
            cursor.execute("""
                UPDATE goals SET status = %s WHERE goal_id = %s;
            """, (new_status, goal_id))
            conn.commit()
        except psycopg2.Error as e:
            print(f"Error updating goal status: {e}")
            conn.rollback()
        finally:
            cursor.close()
            conn.close()

def delete_goal(goal_id):
    """Deletes a goal and its associated tasks and feedback."""
    conn = get_db_connection()
    if conn:
        cursor = conn.cursor()
        try:
            cursor.execute("DELETE FROM goals WHERE goal_id = %s;", (goal_id,))
            conn.commit()
        except psycopg2.Error as e:
            print(f"Error deleting goal: {e}")
            conn.rollback()
        finally:
            cursor.close()
            conn.close()

# CRUD Operations for Tasks
# ==============================================================================

def create_task(goal_id, description, due_date):
    """Creates a new task for a given goal."""
    conn = get_db_connection()
    if conn:
        cursor = conn.cursor()
        try:
            cursor.execute("""
                INSERT INTO tasks (goal_id, description, due_date)
                VALUES (%s, %s, %s);
            """, (goal_id, description, due_date))
            conn.commit()
        except psycopg2.Error as e:
            print(f"Error creating task: {e}")
            conn.rollback()
        finally:
            cursor.close()
            conn.close()

def read_tasks(goal_id):
    """Retrieves all tasks for a specific goal."""
    conn = get_db_connection()
    if conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM tasks WHERE goal_id = %s ORDER BY task_id;", (goal_id,))
        tasks = cursor.fetchall()
        cursor.close()
        conn.close()
        return tasks
    return []

def read_all_goals_with_tasks():
    """Retrieves all goals with their nested tasks."""
    conn = get_db_connection()
    if conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM goals;")
        goals = cursor.fetchall()
        
        result = []
        for goal in goals:
            goal_id = goal[0]
            cursor.execute("SELECT * FROM tasks WHERE goal_id = %s;", (goal_id,))
            tasks = cursor.fetchall()
            goal_dict = {
                "goal_id": goal[0],
                "manager": goal[1],
                "employee": goal[2],
                "description": goal[3],
                "due_date": str(goal[4]),
                "status": goal[5],
                "tasks": [{"task_id": t[0], "description": t[2], "due_date": str(t[3]), "status": t[4]} for t in tasks]
            }
            result.append(goal_dict)
            
        cursor.close()
        conn.close()
        return result
    return []

# CRUD Operations for Feedback
# ==============================================================================

def create_feedback(goal_id, manager_name, feedback_text):
    """Creates a new feedback record."""
    conn = get_db_connection()
    if conn:
        cursor = conn.cursor()
        try:
            cursor.execute("""
                INSERT INTO feedback (goal_id, manager_name, feedback_text)
                VALUES (%s, %s, %s);
            """, (goal_id, manager_name, feedback_text))
            conn.commit()
        except psycopg2.Error as e:
            print(f"Error creating feedback: {e}")
            conn.rollback()
        finally:
            cursor.close()
            conn.close()

def read_all_feedback():
    """Retrieves all feedback records."""
    conn = get_db_connection()
    if conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM feedback ORDER BY created_at DESC;")
        all_feedback = cursor.fetchall()
        cursor.close()
        conn.close()
        return all_feedback
    return []

# Reporting Functionality
# ==============================================================================

def get_distinct_employees():
    """Retrieves a list of all distinct employee names."""
    conn = get_db_connection()
    if conn:
        cursor = conn.cursor()
        cursor.execute("SELECT DISTINCT employee FROM goals;")
        employees = [row[0] for row in cursor.fetchall()]
        cursor.close()
        conn.close()
        return employees
    return []

def get_employee_performance(employee_name):
    """Retrieves all goals and feedback for a specific employee."""
    conn = get_db_connection()
    if conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM goals WHERE employee = %s;", (employee_name,))
        goals = cursor.fetchall()

        performance_data = []
        for goal in goals:
            goal_id = goal[0]
            cursor.execute("SELECT * FROM tasks WHERE goal_id = %s;", (goal_id,))
            tasks = cursor.fetchall()
            cursor.execute("SELECT * FROM feedback WHERE goal_id = %s;", (goal_id,))
            feedback = cursor.fetchall()
            
            goal_info = {
                "goal_id": goal_id,
                "description": goal[3],
                "status": goal[5],
                "due_date": str(goal[4]),
                "tasks": [{"description": t[2], "status": t[4]} for t in tasks],
                "feedback": [{"manager": f[2], "text": f[3]} for f in feedback]
            }
            performance_data.append(goal_info)
        
        cursor.close()
        conn.close()
        return performance_data
    return []

# Business Insights with Aggregate Functions
# ==============================================================================

def get_total_goals():
    """Gets the total count of all goals."""
    conn = get_db_connection()
    if conn:
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM goals;")
        total = cursor.fetchone()[0]
        cursor.close()
        conn.close()
        return total
    return 0

def get_completed_goals():
    """Gets the count of goals with 'Completed' status."""
    conn = get_db_connection()
    if conn:
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM goals WHERE status = 'Completed';")
        completed = cursor.fetchone()[0]
        cursor.close()
        conn.close()
        return completed
    return 0

def get_avg_tasks_per_goal():
    """Calculates the average number of tasks per goal."""
    conn = get_db_connection()
    if conn:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT AVG(task_count) FROM (
                SELECT COUNT(task_id) AS task_count
                FROM tasks
                GROUP BY goal_id
            ) AS task_counts;
        """)
        avg = cursor.fetchone()[0] or 0.0 # Use 0.0 if no tasks exist to prevent NoneType error
        cursor.close()
        conn.close()
        return avg
    return 0.0

def get_min_tasks_per_goal():
    """Finds the minimum number of tasks for any goal."""
    conn = get_db_connection()
    if conn:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT MIN(task_count) FROM (
                SELECT COUNT(task_id) AS task_count
                FROM tasks
                GROUP BY goal_id
            ) AS task_counts;
        """)
        min_tasks = cursor.fetchone()[0] or 0
        cursor.close()
        conn.close()
        return min_tasks
    return 0

def get_max_tasks_per_goal():
    """Finds the maximum number of tasks for any goal."""
    conn = get_db_connection()
    if conn:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT MAX(task_count) FROM (
                SELECT COUNT(task_id) AS task_count
                FROM tasks
                GROUP BY goal_id
            ) AS task_counts;
        """)
        max_tasks = cursor.fetchone()[0] or 0
        cursor.close()
        conn.close()
        return max_tasks
    return 0