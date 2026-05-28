# 📚 PROJECT OVERVIEW - FIXIFY BACKEND

## What You've Got

A **complete, production-ready Flask backend** for Fixify (Rozgaar) worker hiring web app with:

✅ User authentication (signup, login, OTP verification)
✅ Email-based OTP verification
✅ Secure password hashing (bcrypt)
✅ JWT token authentication
✅ MySQL database with SQLAlchemy ORM
✅ CORS enabled for React frontend
✅ Clean MVC architecture
✅ Comprehensive error handling
✅ Full API documentation
✅ Testing guide
✅ Beginner-friendly code with comments

---

## 🎯 File-by-File Explanation

### **Root Files**

| File | Purpose |
|------|---------|
| `README.md` | Complete documentation with API endpoints, setup, deployment |
| `QUICKSTART.md` | Quick 5-minute setup guide |
| `TESTING.md` | API testing guide (Postman, curl, Python, JavaScript) |
| `TEST_API.sh` | Shell script with curl commands for testing |
| `.gitignore` | Git ignore patterns (venv, .env, __pycache__, etc.) |

### **Backend Folder**

```
backend/
├── app.py                  # Main Flask application (entry point)
├── config.py              # Configuration management (dev/prod/test)
├── requirements.txt       # All Python dependencies
├── .env                   # Environment variables (YOUR secrets go here)
├── .env.example           # Template for .env file
├── init_db.py             # Database initialization script
│
├── models/
│   ├── __init__.py
│   └── user.py            # User database model with password hashing
│
├── services/              # Business logic layer
│   ├── __init__.py
│   ├── auth_service.py    # Signup, login, OTP verification logic
│   ├── otp_service.py     # OTP generation and validation
│   └── email_service.py   # Email sending (Gmail SMTP)
│
├── controllers/           # Request/response handling
│   ├── __init__.py
│   └── auth_controller.py # Handles HTTP requests for auth
│
├── routes/                # API endpoint definitions
│   ├── __init__.py
│   └── auth_routes.py     # All auth endpoints
│
├── utils/                 # Utility functions
│   ├── __init__.py
│   ├── validators.py      # Input validation (email, phone, password, OTP)
│   └── decorators.py      # JWT protection decorator
│
├── database/              # Database setup
│   ├── __init__.py
│   └── db.py             # SQLAlchemy ORM initialization
│
├── templates/             # HTML templates (for future email templates)
└── static/               # Static files (future use)
```

---

## 🔄 How Code Flows

### **Example: User Signup**

```
1. React Frontend sends POST to /api/auth/signup
                                    ↓
2. Flask app routes to auth_bp blueprint
                                    ↓
3. Routes file calls AuthController.signup()
                                    ↓
4. Controller validates input using SignupValidator
                                    ↓
5. Controller calls AuthService.register_user()
                                    ↓
6. Service:
   - Checks if email/phone already exists
   - Creates User model instance
   - Hashes password with bcrypt
   - Generates 6-digit OTP
   - Saves to MySQL database
   - Calls EmailService.send_otp_email()
                                    ↓
7. EmailService sends OTP via Gmail SMTP
                                    ↓
8. Controller returns JSON response to React
```

### **Example: User Login**

```
1. React sends POST /api/auth/login with email + password
                                    ↓
2. Controller validates input
                                    ↓
3. AuthService finds user in database
                                    ↓
4. Service checks:
   - Email exists?
   - Email verified?
   - Password matches (using bcrypt.checkpw)?
                                    ↓
5. If all good:
   - Generate JWT token using Flask-JWT-Extended
   - Return token + user data to frontend
                                    ↓
6. Frontend saves token in localStorage
   - Token sent in Authorization header for protected routes
```

---

## 📝 Key Features Explained

### 1. **User Model (models/user.py)**

**Fields:**
- `id`: Auto-increment primary key
- `full_name`: User's full name
- `email`: Unique email (indexed for fast lookup)
- `phone`: Unique phone (indexed)
- `password`: Bcrypt-hashed password (never plain text!)
- `role`: 'customer' or 'worker'
- `is_verified`: Email verification status
- `otp`: Current 6-digit OTP
- `otp_expiry`: When OTP expires
- `created_at`: Account creation timestamp

**Methods:**
- `set_password(pwd)`: Hashes password with bcrypt
- `check_password(pwd)`: Verifies password against hash
- `to_dict()`: Converts to JSON

