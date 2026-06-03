"""
User model representing users in the Fixify application.
Includes fields for authentication, OTP verification, user roles, 
professional worker details, and address structures.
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
        
        # New Added Fields:
        avatar: Base64 string or URL for profile image
        profession: Main field of work (e.g., Plumber)
        experience: Number of years in service
        skills: List/Array of secondary tags saved as JSON
        street_name: Local address / area line
        city: Working operation city
        state: Operation region state
        pincode: 6-digit postal zone code
        hourly_wage: Price charged per hour
        full_day_wage: Price charged for whole day shifts
        availability_status: Current status (Available Today, Busy, etc.)
        bio: Personal introduction / info paragraph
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
    
    # --- NEW ADDED FIELDS ---
    avatar = db.Column(db.Text, nullable=True)  # db.Text because base64 data can be long
    profession = db.Column(db.String(100), nullable=True)
    experience = db.Column(db.Integer, nullable=True)
    skills = db.Column(db.JSON, nullable=True)  # Frontend array ['Fixing', 'Leaking'] directly saves here
    profile_photo = db.Column(db.String(500), nullable=True)
    short_bio = db.Column(db.Text, nullable=True)
    available_status = db.Column(db.Boolean, nullable=False, default=True)
    
    # Address Layout
    street_name = db.Column(db.String(255), nullable=True)
    street = db.Column(db.String(255), nullable=True)
    city = db.Column(db.String(100), nullable=True)
    state = db.Column(db.String(100), nullable=True)
    pincode = db.Column(db.String(20), nullable=True)
    
    # Wages & Work Status
    hourly_wage = db.Column(db.Integer, nullable=True)
    full_day_wage = db.Column(db.Integer, nullable=True)
    daily_wages = db.Column(db.Float, nullable=True)
    hourly_wages = db.Column(db.Float, nullable=True)
    availability_status = db.Column(db.String(50), default="Available Today")
    bio = db.Column(db.Text, nullable=True)
    
    # Verification
    is_verified = db.Column(db.Boolean, default=False)
    otp = db.Column(db.String(6), nullable=True)
    otp_expiry = db.Column(db.DateTime, nullable=True)
    
    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<User {self.email}>'
    
    def set_password(self, password):
        """Hash and set the user password using bcrypt."""
        salt = bcrypt.gensalt()
        hashed = bcrypt.hashpw(password.encode('utf-8'), salt)
        self.password = hashed.decode('utf-8')
    
    def check_password(self, password):
        """Verify if the provided password matches the hashed password."""
        return bcrypt.checkpw(
            password.encode('utf-8'),
            self.password.encode('utf-8')
        )
    
    def to_dict(self):
        """
        Convert user object to dictionary for JSON responses.
        Sends essential info to Navbar and Profile views.
        """
        return {
            'id': self.id,
            'name': self.full_name,
            'fullName': self.full_name,  # Matches frontend 'user.fullName'
            'email': self.email,
            'phone': self.phone,
            'role': self.role,
            'avatar': self.avatar,       # Sent to Navbar for profile pic/initials fallback
            'profile_photo': self.profile_photo or self.avatar,
            'profession': self.profession,
            'experience': self.experience,
            'skills': self.skills or [],
            'street': self.street or self.street_name,
            'city': self.city,
            'state': self.state,
            'pincode': self.pincode,
            'daily_wages': self.daily_wages if self.daily_wages is not None else self.full_day_wage,
            'hourly_wages': self.hourly_wages if self.hourly_wages is not None else self.hourly_wage,
            'available_status': self.available_status,
            'short_bio': self.short_bio or self.bio,
            'address': {
                'streetName': self.street_name or self.street,
                'city': self.city,
                'state': self.state,
                'pincode': self.pincode
            },
            'wages': {
                'hourly': self.hourly_wage if self.hourly_wage is not None else self.hourly_wages,
                'fullDay': self.full_day_wage if self.full_day_wage is not None else self.daily_wages
            },
            'availabilityStatus': self.availability_status,
            'bio': self.bio,
            'is_verified': self.is_verified,
            'created_at': self.created_at.isoformat()
        }
