"""
Flask application factory for CertEye backend.
"""
import os
from flask import Flask, jsonify, render_template
from backend.config import get_config
from .models import init_db, db
from .routes import register_blueprints


def create_app(config_name=None):
    """Create and configure the Flask application."""
    app = Flask(
        __name__,
        template_folder=_template_dir(),
        static_folder=_static_dir(),
    )

    if config_name is None:
        config_name = os.environ.get("FLASK_ENV", "development")

    config = get_config(config_name)
    app.config.from_object(config)

    init_db(app)
    register_blueprints(app)
    _register_web_routes(app)
    _register_error_handlers(app)

    return app


def _template_dir():
    return os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "templates"))


def _static_dir():
    return os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "static"))


def _register_web_routes(app):
    @app.route("/")
    def index():
        return render_template("dashboard.html")

    @app.route("/api/dashboard-stats", methods=["GET"])
    def dashboard_stats():
        try:
            from .models import Certificate

            all_certs = Certificate.query.all()
            total = len(all_certs)

            critical = len([c for c in all_certs if c.risk_level == "CRITICAL"])
            high = len([c for c in all_certs if c.risk_level == "HIGH"])
            normal = len([c for c in all_certs if c.risk_level == "NORMAL"])
            expired = len([c for c in all_certs if c.is_expired])

            expiring_soon = min(all_certs, key=lambda c: c.days_to_expiry) if all_certs else None

            return jsonify(
                {
                    "success": True,
                    "total_certificates": total,
                    "critical_count": critical,
                    "high_count": high,
                    "normal_count": normal,
                    "expired_count": expired,
                    "expiring_soon": expiring_soon.to_dict() if expiring_soon else None,
                }
            ), 200
        except Exception as exc:
            return jsonify({"success": False, "error": str(exc)}), 500


def _register_error_handlers(app):
    @app.errorhandler(404)
    def not_found(error):
        return jsonify({"success": False, "error": "Resource not found"}), 404

    @app.errorhandler(500)
    def internal_error(error):
        db.session.rollback()
        return jsonify({"success": False, "error": "Internal server error"}), 500
