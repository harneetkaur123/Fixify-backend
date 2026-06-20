"""
Booking model representing service bookings between customers and workers.
"""

from datetime import datetime
from database.db import db


class Booking(db.Model):
    """
    Booking model for service bookings.
    
    Attributes:
        id: Unique identifier for the booking
        customer_id: Foreign key to customer user
        worker_id: Foreign key to worker user
        full_name: Customer's full name at time of booking
        phone: Customer's phone at time of booking
        service_address: Service location address
        customer_latitude: Customer location latitude
        customer_longitude: Customer location longitude
        issue_description: Detailed description of the issue/service needed
        preferred_date: Preferred date for service
        preferred_time: Preferred time for service
        duration_hours: Expected duration of service in hours
        service_rate: Hourly rate agreed for this booking
        service_fee: Additional service fee/charges
        total_amount: Total booking amount (service_rate * duration + service_fee)
        status: Booking status (pending, accepted, declined, completed, cancelled)
        created_at: Booking creation timestamp
        updated_at: Last booking update timestamp
    """
    
    __tablename__ = 'bookings'
    
    # Booking Status Constants
    STATUS_PENDING = 'pending'
    STATUS_ACCEPTED = 'accepted'
    STATUS_DECLINED = 'declined'
    STATUS_COMPLETED = 'completed'
    STATUS_CANCELLED = 'cancelled'
    
    VALID_STATUSES = [
        STATUS_PENDING,
        STATUS_ACCEPTED,
        STATUS_DECLINED,
        STATUS_COMPLETED,
        STATUS_CANCELLED
    ]
    
    # Primary Key
    id = db.Column(db.Integer, primary_key=True)
    
    # Foreign Keys
    customer_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    worker_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    
    # Customer Information (snapshot at booking time)
    full_name = db.Column(db.String(100), nullable=False)
    phone = db.Column(db.String(20), nullable=False)
    
    # Service Location
    service_address = db.Column(db.String(500), nullable=False)
    customer_latitude = db.Column(db.Float, nullable=False)
    customer_longitude = db.Column(db.Float, nullable=False)
    
    # Service Details
    issue_description = db.Column(db.Text, nullable=False)
    preferred_date = db.Column(db.Date, nullable=False)
    preferred_time = db.Column(db.String(10), nullable=False)  # HH:MM format
    duration_hours = db.Column(db.Float, nullable=False)
    
    # Pricing
    service_rate = db.Column(db.Float, nullable=False)  # Rate per hour
    service_fee = db.Column(db.Float, default=0.0)  # Platform/additional fees
    total_amount = db.Column(db.Float, nullable=False)  # Total cost
    
    # Status
    status = db.Column(
        db.String(20),
        default=STATUS_PENDING,
        index=True,
        nullable=False
    )
    
    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    customer = db.relationship('User', foreign_keys=[customer_id], backref='bookings_as_customer')
    worker = db.relationship('User', foreign_keys=[worker_id], backref='bookings_as_worker')
    
    def __repr__(self):
        return f'<Booking {self.id} - {self.status}>'
    
    def to_dict(self):
        """
        Convert booking to dictionary.
        
        Returns:
            Dictionary representation of booking
        """
        return {
            'id': self.id,
            'customer_id': self.customer_id,
            'worker_id': self.worker_id,
            'full_name': self.full_name,
            'phone': self.phone,
            'service_address': self.service_address,
            'customer_latitude': self.customer_latitude,
            'customer_longitude': self.customer_longitude,
            'issue_description': self.issue_description,
            'preferred_date': self.preferred_date.isoformat() if self.preferred_date else None,
            'preferred_time': self.preferred_time,
            'duration_hours': self.duration_hours,
            'service_rate': self.service_rate,
            'service_fee': self.service_fee,
            'total_amount': self.total_amount,
            'status': self.status,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
            'customer': {
                'id': self.customer.id,
                'name': self.customer.full_name,
                'email': self.customer.email,
                'phone': self.customer.phone
            } if self.customer else None,
            'worker': {
                'id': self.worker.id,
                'name': self.worker.full_name,
                'email': self.worker.email,
                'phone': self.worker.phone
            } if self.worker else None
        }
