"""
Notification controller for managing user notifications.
"""

from flask import request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from services.notification_service import NotificationService


class NotificationController:
    """Controller for notification endpoints"""
    
    @staticmethod
    # @jwt_required()
    def get_notifications():
        """
        Get user's notifications.
        
        Query Parameters:
            unread_only (optional): Only return unread notifications (default: false)
            skip (optional): Number of results to skip (default: 0)
            limit (optional): Number of results to return (default: 20)
        
        Returns:
            JSON with list of notifications
        """
        try:
            current_user_id = get_jwt_identity()
            unread_only = request.args.get('unread_only', default='false', type=str).lower() == 'true'
            skip = request.args.get('skip', default=0, type=int)
            limit = request.args.get('limit', default=20, type=int)
            
            if limit > 100:
                limit = 100
            
            # Get notifications
            total_count, notifications = NotificationService.get_user_notifications(
                user_id=current_user_id,
                skip=skip,
                limit=limit,
                unread_only=unread_only
            )
            
            notifications_data = [notif.to_dict() for notif in notifications]
            
            return jsonify({
                'success': True,
                'message': 'Notifications retrieved',
                'data': {
                    'total_count': total_count,
                    'returned_count': len(notifications_data),
                    'skip': skip,
                    'limit': limit,
                    'notifications': notifications_data
                }
            }), 200
        
        except Exception as e:
            return jsonify({
                'success': False,
                'message': f'Error retrieving notifications: {str(e)}'
            }), 500
    
    @staticmethod
    # @jwt_required()
    def get_unread_count():
        """
        Get count of unread notifications.
        
        Returns:
            JSON with unread notification count
        """
        try:
            current_user_id = get_jwt_identity()
            
            # Get unread count
            unread_count = NotificationService.get_unread_count(current_user_id)
            
            return jsonify({
                'success': True,
                'message': 'Unread count retrieved',
                'data': {
                    'unread_count': unread_count
                }
            }), 200
        
        except Exception as e:
            return jsonify({
                'success': False,
                'message': f'Error retrieving unread count: {str(e)}'
            }), 500
    
    @staticmethod
    # @jwt_required()
    def mark_as_read(notification_id):
        """
        Mark a notification as read.
        
        Path Parameters:
            notification_id: Notification ID to mark as read
        
        Returns:
            JSON with confirmation
        """
        try:
            current_user_id = get_jwt_identity()
            
            # Mark as read
            success, message = NotificationService.mark_notification_as_read(
                notification_id=notification_id,
                user_id=current_user_id
            )
            
            if not success:
                return jsonify({
                    'success': False,
                    'message': message
                }), 404
            
            return jsonify({
                'success': True,
                'message': message
            }), 200
        
        except Exception as e:
            return jsonify({
                'success': False,
                'message': f'Error marking notification as read: {str(e)}'
            }), 500
    
    @staticmethod
    # @jwt_required()
    def mark_all_as_read():
        """
        Mark all notifications as read for the current user.
        
        Returns:
            JSON with confirmation and count of marked notifications
        """
        try:
            current_user_id = get_jwt_identity()
            
            # Mark all as read
            success, count = NotificationService.mark_all_notifications_as_read(current_user_id)
            
            if not success:
                return jsonify({
                    'success': False,
                    'message': 'Failed to mark notifications as read'
                }), 500
            
            return jsonify({
                'success': True,
                'message': f'Marked {count} notifications as read',
                'data': {
                    'marked_count': count
                }
            }), 200
        
        except Exception as e:
            return jsonify({
                'success': False,
                'message': f'Error marking notifications as read: {str(e)}'
            }), 500
    
    @staticmethod
    # @jwt_required()
    def delete_notification(notification_id):
        """
        Delete a notification.
        
        Path Parameters:
            notification_id: Notification ID to delete
        
        Returns:
            JSON with confirmation
        """
        try:
            current_user_id = get_jwt_identity()
            
            # Delete notification
            success, message = NotificationService.delete_notification(
                notification_id=notification_id,
                user_id=current_user_id
            )
            
            if not success:
                return jsonify({
                    'success': False,
                    'message': message
                }), 404
            
            return jsonify({
                'success': True,
                'message': message
            }), 200
        
        except Exception as e:
            return jsonify({
                'success': False,
                'message': f'Error deleting notification: {str(e)}'
            }), 500
