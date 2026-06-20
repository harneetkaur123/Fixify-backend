"""
Worker dashboard routes.
Handles worker-specific endpoints for dashboard, profile, and bookings.
"""

from flask import Blueprint
from controllers.worker_dashboard_controller import WorkerDashboardController
from controllers.booking_controller import BookingController

worker_dashboard_bp = Blueprint('worker_dashboard', __name__, url_prefix='/api/worker')

# GET /api/worker/dashboard/overview - Get dashboard statistics
@worker_dashboard_bp.route('/dashboard/overview', methods=['GET'])
def get_dashboard_overview():
    return WorkerDashboardController.get_dashboard_overview()

# GET /api/worker/bookings - Get worker's bookings
@worker_dashboard_bp.route('/bookings', methods=['GET'])
def get_worker_bookings():
    return WorkerDashboardController.get_worker_bookings()

# GET /api/worker/profile - Get worker profile
@worker_dashboard_bp.route('/profile', methods=['GET'])
def get_worker_profile():
    return WorkerDashboardController.get_worker_profile()

# PUT /api/worker/profile - Update worker profile
@worker_dashboard_bp.route('/profile', methods=['PUT'])
def update_worker_profile():
    return WorkerDashboardController.update_worker_profile()

# PATCH /api/worker/availability - Update availability status
@worker_dashboard_bp.route('/availability', methods=['PATCH'])
def update_availability():
    return WorkerDashboardController.update_availability()

# PATCH /api/worker/location - Update current location
@worker_dashboard_bp.route('/location', methods=['PATCH'])
def update_location():
    return WorkerDashboardController.update_location()
