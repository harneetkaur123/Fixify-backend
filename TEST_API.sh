"""
API Testing Script
Test all API endpoints with curl commands.
Copy and paste these in your terminal (or use PowerShell on Windows).
"""

# ============================================
# HEALTH CHECK
# ============================================
echo "Testing Health Check..."
curl -X GET http://localhost:5000/api/health


# ============================================
# TEST 1: SIGNUP
# ============================================
echo "Test 1: Signup"
curl -X POST http://localhost:5000/api/auth/signup \
  -H "Content-Type: application/json" \
  -d "{
    \"fullName\": \"John Doe\",
    \"email\": \"john@example.com\",
    \"phone\": \"+1234567890\",
    \"password\": \"SecurePass123\",
    \"confirmPassword\": \"SecurePass123\",
    \"role\": \"customer\"
  }"


# ============================================
# TEST 2: VERIFY OTP
# Replace OTP with actual OTP from email
# ============================================
echo "Test 2: Verify OTP"
curl -X POST http://localhost:5000/api/auth/verify-otp \
  -H "Content-Type: application/json" \
  -d "{
    \"email\": \"john@example.com\",
    \"otp\": \"123456\"
  }"


# ============================================
# TEST 3: LOGIN
# ============================================
echo "Test 3: Login"
curl -X POST http://localhost:5000/api/auth/login \
  -H "Content-Type: application/json" \
  -d "{
    \"email\": \"john@example.com\",
    \"password\": \"SecurePass123\"
  }"


# ============================================
# TEST 4: RESEND OTP
# ============================================
echo "Test 4: Resend OTP"
curl -X POST http://localhost:5000/api/auth/resend-otp \
  -H "Content-Type: application/json" \
  -d "{
    \"email\": \"john@example.com\"
  }"


# ============================================
# NOTES
# ============================================
# 1. Make sure backend is running on port 5000
# 2. Update email, phone, and OTP values as needed
# 3. Check the JSON responses for errors
# 4. Save the JWT token from login response for future authenticated requests
