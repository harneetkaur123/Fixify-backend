"""
Custom decorators for Flask routes.
Includes JWT protection and error handling decorators.
"""

from functools import wraps
from flask import jsonify
from flask_jwt_extended import verify_jwt_in_request, get_jwt_identity


def token_required(f):
    """
    Decorator to protect routes with JWT authentication.
    Verifies that a valid JWT token is provided in the request.
    
    Usage:
        @app.route('/protected')
        @token_required
        def protected_route():
            user_id = get_jwt_identity()
            ...
    """
    @wraps(f)
    def decorated(*args, **kwargs):
        try:
            # Verify JWT token
            verify_jwt_in_request()
            return f(*args, **kwargs)
        except Exception as e:
            return jsonify({
                'success': False,
                'message': 'Unauthorized. Invalid or missing token.'
            }), 401
    
    return decorated


def handle_errors(f):
    """
    Decorator to handle and format error responses.
    
    Usage:
        @app.route('/api/endpoint')
        @handle_errors
        def endpoint():
            ...
    """
    @wraps(f)
    def decorated(*args, **kwargs):
        try:
            return f(*args, **kwargs)
        except ValueError as e:
            return jsonify({
                'success': False,
                'message': str(e)
            }), 400
        except Exception as e:
            return jsonify({
                'success': False,
                'message': 'An error occurred. Please try again.'
            }), 500
    
    return decorated
