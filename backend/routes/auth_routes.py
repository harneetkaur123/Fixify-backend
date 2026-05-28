"""
Authentication routes for the API.
Defines all authentication endpoints.
"""

from flask import Blueprint
from controllers.auth_controller import AuthController

# Create Blueprint for auth routes
auth_bp = Blueprint('auth', __name__, url_prefix='/api/auth')

# Authentication routes

# POST /api/auth/signup - User registration
@auth_bp.route('/signup', methods=['POST'])
def signup():
    """User registration endpoint"""
    return AuthController.signup()


# POST /api/auth/verify-otp - OTP verification
@auth_bp.route('/verify-otp', methods=['POST'])
def verify_otp():
    """Email OTP verification endpoint"""
    return AuthController.verify_otp()


# POST /api/auth/login - User login
@auth_bp.route('/login', methods=['POST'])
def login():
    """User login endpoint"""
    return AuthController.login()


# POST /api/auth/resend-otp - Resend OTP
@auth_bp.route('/resend-otp', methods=['POST'])
def resend_otp():
    """Resend OTP endpoint"""
    return AuthController.resend_otp()
