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
        """
        Check if user already exists with given email or phone.
        
        Args:
            email (str): Email to check
            phone (str): Phone to check
            
        Returns:
            User or None: User object if exists, None otherwise
        """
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
    def register_user(full_name, email, phone, password, role):
        """
        Register a new user with email verification.
        
        Args:
            full_name (str): Full name of user
            email (str): Email address
            phone (str): Phone number
            password (str): Plain text password (will be hashed)
            role (str): User role (customer or worker)
            
        Returns:
            tuple: (success, message, user_data or None)
        """
        try:
            # Check if user already exists
            existing_user = AuthService.user_exists(email=email, phone=phone)
            if existing_user:
                if existing_user.email == email:
                    return False, "Email already registered", None
                if existing_user.phone == phone:
                    return False, "Phone number already registered", None
            
            # Create new user
            new_user = User(
                full_name=full_name,
                email=email,
                phone=phone,
                role=role.lower(),
                is_verified=False
            )
            
            # Hash password
            new_user.set_password(password)
            
            # Generate OTP
            otp = OTPService.generate_otp()
            otp_expiry = OTPService.get_otp_expiry(expiry_minutes=5)
            
            # Set OTP
            new_user.otp = otp
            new_user.otp_expiry = otp_expiry
            
            # Save user to database
            db.session.add(new_user)
            db.session.commit()
            
            # Send OTP email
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
    def verify_otp(email, otp):
        """
        Verify OTP for email verification.
        
        Args:
            email (str): User email
            otp (str): OTP provided by user
            
        Returns:
            tuple: (success, message)
        """
        try:
            # Find user by email
            user = User.query.filter_by(email=email).first()
            if not user:
                return False, "Email not found"
            
            # Check if already verified
            if user.is_verified:
                return False, "Email already verified"
            
            # Verify OTP
            is_valid, message = OTPService.is_otp_valid(
                user.otp,
                otp,
                user.otp_expiry
            )
            
            if not is_valid:
                return False, message
            
            # Mark as verified and clear OTP
            user.is_verified = True
            user.otp = None
            user.otp_expiry = None
            db.session.commit()
            
            # Send welcome email
            EmailService.send_welcome_email(user.email, user.full_name)
            
            return True, "Email verified successfully"
            
        except Exception as e:
            db.session.rollback()
            return False, f"Error during OTP verification: {str(e)}"
    
    @staticmethod
    def login_user(email, password):
        """
        Authenticate user and generate JWT token.
        
        Args:
            email (str): User email
            password (str): User password
            
        Returns:
            tuple: (success, message, token, user_data or None)
        """
        try:
            # Find user by email
            user = User.query.filter_by(email=email).first()
            if not user:
                return False, "Invalid email or password", None, None
            
            # Check if email is verified
            if not user.is_verified:
                return False, "Email not verified. Please verify your email first.", None, None
            
            # Check password
            if not user.check_password(password):
                return False, "Invalid email or password", None, None
            
            # Generate JWT token
            access_token = create_access_token(identity=user.id)
            
            # Return success with token and user data
            user_data = user.to_dict()
            
            return True, "Login successful", access_token, user_data
            
        except Exception as e:
            return False, f"Error during login: {str(e)}", None, None
    
    @staticmethod
    def resend_otp(email):
        """
        Resend OTP to user email.
        
        Args:
            email (str): User email
            
        Returns:
            tuple: (success, message)
        """
        try:
            # Find user by email
            user = User.query.filter_by(email=email).first()
            if not user:
                return False, "Email not found"
            
            # Check if already verified
            if user.is_verified:
                return False, "Email already verified"
            
            # Generate new OTP
            otp = OTPService.generate_otp()
            otp_expiry = OTPService.get_otp_expiry(expiry_minutes=5)
            
            # Update OTP
            user.otp = otp
            user.otp_expiry = otp_expiry
            db.session.commit()
            
            # Send OTP email
            email_sent = EmailService.send_otp_email(email, user.full_name, otp)
            
            if not email_sent:
                return False, "OTP could not be sent. Please try again."
            
            return True, "OTP resent to email"
            
        except Exception as e:
            db.session.rollback()
            return False, f"Error while resending OTP: {str(e)}"
