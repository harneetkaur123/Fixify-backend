# Fixify Backend - Worker Hiring Web App

A production-ready, beginner-friendly Flask backend for the Fixify (Rozgaar) worker hiring web application.

## 📋 Features

✅ **User Authentication**
- User signup with email and phone
- OTP-based email verification
- Secure password hashing (bcrypt)
- JWT token-based login
- Role-based access (customer/worker)

✅ **Security**
- Password hashing with bcrypt
- JWT authentication for protected routes
- CORS enabled for React frontend
- Input validation and error handling
- Secure OTP management with expiry

✅ **Email Verification**
- 6-digit OTP generation
- Professional HTML email templates
- OTP expiry (5 minutes)
- Resend OTP functionality

✅ **Database**
- MySQL with SQLAlchemy ORM
- User model with all required fields
- Automatic table creation

✅ **Code Quality**
- Clean MVC architecture
- Well-commented code
- Environment variables for configuration
- Separate services, controllers, routes, models
- Beginner-friendly structure

## 🏗️ Project Structure

```
backend/
├── app.py                    # Main Flask application
├── config.py               # Configuration management
├── requirements.txt        # Python dependencies
├── .env                    # Environment variables (template)
│
├── models/
│   ├── __init__.py
│   └── user.py            # User database model
│
├── services/
│   ├── __init__.py
│   ├── auth_service.py    # Authentication business logic
│   ├── otp_service.py     # OTP generation and validation
│   └── email_service.py   # Email sending service
│
├── controllers/
│   ├── __init__.py
│   └── auth_controller.py # Request/response handling
│
├── routes/
│   ├── __init__.py
│   └── auth_routes.py     # API endpoint definitions
│
├── utils/
│   ├── __init__.py
│   ├── validators.py      # Input validation
│   └── decorators.py      # Custom decorators
│
├── database/
│   ├── __init__.py
│   └── db.py             # Database initialization
│
├── templates/             # HTML templates (future use)
└── static/               # Static files (future use)
```

## 🚀 Quick Start

### 1. Prerequisites
- Python 3.8+
- MySQL Server
- pip (Python package manager)

### 2. Setup Instructions

#### Step 1: Clone the repository
```bash
cd Fixify-backend
```

#### Step 2: Create virtual environment
```bash
# On Windows
python -m venv venv
venv\Scripts\activate

# On macOS/Linux
python3 -m venv venv
source venv/bin/activate
```

#### Step 3: Install dependencies
```bash
pip install -r backend/requirements.txt
```

#### Step 4: Setup MySQL Database
```sql
-- Open MySQL command line and run:
CREATE DATABASE fixify_db;
CREATE USER 'fixify_user'@'localhost' IDENTIFIED BY 'secure_password_here';
GRANT ALL PRIVILEGES ON fixify_db.* TO 'fixify_user'@'localhost';
FLUSH PRIVILEGES;
```

#### Step 5: Configure environment variables
```bash
# Navigate to backend folder
cd backend

# Edit .env file with your settings:
# - Database credentials
# - Email (Gmail) credentials
# - Secret keys
# - Frontend URL
```

**Important Email Setup (Gmail):**
1. Enable 2-factor authentication in Gmail
2. Generate an "App Password" (16-character password)
3. Use this password in `.env` as `MAIL_PASSWORD`
4. Use your Gmail address as `MAIL_USERNAME`

#### Step 6: Run the Flask app
```bash
# From backend folder
python app.py
```

The server will start at `http://localhost:5000`

## 📡 API Endpoints

### Base URL
```
http://localhost:5000/api
```

### 1. Signup
**Endpoint:** `POST /api/auth/signup`

**Request Body:**
```json
{
  "fullName": "John Doe",
  "email": "john@example.com",
  "phone": "+1234567890",
  "password": "SecurePass123",
  "confirmPassword": "SecurePass123",
  "role": "customer"
}
```

**Success Response (201):**
```json
{
  "success": true,
  "message": "Signup successful. OTP sent to email.",
  "data": {
    "id": 1,
    "email": "john@example.com"
  }
}
```

**Error Response (400):**
```json
{
  "success": false,
  "message": "Email already registered"
}
```

---

### 2. Verify OTP
**Endpoint:** `POST /api/auth/verify-otp`

**Request Body:**
```json
{
  "email": "john@example.com",
  "otp": "123456"
}
```

**Success Response (200):**
```json
{
  "success": true,
  "message": "Email verified successfully"
}
```

**Error Response (400):**
```json
{
  "success": false,
  "message": "OTP has expired. Please request a new OTP."
}
```

---

### 3. Login
**Endpoint:** `POST /api/auth/login`

**Request Body:**
```json
{
  "email": "john@example.com",
  "password": "SecurePass123"
}
```

**Success Response (200):**
```json
{
  "success": true,
  "message": "Login successful",
  "token": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "user": {
    "id": 1,
    "name": "John Doe",
    "email": "john@example.com",
    "phone": "+1234567890",
    "role": "customer",
    "is_verified": true,
    "created_at": "2024-05-19T10:30:00"
  }
}
```

