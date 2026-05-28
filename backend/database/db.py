"""
Database initialization and setup.
This file handles SQLAlchemy ORM database connection.
"""

from flask_sqlalchemy import SQLAlchemy

# Initialize SQLAlchemy ORM
db = SQLAlchemy()


def init_db(app):
    """
    Initialize database with the Flask app.
    
    Args:
        app: Flask application instance
    """
    db.init_app(app)
    
    # Create tables if they don't exist
    with app.app_context():
        db.create_all()


def create_tables(app):
    """Create all database tables"""
    with app.app_context():
        db.create_all()
