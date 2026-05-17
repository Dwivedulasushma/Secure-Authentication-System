from datetime import datetime, timezone
from flask import Blueprint, request, jsonify, g
from app.extensions import db
from app.models.user import User
from app.models.refresh_token import RefreshToken
from app.utils.jwt_utils import generate_access_token, generate_refresh_token_string
from app.utils.decorators import login_required
from app.utils.validators import validate_registration, validate_login
from flask import current_app

auth_bp = Blueprint("auth", __name__, url_prefix="/api/auth")


@auth_bp.route("/register", methods=["POST"])
def register():
    data = request.get_json(silent=True) or {}
    errors = validate_registration(data)
    if errors:
        return jsonify({"errors": errors}), 422

    email = data["email"].strip().lower()
    username = data["username"].strip()

    if User.query.filter_by(email=email).first():
        return jsonify({"error": "Email already registered"}), 409
    if User.query.filter_by(username=username).first():
        return jsonify({"error": "Username already taken"}), 409

    user = User(username=username, email=email)
    user.set_password(data["password"])
    db.session.add(user)
    db.session.commit()

    return jsonify({"message": "User registered successfully", "user": user.to_dict()}), 201


@auth_bp.route("/login", methods=["POST"])
def login():
    data = request.get_json(silent=True) or {}
    errors = validate_login(data)
    if errors:
        return jsonify({"errors": errors}), 422

    email = data["email"].strip().lower()
    user = User.query.filter_by(email=email).first()

    if not user or not user.check_password(data["password"]):
        return jsonify({"error": "Invalid email or password"}), 401
    if not user.is_active:
        return jsonify({"error": "Account is disabled"}), 403

    access_token = generate_access_token(user.id, user.username)
    refresh_token_str = generate_refresh_token_string()
    expires_at = datetime.now(timezone.utc) + current_app.config["JWT_REFRESH_EXPIRY"]

    refresh_token = RefreshToken(
        token=refresh_token_str, user_id=user.id, expires_at=expires_at
    )
    db.session.add(refresh_token)
    user.update_last_login()
    db.session.commit()

    return jsonify({
        "access_token": access_token,
        "refresh_token": refresh_token_str,
        "token_type": "Bearer",
        "user": user.to_dict(),
    }), 200


@auth_bp.route("/refresh", methods=["POST"])
def refresh():
    data = request.get_json(silent=True) or {}
    token_str = data.get("refresh_token", "")

    if not token_str:
        return jsonify({"error": "Refresh token required"}), 400

    refresh_token = RefreshToken.query.filter_by(token=token_str).first()
    if not refresh_token or not refresh_token.is_valid:
        return jsonify({"error": "Invalid or expired refresh token"}), 401

    user = refresh_token.user
    if not user.is_active:
        return jsonify({"error": "Account is disabled"}), 403

    # Rotate refresh token (revoke old, issue new)
    refresh_token.revoke()
    new_refresh_str = generate_refresh_token_string()
    expires_at = datetime.now(timezone.utc) + current_app.config["JWT_REFRESH_EXPIRY"]
    new_refresh = RefreshToken(
        token=new_refresh_str, user_id=user.id, expires_at=expires_at
    )
    db.session.add(new_refresh)
    db.session.commit()

    access_token = generate_access_token(user.id, user.username)
    return jsonify({
        "access_token": access_token,
        "refresh_token": new_refresh_str,
        "token_type": "Bearer",
    }), 200


@auth_bp.route("/logout", methods=["POST"])
@login_required
def logout():
    data = request.get_json(silent=True) or {}
    token_str = data.get("refresh_token", "")

    if token_str:
        refresh_token = RefreshToken.query.filter_by(
            token=token_str, user_id=g.current_user.id
        ).first()
        if refresh_token:
            refresh_token.revoke()

    return jsonify({"message": "Logged out successfully"}), 200


@auth_bp.route("/logout-all", methods=["POST"])
@login_required
def logout_all():
    """Revoke all active sessions for the current user."""
    tokens = RefreshToken.query.filter_by(
        user_id=g.current_user.id, revoked=False
    ).all()
    for t in tokens:
        t.revoked = True
    db.session.commit()
    return jsonify({"message": f"Revoked {len(tokens)} session(s)"}), 200


@auth_bp.route("/me", methods=["GET"])
@login_required
def me():
    return jsonify({"user": g.current_user.to_dict()}), 200