**Error Response (401):**
```json
{
  "success": false,
  "message": "Email not verified. Please verify your email first."
}
```

---

### 4. Resend OTP
**Endpoint:** `POST /api/auth/resend-otp`

**Request Body:**
```json
{
  "email": "john@example.com"
}
```

**Success Response (200):**
```json
{
  "success": true,
  "message": "OTP resent to email"
}
```

---

### 5. Health Check
**Endpoint:** `GET /api/health`

**Response (200):**
```json
{
  "success": true,
  "message": "Backend is running",
  "status": "healthy"
}
```

---

## 🔒 Security Features

### 1. Password Security
- Passwords are hashed using bcrypt with salt
- Passwords never stored in plain text
- Minimum 8 characters required

### 2. JWT Authentication
- Secure token-based authentication
- Access token expires in 24 hours
- Tokens stored in HTTP headers

### 3. Email Verification
- 6-digit OTP with 5-minute expiry
- OTP cleared after verification
- Resend OTP functionality

### 4. Input Validation
- Email format validation
- Phone number validation (10-15 digits)
- Password confirmation validation
- Role validation (customer/worker)

### 5. Error Handling
- Proper HTTP status codes
- Meaningful error messages
- No sensitive data in error responses

## 🔗 Connecting React Frontend

### 1. Install Axios (or fetch API)
```bash
npm install axios
```

### 2. Create API Configuration
```javascript
// src/api/axiosConfig.js
import axios from 'axios';

const API = axios.create({
  baseURL: 'http://localhost:5000/api',
  headers: {
    'Content-Type': 'application/json'
  }
});

// Add token to requests
API.interceptors.request.use((config) => {
  const token = localStorage.getItem('token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

export default API;
```

### 3. Example API Call (Signup)
```javascript
// src/services/authService.js
import API from '../api/axiosConfig';

export const signup = async (userData) => {
  try {
    const response = await API.post('/auth/signup', userData);
    return response.data;
  } catch (error) {
    throw error.response.data;
  }
};

export const verifyOtp = async (email, otp) => {
  try {
    const response = await API.post('/auth/verify-otp', { email, otp });
    return response.data;
  } catch (error) {
    throw error.response.data;
  }
};

export const login = async (email, password) => {
  try {
    const response = await API.post('/auth/login', { email, password });
    if (response.data.success) {
      localStorage.setItem('token', response.data.token);
      localStorage.setItem('user', JSON.stringify(response.data.user));
    }
    return response.data;
  } catch (error) {
    throw error.response.data;
  }
};
```

### 4. Use in React Components
```javascript
// src/pages/SignupPage.jsx
import { useState } from 'react';
import { signup } from '../services/authService';

export default function SignupPage() {
  const [formData, setFormData] = useState({
    fullName: '',
    email: '',
    phone: '',
    password: '',
    confirmPassword: '',
    role: 'customer'
  });

  const handleSignup = async (e) => {
    e.preventDefault();
    try {
      const result = await signup(formData);
      if (result.success) {
        alert('OTP sent! Check your email.');
        // Redirect to OTP verification page
      }
    } catch (error) {
      alert(error.message);
    }
  };

  return (
    <form onSubmit={handleSignup}>
      {/* Form fields */}
    </form>
  );
}
```

## 🧪 API Testing with Postman

### 1. Download and Install Postman
Download from: https://www.postman.com/downloads/

### 2. Create New Collection
- Name: "Fixify Backend"
- Click Create

### 3. Test Signup Endpoint

**Step 1:** Create new POST request
- URL: `http://localhost:5000/api/auth/signup`
- Select "Body" tab
- Choose "raw" and "JSON"

**Step 2:** Enter request body
```json
{
  "fullName": "John Doe",
  "email": "john@example.com",
  "phone": "+1234567890",
  "password": "SecurePass123",
  "confirmPassword": "SecurePass123",
  "role": "customer"
}
```

**Step 3:** Click Send

### 4. Test Verify OTP Endpoint

```json
{
  "email": "john@example.com",
  "otp": "123456"
}
```

### 5. Test Login Endpoint

```json
{
  "email": "john@example.com",
  "password": "SecurePass123"
}
```

**After login:** Copy the returned token
- Click "Authorization" tab
- Type: Bearer Token
- Paste the token

### 6. Save Response in Variable

For automated testing, save the token:
```javascript
// In Tests tab
if (pm.response.code === 200) {
  pm.environment.set("token", pm.response.json().token);
}
```

## 🗄️ Database Schema

### User Table

```sql
CREATE TABLE users (
  id INT PRIMARY KEY AUTO_INCREMENT,
  full_name VARCHAR(100) NOT NULL,
  email VARCHAR(120) UNIQUE NOT NULL,
  phone VARCHAR(20) UNIQUE NOT NULL,
  password VARCHAR(255) NOT NULL,
  role VARCHAR(20) NOT NULL,
  is_verified BOOLEAN DEFAULT FALSE,
  otp VARCHAR(6),
  otp_expiry DATETIME,
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);
```

