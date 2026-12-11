from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from models.user import User

auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        username = request.form.get("username", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        role = request.form.get("role", "").strip().lower()

        if not username or not email or not password or not role:
            flash("All fields are required.", "error")
            return redirect(url_for("auth.register"))

        if role not in ["student", "lecturer"]:
            flash("Invalid account type.", "error")
            return redirect(url_for("auth.register"))

        if len(password) < 8:
            flash("Password must be at least 8 characters.", "error")
            return redirect(url_for("auth.register"))

        if User.find_by_email(email):
            flash("Email already registered.", "error")
            return redirect(url_for("auth.register"))

        try:
            User.create(username, email, password, role)
            flash("Registration successful. Please log in.", "success")
            return redirect(url_for("auth.login"))

        except Exception:
            flash("Registration failed. Please try again.", "error")
            return redirect(url_for("auth.register"))

    return render_template("register.html")


@auth_bp.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        user = User.find_by_email(email)

        if user and User.verify_password(user, password):

            session.clear()

            session["user_id"] = user["user_id"]
            session["username"] = user["username"]
            session["role"] = user["role"]

            if user["role"] == "cod":
                return redirect(url_for("cod.dashboard"))

            elif user["role"] == "lecturer":
                return redirect(url_for("lecturer.dashboard"))

            elif user["role"] == "student":
                return redirect(url_for("student.dashboard"))

            else:
                session.clear()
                flash("Invalid account role.", "error")
                return redirect(url_for("auth.login"))

        flash("Invalid email or password.", "error")

    return render_template("login.html")


@auth_bp.route("/logout")
def logout():

    session.clear()

    flash("You have logged out successfully.", "success")

    return redirect(url_for("auth.login"))