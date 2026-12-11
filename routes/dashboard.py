from flask import Blueprint, redirect, url_for, session

dashboard_bp = Blueprint("dashboard", __name__)


@dashboard_bp.route("/dashboard")
def home():

    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    role = session.get("role")

    if role == "cod":
        return redirect(url_for("cod.dashboard"))

    elif role == "lecturer":
        return redirect(url_for("lecturer.dashboard"))

    elif role == "student":
        return redirect(url_for("student.dashboard"))

    session.clear()
    return redirect(url_for("auth.login"))