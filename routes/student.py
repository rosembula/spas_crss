from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from database.db import get_db

student_bp = Blueprint("student", __name__, url_prefix="/student")

@student_bp.route("/dashboard")
def dashboard():

    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    db = get_db()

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


@student_bp.route("/complete-profile", methods=["GET", "POST"])
def complete_profile():

    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    db = get_db()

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
        return redirect(url_for("dashboard.home"))

    return render_template("student/profile.html")
@student_bp.route("/profile")
def view_profile():

    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    db = get_db()

    student = db.execute(
        "SELECT * FROM students WHERE user_id = ?",
        (session["user_id"],)
    ).fetchone()

    if not student:
        return redirect(url_for("student.complete_profile"))

    return render_template("student/view_profile.html", student=student)
@student_bp.route("/edit-profile", methods=["GET", "POST"])
def edit_profile():

    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    db = get_db()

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

    return render_template("student/edit_profile.html", student=student)