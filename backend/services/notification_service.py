"""
Notification service for managing user notifications.
"""

from database.db import db
from models.notification import Notification


class NotificationService:
    """Service for notification operations"""
    
    @staticmethod
    def get_user_notifications(user_id, skip=0, limit=20, unread_only=False):
        """
        Get notifications for a user.
        
        Args:
            user_id: User ID to get notifications for
            skip: Number of results to skip (pagination)
            limit: Number of results to return
            unread_only: Only return unread notifications
            
        Returns:
            Tuple of (total_count, notifications)
        """
        try:
            query = Notification.query.filter_by(user_id=user_id)
            
            if unread_only:
                query = query.filter_by(is_read=False)
            
            total_count = query.count()
            notifications = query.order_by(Notification.created_at.desc()).offset(skip).limit(limit).all()
            
            return total_count, notifications
        
        except Exception as e:
            return 0, []
    
    @staticmethod
    def mark_notification_as_read(notification_id, user_id):
        """
        Mark a notification as read.
        
        Args:
            notification_id: Notification ID to mark as read
            user_id: User ID (for permission check)
            
        Returns:
            Tuple of (success, message)
        """
        try:
            notification = Notification.query.filter_by(
                id=notification_id,
                user_id=user_id
            ).first()
            
            if not notification:
                return False, "Notification not found"
            
            notification.is_read = True
            db.session.commit()
            
            return True, "Notification marked as read"
        
        except Exception as e:
            db.session.rollback()
            return False, f"Error marking notification as read: {str(e)}"
    
    @staticmethod
    def mark_all_notifications_as_read(user_id):
        """
        Mark all notifications as read for a user.
        
        Args:
            user_id: User ID to mark all notifications as read
            
        Returns:
            Tuple of (success, count)
        """
        try:
            count = Notification.query.filter_by(
                user_id=user_id,
                is_read=False
            ).update({'is_read': True})
            
            db.session.commit()
            
            return True, count
        
        except Exception as e:
            db.session.rollback()
            return False, 0
    
    @staticmethod
    def get_unread_count(user_id):
        """
        Get count of unread notifications for a user.
        
        Args:
            user_id: User ID to get unread count for
            
        Returns:
            Unread notification count
        """
        try:
            count = Notification.query.filter_by(
                user_id=user_id,
                is_read=False
            ).count()
            
            return count
        
        except Exception as e:
            return 0
    
    @staticmethod
    def delete_notification(notification_id, user_id):
        """
        Delete a notification.
        
        Args:
            notification_id: Notification ID to delete
            user_id: User ID (for permission check)
            
        Returns:
            Tuple of (success, message)
        """
        try:
            notification = Notification.query.filter_by(
                id=notification_id,
                user_id=user_id
            ).first()
            
            if not notification:
                return False, "Notification not found"
            
            db.session.delete(notification)
            db.session.commit()
            
            return True, "Notification deleted"
        
        except Exception as e:
            db.session.rollback()
            return False, f"Error deleting notification: {str(e)}"
