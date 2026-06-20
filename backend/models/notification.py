"""
Notification model for user notifications.
"""

from datetime import datetime
from database.db import db


class Notification(db.Model):
    """
    Notification model for in-app notifications.
    
    Attributes:
        id: Unique identifier for the notification
        user_id: Foreign key to user receiving notification
        booking_id: Foreign key to related booking (optional)
        message: Notification message content
        is_read: Whether the notification has been read
        created_at: Notification creation timestamp
    """
    
    __tablename__ = 'notifications'
    
    # Primary Key
    id = db.Column(db.Integer, primary_key=True)
    
    # Foreign Keys
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    booking_id = db.Column(db.Integer, db.ForeignKey('bookings.id'), nullable=True, index=True)
    
    # Content
    message = db.Column(db.Text, nullable=False)
    
    # Status
    is_read = db.Column(db.Boolean, default=False, index=True)
    
    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    
    # Relationships
    user = db.relationship('User', backref='notifications')
    booking = db.relationship('Booking', backref='notifications')
    
    def __repr__(self):
        return f'<Notification {self.id} - read:{self.is_read}>'
    
    def to_dict(self):
        """
        Convert notification to dictionary.
        
        Returns:
            Dictionary representation of notification
        """
        return {
            'id': self.id,
            'user_id': self.user_id,
            'booking_id': self.booking_id,
            'message': self.message,
            'is_read': self.is_read,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
