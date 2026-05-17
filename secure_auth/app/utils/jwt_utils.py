import jwt
import secrets
from datetime import datetime, timezone
from flask import current_app


def generate_access_token(user_id: int, username: str) -> str:
    """Generate a short-lived JWT access token."""
    expiry = datetime.now(timezone.utc) + current_app.config["JWT_ACCESS_EXPIRY"]
    payload = {
        "sub": user_id,
        "username": username,
        "iat": datetime.now(timezone.utc),
        "exp": expiry,
        "type": "access",
    }
    return jwt.encode(
        payload,
        current_app.config["JWT_SECRET_KEY"],
        algorithm="HS256",
    )


def generate_refresh_token_string() -> str:
    """Generate a secure random refresh token string."""
    return secrets.token_urlsafe(64)


def decode_access_token(token: str) -> dict:
    """
    Decode and validate a JWT access token.
    Raises jwt.ExpiredSignatureError or jwt.InvalidTokenError on failure.
    """
    return jwt.decode(
        token,
        current_app.config["JWT_SECRET_KEY"],
        algorithms=["HS256"],
    )
