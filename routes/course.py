from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from database.db import get_db

course_bp = Blueprint("course", __name__, url_prefix="/courses")


def check_cod():
    print("current role:",repr(session.get("role")))
    return session.get("role") =="cod"


@course_bp.route("/")
def index():

    if not check_cod():
        flash("Access denied.", "danger")
        return redirect(url_for("dashboard.home"))

    db = get_db()

    courses = db.execute(
        "SELECT * FROM courses ORDER BY course_code"
    ).fetchall()

    return render_template("courses/index.html", courses=courses)


@course_bp.route("/add", methods=["GET", "POST"])
def add_course():

    if not check_cod():
        flash("Access denied.", "danger")
        return session.get("role")=="cod"

    if request.method == "POST":

        db = get_db()

        course_code = request.form["course_code"].strip()
        course_name = request.form["course_name"].strip()
        course_description = request.form["course_description"].strip()
        credit_hours = request.form["credit_hours"]
        department = request.form["department"].strip()
        academic_year = request.form["academic_year"].strip()

        try:
            db.execute("""
                INSERT INTO courses
                (course_code, course_name, course_description,
                 credit_hours, department, academic_year)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (
                course_code,
                course_name,
                course_description,
                credit_hours,
                department,
                academic_year
            ))

            db.commit()

            flash("Course added successfully!", "success")
            return redirect(url_for("course.index"))

        except Exception:
            db.rollback()
            flash("Unable to add course. Check the course code and details.", "danger")

    return render_template("courses/add.html")


@course_bp.route("/edit/<int:course_id>", methods=["GET", "POST"])
def edit_course(course_id):

    if not check_cod():
        flash("Access denied.", "danger")
        return redirect(url_for("dashboard.home"))

    db = get_db()

    course = db.execute(
        "SELECT * FROM courses WHERE course_id = ?",
        (course_id,)
    ).fetchone()

    if not course:
        flash("Course not found.", "danger")
        return redirect(url_for("course.index"))

    if request.method == "POST":

        db.execute("""
            UPDATE courses
            SET course_code = ?,
                course_name = ?,
                course_description = ?,
                credit_hours = ?,
                department = ?,
                academic_year = ?
            WHERE course_id = ?
        """, (
            request.form["course_code"].strip(),
            request.form["course_name"].strip(),
            request.form["course_description"].strip(),
            request.form["credit_hours"],
            request.form["department"].strip(),
            request.form["academic_year"].strip(),
            course_id
        ))

        db.commit()

        flash("Course updated successfully!", "success")
        return redirect(url_for("course.index"))

    return render_template("courses/edit.html", course=course)


@course_bp.route("/delete/<int:course_id>", methods=["POST"])
def delete_course(course_id):

    if not check_cod():
        flash("Access denied.", "danger")
        return redirect(url_for("dashboard.home"))

    db = get_db()

    db.execute(
        "DELETE FROM courses WHERE course_id = ?",
        (course_id,)
    )

    db.commit()

    flash("Course deleted successfully!", "success")
    return redirect(url_for("course.index"))