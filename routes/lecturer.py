from flask import Blueprint, render_template, redirect, url_for, flash, session
from functools import wraps
from database.db import get_db


lecturer_bp = Blueprint("lecturer", __name__, url_prefix="/lecturer")


# Protect lecturer routes
def lecturer_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):

        if "user_id" not in session:
            return redirect(url_for("auth.login"))

        if session.get("role") != "lecturer":
            flash("Access denied. Lecturers only.", "error")
            return redirect(url_for("dashboard.home"))

        return f(*args, **kwargs)

    return decorated_function


# LECTURER DASHBOARD
@lecturer_bp.route("/dashboard")
@lecturer_required
def dashboard():

    db = get_db()

    try:
        lecturer = db.execute("""
            SELECT *
            FROM lecturers
            WHERE user_id = ?
        """, (session["user_id"],)).fetchone()

        courses = []

        if not lecturer:
            flash("Lecturer profile not found.", "warning")

            return render_template(
                "lecturer/lecturer_dashboard.html",
                lecturer=None,
                courses=courses
            )

        courses = db.execute("""
            SELECT DISTINCT
                courses.course_id,
                courses.course_code,
                courses.course_name,
                courses.credit_hours
            FROM schedules
            JOIN courses
                ON schedules.course_id = courses.course_id
            WHERE schedules.lecturer_id = ?
            ORDER BY courses.course_code
        """, (lecturer["lecturer_id"],)).fetchall()

        return render_template(
            "lecturer/lecturer_dashboard.html",
            lecturer=lecturer,
            courses=courses
        )

    finally:
        db.close()


# LECTURER PROFILE
@lecturer_bp.route("/profile")
@lecturer_required
def profile():

    db = get_db()

    try:
        lecturer = db.execute("""
            SELECT
                lecturers.*,
                users.username,
                users.email
            FROM lecturers
            JOIN users
                ON lecturers.user_id = users.user_id
            WHERE lecturers.user_id = ?
        """, (session["user_id"],)).fetchone()

        if not lecturer:
            flash("Lecturer profile not found.", "warning")
            return redirect(url_for("lecturer.dashboard"))

        return render_template(
            "lecturer/profile.html",
            lecturer=lecturer
        )

    finally:
        db.close()


# REGISTERED STUDENTS
@lecturer_bp.route("/students")
@lecturer_required
def students():

    db = get_db()

    try:
        lecturer = db.execute("""
            SELECT lecturer_id
            FROM lecturers
            WHERE user_id = ?
        """, (session["user_id"],)).fetchone()

        if not lecturer:
            flash("Lecturer profile not found.", "warning")
            return redirect(url_for("lecturer.dashboard"))

        students = db.execute("""
            SELECT
                students.registration_number,
                students.first_name,
                students.last_name,
                students.department,
                students.year_of_study,
                registrations.semester,
                users.email,
                courses.course_code,
                courses.course_name,
                registrations.academic_year,
                registrations.status

            FROM schedules

            JOIN courses
                ON schedules.course_id = courses.course_id

            JOIN registrations
                ON registrations.course_id = courses.course_id
                AND registrations.academic_year = schedules.academic_year
                AND registrations.semester = schedules.semester

            JOIN students
                ON registrations.student_id = students.student_id

            JOIN users
                ON students.user_id = users.user_id

            WHERE schedules.lecturer_id = ?
            AND registrations.status = 'registered'

            ORDER BY students.registration_number
        """, (lecturer["lecturer_id"],)).fetchall()

        return render_template(
            "lecturer/students.html",
            students=students
        )

    finally:
        db.close()


# TEACHING TIMETABLE
@lecturer_bp.route("/timetable")
@lecturer_required
def timetable():

    db = get_db()

    try:
        lecturer = db.execute("""
            SELECT lecturer_id
            FROM lecturers
            WHERE user_id = ?
        """, (session["user_id"],)).fetchone()

        if not lecturer:
            flash("Lecturer profile not found.", "warning")
            return redirect(url_for("lecturer.dashboard"))

        schedules = db.execute("""
            SELECT
                courses.course_code,
                courses.course_name,
                schedules.day_of_week,
                schedules.start_time,
                schedules.end_time,
                schedules.classroom,
                schedules.semester,
                schedules.academic_year

            FROM schedules

            JOIN courses
                ON schedules.course_id = courses.course_id

            WHERE schedules.lecturer_id = ?

            ORDER BY schedules.day_of_week, schedules.start_time

        """, (lecturer["lecturer_id"],)).fetchall()

        return render_template(
            "lecturer/timetable.html",
            schedules=schedules
        )

    finally:
        db.close()