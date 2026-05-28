"""
Main Flask application.
This is the entry point for the Fixify backend.
"""

from flask import Flask, jsonify
from flask_cors import CORS
from flask_jwt_extended import JWTManager
from config import config
from database.db import init_db, db
from services.email_service import mail
from routes.auth_routes import auth_bp


def create_app(environment='development'):
    """
    Application factory function.
    Creates and configures the Flask application.
    
    Args:
        environment (str): Environment name (development, production, testing)
        
    Returns:
        Flask: Configured Flask application
    """
    
    # Initialize Flask app
    app = Flask(__name__)
    
    # Load configuration
    app.config.from_object(config[environment])
    
    # Initialize extensions
    init_db(app)
    mail.init_app(app)
    jwt = JWTManager(app)
    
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
    
    # Health check endpoint
    @app.route('/api/health', methods=['GET'])
    def health_check():
        """Health check endpoint"""
        return jsonify({
            'success': True,
            'message': 'Backend is running',
            'status': 'healthy'
        }), 200
    
    # Root endpoint
    @app.route('/', methods=['GET'])
    def index():
        """Root endpoint"""
        return jsonify({
            'app': 'Fixify Backend',
            'version': '1.0.0',
            'message': 'Welcome to Fixify - Worker Hiring Web App'
        }), 200
    
    # 404 error handler
    @app.errorhandler(404)
    def not_found(error):
        """Handle 404 errors"""
        return jsonify({
            'success': False,
            'message': 'Endpoint not found'
        }), 404
    
    # 500 error handler
    @app.errorhandler(500)
    def internal_error(error):
        """Handle 500 errors"""
        return jsonify({
            'success': False,
            'message': 'Internal server error'
        }), 500
    
    # JWT error handlers
    @jwt.user_lookup_loader
    def user_lookup_callback(jwt_header, jwt_data):
        """Load user from JWT"""
        identity = jwt_data["sub"]
        return identity
    
    @jwt.expired_token_loader
    def expired_token_callback(jwt_header, jwt_data):
        """Handle expired token"""
        return jsonify({
            'success': False,
            'message': 'Token has expired'
        }), 401
    
    @jwt.invalid_token_loader
    def invalid_token_callback(error):
        """Handle invalid token"""
        return jsonify({
            'success': False,
            'message': 'Invalid token'
        }), 401
    
    @jwt.unauthorized_loader
    def missing_token_callback(error):
        """Handle missing token"""
        return jsonify({
            'success': False,
            'message': 'Authorization required'
        }), 401
    
    # Create database tables
    with app.app_context():
        db.create_all()
    
    return app


if __name__ == '__main__':
    # Create app with development configuration
    app = create_app(environment='development')
    
    # Run Flask development server
    # Host: 0.0.0.0 (accessible from anywhere)
    # Port: 5000
    # Debug: Enabled for development
    app.run(host='0.0.0.0', port=5000, debug=True)
