"""
crud.py - Database operations (Create, Read, Update, Delete) for Students and Attendance.

This file separates raw SQL query logic from the FastAPI routing handlers,
making the codebase easy to read, test, and maintain for beginners.
"""

import sqlite3
from datetime import date, datetime
from typing import List, Optional, Dict, Any
from database import get_db_connection
from models import StudentCreate, AttendanceItem


# ==========================================
# Student CRUD Operations
# ==========================================

def create_student(student_data: StudentCreate) -> Dict[str, Any]:
    """
    Inserts a new student into the students table.
    Raises sqlite3.IntegrityError if the roll_number is already registered.
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            """
            INSERT INTO students (name, roll_number, department, year)
            VALUES (?, ?, ?, ?)
            """,
            (student_data.name.strip(), student_data.roll_number.strip(), student_data.department.strip(), student_data.year.strip())
        )
        conn.commit()
        new_id = cursor.lastrowid
        return {
            "id": new_id,
            "name": student_data.name.strip(),
            "roll_number": student_data.roll_number.strip(),
            "department": student_data.department.strip(),
            "year": student_data.year.strip()
        }
    finally:
        conn.close()


def get_all_students(search: Optional[str] = None) -> List[Dict[str, Any]]:
    """
    Fetches all students, optionally filtered by a search query on name or roll_number.
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        if search and search.strip():
            query = """
                SELECT id, name, roll_number, department, year
                FROM students
                WHERE name LIKE ? OR roll_number LIKE ?
                ORDER BY name COLLATE NOCASE ASC
            """
            term = f"%{search.strip()}%"
            cursor.execute(query, (term, term))
        else:
            query = """
                SELECT id, name, roll_number, department, year
                FROM students
                ORDER BY name COLLATE NOCASE ASC
            """
            cursor.execute(query)

        rows = cursor.fetchall()
        return [dict(row) for row in rows]
    finally:
        conn.close()


def get_student_by_id(student_id: int) -> Optional[Dict[str, Any]]:
    """
    Retrieves a single student by primary key ID.
    Returns None if no matching student exists.
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            "SELECT id, name, roll_number, department, year FROM students WHERE id = ?",
            (student_id,)
        )
        row = cursor.fetchone()
        return dict(row) if row else None
    finally:
        conn.close()


def delete_student(student_id: int) -> bool:
    """
    Deletes a student by ID.
    Because SQLite foreign keys with ON DELETE CASCADE are enabled,
    associated attendance records are also cleaned up automatically.
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("DELETE FROM students WHERE id = ?", (student_id,))
        conn.commit()
        return cursor.rowcount > 0
    finally:
        conn.close()


# ==========================================
# Attendance CRUD Operations
# ==========================================

def save_or_update_attendance(record_date: str, records: List[AttendanceItem]) -> int:
    """
    Saves or updates daily attendance for a list of students.
    Uses SQLite's INSERT OR REPLACE to seamlessly create new records or update existing ones.
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    saved_count = 0
    try:
        for rec in records:
            # Check if student actually exists first
            cursor.execute("SELECT id FROM students WHERE id = ?", (rec.student_id,))
            if not cursor.fetchone():
                continue

            # Insert or update attendance for that specific student and date
            cursor.execute(
                """
                INSERT INTO attendance (student_id, date, status)
                VALUES (?, ?, ?)
                ON CONFLICT(student_id, date) DO UPDATE SET status = excluded.status
                """,
                (rec.student_id, record_date, rec.status)
            )
            saved_count += 1

        conn.commit()
        return saved_count
    finally:
        conn.close()


def get_attendance_by_date(record_date: str) -> List[Dict[str, Any]]:
    """
    Fetches all registered students alongside their marked status for the given date.
    If attendance has not been marked yet for a student on this date, status will be None.
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            """
            SELECT 
                s.id as student_id,
                s.name as student_name,
                s.roll_number,
                s.department,
                s.year,
                a.id as attendance_id,
                a.status,
                ? as date
            FROM students s
            LEFT JOIN attendance a ON s.id = a.student_id AND a.date = ?
            ORDER BY s.roll_number ASC
            """,
            (record_date, record_date)
        )
        rows = cursor.fetchall()
        return [dict(row) for row in rows]
    finally:
        conn.close()


