from __future__ import annotations

from urllib.parse import urlparse, urljoin

from flask import Flask, abort, redirect, render_template, request, url_for, flash
from flask_login import current_user, login_required, login_user, logout_user

from . import create_app as _create_app, db
from .forms import LoginForm, SignupForm, TaskForm, EditTaskForm
from .models import User, Task


def is_safe_url(target: str) -> bool:
    ref_url = urlparse(request.host_url)
    test_url = urlparse(urljoin(request.host_url, target))
    return test_url.scheme in ("http", "https") and ref_url.netloc == test_url.netloc


def register_routes(app: Flask) -> None:
    @app.errorhandler(404)
    def not_found(e):
        return render_template("errors/404.html"), 404

    @app.errorhandler(500)
    def server_error(e):
        return render_template("errors/500.html"), 500

    @app.route("/")
    def index():
        tasks = Task.get_all()
        return render_template("index.html", tasks=tasks)

    @app.route("/task/<slug>/")
    def task_detail(slug: str):
        task = Task.get_by_slug(slug)
        if not task:
            abort(404)
        return render_template("task_detail.html", task=task)

    @app.route("/login", methods=["GET", "POST"])
    def login():
        if current_user.is_authenticated:
            return redirect(url_for("index"))
        form = LoginForm()
        if form.validate_on_submit():
            user = User.get_by_email(form.email.data)
            if user and user.check_password(form.password.data):
                login_user(user, remember=form.remember_me.data)
                next_url = request.args.get("next")
                if next_url and is_safe_url(next_url):
                    return redirect(next_url)
                return redirect(url_for("index"))
            flash("Invalid credentials", "error")
        return render_template("login_form.html", form=form)

    @app.route("/signup/", methods=["GET", "POST"])
    def signup():
        if current_user.is_authenticated:
            return redirect(url_for("index"))
        form = SignupForm()
        if form.validate_on_submit():
            if User.get_by_email(form.email.data):
                form.email.errors.append("Email already registered")
            else:
                try:
                    user = User(username=form.username.data, email=form.email.data)
                    user.set_password(form.password.data)
                    user.save()
                    login_user(user)
                    return redirect(url_for("index"))
                except Exception as ex:
                    # fallback: surface generic error
                    flash("Could not create account", "error")
        return render_template("admin/signup_form.html", form=form)

    @app.route("/logout")
    @login_required
    def logout():
        logout_user()
        return redirect(url_for("index"))

    @app.route("/admin/task/", methods=["GET", "POST"])
    @login_required
    def create_task():
        form = TaskForm()
        if form.validate_on_submit():
            task = Task(
                user_id=current_user.id,
                title=form.title.data,
                description=form.description.data,
                status=form.status.data,
                priority=form.priority.data,
                slug="",
            )
            task.save()
            return redirect(task.public_url())
        return render_template("admin/task_form.html", form=form)

    @app.route("/task/<slug>/edit/", methods=["GET", "POST"])
    @login_required
    def edit_task(slug: str):
        task = Task.get_by_slug(slug)
        if not task:
            abort(404)
        # Only allow task owner to edit
        if task.user_id != current_user.id:
            abort(403)
        
        form = EditTaskForm(obj=task)
        if form.validate_on_submit():
            task.update(
                title=form.title.data,
                description=form.description.data,
                status=form.status.data,
                priority=form.priority.data
            )
            flash("Task updated successfully!", "success")
            return redirect(task.public_url())
        return render_template("admin/edit_task_form.html", form=form, task=task)

    @app.route("/task/<slug>/complete/", methods=["POST"])
    @login_required
    def complete_task(slug: str):
        task = Task.get_by_slug(slug)
        if not task:
            abort(404)
        # Only allow task owner to complete
        if task.user_id != current_user.id:
            abort(403)
        
        task.update(status="completed")
        flash("Task completed successfully!", "success")
        return redirect(url_for("index"))

    @app.route("/task/<slug>/delete/", methods=["POST"])
    @login_required
    def delete_task(slug: str):
        task = Task.get_by_slug(slug)
        if not task:
            abort(404)
        # Only allow task owner to delete
        if task.user_id != current_user.id:
            abort(403)
        
        task.delete()
        flash("Task deleted successfully!", "success")
        return redirect(url_for("index"))


def create_app() -> Flask:
    app = _create_app()
    with app.app_context():
        db.create_all()
    return app


if __name__ == "__main__":
    app = create_app()
    app.run(debug=True)