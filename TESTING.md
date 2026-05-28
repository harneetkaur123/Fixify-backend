"""
TESTING GUIDE FOR FIXIFY BACKEND

This guide explains how to test all API endpoints.
You can use Postman, curl, or Python requests.
"""

# ============================================
# PREREQUISITES
# ============================================
# 1. Backend running: python app.py
# 2. MySQL database configured and running
# 3. .env file with valid configuration


# ============================================
# METHOD 1: POSTMAN (GUI) - RECOMMENDED
# ============================================

STEP 1: Create Environment
- Open Postman
- Click "Environments" (left sidebar)
- Click "Create Environment"
- Name: "Fixify Development"
- Add variables:
  - base_url: http://localhost:5000/api
  - token: (leave empty for now)
  - email: test@example.com

STEP 2: Create Collection
- Click "Collections" (left sidebar)
- Click "Create Collection"
- Name: "Fixify API"

STEP 3: Add Requests
- Right-click collection
- Click "Add request"
- Create requests for each endpoint (see below)

STEP 4: Configure Request
- Method: POST
- URL: {{base_url}}/auth/signup
- Headers: Content-Type: application/json
- Body (raw JSON):
  {
    "fullName": "Test User",
    "email": "test@example.com",
    "phone": "+1234567890",
    "password": "Password123",
    "confirmPassword": "Password123",
    "role": "customer"
  }

STEP 5: Save Response Values
- Click "Tests" tab
- Add script to save token:
  
  if (pm.response.code === 200) {
    const data = pm.response.json();
    if (data.token) {
      pm.environment.set("token", data.token);
    }
  }


# ============================================
# METHOD 2: CURL (Command Line)
# ============================================

# 1. HEALTH CHECK
curl -X GET http://localhost:5000/api/health

# 2. SIGNUP
curl -X POST http://localhost:5000/api/auth/signup \
  -H "Content-Type: application/json" \
  -d '{
    "fullName": "Test User",
    "email": "test@example.com",
    "phone": "+1234567890",
    "password": "Password123",
    "confirmPassword": "Password123",
    "role": "customer"
  }'

# 3. VERIFY OTP (replace with actual OTP from email)
curl -X POST http://localhost:5000/api/auth/verify-otp \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "otp": "123456"
  }'

# 4. LOGIN
curl -X POST http://localhost:5000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "password": "Password123"
  }'

# 5. RESEND OTP
curl -X POST http://localhost:5000/api/auth/resend-otp \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com"
  }'


# ============================================
# METHOD 3: PYTHON REQUESTS
# ============================================

"""
# Install: pip install requests
"""

import requests
import json

BASE_URL = "http://localhost:5000/api"

def test_signup():
    """Test signup endpoint"""
    data = {
        "fullName": "Test User",
        "email": "test@example.com",
        "phone": "+1234567890",
        "password": "Password123",
        "confirmPassword": "Password123",
        "role": "customer"
    }
    
    response = requests.post(
        f"{BASE_URL}/auth/signup",
        json=data,
        headers={"Content-Type": "application/json"}
    )
    
    print("Status:", response.status_code)
    print("Response:", json.dumps(response.json(), indent=2))
    return response.json()

def test_verify_otp(email, otp):
    """Test OTP verification"""
    data = {
        "email": email,
        "otp": otp
    }
    
    response = requests.post(
        f"{BASE_URL}/auth/verify-otp",
        json=data,
        headers={"Content-Type": "application/json"}
    )
    
    print("Status:", response.status_code)
    print("Response:", json.dumps(response.json(), indent=2))
    return response.json()

def test_login(email, password):
    """Test login endpoint"""
    data = {
        "email": email,
        "password": password
    }
    
    response = requests.post(
        f"{BASE_URL}/auth/login",
        json=data,
        headers={"Content-Type": "application/json"}
    )
    
    print("Status:", response.status_code)
    print("Response:", json.dumps(response.json(), indent=2))
    return response.json()

# Run tests
print("=== SIGNUP TEST ===")
signup_result = test_signup()

print("\n=== LOGIN TEST ===")
login_result = test_login("test@example.com", "Password123")

if login_result.get("success"):
    token = login_result.get("token")
    print(f"\nToken received: {token[:20]}...")


# ============================================
# METHOD 4: JAVASCRIPT/AXIOS (for React)
# ============================================

/*
// Install: npm install axios
*/

import axios from 'axios';

const API_BASE = 'http://localhost:5000/api';

const api = axios.create({
  baseURL: API_BASE,
  headers: {
    'Content-Type': 'application/json'
  }
});

// Signup test
async function testSignup() {
  try {
    const response = await api.post('/auth/signup', {
      fullName: 'Test User',
      email: 'test@example.com',
      phone: '+1234567890',
      password: 'Password123',
      confirmPassword: 'Password123',
      role: 'customer'
    });
    
    console.log('Signup Response:', response.data);
    return response.data;
  } catch (error) {
    console.error('Signup Error:', error.response?.data || error.message);
  }
}

// Login test
async function testLogin() {
  try {
    const response = await api.post('/auth/login', {
      email: 'test@example.com',
      password: 'Password123'
    });
    
    console.log('Login Response:', response.data);
    
    // Save token
    if (response.data.token) {
      localStorage.setItem('token', response.data.token);
      api.defaults.headers.common['Authorization'] = `Bearer ${response.data.token}`;
    }
    
    return response.data;
  } catch (error) {
    console.error('Login Error:', error.response?.data || error.message);
  }
}

// Run tests
testSignup();
testLogin();


# ============================================
# EXPECTED RESPONSES
# ============================================

## Signup Success (201)
{
  "success": true,
  "message": "Signup successful. OTP sent to email.",
  "data": {
    "id": 1,
    "email": "test@example.com"
  }
}

## Signup Error (400)
{
  "success": false,
  "message": "Email already registered"
}

## OTP Verify Success (200)
{
  "success": true,
  "message": "Email verified successfully"
}

## Login Success (200)
{
  "success": true,
  "message": "Login successful",
  "token": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "user": {
    "id": 1,
    "name": "Test User",
    "email": "test@example.com",
    "phone": "+1234567890",
    "role": "customer",
    "is_verified": true,
    "created_at": "2024-05-19T10:30:00"
  }
}

## Login Error (401)
{
  "success": false,
  "message": "Invalid email or password"
}


# ============================================
# TROUBLESHOOTING
# ============================================

1. OTP not received?
   - Check spam folder in email
   - Verify MAIL_* settings in .env
   - Check Gmail app password is correct

2. Database connection error?
   - Ensure MySQL is running
   - Verify DB credentials in .env
   - Run: CREATE DATABASE fixify_db;

3. Port 5000 in use?
   - Change port in app.py
   - Or: lsof -i :5000 and kill process

4. CORS error?
   - Verify FRONTEND_URL in .env
   - Ensure React app running on correct port

5. JWT token invalid?
   - Token might be expired (24 hours)
   - Login again to get new token
   - Check token is in Authorization header


# ============================================
# TEST CHECKLIST
# ============================================

✓ Backend running on localhost:5000
✓ Database created and tables exist
✓ Email service configured (Gmail)
✓ Health check returns 200
✓ Signup with valid data works
✓ OTP email received
✓ OTP verification works
✓ Login returns JWT token
✓ Token is valid and not expired
✓ Resend OTP functionality works
✓ Error handling for invalid data
✓ CORS works with React frontend

# ============================================

For more information, see README.md