# ==========================================
# Dashboard & Reports CRUD Operations
# ==========================================

def get_dashboard_stats() -> Dict[str, Any]:
    """
    Computes key system metrics for the dashboard:
    1. Total number of students
    2. Today's present students
    3. Today's absent students
    4. Overall system-wide attendance percentage
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    today_str = date.today().isoformat()
    try:
        # Total students
        cursor.execute("SELECT COUNT(*) as total FROM students")
        total_students = cursor.fetchone()["total"]

        # Today's Present
        cursor.execute(
            "SELECT COUNT(*) as present_count FROM attendance WHERE date = ? AND status = 'Present'",
            (today_str,)
        )
        today_present = cursor.fetchone()["present_count"]

        # Today's Absent
        cursor.execute(
            "SELECT COUNT(*) as absent_count FROM attendance WHERE date = ? AND status = 'Absent'",
            (today_str,)
        )
        today_absent = cursor.fetchone()["absent_count"]

        # Overall percentage across all attendance records
        cursor.execute("SELECT COUNT(*) as total_records FROM attendance")
        total_records = cursor.fetchone()["total_records"]

        cursor.execute("SELECT COUNT(*) as total_present FROM attendance WHERE status = 'Present'")
        total_present = cursor.fetchone()["total_present"]

        overall_percentage = round((total_present / total_records * 100), 1) if total_records > 0 else 0.0

        return {
            "total_students": total_students,
            "today_present": today_present,
            "today_absent": today_absent,
            "overall_percentage": overall_percentage,
            "today_date": today_str
        }
    finally:
        conn.close()


def get_student_report(student_id: int) -> Optional[Dict[str, Any]]:
    """
    Generates a detailed attendance report for a specific student,
    including total working days, present/absent days, percentage,
    and a weekly attendance history.
    """
    student = get_student_by_id(student_id)
    if not student:
        return None

    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        # Total days recorded for this student
        cursor.execute(
            "SELECT COUNT(*) as total_days FROM attendance WHERE student_id = ?",
            (student_id,)
        )
        total_days = cursor.fetchone()["total_days"]

        # Total Present days
        cursor.execute(
            "SELECT COUNT(*) as present_days FROM attendance WHERE student_id = ? AND status = 'Present'",
            (student_id,)
        )
        present_days = cursor.fetchone()["present_days"]

        # Total Absent days
        cursor.execute(
            "SELECT COUNT(*) as absent_days FROM attendance WHERE student_id = ? AND status = 'Absent'",
            (student_id,)
        )
        absent_days = cursor.fetchone()["absent_days"]

        # Attendance Percentage
        percentage = round((present_days / total_days * 100), 1) if total_days > 0 else 0.0

        # Weekly attendance report: last 7 attendance logs for this student
        cursor.execute(
            """
            SELECT date, status
            FROM attendance
            WHERE student_id = ?
            ORDER BY date DESC
            LIMIT 7
            """,
            (student_id,)
        )
        recent_records = cursor.fetchall()

        weekly_history = []
        for record in recent_records:
            record_date_str = record["date"]
            # Convert date string to weekday name (e.g. Monday, Tuesday)
            try:
                parsed_date = datetime.strptime(record_date_str, "%Y-%m-%d")
                day_name = parsed_date.strftime("%A")
            except ValueError:
                day_name = "Unknown"

            weekly_history.append({
                "date": record_date_str,
                "day_name": day_name,
                "status": record["status"]
            })

        return {
            "student_id": student["id"],
            "name": student["name"],
            "roll_number": student["roll_number"],
            "department": student["department"],
            "year": student["year"],
            "total_days": total_days,
            "present_days": present_days,
            "absent_days": absent_days,
            "percentage": percentage,
            "weekly_history": weekly_history
        }
    finally:
        conn.close()
