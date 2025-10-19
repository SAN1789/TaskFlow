from __future__ import annotations

from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, BooleanField, SubmitField, TextAreaField, SelectField
from wtforms.validators import DataRequired, Email, Length
from email_validator import validate_email, EmailNotValidError
from wtforms.validators import ValidationError


class SignupForm(FlaskForm):
    username = StringField("Username", validators=[DataRequired(), Length(min=2, max=80)])
    email = StringField("Email", validators=[DataRequired(), Email()])
    password = PasswordField("Password", validators=[DataRequired(), Length(min=6)])
    submit = SubmitField("Sign Up")

    def validate_email(self, field):
        try:
            validate_email(field.data, check_deliverability=False)
        except EmailNotValidError as e:
            raise ValidationError(str(e))


class LoginForm(FlaskForm):
    email = StringField("Email", validators=[DataRequired(), Email()])
    password = PasswordField("Password", validators=[DataRequired()])
    remember_me = BooleanField("Remember me")
    submit = SubmitField("Log In")


class TaskForm(FlaskForm):
    title = StringField("Title", validators=[DataRequired(), Length(min=2, max=200)])
    description = TextAreaField("Description", validators=[DataRequired(), Length(min=10)])
    status = SelectField("Status", choices=[
        ("pending", "Pending"),
        ("in_progress", "In Progress"),
        ("completed", "Completed")
    ], default="pending")
    priority = SelectField("Priority", choices=[
        ("low", "Low"),
        ("medium", "Medium"),
        ("high", "High")
    ], default="medium")
    submit = SubmitField("Create Task")


class EditTaskForm(FlaskForm):
    title = StringField("Title", validators=[DataRequired(), Length(min=2, max=200)])
    description = TextAreaField("Description", validators=[DataRequired(), Length(min=10)])
    status = SelectField("Status", choices=[
        ("pending", "Pending"),
        ("in_progress", "In Progress"),
        ("completed", "Completed")
    ])
    priority = SelectField("Priority", choices=[
        ("low", "Low"),
        ("medium", "Medium"),
        ("high", "High")
    ])
    submit = SubmitField("Update Task")