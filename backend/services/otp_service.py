"""
OTP (One-Time Password) generation and verification service.
Generates secure 6-digit OTPs with expiry times.
"""

import random
import string
from datetime import datetime, timedelta


class OTPService:
    """Service for generating and managing OTPs"""
    
    @staticmethod
    def generate_otp():
        """
        Generate a random 6-digit numeric OTP.
        
        Returns:
            str: 6-digit OTP
        """
        # Generate random 6-digit OTP
        otp = ''.join(random.choices(string.digits, k=6))
        return otp
    
    @staticmethod
    def get_otp_expiry(expiry_minutes=5):
        """
        Calculate OTP expiry time.
        
        Args:
            expiry_minutes (int): Number of minutes until OTP expires (default: 5)
            
        Returns:
            datetime: Expiry timestamp
        """
        return datetime.utcnow() + timedelta(minutes=expiry_minutes)
    
    @staticmethod
    def is_otp_valid(otp_in_db, otp_provided, otp_expiry):
        """
        Verify if provided OTP is valid and not expired.
        
        Args:
            otp_in_db (str): OTP stored in database
            otp_provided (str): OTP provided by user
            otp_expiry (datetime): OTP expiry time
            
        Returns:
            tuple: (is_valid, message)
        """
        # Check if OTP exists
        if not otp_in_db:
            return False, "No OTP found for this email"
        
        # Check if OTP matches
        if otp_in_db != otp_provided:
            return False, "Invalid OTP"
        
        # Check if OTP has expired
        if datetime.utcnow() > otp_expiry:
            return False, "OTP has expired. Please request a new OTP."
        
        return True, "OTP is valid"
