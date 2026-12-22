from flask import Blueprint, render_template, redirect, url_for, request, flash
from flask_login import login_user, logout_user, login_required, current_user
from Source.extensions import db
from Source.db_models import UserDB

auth_bp = Blueprint("auth", __name__)

@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if current_user.is_authenticated:
        return redirect(url_for("transactions.list_transactions"))

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        email = request.form.get("email", "").strip()
        password = request.form.get("password", "")

        if not username or not email or not password:
            flash("All fields are required.", "danger")
            return render_template("register.html")

        if UserDB.query.filter((UserDB.username == username) | (UserDB.email == email)).first():
            flash("Username or email already exists.", "danger")
            return render_template("register.html")

        new_user = UserDB(username=username, email=email)
        new_user.set_password(password)  # Stores hashed password, never plain text!
        db.session.add(new_user)
        db.session.commit()

        flash("Registration successful! Please log in.", "success")
        return redirect(url_for("auth.login"))

    return render_template("register.html")

@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("transactions.list_transactions"))

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        remember_me = bool(request.form.get("remember"))  # Remember-me cookie checkbox

        user = UserDB.query.filter_by(username=username).first()

        if user and user.check_password(password):
            login_user(user, remember=remember_me)
            next_page = request.args.get("next")
            return redirect(next_page or url_for("transactions.list_transactions"))

        flash("Invalid username or password.", "danger")

    return render_template("login.html")

@auth_bp.route("/logout")
@login_required
def logout():
    logout_user()
    flash("You have been logged out.", "info")
    return redirect(url_for("auth.login"))
