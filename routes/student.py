from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from database.db import get_db


student_bp = Blueprint("student", __name__, url_prefix="/student")


# STUDENT DASHBOARD
@student_bp.route("/dashboard")
def dashboard():

    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    db = get_db()

    try:
        student = db.execute(
            "SELECT * FROM students WHERE user_id = ?",
            (session["user_id"],)
        ).fetchone()

        if not student:
            return redirect(url_for("student.complete_profile"))

        return render_template(
            "student/student_dashboard.html",
            student=student
        )

    finally:
        db.close()


# COMPLETE STUDENT PROFILE
@student_bp.route("/complete-profile", methods=["GET", "POST"])
def complete_profile():

    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    db = get_db()

    try:
        if request.method == "POST":

            registration_number = request.form["registration_number"]
            first_name = request.form["first_name"]
            last_name = request.form["last_name"]
            phone_number = request.form["phone_number"]
            department = request.form["department"]
            year_of_study = request.form["year_of_study"]
            semester = request.form["semester"]

            db.execute("""
                INSERT INTO students
                (user_id, registration_number, first_name, last_name,
                 phone_number, department, year_of_study, semester)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                session["user_id"],
                registration_number,
                first_name,
                last_name,
                phone_number,
                department,
                year_of_study,
                semester
            ))

            db.commit()

            flash("Profile completed successfully!", "success")

            return redirect(url_for("student.dashboard"))

        return render_template("student/profile.html")

    finally:
        db.close()


# VIEW STUDENT PROFILE
@student_bp.route("/profile")
def view_profile():

    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    db = get_db()

    try:
        student = db.execute(
            "SELECT * FROM students WHERE user_id = ?",
            (session["user_id"],)
        ).fetchone()

        if not student:
            return redirect(url_for("student.complete_profile"))

        return render_template(
            "student/view_profile.html",
            student=student
        )

    finally:
        db.close()


# EDIT STUDENT PROFILE
@student_bp.route("/edit-profile", methods=["GET", "POST"])
def edit_profile():

    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    db = get_db()

    try:
        student = db.execute(
            "SELECT * FROM students WHERE user_id = ?",
            (session["user_id"],)
        ).fetchone()

        if not student:
            return redirect(url_for("student.complete_profile"))

        if request.method == "POST":

            phone_number = request.form["phone_number"]
            department = request.form["department"]
            year_of_study = request.form["year_of_study"]
            semester = request.form["semester"]

            db.execute("""
                UPDATE students
                SET phone_number = ?,
                    department = ?,
                    year_of_study = ?,
                    semester = ?
                WHERE user_id = ?
            """, (
                phone_number,
                department,
                year_of_study,
                semester,
                session["user_id"]
            ))

            db.commit()

            flash("Profile updated successfully!", "success")

            return redirect(url_for("student.view_profile"))

        return render_template(
            "student/edit_profile.html",
            student=student
        )

    finally:
        db.close()


# VIEW AVAILABLE COURSES
@student_bp.route("/courses")
def available_courses():

    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    db = get_db()

    try:
        student = db.execute(
            "SELECT * FROM students WHERE user_id = ?",
            (session["user_id"],)
        ).fetchone()

        if not student:
            return redirect(url_for("student.complete_profile"))

        courses = db.execute("""
            SELECT *
            FROM courses
            ORDER BY course_code
        """).fetchall()

        return render_template(
            "student/available_courses.html",
            student=student,
            courses=courses
        )

    finally:
        db.close()


# STUDENT CLASS TIMETABLE
@student_bp.route("/timetable")
def timetable():

    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    db = get_db()

    try:
        student = db.execute("""
            SELECT student_id
            FROM students
            WHERE user_id = ?
        """, (session["user_id"],)).fetchone()

        if not student:
            return redirect(url_for("student.complete_profile"))

        schedules = db.execute("""
            SELECT
                courses.course_code,
                courses.course_name,
                schedules.day_of_week,
                schedules.start_time,
                schedules.end_time,
                schedules.classroom,
                schedules.semester,
                schedules.academic_year,
                lecturers.first_name AS lecturer_first_name,
                lecturers.last_name AS lecturer_last_name

            FROM registrations

            JOIN schedules
                ON registrations.course_id = schedules.course_id
                AND registrations.academic_year = schedules.academic_year
                AND registrations.semester = schedules.semester

            JOIN courses
                ON schedules.course_id = courses.course_id

            JOIN lecturers
                ON schedules.lecturer_id = lecturers.lecturer_id

            WHERE registrations.student_id = ?
            AND registrations.status = 'registered'

            ORDER BY schedules.day_of_week, schedules.start_time

        """, (student["student_id"],)).fetchall()

        return render_template(
            "student/timetable.html",
            schedules=schedules
        )

    finally:
        db.close()


# STUDENT ACADEMIC RECORDS
@student_bp.route("/academic-records")
def academic_records():

    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    db = get_db()

    try:
        student = db.execute("""
            SELECT student_id
            FROM students
            WHERE user_id = ?
        """, (session["user_id"],)).fetchone()

        if not student:
            return redirect(url_for("student.complete_profile"))

        records = db.execute("""
            SELECT
                courses.course_code,
                courses.course_name,
                courses.credit_hours,
                courses.department,
                registrations.academic_year,
                registrations.semester,
                registrations.registration_date,
                registrations.status

            FROM registrations

            JOIN courses
                ON registrations.course_id = courses.course_id

            WHERE registrations.student_id = ?

            ORDER BY registrations.academic_year DESC,
                     registrations.semester

        """, (student["student_id"],)).fetchall()

        return render_template(
            "student/academic_records.html",
            records=records
        )

    finally:
        db.close()