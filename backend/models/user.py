"""
User model representing users in the Fixify application.
Includes fields for authentication, OTP verification, and user roles.
"""

from datetime import datetime
from database.db import db
import bcrypt


class User(db.Model):
    """
    User model for storing user information.
    
    Attributes:
        id: Unique identifier for the user
        full_name: Full name of the user
        email: Email address (unique)
        phone: Phone number (unique)
        password: Hashed password
        role: User role (customer or worker)
        is_verified: Email verification status
        otp: One-time password for email verification
        otp_expiry: Expiry time of OTP
        created_at: Account creation timestamp
    """
    
    __tablename__ = 'users'
    
    # Primary Key
    id = db.Column(db.Integer, primary_key=True)
    
    # User Information
    full_name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    phone = db.Column(db.String(20), unique=True, nullable=False, index=True)
    password = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), nullable=False)  # 'customer' or 'worker'
    
    # Verification
    is_verified = db.Column(db.Boolean, default=False)
    otp = db.Column(db.String(6), nullable=True)
    otp_expiry = db.Column(db.DateTime, nullable=True)
    
    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<User {self.email}>'
    
    def set_password(self, password):
        """
        Hash and set the user password using bcrypt.
        
        Args:
            password (str): Plain text password
        """
        # Generate salt and hash password
        salt = bcrypt.gensalt()
        hashed = bcrypt.hashpw(password.encode('utf-8'), salt)
        self.password = hashed.decode('utf-8')
    
    def check_password(self, password):
        """
        Verify if the provided password matches the hashed password.
        
        Args:
            password (str): Plain text password to verify
            
        Returns:
            bool: True if password matches, False otherwise
        """
        return bcrypt.checkpw(
            password.encode('utf-8'),
            self.password.encode('utf-8')
        )
    
    def to_dict(self):
        """
        Convert user object to dictionary for JSON responses.
        
        Returns:
            dict: User data without sensitive information
        """
        return {
            'id': self.id,
            'name': self.full_name,
            'email': self.email,
            'phone': self.phone,
            'role': self.role,
            'is_verified': self.is_verified,
            'created_at': self.created_at.isoformat()
        }
