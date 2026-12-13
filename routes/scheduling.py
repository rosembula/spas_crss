from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from database.db import get_db
from functools import wraps
from datetime import datetime

scheduling_bp = Blueprint(
    "scheduling",
    __name__,
    url_prefix="/scheduling"
)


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


@scheduling_bp.route("/")
@cod_required
def index():

    db = get_db()

    schedules = db.execute("""
        SELECT
            schedules.*,
            courses.course_code,
            courses.course_name,
            lecturers.first_name,
            lecturers.last_name
        FROM schedules
        JOIN courses
            ON schedules.course_id = courses.course_id
        JOIN lecturers
            ON schedules.lecturer_id = lecturers.lecturer_id
        ORDER BY schedules.day_of_week, schedules.start_time
    """).fetchall()

    db.close()

    return render_template(
        "scheduling/index.html",
        schedules=schedules
    )


@scheduling_bp.route("/add", methods=["GET", "POST"])
@cod_required
def add_schedule():

    db = get_db()

    courses = db.execute(
        "SELECT * FROM courses ORDER BY course_code"
    ).fetchall()

    lecturers = db.execute(
        "SELECT * FROM lecturers ORDER BY first_name"
    ).fetchall()

    if request.method == "POST":

        course_id = request.form.get("course_id")
        lecturer_id = request.form.get("lecturer_id")
        classroom = request.form.get("classroom", "").strip()
        day_of_week = request.form.get("day_of_week")
        start_time = request.form.get("start_time")
        end_time = request.form.get("end_time")
        semester = request.form.get("semester")
        academic_year = request.form.get("academic_year")

        if not all([
            course_id, lecturer_id, classroom, day_of_week,
            start_time, end_time, semester, academic_year
        ]):
            flash("Please fill in all fields.", "danger")

        else:
            try:
                start = datetime.strptime(start_time, "%H:%M")
                end = datetime.strptime(end_time, "%H:%M")

                if start >= end:
                    flash("End time must be later than start time.", "danger")

                else:
                    clash = db.execute("""
                        SELECT * FROM schedules
                        WHERE day_of_week = ?
                        AND academic_year = ?
                        AND semester = ?
                        AND start_time < ?
                        AND end_time > ?
                        AND (
                            classroom = ?
                            OR lecturer_id = ?
                        )
                    """, (
                        day_of_week,
                        academic_year,
                        semester,
                        end_time,
                        start_time,
                        classroom,
                        lecturer_id
                    )).fetchone()

                    if clash:
                        flash(
                            "Scheduling clash! The classroom or lecturer is already booked during this time.",
                            "danger"
                        )

                    else:
                        db.execute("""
                            INSERT INTO schedules (
                                course_id,
                                lecturer_id,
                                classroom,
                                day_of_week,
                                start_time,
                                end_time,
                                semester,
                                academic_year
                            )
                            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                        """, (
                            course_id,
                            lecturer_id,
                            classroom,
                            day_of_week,
                            start_time,
                            end_time,
                            semester,
                            academic_year
                        ))

                        db.commit()

                        flash("Schedule added successfully!", "success")
                        db.close()

                        return redirect(url_for("scheduling.index"))

            except ValueError:
                flash("Please enter valid times.", "danger")

    db.close()

    return render_template(
        "scheduling/add.html",
        courses=courses,
        lecturers=lecturers
    )