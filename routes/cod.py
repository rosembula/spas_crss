from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from database.db import get_db
from functools import wraps
from werkzeug.security import generate_password_hash

cod_bp = Blueprint("cod", __name__, url_prefix="/cod")


def cod_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if "user_id" not in session:
            return redirect(url_for("auth.login"))

        if session.get("role") != "cod":
            flash("Access denied. COD personnel only.", "error")
            return redirect(url_for("dashboard.home"))

        return f(*args, **kwargs)

    return decorated_function


@cod_bp.route("/dashboard")
@cod_required
def dashboard():
    return render_template("cod/cod_dashboard.html")


@cod_bp.route("/students")
@cod_required
def students():
    db = get_db()
    search = request.args.get("search", "").strip()

    students = db.execute("""
        SELECT *
        FROM students
        WHERE registration_number LIKE ?
        ORDER BY first_name
    """, (f"%{search}%",)).fetchall()

    return render_template(
        "cod/students.html",
        students=students,
        search=search
    )
@cod_bp.route("/registrations")
@cod_required
def registrations():

    db = get_db()

    registrations = db.execute("""
        SELECT
            registrations.registration_id,
            registrations.academic_year,
            registrations.semester,
            registrations.registration_date,
            registrations.status,

            students.registration_number,
            students.first_name,
            students.last_name,

            courses.course_code,
            courses.course_name,
            courses.credit_hours

        FROM registrations

        JOIN students
        ON registrations.student_id = students.student_id

        JOIN courses
        ON registrations.course_id = courses.course_id

        ORDER BY registrations.registration_date DESC

    """).fetchall()

    db.close()

    return render_template(
        "cod/registrations.html",
        registrations=registrations
    )
@cod_bp.route("/lecturers")
@cod_required
def lecturers():

    db = get_db()

    search = request.args.get("search", "").strip()

    lecturers = db.execute("""
        SELECT
            lecturers.*,
            users.username,
            users.email
        FROM lecturers
        JOIN users ON lecturers.user_id = users.user_id
        WHERE lecturers.staff_number LIKE ?
           OR lecturers.first_name LIKE ?
           OR lecturers.last_name LIKE ?
        ORDER BY lecturers.first_name
    """, (
        f"%{search}%",
        f"%{search}%",
        f"%{search}%"
    )).fetchall()

    db.close()

    return render_template(
        "cod/lecturers.html",
        lecturers=lecturers,
        search=search
    )
@cod_bp.route("/lecturers/add", methods=["GET", "POST"])
@cod_required
def add_lecturer():

    if request.method == "POST":

        username = request.form.get("username", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "").strip()

        staff_number = request.form.get("staff_number", "").strip()
        first_name = request.form.get("first_name", "").strip()
        last_name = request.form.get("last_name", "").strip()
        phone_number = request.form.get("phone_number", "").strip()
        department = request.form.get("department", "").strip()
        specialization = request.form.get("specialization", "").strip()

        if not all([
            username, email, password, staff_number,
            first_name, last_name, department
        ]):
            flash("Please fill in all required fields.", "danger")
            return redirect(url_for("cod.add_lecturer"))

        db = get_db()

        try:
            existing_user = db.execute("""
                SELECT user_id FROM users
                WHERE username = ? OR email = ?
            """, (username, email)).fetchone()

            existing_lecturer = db.execute("""
                SELECT lecturer_id FROM lecturers
                WHERE staff_number = ?
            """, (staff_number,)).fetchone()

            if existing_user or existing_lecturer:
                flash("Username, email or staff number already exists.", "danger")

            else:
                cursor = db.execute("""
                    INSERT INTO users
                    (username, email, password, role)
                    VALUES (?, ?, ?, 'lecturer')
                """, (
                    username,
                    email,
                    generate_password_hash(password)
                ))

                user_id = cursor.lastrowid

                db.execute("""
                    INSERT INTO lecturers
                    (user_id, staff_number, first_name, last_name,
                     phone_number, department, specialization)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                """, (
                    user_id,
                    staff_number,
                    first_name,
                    last_name,
                    phone_number,
                    department,
                    specialization
                ))

                db.commit()

                flash("Lecturer added successfully!", "success")
                db.close()

                return redirect(url_for("cod.lecturers"))

        except Exception:
            db.rollback()
            flash("Unable to add lecturer. Please check the details.", "danger")

        finally:
            db.close()

    return render_template("cod/add_lecturer.html")


@cod_bp.route("/students/add", methods=["GET", "POST"])
@cod_required
def add_student():
    if request.method == "POST":
        username = request.form.get("username","").strip()
        email = request.form.get("email","").strip().lower()
        password = request.form.get("password","").strip()
        registration_number = request.form.get("registration_number", "").strip()
        first_name = request.form.get("first_name", "").strip()
        last_name = request.form.get("last_name", "").strip()
        phone_number = request.form.get("phone_number", "").strip()
        department = request.form.get("department", "").strip()
        year_of_study = request.form.get("year_of_study", "").strip()
        semester = request.form.get("semester", "").strip()

        if not all([username,email,password,registration_number,first_name,last_name,phone_number,department,year_of_study,semester]):
            flash("All fields are required.", "error")
            return redirect(url_for("cod.add_student"))
        from models.user import User

        db = get_db()

        try:
            db.execute("""
                INSERT INTO students
                (registration_number, first_name, last_name,
                 phone_number, department, year_of_study, semester)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (
                registration_number,
                first_name,
                last_name,
                phone_number,
                department,
                year_of_study,
                semester
            ))

            db.commit()
            flash("Student added successfully.", "success")
            return redirect(url_for("cod.students"))

        except Exception:
            db.rollback()
            flash("Could not add student. Check the details.", "error")

    return render_template("cod/add_student.html")


@cod_bp.route("/students/edit/<int:student_id>", methods=["GET", "POST"])
@cod_required
def edit_student(student_id):
    db = get_db()

    student = db.execute("""
        SELECT *
        FROM students
        WHERE student_id = ?
    """, (student_id,)).fetchone()

    if not student:
        flash("Student not found.", "error")
        return redirect(url_for("cod.students"))

    if request.method == "POST":
        db.execute("""
            UPDATE students
            SET registration_number = ?,
                first_name = ?,
                last_name = ?,
                phone_number = ?,
                department = ?,
                year_of_study = ?,
                semester = ?
            WHERE student_id = ?
        """, (
            request.form.get("registration_number", "").strip(),
            request.form.get("first_name", "").strip(),
            request.form.get("last_name", "").strip(),
            request.form.get("phone_number", "").strip(),
            request.form.get("department", "").strip(),
            request.form.get("year_of_study", "").strip(),
            request.form.get("semester", "").strip(),
            student_id
        ))

        db.commit()
        flash("Student updated successfully.", "success")
        return redirect(url_for("cod.students"))

    return render_template("cod/edit_student.html", student=student)


@cod_bp.route("/students/delete/<int:student_id>", methods=["POST"])
@cod_required
def delete_student(student_id):
    db = get_db()

    db.execute("""
        DELETE FROM students
        WHERE student_id = ?
    """, (student_id,))

    db.commit()

    flash("Student deleted successfully.", "success")
    return redirect(url_for("cod.students"))