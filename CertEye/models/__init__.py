"""
Models package for CertEye application.
Exports database models and initialization functions.
"""
from flask_sqlalchemy import SQLAlchemy

# Initialize SQLAlchemy ORM
db = SQLAlchemy()


def init_db(app):
    """Initialize database with Flask app."""
    db.init_app(app)
    with app.app_context():
        db.create_all()


# Import models after db is initialized
from .certificate import Certificate

__all__ = ['db', 'Certificate', 'init_db']
