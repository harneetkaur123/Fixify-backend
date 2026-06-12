"""
Input validation utilities for API endpoints.
Validates user input data before processing.
"""

import re
import json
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

    @staticmethod
    def parse_optional_float(value, field_name):
        """Parse an optional non-negative number."""
        if value in (None, ''):
            return True, None, None
        try:
            parsed = float(value)
        except (TypeError, ValueError):
            return False, None, f"Invalid {field_name}"
        if parsed < 0:
            return False, None, f"Invalid {field_name}"
        return True, parsed, None

    @staticmethod
    def parse_optional_int(value, field_name):
        """Parse an optional non-negative integer."""
        if value in (None, ''):
            return True, None, None
        try:
            parsed = int(value)
        except (TypeError, ValueError):
            return False, None, f"Invalid {field_name}"
        if parsed < 0:
            return False, None, f"Invalid {field_name}"
        return True, parsed, None

    @staticmethod
    def parse_optional_bool(value, default=True):
        """Parse booleans from JSON values or multipart form strings."""
        if value in (None, ''):
            return default
        if isinstance(value, bool):
            return value
        if isinstance(value, str):
            lowered = value.strip().lower()
            if lowered in ('true', '1', 'yes', 'on'):
                return True
            if lowered in ('false', '0', 'no', 'off'):
                return False
        return None

    @staticmethod
    def parse_skills(value):
        """Parse skills from a JSON list, JSON string, comma string, or empty value."""
        if value in (None, ''):
            return True, None, None
        if isinstance(value, list):
            return True, [str(skill).strip() for skill in value if str(skill).strip()], None
        if isinstance(value, str):
            text = value.strip()
            if not text:
                return True, None, None
            try:
                parsed = json.loads(text)
            except json.JSONDecodeError:
                parsed = [skill.strip() for skill in text.split(',') if skill.strip()]
            if isinstance(parsed, list):
                return True, [str(skill).strip() for skill in parsed if str(skill).strip()], None
        return False, None, "Skills must be a list"

    @staticmethod
    def validate_profile_photo(file, allowed_extensions, max_size):
        """Validate uploaded profile image extension and size."""
        if not file or not file.filename:
            return True, "No profile photo provided"
        extension = file.filename.rsplit('.', 1)[-1].lower() if '.' in file.filename else ''
        if extension not in allowed_extensions:
            return False, "Profile photo must be jpg, jpeg, png, or webp"
        current_position = file.stream.tell()
        file.stream.seek(0, 2)
        size = file.stream.tell()
        file.stream.seek(current_position)
        if size > max_size:
            max_mb = int(max_size / (1024 * 1024))
            return False, f"Profile photo size must be {max_mb}MB or less"
        return True, "Valid profile photo"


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
        if 'fullName' not in data and 'name' in data:
            data['fullName'] = data['name']
        if 'confirmPassword' not in data and 'password' in data:
            data['confirmPassword'] = data['password']
        if 'role' not in data or not data.get('role'):
            data['role'] = 'worker'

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

        is_valid, parsed, message = Validators.parse_optional_float(data.get('daily_wages'), 'daily wages')
        if not is_valid:
            return False, message
        data['daily_wages'] = parsed

        is_valid, parsed, message = Validators.parse_optional_float(data.get('hourly_wages'), 'hourly wages')
        if not is_valid:
            return False, message
        data['hourly_wages'] = parsed

        is_valid, parsed, message = Validators.parse_optional_int(data.get('experience'), 'experience')
        if not is_valid:
            return False, message
        data['experience'] = parsed

        pincode = data.get('pincode')
        if pincode not in (None, ''):
            pincode = str(pincode).strip()
            if len(pincode) < 4 or len(pincode) > 20:
                return False, "Pincode must be 4 to 20 characters"
            data['pincode'] = pincode

        short_bio = data.get('short_bio')
        if short_bio not in (None, '') and len(str(short_bio)) > 1000:
            return False, "Short bio must be 1000 characters or less"

        available_status = Validators.parse_optional_bool(data.get('available_status'), default=True)
        if available_status is None:
            return False, "Invalid available status"
        data['available_status'] = available_status

        is_valid, skills, message = Validators.parse_skills(data.get('skills'))
        if not is_valid:
            return False, message
        data['skills'] = skills
        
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