## 🔧 Configuration Explanation

### config.py
- **SQLALCHEMY_DATABASE_URI:** Database connection string
- **JWT_SECRET_KEY:** Secret key for JWT signing
- **JWT_ACCESS_TOKEN_EXPIRES:** Token expiration time
- **MAIL_*:** Email service configuration
- **OTP_EXPIRY_MINUTES:** OTP validity duration
- **FRONTEND_URL:** React frontend URL (for CORS)

### .env File
```
FLASK_ENV=development              # development or production
FLASK_DEBUG=True                   # Enable debug mode

DB_HOST=localhost                  # Database host
DB_USER=fixify_user                # Database user
DB_PASSWORD=secure_password        # Database password
DB_NAME=fixify_db                  # Database name
DB_PORT=3306                       # MySQL port

MAIL_SERVER=smtp.gmail.com         # SMTP server
MAIL_PORT=587                      # SMTP port
MAIL_USE_TLS=True                  # Use TLS encryption
MAIL_USERNAME=your-email@gmail.com # Gmail address
MAIL_PASSWORD=app-password         # Gmail app password

JWT_SECRET_KEY=your-secret-key     # JWT signing key
JWT_ACCESS_TOKEN_EXPIRES=86400     # 24 hours in seconds

OTP_EXPIRY_MINUTES=5               # OTP valid for 5 minutes

FRONTEND_URL=http://localhost:5173 # React app URL
```

## 📝 Code Structure Explanation

### Models (models/user.py)
- Defines User database schema
- Password hashing with `set_password()`
- Password verification with `check_password()`
- `to_dict()` for JSON serialization

### Services (services/)
- **auth_service.py:** Business logic for signup, login, OTP verification
- **otp_service.py:** OTP generation and validation
- **email_service.py:** Email sending (Gmail via SMTP)

### Controllers (controllers/auth_controller.py)
- Handles HTTP requests
- Input validation
- Calls services for business logic
- Formats and returns JSON responses

### Routes (routes/auth_routes.py)
- Maps API endpoints to controller methods
- Uses Flask Blueprints for clean organization

### Utils (utils/)
- **validators.py:** Input validation functions
- **decorators.py:** Custom decorators for JWT protection

## 🚨 Common Issues and Solutions

### Issue 1: "Module not found" errors
**Solution:**
```bash
# Make sure you're in venv
source venv/bin/activate  # macOS/Linux
venv\Scripts\activate     # Windows

# Reinstall requirements
pip install -r backend/requirements.txt
```

### Issue 2: Database connection error
**Solution:**
- Verify MySQL is running
- Check database credentials in .env
- Ensure database exists: `CREATE DATABASE fixify_db;`

### Issue 3: Email not sending
**Solution:**
- Enable Gmail 2-factor authentication
- Generate app password (not regular password)
- Add app password to .env as MAIL_PASSWORD
- Check firewall settings

### Issue 4: CORS errors with React
**Solution:**
- Verify React app URL in FRONTEND_URL (.env)
- Ensure backend is running
- Check browser console for specific CORS error

### Issue 5: JWT token invalid
**Solution:**
- Check token is sent in Authorization header: `Authorization: Bearer <token>`
- Token expires after 24 hours
- Re-login to get new token

## 📚 Additional Resources

- Flask Documentation: https://flask.palletsprojects.com/
- SQLAlchemy ORM: https://www.sqlalchemy.org/
- JWT Guide: https://jwt.io/introduction
- Flask-JWT-Extended: https://flask-jwt-extended.readthedocs.io/
- Postman Docs: https://learning.postman.com/

## 🤝 Contributing

To add new features:
1. Create new model in models/ if needed
2. Create service logic in services/
3. Create controller methods in controllers/
4. Add routes in routes/
5. Test with Postman

## 📄 License

MIT License - Feel free to use for your projects

## ✅ Next Steps

1. **User Profile Routes** - Get/update user profile
2. **Worker Profiles** - Specialized worker information
3. **Job Posts** - Create and manage job listings
4. **Job Applications** - Apply for jobs
5. **Ratings & Reviews** - Review system
6. **Payment Integration** - Stripe or Razorpay
7. **Real-time Chat** - Socket.io for messaging
8. **Notifications** - Push notifications

## 🎯 Production Deployment

For production:
1. Change FLASK_ENV to "production"
2. Use strong SECRET_KEY and JWT_SECRET_KEY
3. Use production database (hosted)
4. Use production email service
5. Enable HTTPS
6. Use Gunicorn instead of Flask dev server
7. Deploy on Heroku, AWS, DigitalOcean, etc.

```bash
# Production run with Gunicorn
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

---

**Happy coding! 🚀**

For questions or issues, please check the code comments or refer to the documentation above.
