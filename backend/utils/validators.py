"""
Input validation utilities for API endpoints.
Validates user input data before processing.
"""

import re
from email_validator import validate_email, EmailNotValidError


class Validators:
    """Collection of validation methods"""
    
    @staticmethod
    def validate_email(email):
        """
        Validate email format using email_validator library.
        
        Args:
            email (str): Email address to validate
            
        Returns:
            tuple: (is_valid, message)
        """
        try:
            # Validate and normalize email
            validate_email(email)
            return True, "Valid email"
        except EmailNotValidError as e:
            return False, str(e)
    
    @staticmethod
    def validate_phone(phone):
        """
        Validate phone number format (10-15 digits).
        
        Args:
            phone (str): Phone number to validate
            
        Returns:
            tuple: (is_valid, message)
        """
        # Remove spaces and special characters, keep only digits and +
        cleaned = re.sub(r'[^\d+]', '', phone)
        
        # Check if valid phone format (10-15 digits)
        if re.match(r'^\+?[0-9]{10,15}$', cleaned):
            return True, "Valid phone number"
        return False, "Phone number must be 10-15 digits"
    
    @staticmethod
    def validate_password(password):
        """
        Validate password strength.
        Password must be at least 8 characters.
        
        Args:
            password (str): Password to validate
            
        Returns:
            tuple: (is_valid, message)
        """
        if len(password) < 8:
            return False, "Password must be at least 8 characters"
        if len(password) > 128:
            return False, "Password must be less than 128 characters"
        return True, "Valid password"
    
    @staticmethod
    def validate_full_name(name):
        """
        Validate full name (at least 2 characters).
        
        Args:
            name (str): Full name to validate
            
        Returns:
            tuple: (is_valid, message)
        """
        name = name.strip()
        if len(name) < 2:
            return False, "Full name must be at least 2 characters"
        if len(name) > 100:
            return False, "Full name must be less than 100 characters"
        return True, "Valid name"
    
    @staticmethod
    def validate_role(role):
        """
        Validate user role.
        Role must be either 'customer' or 'worker'.
        
        Args:
            role (str): User role to validate
            
        Returns:
            tuple: (is_valid, message)
        """
        valid_roles = ['customer', 'worker']
        if role.lower() not in valid_roles:
            return False, f"Role must be one of: {', '.join(valid_roles)}"
        return True, "Valid role"
    
    @staticmethod
    def validate_otp(otp):
        """
        Validate OTP format (6 digits).
        
        Args:
            otp (str): OTP to validate
            
        Returns:
            tuple: (is_valid, message)
        """
        if not otp or not otp.isdigit() or len(otp) != 6:
            return False, "OTP must be 6 digits"
        return True, "Valid OTP"


class SignupValidator:
    """Validates signup request data"""
    
    @staticmethod
    def validate(data):
        """
        Validate all signup fields.
        
        Args:
            data (dict): Signup form data
            
        Returns:
            tuple: (is_valid, error_message or None)
        """
        # Check required fields
        required_fields = ['fullName', 'email', 'phone', 'password', 'confirmPassword', 'role']
        for field in required_fields:
            if field not in data or not data[field]:
                return False, f"{field} is required"
        
        # Validate full name
        is_valid, message = Validators.validate_full_name(data['fullName'])
        if not is_valid:
            return False, message
        
        # Validate email
        is_valid, message = Validators.validate_email(data['email'])
        if not is_valid:
            return False, message
        
        # Validate phone
        is_valid, message = Validators.validate_phone(data['phone'])
        if not is_valid:
            return False, message
        
        # Validate password
        is_valid, message = Validators.validate_password(data['password'])
        if not is_valid:
            return False, message
        
        # Check password and confirm password match
        if data['password'] != data['confirmPassword']:
            return False, "Passwords do not match"
        
        # Validate role
        is_valid, message = Validators.validate_role(data['role'])
        if not is_valid:
            return False, message
        
        return True, None


class LoginValidator:
    """Validates login request data"""
    
    @staticmethod
    def validate(data):
        """
        Validate login fields.
        
        Args:
            data (dict): Login form data
            
        Returns:
            tuple: (is_valid, error_message or None)
        """
        # Check required fields
        required_fields = ['email', 'password']
        for field in required_fields:
            if field not in data or not data[field]:
                return False, f"{field} is required"
        
        # Validate email format
        is_valid, message = Validators.validate_email(data['email'])
        if not is_valid:
            return False, message
        
        return True, None
