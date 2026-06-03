"""
Database initialization script.
Run this to create tables and seed initial data.
"""

import sys
sys.path.insert(0, '.')

from app import create_app
from database.db import db

# Create app with development config
app = create_app('development')

# Initialize database
with app.app_context():
    print("Creating database tables...")
    db.create_all()
    print("✅ Database tables created successfully!")
    print("\nDatabase is ready to use.")
    print("You can now run: python app.py")