"""
Booking routes.
Handles endpoints for quotes, booking creation, and status updates.
"""

from flask import Blueprint
from controllers.booking_controller import BookingController

booking_bp = Blueprint('booking', __name__, url_prefix='/api/bookings')

# POST /api/bookings/quote - Get a quote for service
@booking_bp.route('/quote', methods=['POST'])
def get_booking_quote():
    return BookingController.get_booking_quote()

# POST /api/bookings/confirm - Confirm and create a booking
@booking_bp.route('/confirm', methods=['POST'])
def confirm_booking():
    return BookingController.confirm_booking()

# GET /api/bookings/<booking_id> - Get booking details
@booking_bp.route('/<int:booking_id>', methods=['GET'])
def get_booking_details(booking_id):
    return BookingController.get_booking_details(booking_id)

# PATCH /api/bookings/<booking_id>/status - Update booking status
@booking_bp.route('/<int:booking_id>/status', methods=['PATCH'])
def update_booking_status(booking_id):
    return BookingController.update_booking_status(booking_id)
