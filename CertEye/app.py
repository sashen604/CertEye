"""
CertEye - Centralized Internal PKI Certificate Lifecycle Management System
Main Flask application entry point.
"""
import os
from flask import Flask, render_template, jsonify
from config import get_config
from models import db, init_db
from routes.api import api


def create_app(config_name=None):
    """
    Application factory for creating and configuring Flask app.
    
    Args:
        config_name: Configuration environment (development, production, testing)
    
    Returns:
        Configured Flask application instance
    """
    # Create Flask app
    app = Flask(__name__)
    
    # Load configuration
    if config_name is None:
        config_name = os.environ.get('FLASK_ENV', 'development')
    
    config = get_config(config_name)
    app.config.from_object(config)
    
    # Initialize database
    init_db(app)
    
    # Register blueprints
    app.register_blueprint(api)
    
    # Register routes
    register_routes(app)
    
    return app


def register_routes(app):
    """Register web routes for the application."""
    
    @app.route('/')
    def index():
        """Dashboard homepage."""
        return render_template('dashboard.html')
    
    @app.route('/api/dashboard-stats', methods=['GET'])
    def dashboard_stats():
        """Get statistics for the dashboard."""
        try:
            from models import Certificate
            
            all_certs = Certificate.query.all()
            total = len(all_certs)
            
            # Count by risk level
            critical = len([c for c in all_certs if c.risk_level == 'CRITICAL'])
            high = len([c for c in all_certs if c.risk_level == 'HIGH'])
            normal = len([c for c in all_certs if c.risk_level == 'NORMAL'])
            expired = len([c for c in all_certs if c.is_expired])
            
            # Find certificate expiring soonest
            expiring_soon = min(all_certs, key=lambda c: c.days_to_expiry) if all_certs else None
            
            return jsonify({
                'success': True,
                'total_certificates': total,
                'critical_count': critical,
                'high_count': high,
                'normal_count': normal,
                'expired_count': expired,
                'expiring_soon': expiring_soon.to_dict() if expiring_soon else None
            }), 200
        except Exception as e:
            return jsonify({
                'success': False,
                'error': str(e)
            }), 500
    
    @app.errorhandler(404)
    def not_found(error):
        """Handle 404 errors."""
        return jsonify({
            'success': False,
            'error': 'Resource not found'
        }), 404
    
    @app.errorhandler(500)
    def internal_error(error):
        """Handle 500 errors."""
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': 'Internal server error'
        }), 500


if __name__ == '__main__':
    app = create_app()
    app.run(host='0.0.0.0', port=5000, debug=True)
