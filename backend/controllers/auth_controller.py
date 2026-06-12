"""
Authentication controller.
Handles HTTP requests and responses for authentication operations.
"""

import os
import uuid
from flask import request, jsonify, current_app
from werkzeug.utils import secure_filename
from services.auth_service import AuthService
from utils.validators import SignupValidator, LoginValidator, Validators


class AuthController:
    """Controller for authentication operations"""
    
    @staticmethod
    def signup():
        """
        Handle user signup/registration.
        
        Expected JSON:
        {
            "fullName": "John Doe",
            "email": "john@example.com",
            "phone": "+1234567890",
            "password": "securepassword123",
            "confirmPassword": "securepassword123",
            "role": "customer"
        }
        
        Returns:
            JSON response with signup result
        """
        try:
            # Get request data. Supports legacy JSON and multipart/form-data with profile_photo.
            if request.content_type and request.content_type.startswith('multipart/form-data'):
                data = request.form.to_dict()
            else:
                data = request.get_json()
            
            if not data:
                return jsonify({
                    'success': False,
                    'message': 'No data provided'
                }), 400

            profile_photo = request.files.get('profile_photo')
            is_valid_photo, photo_message = Validators.validate_profile_photo(
                profile_photo,
                current_app.config['ALLOWED_PROFILE_PHOTO_EXTENSIONS'],
                current_app.config['MAX_PROFILE_PHOTO_SIZE']
            )
            if not is_valid_photo:
                return jsonify({
                    'success': False,
                    'message': photo_message
                }), 400
            
            has_available_status = 'available_status' in data

            # Validate input
            is_valid, error_message = SignupValidator.validate(data)
            if not is_valid:
                return jsonify({
                    'success': False,
                    'message': error_message
                }), 400

            profile_photo_path = AuthController.save_profile_photo(profile_photo) if profile_photo else None
            profile_data = {}
            for field in (
                'daily_wages', 'hourly_wages', 'street', 'city', 'state', 'pincode',
                'profession', 'skills', 'experience', 'short_bio'
            ):
                if data.get(field) is not None:
                    profile_data[field] = data.get(field)
            if profile_photo_path:
                profile_data['profile_photo'] = profile_photo_path
            if has_available_status:
                profile_data['available_status'] = data.get('available_status')
            
            # Register user
            success, message, user_data = AuthService.register_user(
                full_name=data['fullName'],
                email=data['email'],
                phone=data['phone'],
                password=data['password'],
                role=data['role'],
                profile_data=profile_data
            )
            
            if success:
                return jsonify({
                    'success': True,
                    'message': message,
                    'data': user_data
                }), 201
            else:
                return jsonify({
                    'success': False,
                    'message': message
                }), 400
        
        except Exception as e:
            return jsonify({
                'success': False,
                'message': f'Server error: {str(e)}'
            }), 500

    @staticmethod
    def save_profile_photo(file):
        """Save uploaded profile photo and return the public relative URL."""
        upload_folder = current_app.config['PROFILE_UPLOAD_FOLDER']
        os.makedirs(upload_folder, exist_ok=True)
        extension = file.filename.rsplit('.', 1)[-1].lower()
        filename = secure_filename(f"{uuid.uuid4().hex}.{extension}")
        file.save(os.path.join(upload_folder, filename))
        return f"/uploads/profile/{filename}"
    
    @staticmethod
    def verify_otp():
        """
        Handle OTP verification for email.
        
        Expected JSON:
        {
            "email": "john@example.com",
            "otp": "123456"
        }
        
        Returns:
            JSON response with verification result
        """
        try:
            # Get request data
            data = request.get_json()
            
            if not data:
                return jsonify({
                    'success': False,
                    'message': 'No data provided'
                }), 400
            
            # Validate required fields
            if 'email' not in data or not data['email']:
                return jsonify({
                    'success': False,
                    'message': 'Email is required'
                }), 400
            
            if 'otp' not in data or not data['otp']:
                return jsonify({
                    'success': False,
                    'message': 'OTP is required'
                }), 400
            
            # Validate OTP format
            is_valid, message = Validators.validate_otp(data['otp'])
            if not is_valid:
                return jsonify({
                    'success': False,
                    'message': message
                }), 400
            
            # Verify OTP
            success, message = AuthService.verify_otp(
                email=data['email'],
                otp=data['otp']
            )
            
            if success:
                return jsonify({
                    'success': True,
                    'message': message
                }), 200
            else:
                return jsonify({
                    'success': False,
                    'message': message
                }), 400
        
        except Exception as e:
            return jsonify({
                'success': False,
                'message': f'Server error: {str(e)}'
            }), 500
    
    @staticmethod
    def login():
        """
        Handle user login.
        
        Expected JSON:
        {
            "email": "john@example.com",
            "password": "securepassword123"
        }
        
        Returns:
            JSON response with JWT token and user data
        """
        try:
            # Get request data
            data = request.get_json()
            
            if not data:
                return jsonify({
                    'success': False,
                    'message': 'No data provided'
                }), 400
            
            # Validate input
            is_valid, error_message = LoginValidator.validate(data)
            if not is_valid:
                return jsonify({
                    'success': False,
                    'message': error_message
                }), 400
            
            # Authenticate user
            success, message, token, user_data = AuthService.login_user(
                email=data['email'],
                password=data['password']
            )
            
            if success:
                # Augment user payload with profile photo URL
                profile_path = user_data.get('profile_photo') or user_data.get('avatar')
                if profile_path:
                    host = request.host_url.rstrip('/')
                    profile_url = f"{host}{profile_path if profile_path.startswith('/') else '/' + profile_path}"
                    user_data['profile_photo_url'] = profile_url

                return jsonify({
                    'success': True,
                    'message': message,
                    'token': token,
                    'user': user_data
                }), 200
            else:
                return jsonify({
                    'success': False,
                    'message': message
                }), 401
        
        except Exception as e:
            return jsonify({
                'success': False,
                'message': f'Server error: {str(e)}'
            }), 500
    
    @staticmethod
    def resend_otp():
        """
        Handle OTP resend request.
        
        Expected JSON:
        {
            "email": "john@example.com"
        }
        
        Returns:
            JSON response with result
        """
        try:
            # Get request data
            data = request.get_json()
            
            if not data:
                return jsonify({
                    'success': False,
                    'message': 'No data provided'
                }), 400
            
            # Validate required fields
            if 'email' not in data or not data['email']:
                return jsonify({
                    'success': False,
                    'message': 'Email is required'
                }), 400
            
            # Validate email format
            is_valid, message = Validators.validate_email(data['email'])
            if not is_valid:
                return jsonify({
                    'success': False,
                    'message': message
                }), 400
            
            # Resend OTP
            success, message = AuthService.resend_otp(email=data['email'])
            
            if success:
                return jsonify({
                    'success': True,
                    'message': message
                }), 200
            else:
                return jsonify({
                    'success': False,
                    'message': message
                }), 400
        
        except Exception as e:
            return jsonify({
                'success': False,
                'message': f'Server error: {str(e)}'
            }), 500
