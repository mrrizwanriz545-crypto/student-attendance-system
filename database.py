import sqlite3
from datetime import datetime

DB_NAME = "attendance.db"


def get_connection():
    """Creates a thread-safe SQLite connection with WAL mode enabled."""
    conn = sqlite3.connect(DB_NAME, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL;")
    conn.execute("PRAGMA foreign_keys=ON;")
    return conn


def init_db():
    """Initializes the students and attendance tables if they do not exist."""
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            roll_no TEXT UNIQUE NOT NULL,
            name TEXT NOT NULL,
            department TEXT NOT NULL,
            created_at TEXT NOT NULL
        );
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS attendance (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL,
            date TEXT NOT NULL,
            status TEXT NOT NULL CHECK(status IN ('Present', 'Absent', 'Late')),
            updated_at TEXT NOT NULL,
            FOREIGN KEY (student_id) REFERENCES students(id) ON DELETE CASCADE,
            UNIQUE(student_id, date)
        );
    """)

    conn.commit()
    conn.close()


def add_student(roll_no, name, department):
    """Inserts a new student record into the database."""
    conn = get_connection()
    cursor = conn.cursor()
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    try:
        cursor.execute(
            "INSERT INTO students (roll_no, name, department, created_at) VALUES (?, ?, ?, ?)",
            (roll_no.strip(), name.strip(), department.strip(), now),
        )
        conn.commit()
        return True, "Student added successfully."
    except sqlite3.IntegrityError:
        return False, f"Roll number '{roll_no}' already exists."
    finally:
        conn.close()


def delete_student(student_id):
    """Deletes a student and cascades to their attendance records."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM students WHERE id = ?", (student_id,))
    conn.commit()
    conn.close()


def get_attendance_for_date(target_date):
    """Fetches all students joined with their attendance status for a given date."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        """
        SELECT 
            s.id,
            s.roll_no,
            s.name,
            s.department,
            COALESCE(a.status, 'Unmarked') AS status
        FROM students s
        LEFT JOIN attendance a 
            ON s.id = a.student_id AND a.date = ?
        ORDER BY s.roll_no ASC
        """,
        (target_date,),
    )
    rows = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return rows


def save_batch_attendance(target_date, records):
    """Atomically inserts or updates attendance statuses for multiple students."""
    conn = get_connection()
    cursor = conn.cursor()
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    try:
        for item in records:
            student_id = item.get("student_id")
            status = item.get("status")
            if status in ("Present", "Absent", "Late"):
                cursor.execute(
                    """
                    INSERT INTO attendance (student_id, date, status, updated_at)
                    VALUES (?, ?, ?, ?)
                    ON CONFLICT(student_id, date) DO UPDATE SET
                        status = excluded.status,
                        updated_at = excluded.updated_at
                    """,
                    (student_id, target_date, status, now),
                )
        conn.commit()
        return True, "Attendance saved successfully."
    except Exception as e:
        conn.rollback()
        return False, str(e)
    finally:
        conn.close()