### 2. **OTP Service (services/otp_service.py)**

```python
# Generate random 6-digit OTP
otp = OTPService.generate_otp()  # Returns "483921"

# Calculate expiry time (5 minutes from now)
expiry = OTPService.get_otp_expiry(5)

# Validate OTP
is_valid, msg = OTPService.is_otp_valid(db_otp, user_otp, expiry)
```

### 3. **Email Service (services/email_service.py)**

Sends professional HTML emails using Gmail SMTP:
- OTP verification email
- Welcome email after verification

### 4. **Auth Service (services/auth_service.py)**

Core authentication logic:
- `register_user()`: Create account with OTP
- `verify_otp()`: Verify email via OTP
- `login_user()`: Authenticate and return JWT token
- `resend_otp()`: Resend OTP to email

### 5. **Input Validation (utils/validators.py)**

Validates all user input:
- Email format
- Phone number (10-15 digits)
- Password (min 8 chars)
- Full name (2-100 chars)
- Role (customer/worker)
- OTP (6 digits)

### 6. **JWT Protection (utils/decorators.py)**

```python
@app.route('/protected')
@token_required
def protected_route():
    user_id = get_jwt_identity()
    # Route only accessible with valid JWT token
```

---

## 🔐 Security Implementation

### **Password Security**
```python
# When user signs up:
user.set_password('MyPassword123')
# Internally: 
# 1. Generate random salt
# 2. Hash password with salt using bcrypt
# 3. Store hash in database (NOT the password!)

# When user logs in:
if user.check_password('MyPassword123'):
    # Compares provided password against stored hash
    # Returns True if match, False otherwise
```

### **OTP Security**
- 6 random digits (1 in 1 million combinations)
- Expires in 5 minutes
- Stored in database, cleared after use
- Cannot be reused

### **JWT Security**
- Signed with SECRET_KEY
- Expires after 24 hours
- Sent in Authorization header
- Cannot be forged without knowing secret key

### **Email Security**
- 2FA required on Gmail
- App-specific password (not regular password)
- TLS encryption (smtp.gmail.com:587)

---

## 🚀 API Endpoints Summary

All endpoints are under `/api/`

| Endpoint | Method | Purpose | Auth |
|----------|--------|---------|------|
| `/auth/signup` | POST | Register user | No |
| `/auth/verify-otp` | POST | Verify email OTP | No |
| `/auth/login` | POST | Login user | No |
| `/auth/resend-otp` | POST | Resend OTP | No |
| `/health` | GET | Health check | No |

**Future endpoints to add:**
- `/user/profile` - Get user profile
- `/user/update` - Update profile
- `/worker/profile` - Worker portfolio
- `/jobs` - Job listings
- `/jobs/apply` - Apply for job
- `/ratings` - Reviews and ratings

---

## 🛠️ How to Add New Endpoints

**Example: Add endpoint to get user profile**

**Step 1:** Add method to `models/user.py` if needed

**Step 2:** Add business logic to service:
```python
# In services/auth_service.py
@staticmethod
def get_user_profile(user_id):
    user = User.query.get(user_id)
    if not user:
        return None
    return user.to_dict()
```

**Step 3:** Add controller method:
```python
# In controllers/auth_controller.py
@staticmethod
def get_profile():
    user_id = get_jwt_identity()
    user_data = AuthService.get_user_profile(user_id)
    if user_data:
        return jsonify({'success': True, 'user': user_data}), 200
    return jsonify({'success': False}), 404
```

**Step 4:** Add route:
```python
# In routes/auth_routes.py
@auth_bp.route('/profile', methods=['GET'])
@token_required
def get_profile():
    return AuthController.get_profile()
```

**Done!** Your new endpoint is ready.

---

## 🐛 Debugging Tips

### Check Database
```python
# In terminal with venv activated
python
from database.db import db
from models.user import User
from app import create_app

app = create_app()
with app.app_context():
    users = User.query.all()
    for user in users:
        print(f"ID: {user.id}, Email: {user.email}, Verified: {user.is_verified}")
```

### Check Email Configuration
```python
# Test email sending in Flask shell
from app import create_app
from services.email_service import EmailService

app = create_app()
with app.app_context():
    sent = EmailService.send_otp_email('test@example.com', 'Test', '123456')
    print("Email sent:", sent)
```

