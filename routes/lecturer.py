from flask import Blueprint, render_template, redirect, url_for, flash, session
from functools import wraps

lecturer_bp = Blueprint("lecturer", __name__, url_prefix="/lecturer")


def lecturer_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):

        if "user_id" not in session:
            return redirect(url_for("auth.login"))

        if session.get("role") != "lecturer":
            flash("Access denied. Lecturers only.", "error")
            return redirect(url_for("auth.login"))

        return f(*args, **kwargs)

    return decorated_function


@lecturer_bp.route("/dashboard")
@lecturer_required
def dashboard():

    return render_template("lecturer/dashboard.html")