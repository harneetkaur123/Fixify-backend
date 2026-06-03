"""
Authentication service for user registration, verification, and login.
Handles business logic for authentication operations.
"""

from datetime import datetime
from database.db import db
from models.user import User
from services.otp_service import OTPService
from services.email_service import EmailService
from flask_jwt_extended import create_access_token


class AuthService:
    """Service for authentication operations"""
    
    @staticmethod
    def user_exists(email=None, phone=None):
        """Check if user already exists with given email or phone."""
        if email:
            user = User.query.filter_by(email=email).first()
            if user:
                return user
        
        if phone:
            user = User.query.filter_by(phone=phone).first()
            if user:
                return user
        
        return None
    
    @staticmethod
    def register_user(full_name, email, phone, password, role, profile_data=None):
        """Register a new user with email verification."""
        try:
            profile_data = profile_data or {}
            # Check if user already exists
            existing_user = AuthService.user_exists(email=email, phone=phone)
            if existing_user:
                # FIX: Agar user already database me h par verify nahi hua, toh use dubara register karne do ya purana verify karne bhej do
                if existing_user.is_verified:
                    if existing_user.email == email:
                        return False, "Email already registered", None
                    if existing_user.phone == phone:
                        return False, "Phone number already registered", None
                else:
                    # User exists but not verified, update details and generate new OTP session
                    existing_user.full_name = full_name
                    existing_user.phone = phone
                    existing_user.set_password(password)
                    existing_user.role = role.lower()
                    AuthService.apply_profile_data(existing_user, profile_data)
                    
                    otp = OTPService.generate_otp()
                    # Safe side buffer keeping 10 minutes instead of tight 5 minutes to prevent network delays
                    otp_expiry = OTPService.get_otp_expiry(expiry_minutes=10)
                    
                    existing_user.otp = otp
                    existing_user.otp_expiry = otp_expiry
                    db.session.commit()
                    
                    EmailService.send_otp_email(email, full_name, otp)
                    return True, "User already pending verification. New OTP sent to email.", {
                        'id': existing_user.id,
                        'email': existing_user.email
                    }
            
            # Create new fresh unverified user
            new_user = User(
                full_name=full_name,
                email=email,
                phone=phone,
                role=role.lower(),
                is_verified=False
            )
            
            new_user.set_password(password)
            AuthService.apply_profile_data(new_user, profile_data)
            
            otp = OTPService.generate_otp()
            # Extended expiry token to prevent premature expiration
            otp_expiry = OTPService.get_otp_expiry(expiry_minutes=10)
            
            new_user.otp = otp
            new_user.otp_expiry = otp_expiry
            
            db.session.add(new_user)
            db.session.commit()
            
            email_sent = EmailService.send_otp_email(email, full_name, otp)
            
            if not email_sent:
                return False, "User registered but email could not be sent. Please contact support.", None
            
            return True, "Signup successful. OTP sent to email.", {
                'id': new_user.id,
                'email': new_user.email
            }
            
        except Exception as e:
            db.session.rollback()
            return False, f"Error during registration: {str(e)}", None

    @staticmethod
    def apply_profile_data(user, profile_data):
        """Apply optional professional profile fields without affecting old signup payloads."""
        for field in (
            'daily_wages', 'hourly_wages', 'street', 'city', 'state', 'pincode',
            'profile_photo', 'profession', 'skills', 'experience',
            'available_status', 'short_bio'
        ):
            if field in profile_data:
                setattr(user, field, profile_data[field])

        # Keep existing frontend aliases populated for backward compatibility.
        if 'profile_photo' in profile_data:
            user.avatar = profile_data['profile_photo']
        if 'street' in profile_data:
            user.street_name = profile_data['street']
        if 'daily_wages' in profile_data:
            user.full_day_wage = profile_data['daily_wages']
        if 'hourly_wages' in profile_data:
            user.hourly_wage = profile_data['hourly_wages']
        if 'available_status' in profile_data:
            user.availability_status = "Available Today" if user.available_status else "Unavailable"
        if 'short_bio' in profile_data:
            user.bio = profile_data['short_bio']
    
    @staticmethod
    def verify_otp(email, otp):
        """Verify OTP for email verification."""
        try:
            user = User.query.filter_by(email=email).first()
            if not user:
                return False, "Email address not recognized"
            
            if user.is_verified:
                return False, "Email already verified. You can log in."
            
            # CRITICAL FIX: Safe execution of checking OTP rules
            is_valid, message = OTPService.is_otp_valid(
                user.otp,
                otp,
                user.otp_expiry
            )
            
            if not is_valid:
                return False, message
            
            # Mark as verified and clear temporary fields
            user.is_verified = True
            user.otp = None
            user.otp_expiry = None
            db.session.commit()
            
            EmailService.send_welcome_email(user.email, user.full_name)
            
            # REUSABLE ADVANTAGE: Verification hote hi dynamic token return karo 
            # taaki user direct login state me chala jaye bina dubara login screen dekhe!
            access_token = create_access_token(identity=user.id)
            return True, "Email verified successfully"
            
        except Exception as e:
            db.session.rollback()
            return False, f"Error during OTP verification: {str(e)}"
    
    @staticmethod
    def login_user(email, password):
        """Authenticate user and generate JWT token."""
        try:
            user = User.query.filter_by(email=email).first()
            if not user:
                return False, "Invalid email or password", None, None
            
            # Security Wall: Strict validation checkpoint
            if not user.is_verified:
                return False, "Email not verified. Please verify your email first.", None, None
            
            if not user.check_password(password):
                return False, "Invalid email or password", None, None
            
            access_token = create_access_token(identity=user.id)
            user_data = user.to_dict()
            
            return True, "Login successful", access_token, user_data
            
        except Exception as e:
            return False, f"Error during login: {str(e)}", None, None
    
    @staticmethod
    def resend_otp(email):
        """Resend OTP to user email."""
        try:
            user = User.query.filter_by(email=email).first()
            if not user:
                return False, "Email not found"
            
            if user.is_verified:
                return False, "Email already verified"
            
            otp = OTPService.generate_otp()
            otp_expiry = OTPService.get_otp_expiry(expiry_minutes=10) # Set to 10 minutes safely
            
            user.otp = otp
            user.otp_expiry = otp_expiry
            db.session.commit()
            
            email_sent = EmailService.send_otp_email(email, user.full_name, otp)
            
            if not email_sent:
                return False, "OTP could not be sent. Please try again."
            
            return True, "OTP resent to email"
            
        except Exception as e:
            db.session.rollback()
            return False, f"Error while resending OTP: {str(e)}"
