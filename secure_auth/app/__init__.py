from flask import Flask, jsonify
from config import get_config
from app.extensions import db, migrate, limiter


def create_app(config_override=None):
    app = Flask(__name__)
    app.config.from_object(config_override or get_config())

    # Init extensions
    db.init_app(app)
    migrate.init_app(app, db)
    limiter.init_app(app)

    # Import models so Flask-Migrate can detect them
    from app.models import User, RefreshToken  # noqa: F401

    # Register blueprints
    from app.routes import auth_bp
    app.register_blueprint(auth_bp)

    # Apply rate limits to sensitive endpoints
    limiter.limit("10 per minute")(auth_bp)

    # Global error handlers
    @app.errorhandler(404)
    def not_found(e):
        return jsonify({"error": "Not found"}), 404

    @app.errorhandler(405)
    def method_not_allowed(e):
        return jsonify({"error": "Method not allowed"}), 405

    @app.errorhandler(429)
    def rate_limited(e):
        return jsonify({"error": "Too many requests. Please slow down."}), 429

    @app.errorhandler(500)
    def internal_error(e):
        return jsonify({"error": "Internal server error"}), 500

    return app
