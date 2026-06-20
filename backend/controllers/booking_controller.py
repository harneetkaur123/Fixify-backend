"""
Booking controller for managing booking operations.
Handles booking quotes, confirmations, and status updates.
"""

from flask import request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from services.booking_service import BookingService
from models.user import User


class BookingController:
    """Controller for booking endpoints"""
    
    @staticmethod
    # @jwt_required()
    def get_booking_quote():
        """
        Get a quote for a service booking.
        Does not create a booking - only calculates pricing.
        
        Request Body:
        {
            "worker_id": 2,
            "duration_hours": 3
        }
        
        Returns:
            JSON with quote details
        """
        try:
            data = request.get_json()
            
            # Validate required fields
            if not data or 'worker_id' not in data or 'duration_hours' not in data:
                return jsonify({
                    'success': False,
                    'message': 'worker_id and duration_hours are required'
                }), 400
            
            worker_id = data.get('worker_id')
            duration_hours = data.get('duration_hours')
            
            # Validate duration
            if not isinstance(duration_hours, (int, float)) or duration_hours <= 0:
                return jsonify({
                    'success': False,
                    'message': 'duration_hours must be a positive number'
                }), 400
            
            # Generate quote
            success, message, quote = BookingService.generate_quote(worker_id, duration_hours)
            
            if not success:
                return jsonify({
                    'success': False,
                    'message': message
                }), 404
            
            return jsonify({
                'success': True,
                'message': 'Quote generated successfully',
                'data': quote
            }), 200
        
        except Exception as e:
            return jsonify({
                'success': False,
                'message': f'Error generating quote: {str(e)}'
            }), 500
    
    @staticmethod
    # @jwt_required()
    def confirm_booking():
        """
        Confirm and create a booking.
        
        Request Body:
        {
            "worker_id": 2,
            "full_name": "John Doe",
            "phone": "+1234567890",
            "service_address": "123 Main St, City",
            "customer_latitude": 26.9124,
            "customer_longitude": 75.7873,
            "issue_description": "Water pipe is leaking",
            "preferred_date": "2024-12-25",
            "preferred_time": "14:30",
            "duration_hours": 2
        }
        
        Returns:
            JSON with created booking details
        """
        try:
            current_user_id = get_jwt_identity()
            data = request.get_json()
            
            # Validate required fields
            required_fields = [
                'worker_id', 'full_name', 'phone', 'service_address',
                'customer_latitude', 'customer_longitude', 'issue_description',
                'preferred_date', 'preferred_time', 'duration_hours'
            ]
            
            if not data or not all(field in data for field in required_fields):
                missing = [f for f in required_fields if f not in (data or {})]
                return jsonify({
                    'success': False,
                    'message': f'Missing required fields: {", ".join(missing)}'
                }), 400
            
            # Validate data types and ranges
            try:
                duration_hours = float(data.get('duration_hours'))
                if duration_hours <= 0:
                    raise ValueError("Duration must be positive")
                
                customer_latitude = float(data.get('customer_latitude'))
                customer_longitude = float(data.get('customer_longitude'))
                
                if not (-90 <= customer_latitude <= 90):
                    raise ValueError("Invalid latitude")
                if not (-180 <= customer_longitude <= 180):
                    raise ValueError("Invalid longitude")
            except (ValueError, TypeError) as e:
                return jsonify({
                    'success': False,
                    'message': f'Invalid data format: {str(e)}'
                }), 400
            
            # Create booking
            success, message, booking = BookingService.create_booking(
                customer_id=current_user_id,
                worker_id=data.get('worker_id'),
                full_name=data.get('full_name'),
                phone=data.get('phone'),
                service_address=data.get('service_address'),
                customer_latitude=customer_latitude,
                customer_longitude=customer_longitude,
                issue_description=data.get('issue_description'),
                preferred_date=data.get('preferred_date'),
                preferred_time=data.get('preferred_time'),
                duration_hours=duration_hours
            )
            
            if not success:
                return jsonify({
                    'success': False,
                    'message': message
                }), 400
            
            return jsonify({
                'success': True,
                'message': 'Booking confirmed successfully',
                'data': booking.to_dict()
            }), 201
        
        except Exception as e:
            return jsonify({
                'success': False,
                'message': f'Error confirming booking: {str(e)}'
            }), 500
    
    @staticmethod
    # @jwt_required()
    def get_booking_details(booking_id):
        """
        Get details of a specific booking.
        
        Path Parameters:
            booking_id: Booking ID
        
        Returns:
            JSON with booking details
        """
        try:
            current_user_id = get_jwt_identity()
            booking = BookingService.get_booking_by_id(booking_id)
            
            if not booking:
                return jsonify({
                    'success': False,
                    'message': 'Booking not found'
                }), 404
            
            # Check permission (only customer or worker can view)
            if booking.customer_id != current_user_id and booking.worker_id != current_user_id:
                return jsonify({
                    'success': False,
                    'message': 'You do not have permission to view this booking'
                }), 403
            
            return jsonify({
                'success': True,
                'message': 'Booking details retrieved',
                'data': booking.to_dict()
            }), 200
        
        except Exception as e:
            return jsonify({
                'success': False,
                'message': f'Error retrieving booking: {str(e)}'
            }), 500
    
    @staticmethod
    # @jwt_required()
    def update_booking_status(booking_id):
        """
        Update booking status.
        
        Path Parameters:
            booking_id: Booking ID
        
        Request Body:
        {
            "status": "accepted"  // or "declined", "completed", "cancelled"
        }
        
        Returns:
            JSON with updated booking
        """
        try:
            current_user_id = get_jwt_identity()
            data = request.get_json()
            
            if not data or 'status' not in data:
                return jsonify({
                    'success': False,
                    'message': 'status is required'
                }), 400
            
            new_status = data.get('status')
            
            # Update status
            success, message, booking = BookingService.update_booking_status(
                booking_id=booking_id,
                new_status=new_status,
                updated_by_user_id=current_user_id
            )
            
            if not success:
                status_code = 400 if 'permission' in message.lower() else 404
                return jsonify({
                    'success': False,
                    'message': message
                }), status_code
            
            return jsonify({
                'success': True,
                'message': message,
                'data': booking.to_dict()
            }), 200
        
        except Exception as e:
            return jsonify({
                'success': False,
                'message': f'Error updating booking status: {str(e)}'
            }), 500
