
from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from database.db import get_db
from functools import wraps

registration_bp = Blueprint(
    "registration",
    __name__,
    url_prefix="/registration"
)


# Check whether the user is a logged-in student
def student_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):

        if "user_id" not in session:
            flash("Please log in first.", "warning")
            return redirect(url_for("auth.login"))

        if session.get("role") != "student":
            flash("Access denied. Students only.", "danger")
            return redirect(url_for("dashboard.index"))

        return f(*args, **kwargs)

    return decorated_function


# Display available courses and registered courses
@registration_bp.route("/")
@student_required
def index():

    db = get_db()

    try:
        student = db.execute("""
            SELECT student_id
            FROM students
            WHERE user_id = ?
        """, (session["user_id"],)).fetchone()

        if not student:
            flash("Please complete your student profile first.", "warning")
            return redirect(url_for("student.complete_profile"))

        student_id = student["student_id"]

        # Get all available courses
        courses = db.execute("""
            SELECT * FROM courses
        """).fetchall()

        # Get courses registered by this student
        registrations = db.execute("""
            SELECT registrations.*, courses.*
            FROM registrations
            JOIN courses
            ON registrations.course_id = courses.course_id
            WHERE registrations.student_id = ?
            ORDER BY registrations.registration_date DESC
        """, (student_id,)).fetchall()

        return render_template(
            "registration/index.html",
            courses=courses,
            registrations=registrations
        )

    finally:
        db.close()


# Register a student for a course
@registration_bp.route("/register/<int:course_id>", methods=["POST"])
@student_required
def register(course_id):

    db = get_db()

    try:
        # Find the student using their logged-in user ID
        student = db.execute("""
            SELECT student_id
            FROM students
            WHERE user_id = ?
        """, (session["user_id"],)).fetchone()

        if not student:
            flash("Please complete your student profile first.", "warning")
            return redirect(url_for("student.complete_profile"))

        student_id = student["student_id"]

        # Get academic year and semester
        academic_year = request.form.get("academic_year")
        semester = request.form.get("semester")

        if not academic_year or not semester:
            flash("Please provide the academic year and semester.", "danger")
            return redirect(url_for("registration.index"))

        # Check whether the course exists
        course = db.execute("""
            SELECT course_id
            FROM courses
            WHERE course_id = ?
        """, (course_id,)).fetchone()

        if not course:
            flash("Course not found.", "danger")
            return redirect(url_for("registration.index"))

        # Check whether the student has already registered
        existing_registration = db.execute("""
            SELECT registration_id
            FROM registrations
            WHERE student_id = ?
            AND course_id = ?
            AND academic_year = ?
            AND semester = ?
        """, (student_id, course_id, academic_year, semester)).fetchone()

        if existing_registration:
            flash(
                "You have already registered for this course in this semester.",
                "warning"
            )
            return redirect(url_for("registration.index"))

        # Save the course registration
        db.execute("""
            INSERT INTO registrations
            (student_id, course_id, academic_year, semester)
            VALUES (?, ?, ?, ?)
        """, (student_id, course_id, academic_year, semester))

        db.commit()

        flash("Course registered successfully!", "success")

    except Exception as e:
        db.rollback()
        print("Registration Error:", e)

        flash(
            "Registration failed. Please try again.",
            "danger"
        )

    finally:
        db.close()

    return redirect(url_for("registration.index"))