### View Logs
```bash
# Watch Flask debug output
python app.py

# Or check database errors
tail -f logs/errors.log
```

---

## 📊 Database Diagram

```
┌─────────────────────────────────┐
│          users table            │
├─────────────────────────────────┤
│ id (PK)                         │
│ full_name                       │
│ email (UNIQUE, INDEXED)         │
│ phone (UNIQUE, INDEXED)         │
│ password (bcrypt hashed)        │
│ role (customer/worker)          │
│ is_verified (bool)              │
│ otp (6 digits or NULL)          │
│ otp_expiry (datetime or NULL)   │
│ created_at (datetime)           │
└─────────────────────────────────┘
```

---

## 📦 Dependencies Explained

| Package | Purpose |
|---------|---------|
| `Flask` | Web framework |
| `Flask-SQLAlchemy` | ORM for database |
| `Flask-CORS` | Enable CORS for React |
| `Flask-Mail` | Send emails |
| `Flask-JWT-Extended` | JWT authentication |
| `python-dotenv` | Load .env variables |
| `bcrypt` | Password hashing |
| `PyMySQL` | MySQL connector |
| `email-validator` | Email validation |

---

## 🎓 Learning Path

**If you're new to Flask:**

1. **Understand Flask basics**
   - Read: `app.py` - How app is created
   - Understand: Routes, Blueprints, JSON responses

2. **Learn Database layer**
   - Read: `database/db.py` - SQLAlchemy setup
   - Read: `models/user.py` - Model definition

3. **Understand Authentication**
   - Read: `services/auth_service.py` - Auth logic
   - Read: `controllers/auth_controller.py` - Request handling

4. **Learn API design**
   - Read: `routes/auth_routes.py` - Endpoint definition
   - Test: Use Postman to call endpoints

5. **Explore Advanced Topics**
   - JWT tokens and expiry
   - Password security
   - CORS configuration
   - Environment variables

---

## 🔄 Development Workflow

```
1. Clone repo
   └─ cd Fixify-backend

2. Setup environment
   └─ python -m venv venv
   └─ venv\Scripts\activate
   └─ pip install -r backend/requirements.txt

3. Configure .env
   └─ Update database credentials
   └─ Update Gmail credentials

4. Setup database
   └─ Create MySQL database
   └─ python backend/init_db.py

5. Run backend
   └─ python backend/app.py
   └─ Runs on http://localhost:5000

6. Test API
   └─ Use Postman / curl / Python
   └─ Check TESTING.md for examples

7. Connect React
   └─ Update FRONTEND_URL in .env
   └─ Install axios in React
   └─ Create API client
   └─ Call endpoints from components

8. Deploy
   └─ Use production config
   └─ Deploy on Heroku/AWS/DigitalOcean
   └─ Use Gunicorn server
```

---

## 💡 Best Practices Used

✅ **Clean Code**
- Clear naming conventions
- Well-commented code
- Single responsibility principle

✅ **Security**
- No hardcoded secrets
- Password hashing
- JWT tokens
- Input validation

✅ **Scalability**
- Separation of concerns (MVC)
- Reusable services
- Modular code

✅ **Maintainability**
- Clear folder structure
- Documented code
- Error handling

✅ **Testing**
- Multiple testing methods provided
- Example requests
- Error scenarios covered

---

## 🚀 Next Steps

1. **Setup backend** (follow QUICKSTART.md)
2. **Test API** (use TESTING.md)
3. **Build React frontend** (connect using API examples)
4. **Add more features** (worker profiles, jobs, etc.)
5. **Deploy** (follow deployment guide in README.md)

---

## 📞 Support Resources

- **Flask Docs**: https://flask.palletsprojects.com/
- **SQLAlchemy**: https://www.sqlalchemy.org/
- **JWT**: https://jwt.io/
- **Postman**: https://learning.postman.com/
- **MySQL**: https://dev.mysql.com/doc/
- **Bcrypt**: https://github.com/pyca/bcrypt

---

## ✨ You're Ready!

You now have a complete, professional Flask backend ready for:
- Production use
- Team development
- Easy maintenance
- Future scaling

**Happy coding! 🎉**

---

**Version**: 1.0.0  
**Last Updated**: 2024-05-19  
**Status**: Production Ready ✅
