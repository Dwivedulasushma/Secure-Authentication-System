import re

USERNAME_RE = re.compile(r"^[a-zA-Z0-9_]{3,30}$")
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def validate_registration(data: dict) -> list[str]:
    errors = []
    username = (data.get("username") or "").strip()
    email = (data.get("email") or "").strip()
    password = data.get("password") or ""

    if not USERNAME_RE.match(username):
        errors.append(
            "Username must be 3–30 characters and contain only letters, numbers, or underscores."
        )
    if not EMAIL_RE.match(email):
        errors.append("Invalid email address.")
    if len(password) < 8:
        errors.append("Password must be at least 8 characters.")
    if not any(c.isupper() for c in password):
        errors.append("Password must contain at least one uppercase letter.")
    if not any(c.isdigit() for c in password):
        errors.append("Password must contain at least one digit.")

    return errors


def validate_login(data: dict) -> list[str]:
    errors = []
    if not (data.get("email") or "").strip():
        errors.append("Email is required.")
    if not data.get("password"):
        errors.append("Password is required.")
    return errors
