"""
Main Flask application.
This is the entry point for the Fixify backend.
"""

import os
from flask import Flask, jsonify, send_from_directory
from flask_cors import CORS
from flask_jwt_extended import JWTManager
from flask_migrate import Migrate  # <-- 1. Flask-Migrate Import Kiya
try:
    from .config import config
except ImportError:
    from config import config
from database.db import init_db, db
from services.email_service import mail
from routes.auth_routes import auth_bp
from routes.worker_discovery_routes import worker_discovery_bp
from routes.booking_routes import booking_bp
from routes.worker_dashboard_routes import worker_dashboard_bp
from routes.notification_routes import notification_bp

# Flask-Migrate instance create kiya globally
migrate = Migrate()


def create_app(environment='development'):
    """
    Application factory function.
    Creates and configures the Flask application.
    """
    
    # Initialize Flask app
    app = Flask(__name__)
    
    # Load configuration
    app.config.from_object(config[environment])
    
    # Initialize extensions
    init_db(app)
    mail.init_app(app)
    jwt = JWTManager(app)
    
    # <-- 2. Migrate ko Flask App aur DB ke sath bind kiya
    migrate.init_app(app, db)
    
    # Enable CORS for React frontend
    CORS(app, resources={
        r"/api/*": {
            "origins": [app.config['FRONTEND_URL']],
            "methods": ["GET", "POST", "PUT", "DELETE", "OPTIONS"],
            "allow_headers": ["Content-Type", "Authorization"]
        }
    })
    
    # Register blueprints (routes)
    app.register_blueprint(auth_bp)
    app.register_blueprint(worker_discovery_bp)
    app.register_blueprint(booking_bp)
    app.register_blueprint(worker_dashboard_bp)
    app.register_blueprint(notification_bp)
    os.makedirs(app.config['PROFILE_UPLOAD_FOLDER'], exist_ok=True)
    
    # Health check endpoint
    @app.route('/api/health', methods=['GET'])
    def health_check():
        return jsonify({
            'success': True,
            'message': 'Backend is running',
            'status': 'healthy'
        }), 200
    
    # Root endpoint
    @app.route('/', methods=['GET'])
    def index():
        return jsonify({
            'app': 'Fixify Backend',
            'version': '1.0.0',
            'message': 'Welcome to Fixify - Worker Hiring Web App'
        }), 200

    @app.route('/uploads/profile/<path:filename>', methods=['GET'])
    def uploaded_profile_photo(filename):
        """Serve uploaded profile photos."""
        return send_from_directory(app.config['PROFILE_UPLOAD_FOLDER'], filename)
    
    # 404 error handler
    @app.errorhandler(404)
    def not_found(error):
        return jsonify({
            'success': False,
            'message': 'Endpoint not found'
        }), 404
    
    # 500 error handler
    @app.errorhandler(500)
    def internal_error(error):
        return jsonify({
            'success': False,
            'message': 'Internal server error'
        }), 500
    
    # JWT error handlers
    @jwt.user_lookup_loader
    def user_lookup_callback(jwt_header, jwt_data):
        identity = jwt_data["sub"]
        return identity
    
    @jwt.expired_token_loader
    def expired_token_callback(jwt_header, jwt_data):
        return jsonify({
            'success': False,
            'message': 'Token has expired'
        }), 401
    
    @jwt.invalid_token_loader
    def invalid_token_callback(error):
        return jsonify({
            'success': False,
            'message': 'Invalid token'
        }), 401
    
    @jwt.unauthorized_loader
    def missing_token_callback(error):
        return jsonify({
            'success': False,
            'message': 'Authorization required'
        }), 401
    
    # Create database tables automatically if not using migrations
    with app.app_context():
        db.create_all()
    
    return app


if __name__ == '__main__':
    app = create_app(environment='development')
    app.run(host='0.0.0.0', port=5000, debug=True)
