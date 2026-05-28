"""
Email service for sending emails.
Handles OTP emails and other email notifications.
"""

from flask import render_template_string
from flask_mail import Mail, Message
from flask import current_app


mail = Mail()


class EmailService:
    """Service for sending emails"""
    
    @staticmethod
    def send_otp_email(user_email, user_name, otp):
        """
        Send OTP verification email to user.
        
        Args:
            user_email (str): Recipient email address
            user_name (str): Recipient name
            otp (str): 6-digit OTP
            
        Returns:
            bool: True if email sent successfully, False otherwise
        """
        try:
            # Email HTML template
            html_body = f"""
            <html>
                <body style="font-family: Arial, sans-serif; background-color: #f5f5f5; padding: 20px;">
                    <div style="max-width: 600px; margin: 0 auto; background-color: white; padding: 30px; border-radius: 5px;">
                        <h2 style="color: #333; text-align: center;">Email Verification</h2>
                        
                        <p>Hello {user_name},</p>
                        
                        <p>Thank you for signing up with <strong>Fixify</strong>. To verify your email address, please use the following OTP:</p>
                        
                        <div style="text-align: center; margin: 30px 0;">
                            <p style="font-size: 32px; font-weight: bold; color: #007bff; letter-spacing: 5px;">{otp}</p>
                        </div>
                        
                        <p style="color: #666;">This OTP will expire in 5 minutes.</p>
                        
                        <p>If you did not sign up for Fixify, please ignore this email.</p>
                        
                        <hr style="margin: 30px 0; border: none; border-top: 1px solid #ddd;">
                        
                        <p style="color: #999; font-size: 12px; text-align: center;">
                            © 2024 Fixify. All rights reserved.<br>
                            <a href="https://fixify.com" style="color: #007bff; text-decoration: none;">Visit Fixify</a>
                        </p>
                    </div>
                </body>
            </html>
            """
            
            # Create email message
            msg = Message(
                subject='Fixify Email Verification OTP',
                recipients=[user_email],
                html=html_body
            )
            
            # Send email
            mail.send(msg)
            return True
            
        except Exception as e:
            print(f"Error sending email: {str(e)}")
            return False
    
    @staticmethod
    def send_welcome_email(user_email, user_name):
        """
        Send welcome email after successful verification.
        
        Args:
            user_email (str): Recipient email address
            user_name (str): Recipient name
            
        Returns:
            bool: True if email sent successfully, False otherwise
        """
        try:
            html_body = f"""
            <html>
                <body style="font-family: Arial, sans-serif; background-color: #f5f5f5; padding: 20px;">
                    <div style="max-width: 600px; margin: 0 auto; background-color: white; padding: 30px; border-radius: 5px;">
                        <h2 style="color: #333; text-align: center;">Welcome to Fixify!</h2>
                        
                        <p>Hello {user_name},</p>
                        
                        <p>Welcome to <strong>Fixify</strong> - Your trusted platform for hiring workers and finding jobs.</p>
                        
                        <p>Your email has been verified successfully. You can now log in and start using Fixify.</p>
                        
                        <div style="text-align: center; margin: 30px 0;">
                            <a href="https://fixify.com" style="background-color: #007bff; color: white; padding: 10px 30px; text-decoration: none; border-radius: 5px; display: inline-block;">
                                Get Started
                            </a>
                        </div>
                        
                        <p>Happy working!</p>
                        
                        <hr style="margin: 30px 0; border: none; border-top: 1px solid #ddd;">
                        
                        <p style="color: #999; font-size: 12px; text-align: center;">
                            © 2024 Fixify. All rights reserved.
                        </p>
                    </div>
                </body>
            </html>
            """
            
            msg = Message(
                subject='Welcome to Fixify!',
                recipients=[user_email],
                html=html_body
            )
            
            mail.send(msg)
            return True
            
        except Exception as e:
            print(f"Error sending welcome email: {str(e)}")
            return False
