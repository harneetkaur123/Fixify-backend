"""
Worker dashboard controller for worker-specific endpoints.
Handles dashboard metrics, worker profile management, and bookings.
"""

from flask import request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from services.booking_service import BookingService
from services.worker_service import WorkerService
from models.user import User
from models.worker_profile import WorkerProfile
from database.db import db


class WorkerDashboardController:
    """Controller for worker dashboard endpoints"""
    
    @staticmethod
    # @jwt_required()
    def get_dashboard_overview():
        """
        Get worker dashboard overview with statistics.
        
        Query Parameters:
            period_days (optional): Number of days for statistics (default: 7)
        
        Returns:
            JSON with dashboard statistics
        """
        try:
            current_user_id = get_jwt_identity()
            period_days = request.args.get('period_days', default=7, type=int)
            
            # Validate period
            if period_days < 1 or period_days > 365:
                period_days = 7
            
            # Get dashboard stats
            stats = BookingService.get_worker_dashboard_stats(current_user_id, period_days)
            
            return jsonify({
                'success': True,
                'message': 'Dashboard overview retrieved',
                'data': stats
            }), 200
        
        except Exception as e:
            return jsonify({
                'success': False,
                'message': f'Error retrieving dashboard overview: {str(e)}'
            }), 500
    
    @staticmethod
    # @jwt_required()
    def get_worker_bookings():
        """
        Get all bookings for the worker.
        
        Query Parameters:
            status (optional): Filter by status (pending, accepted, completed, all)
            skip (optional): Number of results to skip (default: 0)
            limit (optional): Number of results to return (default: 20)
        
        Returns:
            JSON with list of bookings
        """
        try:
            current_user_id = get_jwt_identity()
            status = request.args.get('status', default='all', type=str)
            skip = request.args.get('skip', default=0, type=int)
            limit = request.args.get('limit', default=20, type=int)
            
            if limit > 100:
                limit = 100
            
            # Get bookings
            total_count, bookings = BookingService.get_worker_bookings(
                worker_id=current_user_id,
                status=status,
                skip=skip,
                limit=limit
            )
            
            bookings_data = [booking.to_dict() for booking in bookings]
            
            return jsonify({
                'success': True,
                'message': 'Worker bookings retrieved',
                'data': {
                    'total_count': total_count,
                    'returned_count': len(bookings_data),
                    'skip': skip,
                    'limit': limit,
                    'bookings': bookings_data
                }
            }), 200
        
        except Exception as e:
            return jsonify({
                'success': False,
                'message': f'Error retrieving bookings: {str(e)}'
            }), 500
    
    @staticmethod
    # @jwt_required()
    def get_worker_profile():
        """
        Get the current worker's profile.
        
        Returns:
            JSON with worker profile details
        """
        try:
            current_user_id = get_jwt_identity()
            
            # Get user
            user = User.query.filter_by(id=current_user_id).first()
            if not user:
                return jsonify({
                    'success': False,
                    'message': 'User not found'
                }), 404
            
            # Check if user is a worker
            if user.role != 'worker':
                return jsonify({
                    'success': False,
                    'message': 'User is not a worker'
                }), 403
            
            # Get worker profile
            worker_profile = WorkerProfile.query.filter_by(user_id=current_user_id).first()
            
            if not worker_profile:
                return jsonify({
                    'success': False,
                    'message': 'Worker profile not found. Create one first.'
                }), 404
            
            return jsonify({
                'success': True,
                'message': 'Worker profile retrieved',
                'data': worker_profile.to_dict()
            }), 200
        
        except Exception as e:
            return jsonify({
                'success': False,
                'message': f'Error retrieving worker profile: {str(e)}'
            }), 500
    
    @staticmethod
    # @jwt_required()
    def update_worker_profile():
        """
        Update worker profile.
        
        Request Body:
        {
            "category": "Plumber",
            "bio": "Professional plumber with 10 years experience",
            "hourly_rate": 50.0,
            "latitude": 26.9124,
            "longitude": 75.7873,
            "address": "123 Main St, City"
        }
        
        Returns:
            JSON with updated worker profile
        """
        try:
            current_user_id = get_jwt_identity()
            data = request.get_json()
            
            if not data:
                return jsonify({
                    'success': False,
                    'message': 'No data provided'
                }), 400
            
            # Get user
            user = User.query.filter_by(id=current_user_id).first()
            if not user:
                return jsonify({
                    'success': False,
                    'message': 'User not found'
                }), 404
            
            # Check if user is a worker
            if user.role != 'worker':
                return jsonify({
                    'success': False,
                    'message': 'User is not a worker'
                }), 403
            
            # Extract fields
            category = data.get('category')
            bio = data.get('bio')
            hourly_rate = data.get('hourly_rate')
            latitude = data.get('latitude')
            longitude = data.get('longitude')
            address = data.get('address')
            
            # Validate hourly_rate if provided
            if hourly_rate is not None:
                try:
                    hourly_rate = float(hourly_rate)
                    if hourly_rate < 0:
                        raise ValueError("Hourly rate cannot be negative")
                except (ValueError, TypeError):
                    return jsonify({
                        'success': False,
                        'message': 'Invalid hourly_rate format'
                    }), 400
            
            # Validate coordinates if provided
            if latitude is not None and longitude is not None:
                try:
                    latitude = float(latitude)
                    longitude = float(longitude)
                    if not (-90 <= latitude <= 90):
                        raise ValueError("Invalid latitude")
                    if not (-180 <= longitude <= 180):
                        raise ValueError("Invalid longitude")
                except (ValueError, TypeError):
                    return jsonify({
                        'success': False,
                        'message': 'Invalid latitude or longitude'
                    }), 400
            
            # Update profile
            success, message, worker_profile = WorkerService.create_or_update_worker_profile(
                user_id=current_user_id,
                category=category,
                bio=bio,
                hourly_rate=hourly_rate,
                latitude=latitude,
                longitude=longitude,
                address=address
            )
            
            if not success:
                return jsonify({
                    'success': False,
                    'message': message
                }), 400
            
            return jsonify({
                'success': True,
                'message': message,
                'data': worker_profile.to_dict()
            }), 200
        
        except Exception as e:
            return jsonify({
                'success': False,
                'message': f'Error updating profile: {str(e)}'
            }), 500
    
    @staticmethod
    # @jwt_required()
    def update_availability():
        """
        Update worker availability status.
        
        Request Body:
        {
            "is_available": true
        }
        
        Returns:
            JSON with confirmation
        """
        try:
            current_user_id = get_jwt_identity()
            data = request.get_json()
            
            if data is None or 'is_available' not in data:
                return jsonify({
                    'success': False,
                    'message': 'is_available is required'
                }), 400
            
            is_available = data.get('is_available')
            
            if not isinstance(is_available, bool):
                return jsonify({
                    'success': False,
                    'message': 'is_available must be a boolean'
                }), 400
            
            # Update availability
            success, message = WorkerService.update_worker_availability(current_user_id, is_available)
            
            if not success:
                return jsonify({
                    'success': False,
                    'message': message
                }), 404
            
            return jsonify({
                'success': True,
                'message': message,
                'data': {
                    'is_available': is_available
                }
            }), 200
        
        except Exception as e:
            return jsonify({
                'success': False,
                'message': f'Error updating availability: {str(e)}'
            }), 500
    
    @staticmethod
    # @jwt_required()
    def update_location():
        """
        Update worker's current location.
        
        Request Body:
        {
            "latitude": 26.9124,
            "longitude": 75.7873
        }
        
        Returns:
            JSON with confirmation
        """
        try:
            current_user_id = get_jwt_identity()
            data = request.get_json()
            
            if not data or 'latitude' not in data or 'longitude' not in data:
                return jsonify({
                    'success': False,
                    'message': 'latitude and longitude are required'
                }), 400
            
            try:
                latitude = float(data.get('latitude'))
                longitude = float(data.get('longitude'))
                
                if not (-90 <= latitude <= 90):
                    raise ValueError("Invalid latitude")
                if not (-180 <= longitude <= 180):
                    raise ValueError("Invalid longitude")
            except (ValueError, TypeError) as e:
                return jsonify({
                    'success': False,
                    'message': f'Invalid coordinates: {str(e)}'
                }), 400
            
            # Update location
            success, message = WorkerService.update_worker_location(
                current_user_id,
                latitude,
                longitude
            )
            
            if not success:
                return jsonify({
                    'success': False,
                    'message': message
                }), 404
            
            return jsonify({
                'success': True,
                'message': message,
                'data': {
                    'latitude': latitude,
                    'longitude': longitude
                }
            }), 200
        
        except Exception as e:
            return jsonify({
                'success': False,
                'message': f'Error updating location: {str(e)}'
            }), 500
