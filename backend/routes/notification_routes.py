"""
Notification routes.
Handles endpoints for notifications management.
"""

from flask import Blueprint
from controllers.notification_controller import NotificationController

notification_bp = Blueprint('notification', __name__, url_prefix='/api/notifications')

# GET /api/notifications - Get user notifications
@notification_bp.route('', methods=['GET'])
def get_notifications():
    return NotificationController.get_notifications()

# GET /api/notifications/unread-count - Get unread notification count
@notification_bp.route('/unread-count', methods=['GET'])
def get_unread_count():
    return NotificationController.get_unread_count()

# PATCH /api/notifications/<notification_id>/read - Mark notification as read
@notification_bp.route('/<int:notification_id>/read', methods=['PATCH'])
def mark_as_read(notification_id):
    return NotificationController.mark_as_read(notification_id)

# PATCH /api/notifications/read-all - Mark all notifications as read
@notification_bp.route('/read-all', methods=['PATCH'])
def mark_all_as_read():
    return NotificationController.mark_all_as_read()

# DELETE /api/notifications/<notification_id> - Delete a notification
@notification_bp.route('/<int:notification_id>', methods=['DELETE'])
def delete_notification(notification_id):
    return NotificationController.delete_notification(notification_id)
