"""
Worker Profile model representing worker details and service information.
Extends user information with service-specific data.
"""

from datetime import datetime
from database.db import db


class WorkerProfile(db.Model):
    """
    Worker Profile model for detailed worker service information.
    
    Attributes:
        id: Unique identifier for the worker profile
        user_id: Foreign key to users table
        category: Service category (Plumber, Electrician, etc.)
        bio: Worker biography/introduction
        hourly_rate: Hourly service rate
        latitude: Worker's current latitude for location tracking
        longitude: Worker's current longitude for location tracking
        address: Full address of worker
        is_available: Current availability status
        rating_avg: Average rating from customers
        jobs_done_count: Total completed jobs
        avg_response_minutes: Average response time in minutes
        profile_photo_url: URL to profile photo
        created_at: Profile creation timestamp
        updated_at: Last profile update timestamp
    """
    
    __tablename__ = 'worker_profiles'
    
    # Primary Key
    id = db.Column(db.Integer, primary_key=True)
    
    # Foreign Key
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, unique=True, index=True)
    
    # Service Information
    category = db.Column(db.String(100), nullable=False, index=True)  # Plumber, Electrician, etc.
    bio = db.Column(db.Text, nullable=True)
    hourly_rate = db.Column(db.Float, nullable=False, default=0.0)
    
    # Location Information
    latitude = db.Column(db.Float, nullable=True, index=True)
    longitude = db.Column(db.Float, nullable=True, index=True)
    address = db.Column(db.String(500), nullable=True)
    
    # Availability & Status
    is_available = db.Column(db.Boolean, default=True, index=True)
    
    # Rating & Performance Metrics
    rating_avg = db.Column(db.Float, default=0.0)  # Average rating 0-5
    jobs_done_count = db.Column(db.Integer, default=0)  # Total completed jobs
    avg_response_minutes = db.Column(db.Integer, default=0)  # Average response time
    
    # Media
    profile_photo_url = db.Column(db.String(500), nullable=True)
    
    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationship
    user = db.relationship('User', backref='worker_profile', uselist=False)
    
    def __repr__(self):
        return f'<WorkerProfile {self.id} - {self.category}>'
    
    def to_dict(self, include_location=False):
        """
        Convert worker profile to dictionary.
        
        Args:
            include_location: Include latitude/longitude in response
        
        Returns:
            Dictionary representation of worker profile
        """
        data = {
            'id': self.id,
            'user_id': self.user_id,
            'category': self.category,
            'bio': self.bio,
            'hourly_rate': self.hourly_rate,
            'address': self.address,
            'is_available': self.is_available,
            'rating_avg': self.rating_avg,
            'jobs_done_count': self.jobs_done_count,
            'avg_response_minutes': self.avg_response_minutes,
            'profile_photo_url': self.profile_photo_url,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
        
        if include_location:
            data['latitude'] = self.latitude
            data['longitude'] = self.longitude
        
        if self.user:
            data['worker'] = {
                'id': self.user.id,
                'name': self.user.full_name,
                'email': self.user.email,
                'phone': self.user.phone,
                'profile_photo': self.user.profile_photo,
                'skills': self.user.skills
            }
        
        return data
