# Fixify Backend - Quick Start Guide

## 🚀 Setup in 5 Minutes

### 1. Clone Repository
```bash
cd Fixify-backend/backend
```

### 2. Create Virtual Environment
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS/Linux
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Setup Database

**Windows:**
```bash
# Open Command Prompt as Administrator
mysql -u root -p
```

**Then paste:**
```sql
CREATE DATABASE fixify_db;
CREATE USER 'fixify_user'@'localhost' IDENTIFIED BY 'fixify_password_123';
GRANT ALL PRIVILEGES ON fixify_db.* TO 'fixify_user'@'localhost';
FLUSH PRIVILEGES;
EXIT;
```

### 5. Configure .env File

Edit `.env` and update:

```
DB_USER=fixify_user
DB_PASSWORD=fixify_password_123
DB_NAME=fixify_db

MAIL_USERNAME=your-gmail@gmail.com
MAIL_PASSWORD=your-16-digit-app-password

SECRET_KEY=change-this-secret-key
JWT_SECRET_KEY=change-this-jwt-secret
```

**For Gmail:**
1. Go to https://myaccount.google.com/apppasswords
2. Generate 16-character app password
3. Paste in MAIL_PASSWORD

### 6. Run Backend
```bash
python app.py
```

✅ Server running at `http://localhost:5000`

## 🧪 Test API

### Test 1: Health Check
```bash
GET http://localhost:5000/api/health
```

### Test 2: Signup
```bash
POST http://localhost:5000/api/auth/signup

{
  "fullName": "Test User",
  "email": "test@example.com",
  "phone": "+1234567890",
  "password": "TestPassword123",
  "confirmPassword": "TestPassword123",
  "role": "customer"
}
```

### Test 3: Verify OTP
```bash
POST http://localhost:5000/api/auth/verify-otp

{
  "email": "test@example.com",
  "otp": "123456"  // Check email for OTP
}
```

### Test 4: Login
```bash
POST http://localhost:5000/api/auth/login

{
  "email": "test@example.com",
  "password": "TestPassword123"
}
```

## 📁 File Structure

```
backend/
├── app.py                 # Main app
├── config.py             # Configuration
├── requirements.txt      # Dependencies
├── .env                  # Environment vars
├── models/
│   └── user.py          # User model
├── services/
│   ├── auth_service.py  # Auth logic
│   ├── otp_service.py   # OTP logic
│   └── email_service.py # Email logic
├── controllers/
│   └── auth_controller.py # Handle requests
├── routes/
│   └── auth_routes.py   # API routes
├── utils/
│   ├── validators.py    # Validation
│   └── decorators.py    # JWT protection
└── database/
    └── db.py           # Database setup
```

## 🔗 Connect React

```javascript
// axiosConfig.js
import axios from 'axios';

const API = axios.create({
  baseURL: 'http://localhost:5000/api'
});

API.interceptors.request.use((config) => {
  const token = localStorage.getItem('token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

export default API;
```

## ✅ Troubleshooting

**Port 5000 already in use:**
```bash
# Change port in app.py
app.run(host='0.0.0.0', port=5001, debug=True)
```

**Module import error:**
```bash
pip install -r requirements.txt
```

**Database error:**
- Check MySQL is running
- Verify credentials in .env

**Email not sending:**
- Enable 2FA on Gmail
- Generate app password
- Use app password in .env

## 📚 Full Documentation

See `README.md` for complete documentation.

## 🎯 Next Features to Add

- Get user profile
- Update profile
- Worker portfolio
- Job listings
- Applications
- Ratings
- Chat
- Payments

---

**Ready to go! 🚀**
