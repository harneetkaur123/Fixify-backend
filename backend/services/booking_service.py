"""
Booking service for managing booking operations.
Handles quote generation, booking confirmation, status updates.
"""

from datetime import datetime
from database.db import db
from models.booking import Booking
from models.notification import Notification
from models.user import User
from models.worker_profile import WorkerProfile


class BookingService:
    """Service for booking operations"""
    
    # Platform fee percentage (10%)
    PLATFORM_FEE_PERCENTAGE = 0.10
    
    @staticmethod
    def generate_quote(worker_id, duration_hours):
        """
        Generate a quote for a service booking.
        This does not create a booking in the database.
        
        Args:
            worker_id: User ID of the worker
            duration_hours: Duration of service in hours
            
        Returns:
            Tuple of (success, message, quote_data)
        """
        try:
            worker_profile = WorkerProfile.query.filter_by(user_id=worker_id).first()
            if not worker_profile:
                return False, "Worker not found", None
            
            # Calculate amounts
            service_rate = worker_profile.hourly_rate
            service_cost = service_rate * duration_hours
            service_fee = service_cost * BookingService.PLATFORM_FEE_PERCENTAGE
            total_amount = service_cost + service_fee
            
            quote = {
                'worker_id': worker_id,
                'service_rate': service_rate,
                'duration_hours': duration_hours,
                'service_cost': round(service_cost, 2),
                'service_fee': round(service_fee, 2),
                'total_amount': round(total_amount, 2),
                'platform_fee_percentage': BookingService.PLATFORM_FEE_PERCENTAGE * 100
            }
            
            return True, "Quote generated successfully", quote
        
        except Exception as e:
            return False, f"Error generating quote: {str(e)}", None
    
    @staticmethod
    def create_booking(customer_id, worker_id, full_name, phone, service_address,
                      customer_latitude, customer_longitude, issue_description,
                      preferred_date, preferred_time, duration_hours):
        """
        Create a new booking.
        
        Args:
            customer_id: User ID of the customer
            worker_id: User ID of the worker
            full_name: Customer's full name
            phone: Customer's phone number
            service_address: Service location address
            customer_latitude: Service location latitude
            customer_longitude: Service location longitude
            issue_description: Description of the issue/service
            preferred_date: Date for the service (YYYY-MM-DD format)
            preferred_time: Time for the service (HH:MM format)
            duration_hours: Duration of service in hours
            
        Returns:
            Tuple of (success, message, booking)
        """
        try:
            # Validate worker exists and has profile
            worker_profile = WorkerProfile.query.filter_by(user_id=worker_id).first()
            if not worker_profile:
                return False, "Worker profile not found", None
            
            # Validate customer exists
            customer = User.query.filter_by(id=customer_id).first()
            if not customer:
                return False, "Customer not found", None
            
            # Generate quote
            success, message, quote = BookingService.generate_quote(worker_id, duration_hours)
            if not success:
                return False, message, None
            
            # Create booking
            booking = Booking(
                customer_id=customer_id,
                worker_id=worker_id,
                full_name=full_name,
                phone=phone,
                service_address=service_address,
                customer_latitude=customer_latitude,
                customer_longitude=customer_longitude,
                issue_description=issue_description,
                preferred_date=datetime.strptime(preferred_date, '%Y-%m-%d').date(),
                preferred_time=preferred_time,
                duration_hours=duration_hours,
                service_rate=quote['service_rate'],
                service_fee=quote['service_fee'],
                total_amount=quote['total_amount'],
                status=Booking.STATUS_PENDING
            )
            
            db.session.add(booking)
            db.session.commit()
            
            # Create notification for worker
            notification = Notification(
                user_id=worker_id,
                booking_id=booking.id,
                message=f"New booking request from {customer.full_name} for {duration_hours} hours on {preferred_date}"
            )
            db.session.add(notification)
            db.session.commit()
            
            return True, "Booking created successfully", booking
        
        except Exception as e:
            db.session.rollback()
            return False, f"Error creating booking: {str(e)}", None
    
    @staticmethod
    def get_booking_by_id(booking_id):
        """
        Get booking details by ID.
        
        Args:
            booking_id: Booking ID
            
        Returns:
            Booking object or None
        """
        try:
            booking = Booking.query.filter_by(id=booking_id).first()
            return booking
        except Exception as e:
            return None
    
    @staticmethod
    def get_worker_bookings(worker_id, status=None, skip=0, limit=20):
        """
        Get all bookings for a worker.
        
        Args:
            worker_id: User ID of the worker
            status: Filter by booking status (optional)
            skip: Number of results to skip (pagination)
            limit: Number of results to return
            
        Returns:
            Tuple of (total_count, bookings)
        """
        try:
            query = Booking.query.filter_by(worker_id=worker_id)
            
            if status and status != 'all':
                if status not in Booking.VALID_STATUSES:
                    return 0, []
                query = query.filter_by(status=status)
            
            total_count = query.count()
            bookings = query.order_by(Booking.created_at.desc()).offset(skip).limit(limit).all()
            
            return total_count, bookings
        
        except Exception as e:
            return 0, []
    
    @staticmethod
    def get_customer_bookings(customer_id, status=None, skip=0, limit=20):
        """
        Get all bookings for a customer.
        
        Args:
            customer_id: User ID of the customer
            status: Filter by booking status (optional)
            skip: Number of results to skip (pagination)
            limit: Number of results to return
            
        Returns:
            Tuple of (total_count, bookings)
        """
        try:
            query = Booking.query.filter_by(customer_id=customer_id)
            
            if status and status != 'all':
                if status not in Booking.VALID_STATUSES:
                    return 0, []
                query = query.filter_by(status=status)
            
            total_count = query.count()
            bookings = query.order_by(Booking.created_at.desc()).offset(skip).limit(limit).all()
            
            return total_count, bookings
        
        except Exception as e:
            return 0, []
    
    @staticmethod
    def update_booking_status(booking_id, new_status, updated_by_user_id):
        """
        Update booking status.
        
        Args:
            booking_id: Booking ID to update
            new_status: New status (accepted, declined, completed, cancelled)
            updated_by_user_id: User ID of the person updating status
            
        Returns:
            Tuple of (success, message, booking)
        """
        try:
            if new_status not in Booking.VALID_STATUSES:
                return False, "Invalid booking status", None
            
            booking = Booking.query.filter_by(id=booking_id).first()
            if not booking:
                return False, "Booking not found", None
            
            # Validate permissions (only customer or worker can update)
            if updated_by_user_id not in [booking.customer_id, booking.worker_id]:
                return False, "You don't have permission to update this booking", None
            
            old_status = booking.status
            booking.status = new_status
            booking.updated_at = datetime.utcnow()
            db.session.commit()
            
            # Create appropriate notifications
            if new_status == Booking.STATUS_ACCEPTED:
                # Notify customer that worker accepted
                notification = Notification(
                    user_id=booking.customer_id,
                    booking_id=booking.id,
                    message=f"Worker {booking.worker.full_name} has accepted your booking"
                )
            elif new_status == Booking.STATUS_DECLINED:
                # Notify customer that worker declined
                notification = Notification(
                    user_id=booking.customer_id,
                    booking_id=booking.id,
                    message=f"Worker {booking.worker.full_name} has declined your booking"
                )
            elif new_status == Booking.STATUS_COMPLETED:
                # Notify customer that job is completed
                notification = Notification(
                    user_id=booking.customer_id,
                    booking_id=booking.id,
                    message=f"Your booking with {booking.worker.full_name} is now complete"
                )
            elif new_status == Booking.STATUS_CANCELLED:
                # Notify appropriate party
                if updated_by_user_id == booking.customer_id:
                    notification = Notification(
                        user_id=booking.worker_id,
                        booking_id=booking.id,
                        message=f"Booking from {booking.customer.full_name} has been cancelled"
                    )
                else:
                    notification = Notification(
                        user_id=booking.customer_id,
                        booking_id=booking.id,
                        message=f"Your booking with {booking.worker.full_name} has been cancelled"
                    )
            
            if 'notification' in locals():
                db.session.add(notification)
            
            db.session.commit()
            
            return True, f"Booking status updated to {new_status}", booking
        
        except Exception as e:
            db.session.rollback()
            return False, f"Error updating booking: {str(e)}", None
    
    @staticmethod
    def get_worker_dashboard_stats(worker_id, period_days=7):
        """
        Get dashboard statistics for a worker.
        
        Args:
            worker_id: User ID of the worker
            period_days: Number of days to calculate stats for
            
        Returns:
            Dictionary with dashboard statistics
        """
        try:
            from datetime import datetime, timedelta
            
            # Calculate date range
            end_date = datetime.utcnow()
            start_date = end_date - timedelta(days=period_days)
            
            # Query bookings in period
            bookings = Booking.query.filter(
                Booking.worker_id == worker_id,
                Booking.created_at >= start_date,
                Booking.created_at <= end_date
            ).all()
            
            # Calculate metrics
            total_jobs = len(bookings)
            completed_jobs = len([b for b in bookings if b.status == Booking.STATUS_COMPLETED])
            pending_requests = len([b for b in bookings if b.status == Booking.STATUS_PENDING])
            accepted_jobs = len([b for b in bookings if b.status == Booking.STATUS_ACCEPTED])
            
            # Calculate earnings
            completed_bookings = [b for b in bookings if b.status == Booking.STATUS_COMPLETED]
            total_earnings = sum(b.service_rate * b.duration_hours for b in completed_bookings)
            
            # Calculate response time (average hours between booking creation and acceptance)
            response_times = []
            for booking in bookings:
                if booking.status in [Booking.STATUS_ACCEPTED, Booking.STATUS_DECLINED]:
                    response_time = (booking.updated_at - booking.created_at).total_seconds() / 3600
                    response_times.append(response_time)
            
            avg_response_hours = sum(response_times) / len(response_times) if response_times else 0
            
            # Chart data for earnings trend
            daily_earnings = {}
            for booking in completed_bookings:
                date_key = booking.created_at.strftime('%Y-%m-%d')
                if date_key not in daily_earnings:
                    daily_earnings[date_key] = 0
                daily_earnings[date_key] += booking.service_rate * booking.duration_hours
            
            chart_data = [
                {
                    'date': date,
                    'earnings': earnings
                }
                for date, earnings in sorted(daily_earnings.items())
            ]
            
            # Donut data for booking status distribution
            donut_data = {
                'completed': completed_jobs,
                'pending': pending_requests,
                'accepted': accepted_jobs,
                'declined': len([b for b in bookings if b.status == Booking.STATUS_DECLINED]),
                'cancelled': len([b for b in bookings if b.status == Booking.STATUS_CANCELLED])
            }
            
            return {
                'today_earnings': sum(b.service_rate * b.duration_hours for b in completed_bookings if b.created_at.date() == end_date.date()),
                'weekly_earnings': round(total_earnings, 2),
                'total_jobs': total_jobs,
                'pending_requests': pending_requests,
                'completed_jobs': completed_jobs,
                'avg_response_minutes': round(avg_response_hours * 60),
                'chart_data': chart_data,
                'donut_data': donut_data
            }
        
        except Exception as e:
            return {
                'today_earnings': 0,
                'weekly_earnings': 0,
                'total_jobs': 0,
                'pending_requests': 0,
                'completed_jobs': 0,
                'avg_response_minutes': 0,
                'chart_data': [],
                'donut_data': {}
            }
