# ✅ INSTALLATION & SETUP CHECKLIST

Complete this checklist step-by-step to get your Fixify backend running.

---

## PART 1: PREREQUISITES

### ☐ Install Python
- [ ] Python 3.8 or higher
- [ ] Check: `python --version`

### ☐ Install MySQL
- [ ] Download MySQL Community Server (https://dev.mysql.com/downloads/mysql/)
- [ ] Install and start MySQL service
- [ ] Check: Open MySQL command line works

### ☐ Install Git (Optional)
- [ ] For version control
- [ ] Clone: `git clone https://github.com/harneetkaur123/Fixify-backend.git`

---

## PART 2: ENVIRONMENT SETUP

### ☐ Navigate to Project
```bash
cd Fixify-backend/backend
```

### ☐ Create Virtual Environment
**Windows:**
```bash
`python -m venv venv`
venv\Scripts\activate
```

**macOS/Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

✓ You should see `(venv)` in your terminal

### ☐ Verify Virtual Environment
```bash
python --version
pip --version
```

### ☐ Upgrade pip
```bash
python -m pip install --upgrade pip
```

---

## PART 3: INSTALL DEPENDENCIES

### ☐ Install Requirements
```bash
pip install -r requirements.txt
```

**Wait for installation to complete (~2-3 minutes)**

### ☐ Verify Installation
```bash
pip list
```

Should show:
- Flask
- Flask-SQLAlchemy
- Flask-CORS
- Flask-Mail
- Flask-JWT-Extended
- bcrypt
- python-dotenv
- email-validator
- PyMySQL

---

## PART 4: DATABASE SETUP

### ☐ Open MySQL Command Line

**Windows (Command Prompt as Administrator):**
```bash
mysql -u root -p
# Enter your MySQL password
```

**macOS/Linux:**
```bash
mysql -u root -p
# Enter your MySQL password
```

### ☐ Create Database & User

Copy-paste these commands in MySQL:

```sql
CREATE DATABASE fixify_db;

CREATE USER 'fixify_user'@'localhost' IDENTIFIED BY 'fixify_password_123';

GRANT ALL PRIVILEGES ON fixify_db.* TO 'fixify_user'@'localhost';

FLUSH PRIVILEGES;

EXIT;
```

### ☐ Verify Database Created
```sql
mysql -u fixify_user -p
# Enter password: fixify_password_123

USE fixify_db;
SHOW TABLES;

EXIT;
```

Should show empty (no tables yet - they'll be created by Flask)

---

## PART 5: ENVIRONMENT VARIABLES

### ☐ Copy .env Template
```bash
# In backend folder
copy .env.example .env    # Windows
# OR
cp .env.example .env      # macOS/Linux
```

### ☐ Edit .env File

Open `.env` in your text editor and update:

```
FLASK_ENV=development
FLASK_DEBUG=True

# Database - Use what we created above
DB_USER=fixify_user
DB_PASSWORD=fixify_password_123
DB_NAME=fixify_db
DB_HOST=localhost
DB_PORT=3306

# Email - Gmail configuration
MAIL_USERNAME=your-email@gmail.com
MAIL_PASSWORD=your-app-password

# Secrets - Change these!
SECRET_KEY=any-random-secret-key-here
JWT_SECRET_KEY=any-random-jwt-secret-here

# Frontend
FRONTEND_URL=http://localhost:5173
```

### ☐ Setup Gmail (for email sending)

1. Go to: https://myaccount.google.com
2. Go to Security tab (left side)
3. Enable "2-Step Verification"
4. Go to: https://myaccount.google.com/apppasswords
5. Select "Mail" and "Windows Computer" (or your device)
6. Generate app password (16 characters)
7. Copy and paste in `.env` as `MAIL_PASSWORD`

---

## PART 6: INITIALIZE DATABASE

### ☐ Run Database Initialization

Still in backend folder with venv activated:

```bash
python init_db.py
```

**Expected output:**
```
Creating database tables...
✅ Database tables created successfully!

Database is ready to use.
You can now run: python app.py
```

### ☐ Verify Tables Created

```bash
mysql -u fixify_user -p fixify_db
# Enter password: fixify_password_123

SHOW TABLES;
# Should show: users

DESC users;
# Should show all user table columns

EXIT;
```

---

## PART 7: RUN BACKEND

### ☐ Start Flask Server

In backend folder with venv activated:

```bash
python app.py
```

**Expected output:**
```
 * Running on http://127.0.0.1:5000
 * Debug mode: on
```

✓ Backend is now running!

### ☐ Test Health Endpoint

Open browser or new terminal:

```bash
curl http://localhost:5000/api/health
```

**Should return:**
```json
{
  "success": true,
  "message": "Backend is running",
  "status": "healthy"
}
```

---

## PART 8: TEST API ENDPOINTS

### ☐ Install Postman (Recommended)

Download: https://www.postman.com/downloads/

### ☐ Create POST Request

1. Open Postman
2. Click "+ New" tab
3. Select "POST"
4. URL: `http://localhost:5000/api/auth/signup`
5. Click "Body" → "raw" → "JSON"
6. Paste:

```json
{
  "fullName": "Test User",
  "email": "test@example.com",
  "phone": "+1234567890",
  "password": "Password123",
  "confirmPassword": "Password123",
  "role": "customer"
}
```

7. Click "Send"

**Expected response (201):**
```json
{
  "success": true,
  "message": "Signup successful. OTP sent to email.",
  "data": {
    "id": 1,
    "email": "test@example.com"
  }
}
```

### ☐ Check Email

Check your email for OTP (may be in spam)

### ☐ Test OTP Verification

POST to: `http://localhost:5000/api/auth/verify-otp`

Body:
```json
{
  "email": "test@example.com",
  "otp": "123456"  // Replace with actual OTP from email
}
```

### ☐ Test Login

POST to: `http://localhost:5000/api/auth/login`

Body:
```json
{
  "email": "test@example.com",
  "password": "Password123"
}
```

**Response should include JWT token:**
```json
{
  "success": true,
  "token": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "user": {...}
}
```

---

## PART 9: CONNECT REACT FRONTEND

### ☐ Create API Configuration

In your React project (`src/api/axiosConfig.js`):

```javascript
import axios from 'axios';

const API = axios.create({
  baseURL: 'http://localhost:5000/api',
  headers: {
    'Content-Type': 'application/json'
  }
});

// Add token to all requests
API.interceptors.request.use((config) => {
  const token = localStorage.getItem('token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// Handle responses
API.interceptors.response.use(
  response => response,
  error => {
    if (error.response?.status === 401) {
      // Token expired
      localStorage.removeItem('token');
      window.location.href = '/login';
    }
    return Promise.reject(error);
  }
);

export default API;
```

### ☐ Create Auth Service

In React (`src/services/authService.js`):

```javascript
import API from '../api/axiosConfig';

export const authService = {
  signup: (data) => API.post('/auth/signup', data),
  verifyOtp: (email, otp) => API.post('/auth/verify-otp', { email, otp }),
  login: (email, password) => API.post('/auth/login', { email, password }),
  resendOtp: (email) => API.post('/auth/resend-otp', { email })
};
```

### ☐ Use in React Component

```javascript
import { useState } from 'react';
import { authService } from '../services/authService';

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
      const response = await authService.signup(formData);
      console.log('Signup successful:', response.data);
      // Redirect to OTP verification page
    } catch (error) {
      console.error('Signup error:', error.response?.data?.message);
    }
  };

  return (
    <form onSubmit={handleSignup}>
      {/* Form fields */}
    </form>
  );
}
```

---

## PART 9B: SERVICE WORKER PROFILE SIGNUP FIELDS

The signup endpoint now accepts professional profile details for workers/users. Old JSON signup payloads still work. To upload a profile photo, send `multipart/form-data`.

### Signup with profile image
- Endpoint: `POST http://localhost:5000/api/auth/signup`
- Content type: `multipart/form-data`
- Required fields: `fullName`, `email`, `phone`, `password`, `confirmPassword`, `role`
- Optional file field: `profile_photo`
- Optional worker fields: `daily_wages`, `hourly_wages`, `street`, `city`, `state`, `pincode`, `profession`, `skills`, `experience`, `available_status`, `short_bio`

Example HTML/JavaScript FormData usage:

```javascript
const formData = new FormData();
formData.append('fullName', formDataState.fullName);
formData.append('email', formDataState.email);
formData.append('phone', formDataState.phone);
formData.append('password', formDataState.password);
formData.append('confirmPassword', formDataState.confirmPassword);
formData.append('role', formDataState.role);
if (formDataState.profile_photo) {
  formData.append('profile_photo', formDataState.profile_photo);
}
// Optional profile fields
formData.append('profession', formDataState.profession);
formData.append('skills', JSON.stringify(formDataState.skills));
formData.append('experience', formDataState.experience);
formData.append('available_status', formDataState.available_status);

const response = await fetch('http://localhost:5000/api/auth/signup', {
  method: 'POST',
  body: formData,
});
const result = await response.json();
```

If an image is uploaded, the backend saves it under the `uploads/profile` folder and stores the relative path in the user record. If no image is uploaded, the image field remains `null`.

### Login response now includes image URLs
After login, the `user` object includes:
- `profile_photo` — relative image path stored in DB
- `profile_photo_url` — full accessible URL for frontend display

Use `profile_photo_url` directly in `<img src="..." />`.

### React file field example

```javascript
const [formData, setFormData] = useState({
  fullName: "",
  email: "",
  phone: "",
  password: "",
  confirmPassword: "",
  role: "worker",

  daily_wages: "",
  hourly_wages: "",

  street: "",
  city: "",
  state: "",
  pincode: "",

  profession: "",
  skills: [],
  experience: "",
  available_status: true,
  short_bio: "",

  profile_photo: null
});
```

### Controlled Inputs Example

Use normal controlled fields for text, numbers, textarea, checkbox, file upload, and skills.

```jsx
<input
  name="profession"
  value={formData.profession}
  onChange={handleChange}
  placeholder="Electrician"
/>

<input
  type="number"
  name="hourly_wages"
  value={formData.hourly_wages}
  min="0"
  onChange={handleChange}
/>

<textarea
  name="short_bio"
  value={formData.short_bio}
  maxLength={1000}
  onChange={handleChange}
/>

<label>
  <input
    type="checkbox"
    name="available_status"
    checked={formData.available_status}
    onChange={(e) =>
      setFormData((prev) => ({ ...prev, available_status: e.target.checked }))
    }
  />
  Available
</label>

<input
  type="file"
  accept="image/jpeg,image/png,image/webp"
  onChange={(e) =>
    setFormData((prev) => ({ ...prev, profile_photo: e.target.files[0] }))
  }
/>
```

For a simple skills tags input, store tags as an array:

```javascript
const addSkill = (skill) => {
  const cleaned = skill.trim();
  if (!cleaned) return;
  setFormData((prev) => ({
    ...prev,
    skills: [...prev.skills, cleaned]
  }));
};
```

### Send Multipart FormData

Use `FormData` when `profile_photo` is included because JSON cannot carry a real uploaded file.

```javascript
const formDataObj = new FormData();

Object.keys(formData).forEach((key) => {
  if (key === "skills") {
    formDataObj.append(key, JSON.stringify(formData[key]));
  } else if (formData[key] !== null && formData[key] !== "") {
    formDataObj.append(key, formData[key]);
  }
});

const response = await fetch("http://localhost:5000/api/auth/signup", {
  method: "POST",
  body: formDataObj
});

const result = await response.json();
```

Axios example:

```javascript
const response = await axios.post(
  "http://localhost:5000/api/auth/signup",
  formDataObj
);
```

Do not manually set the `Content-Type` header for `FormData`; the browser adds the correct multipart boundary.

### Image Preview Example

```javascript
const [previewUrl, setPreviewUrl] = useState("");

const handlePhotoChange = (e) => {
  const file = e.target.files[0];
  setFormData((prev) => ({ ...prev, profile_photo: file }));
  setPreviewUrl(file ? URL.createObjectURL(file) : "");
};
```

Render it:

```jsx
{previewUrl && <img src={previewUrl} alt="Profile preview" />}
```

### Backend Response Handling

Login/user response includes the new flat profile fields:

```javascript
const user = response.data.user;

console.log(user.profile_photo);
console.log(user.skills);
console.log(user.profession);
console.log(user.available_status);
```

Use the photo path with your backend base URL:

```jsx
{user.profile_photo && (
  <img src={`http://localhost:5000${user.profile_photo}`} alt={user.name} />
)}
```

### Recommended UI Fields

- Profession: dropdown or text input (`Electrician`, `Plumber`, `Cleaner`, etc.)
- Skills: tags input saved as `skills: ["Wiring", "Repair"]`
- Wages: number inputs for `daily_wages` and `hourly_wages`
- Availability: checkbox or toggle for `available_status`
- Address: inputs for `street`, `city`, `state`, `pincode`
- Bio: textarea for `short_bio`, max 1000 characters
- Profile photo: file upload with jpg, jpeg, png, or webp

### Example Multipart Signup Fields

```text
fullName=Rahul Sharma
email=rahul@gmail.com
phone=9876543210
password=Password123
confirmPassword=Password123
role=worker
daily_wages=1200
hourly_wages=150
street=Near Bus Stand
city=Jaipur
state=Rajasthan
pincode=302001
profession=Electrician
skills=["Wiring","Repair","Switch Fitting"]
experience=4
available_status=true
short_bio=Professional electrician with 4 years experience
profile_photo=<selected file>
```

### Example Login User Response

```json
{
  "id": 1,
  "name": "Rahul Sharma",
  "fullName": "Rahul Sharma",
  "email": "rahul@gmail.com",
  "phone": "9876543210",
  "role": "worker",
  "daily_wages": 1200,
  "hourly_wages": 150,
  "street": "Near Bus Stand",
  "city": "Jaipur",
  "state": "Rajasthan",
  "pincode": "302001",
  "profile_photo": "/uploads/profile/abc123.jpg",
  "profession": "Electrician",
  "skills": ["Wiring", "Repair"],
  "experience": 4,
  "available_status": true,
  "short_bio": "Professional electrician"
}
```

### Validation Rules

- `daily_wages` and `hourly_wages` must be zero or more
- `experience` must be zero or more
- `pincode` must be 4 to 20 characters
- `short_bio` must be 1000 characters or less
- `skills` must be a list or JSON string array
- `profile_photo` must be jpg, jpeg, png, or webp and 2MB or less

### Migration Commands

For a fresh local database, `python init_db.py` creates the latest columns. For an existing MySQL database, run a migration.

If Flask-Migrate is initialized:

```bash
cd backend
flask db init
flask db migrate -m "add user professional profile fields"
flask db upgrade
```

Manual MySQL fallback:

```sql
ALTER TABLE users
  ADD COLUMN profile_photo VARCHAR(500) NULL,
  ADD COLUMN short_bio TEXT NULL,
  ADD COLUMN available_status BOOLEAN NOT NULL DEFAULT TRUE,
  ADD COLUMN street VARCHAR(255) NULL,
  MODIFY COLUMN pincode VARCHAR(20) NULL,
  ADD COLUMN daily_wages FLOAT NULL,
  ADD COLUMN hourly_wages FLOAT NULL;
```

Existing columns such as `profession`, `skills`, `experience`, `city`, and `state` are reused.

### Testing Steps

1. Start the backend with `python app.py`.
2. Send old JSON signup and confirm it still returns `201`.
3. Send multipart signup with `profile_photo` and worker fields.
4. Check the database row has wages, address, profession, skills, and photo URL.
5. Open `http://localhost:5000/uploads/profile/<filename>` and confirm the image loads.
6. Verify OTP, then login and confirm the response includes `profile_photo`, `skills`, `profession`, and `available_status`.

### Files Modified

- `backend/models/user.py`: added requested profile columns and response fields.
- `backend/controllers/auth_controller.py`: supports JSON and multipart signup plus image upload.
- `backend/services/auth_service.py`: stores optional profile fields during signup.
- `backend/utils/validators.py`: validates wages, pincode, bio, experience, skills, and photo files.
- `backend/config.py`: adds upload configuration.
- `backend/app.py`: creates upload folder and serves uploaded profile photos.
- `SETUP_CHECKLIST.md`: documents React usage, examples, migration, and testing.

---

## PART 10: TROUBLESHOOTING

### ❌ Module not found error

**Solution:**
```bash
# Check venv is activated (should see (venv) in terminal)
pip install -r requirements.txt
python app.py
```

### ❌ Database connection error

**Solution:**
```bash
# Check MySQL is running
# Check credentials in .env
mysql -u fixify_user -p fixify_db
# If error, recreate database

mysql -u root -p
DROP DATABASE fixify_db;
# Then create again (Part 4)
```

### ❌ Port 5000 already in use

**Solution:**
Edit `app.py` last line:
```python
app.run(host='0.0.0.0', port=5001, debug=True)  # Use 5001 instead
```

### ❌ Email not sending

**Solution:**
1. Check Gmail 2FA is enabled
2. Generate new app password
3. Update `.env` with new password
4. Restart Flask

### ❌ CORS error in React

**Solution:**
```bash
# Check FRONTEND_URL in .env
FRONTEND_URL=http://localhost:5173
# OR http://localhost:3000 if using Create React App
```

### ❌ JWT token error

**Solution:**
- Re-login to get new token
- Token expires after 24 hours
- Make sure token is sent in Authorization header

---

## ✅ SETUP COMPLETE!

When all checkboxes are done:

✓ Backend running on `http://localhost:5000`
✓ Database configured with users table
✓ API endpoints working (tested with Postman)
✓ Email service working
✓ Ready to connect React frontend

---

## 📚 NEXT STEPS

1. **Start building React frontend**
   - Setup with Vite or Create React App
   - Install axios
   - Use authService to call APIs

2. **Add more features**
   - User profile endpoints
   - Worker profiles
   - Job listings
   - Applications system

3. **Deploy**
   - See deployment guide in README.md

---

## 🎓 RESOURCES

| Topic | Link |
|-------|------|
| Flask Tutorial | https://flask.palletsprojects.com/ |
| SQLAlchemy | https://www.sqlalchemy.org/ |
| JWT Guide | https://jwt.io/ |
| MySQL Docs | https://dev.mysql.com/doc/ |
| Postman Learning | https://learning.postman.com/ |

---

## PART 11: NEW ENDPOINTS - WORKER DISCOVERY & BOOKING

### ✅ WORKER DISCOVERY ENDPOINTS

These endpoints allow customers to find and view workers.

#### 1. Search Workers by Location

**Endpoint Name:** Get Nearby Workers

**HTTP Method:** `GET`

**URL:** `http://localhost:5000/api/workers`

**Authentication:** Required (Bearer JWT Token)

**Purpose:** Find workers near customer's location, optionally filtered by category

**Query Parameters:**
- `lat` (required): Customer latitude (e.g., 26.9124)
- `lng` (required): Customer longitude (e.g., 75.7873)
- `category` (optional): Service category (e.g., "plumber")
- `radius_km` (optional): Search radius in km (default: 10)
- `skip` (optional): Pagination offset (default: 0)
- `limit` (optional): Results per page (default: 20)

**Request (Postman):**
```
GET http://localhost:5000/api/workers?lat=26.9124&lng=75.7873&category=plumber&radius_km=10
Authorization: Bearer YOUR_JWT_TOKEN
Content-Type: application/json
```

**Request (cURL):**
```bash
curl -X GET "http://localhost:5000/api/workers?lat=26.9124&lng=75.7873&category=plumber&radius_km=10" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -H "Content-Type: application/json"
```

**Response (200 OK):**
```json
{
  "success": true,
  "message": "Workers found",
  "data": {
    "total_count": 3,
    "returned_count": 3,
    "skip": 0,
    "limit": 20,
    "workers": [
      {
        "worker": {
          "id": 2,
          "user_id": 2,
          "category": "Plumber",
          "bio": "Professional plumber with 10 years experience",
          "hourly_rate": 50.0,
          "address": "123 Main St, Jaipur",
          "is_available": true,
          "rating_avg": 4.8,
          "jobs_done_count": 45,
          "avg_response_minutes": 12,
          "profile_photo_url": "/uploads/profile/worker_2.jpg",
          "worker": {
            "id": 2,
            "name": "Raj Kumar",
            "email": "raj@example.com",
            "phone": "+919876543210",
            "skills": ["Pipe Fixing", "Water Leakage"]
          }
        },
        "distance_km": 2.5
      }
    ]
  }
}
```

**Frontend Usage:** Find Worker page - displays nearby worker cards

**When to Call:** Page load or when filters change

**Business Logic:**
- Uses Haversine formula to calculate distances
- Returns workers sorted by distance (closest first)
- Filters by availability, category, and location

---

#### 2. Get Specific Worker Profile

**Endpoint Name:** Get Worker Profile Details

**HTTP Method:** `GET`

**URL:** `http://localhost:5000/api/workers/<worker_id>`

**Authentication:** Required (Bearer JWT Token)

**Purpose:** Get complete profile of a specific worker

**Path Parameters:**
- `worker_id`: User ID of the worker (integer)

**Request (Postman):**
```
GET http://localhost:5000/api/workers/2
Authorization: Bearer YOUR_JWT_TOKEN
Content-Type: application/json
```

**Response (200 OK):**
```json
{
  "success": true,
  "message": "Worker profile retrieved",
  "data": {
    "id": 1,
    "user_id": 2,
    "category": "Plumber",
    "bio": "Professional plumber with 10 years experience",
    "hourly_rate": 50.0,
    "address": "123 Main St, Jaipur",
    "is_available": true,
    "rating_avg": 4.8,
    "jobs_done_count": 45,
    "avg_response_minutes": 12,
    "profile_photo_url": "/uploads/profile/worker_2.jpg",
    "worker": {
      "id": 2,
      "name": "Raj Kumar",
      "email": "raj@example.com",
      "phone": "+919876543210",
      "skills": ["Pipe Fixing", "Water Leakage"]
    }
  }
}
```

**Frontend Usage:** Worker Detail page - full profile view

**When to Call:** When customer clicks on a worker to see full profile

---

#### 3. Get All Categories

**Endpoint Name:** Get Available Service Categories

**HTTP Method:** `GET`

**URL:** `http://localhost:5000/api/workers/categories/list`

**Authentication:** Required (Bearer JWT Token)

**Purpose:** Get list of all service categories

**Request (Postman):**
```
GET http://localhost:5000/api/workers/categories/list
Authorization: Bearer YOUR_JWT_TOKEN
Content-Type: application/json
```

**Response (200 OK):**
```json
{
  "success": true,
  "message": "Categories retrieved",
  "data": {
    "categories": [
      "Plumber",
      "Electrician",
      "Carpenter",
      "Painter",
      "Cleaner"
    ],
    "total_count": 5
  }
}
```

**Frontend Usage:** Category dropdown/filter on Find Worker page

**When to Call:** Page load or when opening category dropdown

---

### ✅ BOOKING ENDPOINTS

These endpoints handle the booking flow: quote → confirm → update status.

#### 1. Generate Quote (No Booking)

**Endpoint Name:** Get Booking Quote

**HTTP Method:** `POST`

**URL:** `http://localhost:5000/api/bookings/quote`

**Authentication:** Required (Bearer JWT Token)

**Purpose:** Calculate pricing WITHOUT creating a booking

**Request Body:**
```json
{
  "worker_id": 2,
  "duration_hours": 3
}
```

**Request (Postman):**
```
POST http://localhost:5000/api/bookings/quote
Authorization: Bearer YOUR_JWT_TOKEN
Content-Type: application/json

{
  "worker_id": 2,
  "duration_hours": 3
}
```

**Request (cURL):**
```bash
curl -X POST "http://localhost:5000/api/bookings/quote" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "worker_id": 2,
    "duration_hours": 3
  }'
```

**Response (200 OK):**
```json
{
  "success": true,
  "message": "Quote generated successfully",
  "data": {
    "worker_id": 2,
    "service_rate": 50.0,
    "duration_hours": 3,
    "service_cost": 150.0,
    "service_fee": 15.0,
    "total_amount": 165.0,
    "platform_fee_percentage": 10
  }
}
```

**Frontend Usage:** Quote display in booking form

**When to Call:** When customer selects duration before confirming

---

#### 2. Confirm Booking

**Endpoint Name:** Confirm Booking

**HTTP Method:** `POST`

**URL:** `http://localhost:5000/api/bookings/confirm`

**Authentication:** Required (Bearer JWT Token)

**Purpose:** Create a new booking (status: pending)

**Request Body:**
```json
{
  "worker_id": 2,
  "full_name": "John Doe",
  "phone": "+919999999999",
  "service_address": "456 Park Ave, Jaipur",
  "customer_latitude": 26.9100,
  "customer_longitude": 75.7850,
  "issue_description": "Water leaking from tap, needs replacement",
  "preferred_date": "2024-12-25",
  "preferred_time": "14:30",
  "duration_hours": 2
}
```

**Request (Postman):**
```
POST http://localhost:5000/api/bookings/confirm
Authorization: Bearer YOUR_JWT_TOKEN
Content-Type: application/json

{
  "worker_id": 2,
  "full_name": "John Doe",
  "phone": "+919999999999",
  "service_address": "456 Park Ave, Jaipur",
  "customer_latitude": 26.9100,
  "customer_longitude": 75.7850,
  "issue_description": "Water leaking from tap",
  "preferred_date": "2024-12-25",
  "preferred_time": "14:30",
  "duration_hours": 2
}
```

**Response (201 Created):**
```json
{
  "success": true,
  "message": "Booking confirmed successfully",
  "data": {
    "id": 5,
    "customer_id": 1,
    "worker_id": 2,
    "full_name": "John Doe",
    "phone": "+919999999999",
    "service_address": "456 Park Ave, Jaipur",
    "customer_latitude": 26.9100,
    "customer_longitude": 75.7850,
    "issue_description": "Water leaking from tap",
    "preferred_date": "2024-12-25",
    "preferred_time": "14:30",
    "duration_hours": 2,
    "service_rate": 50.0,
    "service_fee": 10.0,
    "total_amount": 110.0,
    "status": "pending",
    "created_at": "2024-06-18T15:45:00",
    "updated_at": "2024-06-18T15:45:00"
  }
}
```

**Frontend Usage:** After customer enters all booking details

**When to Call:** When customer clicks "Confirm Booking" button

**Business Logic:**
- Creates booking with status "pending"
- Calculates total using quote logic
- Creates notification for worker
- Returns booking details

---

#### 3. Get Booking Details

**Endpoint Name:** Get Booking Details

**HTTP Method:** `GET`

**URL:** `http://localhost:5000/api/bookings/<booking_id>`

**Authentication:** Required (Bearer JWT Token)

**Purpose:** Get details of a specific booking

**Path Parameters:**
- `booking_id`: Booking ID (integer)

**Request (Postman):**
```
GET http://localhost:5000/api/bookings/5
Authorization: Bearer YOUR_JWT_TOKEN
Content-Type: application/json
```

**Response (200 OK):**
```json
{
  "success": true,
  "message": "Booking details retrieved",
  "data": {
    "id": 5,
    "customer_id": 1,
    "worker_id": 2,
    "full_name": "John Doe",
    "phone": "+919999999999",
    "service_address": "456 Park Ave, Jaipur",
    "customer_latitude": 26.9100,
    "customer_longitude": 75.7850,
    "issue_description": "Water leaking from tap",
    "preferred_date": "2024-12-25",
    "preferred_time": "14:30",
    "duration_hours": 2,
    "service_rate": 50.0,
    "service_fee": 10.0,
    "total_amount": 110.0,
    "status": "accepted",
    "created_at": "2024-06-18T15:45:00",
    "updated_at": "2024-06-18T16:10:00"
  }
}
```

**Frontend Usage:** Booking details page for both customer and worker

**When to Call:** When user clicks on a booking

---

#### 4. Update Booking Status

**Endpoint Name:** Update Booking Status

**HTTP Method:** `PATCH`

**URL:** `http://localhost:5000/api/bookings/<booking_id>/status`

**Authentication:** Required (Bearer JWT Token)

**Purpose:** Update booking status (accept, decline, complete, cancel)

**Path Parameters:**
- `booking_id`: Booking ID (integer)

**Valid Status Values:**
- `accepted` - Worker accepts the booking
- `declined` - Worker declines the booking
- `completed` - Service is completed
- `cancelled` - Booking is cancelled

**Request Body:**
```json
{
  "status": "accepted"
}
```

**Request (Postman - Worker Accepts):**
```
PATCH http://localhost:5000/api/bookings/5/status
Authorization: Bearer WORKER_JWT_TOKEN
Content-Type: application/json

{
  "status": "accepted"
}
```

**Request (Postman - Complete Job):**
```
PATCH http://localhost:5000/api/bookings/5/status
Authorization: Bearer WORKER_JWT_TOKEN
Content-Type: application/json

{
  "status": "completed"
}
```

**Response (200 OK):**
```json
{
  "success": true,
  "message": "Booking status updated to accepted",
  "data": {
    "id": 5,
    "status": "accepted",
    "updated_at": "2024-06-18T16:10:00"
  }
}
```

**Frontend Usage:**
- Worker: Accept/Decline buttons for pending bookings
- Worker: Complete button when job is done
- Both: Cancel button if needed

**When to Call:**
- Worker: After viewing pending booking request
- Worker: After service completion
- Both: To cancel if necessary

---

### ✅ WORKER DASHBOARD ENDPOINTS

These are worker-only endpoints for dashboard and profile management.

#### 1. Get Dashboard Overview

**Endpoint Name:** Get Worker Dashboard Statistics

**HTTP Method:** `GET`

**URL:** `http://localhost:5000/api/worker/dashboard/overview`

**Authentication:** Required (Bearer JWT Token - Worker Only)

**Purpose:** Get dashboard metrics (earnings, jobs, charts)

**Query Parameters:**
- `period_days` (optional): Number of days for stats (default: 7, max: 365)

**Request (Postman):**
```
GET http://localhost:5000/api/worker/dashboard/overview?period_days=7
Authorization: Bearer WORKER_JWT_TOKEN
Content-Type: application/json
```

**Response (200 OK):**
```json
{
  "success": true,
  "message": "Dashboard overview retrieved",
  "data": {
    "today_earnings": 150.0,
    "weekly_earnings": 850.50,
    "total_jobs": 12,
    "pending_requests": 2,
    "completed_jobs": 8,
    "avg_response_minutes": 18,
    "chart_data": [
      {
        "date": "2024-06-12",
        "earnings": 100.0
      },
      {
        "date": "2024-06-13",
        "earnings": 150.0
      }
    ],
    "donut_data": {
      "completed": 8,
      "pending": 2,
      "accepted": 2,
      "declined": 0,
      "cancelled": 0
    }
  }
}
```

**Frontend Usage:** Worker Dashboard main page

**When to Call:** Page load

---

#### 2. Get Worker's Bookings

**Endpoint Name:** Get Worker's Bookings

**HTTP Method:** `GET`

**URL:** `http://localhost:5000/api/worker/bookings`

**Authentication:** Required (Bearer JWT Token - Worker Only)

**Purpose:** Get all bookings for the worker

**Query Parameters:**
- `status` (optional): Filter by status (pending, accepted, completed, all)
- `skip` (optional): Pagination offset (default: 0)
- `limit` (optional): Results per page (default: 20)

**Request (Postman - Pending Only):**
```
GET http://localhost:5000/api/worker/bookings?status=pending
Authorization: Bearer WORKER_JWT_TOKEN
Content-Type: application/json
```

**Response (200 OK):**
```json
{
  "success": true,
  "message": "Worker bookings retrieved",
  "data": {
    "total_count": 2,
    "returned_count": 2,
    "skip": 0,
    "limit": 20,
    "bookings": [
      {
        "id": 5,
        "customer_id": 1,
        "worker_id": 2,
        "full_name": "John Doe",
        "phone": "+919999999999",
        "service_address": "456 Park Ave",
        "issue_description": "Water leaking",
        "preferred_date": "2024-12-25",
        "preferred_time": "14:30",
        "duration_hours": 2,
        "service_rate": 50.0,
        "total_amount": 110.0,
        "status": "pending",
        "created_at": "2024-06-18T15:45:00"
      }
    ]
  }
}
```

**Frontend Usage:** Worker Dashboard - list of bookings with filters

**When to Call:** Page load or filter change

---

#### 3. Get Worker Profile

**Endpoint Name:** Get Current Worker Profile

**HTTP Method:** `GET`

**URL:** `http://localhost:5000/api/worker/profile`

**Authentication:** Required (Bearer JWT Token - Worker Only)

**Purpose:** Get the logged-in worker's profile

**Request (Postman):**
```
GET http://localhost:5000/api/worker/profile
Authorization: Bearer WORKER_JWT_TOKEN
Content-Type: application/json
```

**Response (200 OK):**
```json
{
  "success": true,
  "message": "Worker profile retrieved",
  "data": {
    "id": 1,
    "user_id": 2,
    "category": "Plumber",
    "bio": "Professional plumber",
    "hourly_rate": 50.0,
    "address": "123 Main St",
    "is_available": true,
    "rating_avg": 4.8,
    "jobs_done_count": 45,
    "profile_photo_url": "/uploads/profile/worker_2.jpg"
  }
}
```

**Frontend Usage:** Worker Edit Profile page

**When to Call:** Page load or when worker needs to view profile

---

#### 4. Update Worker Profile

**Endpoint Name:** Update Worker Profile

**HTTP Method:** `PUT`

**URL:** `http://localhost:5000/api/worker/profile`

**Authentication:** Required (Bearer JWT Token - Worker Only)

**Purpose:** Update worker profile information

**Request Body:**
```json
{
  "category": "Electrician",
  "bio": "Expert electrician with 12 years experience",
  "hourly_rate": 60.0,
  "latitude": 26.9124,
  "longitude": 75.7873,
  "address": "456 Elm St, Jaipur"
}
```

**Request (Postman):**
```
PUT http://localhost:5000/api/worker/profile
Authorization: Bearer WORKER_JWT_TOKEN
Content-Type: application/json

{
  "category": "Electrician",
  "bio": "Expert electrician with 12 years experience",
  "hourly_rate": 60.0,
  "latitude": 26.9124,
  "longitude": 75.7873,
  "address": "456 Elm St, Jaipur"
}
```

**Response (200 OK):**
```json
{
  "success": true,
  "message": "Worker profile updated successfully",
  "data": {
    "id": 1,
    "category": "Electrician",
    "bio": "Expert electrician",
    "hourly_rate": 60.0,
    "address": "456 Elm St, Jaipur"
  }
}
```

**Frontend Usage:** Worker Edit Profile form

**When to Call:** When worker saves profile changes

---

#### 5. Update Availability

**Endpoint Name:** Update Worker Availability

**HTTP Method:** `PATCH`

**URL:** `http://localhost:5000/api/worker/availability`

**Authentication:** Required (Bearer JWT Token - Worker Only)

**Purpose:** Toggle worker availability (go online/offline)

**Request Body:**
```json
{
  "is_available": true
}
```

**Request (Postman - Go Online):**
```
PATCH http://localhost:5000/api/worker/availability
Authorization: Bearer WORKER_JWT_TOKEN
Content-Type: application/json

{
  "is_available": true
}
```

**Response (200 OK):**
```json
{
  "success": true,
  "message": "Availability updated",
  "data": {
    "is_available": true
  }
}
```

**Frontend Usage:** Worker Dashboard - Online/Offline toggle

**When to Call:** When worker clicks availability toggle

---

#### 6. Update Worker Location

**Endpoint Name:** Update Worker Location

**HTTP Method:** `PATCH`

**URL:** `http://localhost:5000/api/worker/location`

**Authentication:** Required (Bearer JWT Token - Worker Only)

**Purpose:** Update worker's GPS coordinates (real-time tracking)

**Request Body:**
```json
{
  "latitude": 26.9124,
  "longitude": 75.7873
}
```

**Request (Postman):**
```
PATCH http://localhost:5000/api/worker/location
Authorization: Bearer WORKER_JWT_TOKEN
Content-Type: application/json

{
  "latitude": 26.9124,
  "longitude": 75.7873
}
```

**Response (200 OK):**
```json
{
  "success": true,
  "message": "Location updated",
  "data": {
    "latitude": 26.9124,
    "longitude": 75.7873
  }
}
```

**Frontend Usage:** Real-time location tracking

**When to Call:** Every 30 seconds while worker is online

---

### ✅ NOTIFICATION ENDPOINTS

#### 1. Get Notifications

**Endpoint Name:** Get User Notifications

**HTTP Method:** `GET`

**URL:** `http://localhost:5000/api/notifications`

**Authentication:** Required (Bearer JWT Token)

**Purpose:** Get all notifications for user

**Query Parameters:**
- `unread_only` (optional): Only unread (default: false)
- `skip` (optional): Pagination offset (default: 0)
- `limit` (optional): Results per page (default: 20)

**Request (Postman):**
```
GET http://localhost:5000/api/notifications?unread_only=true
Authorization: Bearer YOUR_JWT_TOKEN
Content-Type: application/json
```

**Response (200 OK):**
```json
{
  "success": true,
  "message": "Notifications retrieved",
  "data": {
    "total_count": 3,
    "unread_count": 2,
    "notifications": [
      {
        "id": 1,
        "user_id": 2,
        "booking_id": 5,
        "message": "New booking request from John Doe",
        "is_read": false,
        "created_at": "2024-06-18T15:45:00"
      }
    ]
  }
}
```

**Frontend Usage:** Notification center page

**When to Call:** Page load

---

#### 2. Get Unread Count

**Endpoint Name:** Get Unread Notification Count

**HTTP Method:** `GET`

**URL:** `http://localhost:5000/api/notifications/unread-count`

**Authentication:** Required (Bearer JWT Token)

**Purpose:** Get count of unread notifications for badge

**Request (Postman):**
```
GET http://localhost:5000/api/notifications/unread-count
Authorization: Bearer YOUR_JWT_TOKEN
Content-Type: application/json
```

**Response (200 OK):**
```json
{
  "success": true,
  "message": "Unread count retrieved",
  "data": {
    "unread_count": 3
  }
}
```

**Frontend Usage:** Notification badge on header

**When to Call:** Every 30 seconds (polling)

---

#### 3. Mark as Read

**Endpoint Name:** Mark Notification as Read

**HTTP Method:** `PATCH`

**URL:** `http://localhost:5000/api/notifications/<notification_id>/read`

**Authentication:** Required (Bearer JWT Token)

**Request (Postman):**
```
PATCH http://localhost:5000/api/notifications/1/read
Authorization: Bearer YOUR_JWT_TOKEN
Content-Type: application/json
```

**Response (200 OK):**
```json
{
  "success": true,
  "message": "Notification marked as read"
}
```

**Frontend Usage:** Click on notification

**When to Call:** When user views notification

---

---

## Complete Booking Flow Example

### Step-by-Step User Journey

```
1. Customer gets location
   GET /api/workers?lat=26.9124&lng=75.7873

2. Customer views worker details
   GET /api/workers/2

3. Customer gets quote
   POST /api/bookings/quote
   { "worker_id": 2, "duration_hours": 3 }

4. Customer confirms booking
   POST /api/bookings/confirm
   { worker_id, full_name, phone, ... }
   → Booking created with status "pending"
   → Worker receives notification

5. Worker checks notifications
   GET /api/notifications?unread_only=true

6. Worker views booking details
   GET /api/bookings/5

7. Worker accepts booking
   PATCH /api/bookings/5/status
   { "status": "accepted" }
   → Customer receives notification

8. Worker completes job
   PATCH /api/bookings/5/status
   { "status": "completed" }
   → Payment processed
   → Both parties can rate

9. Customer rates worker
   → Review created
   → Worker's rating updated
```

---

## Testing All Endpoints with Postman

### Import Collection Variables

Set these environment variables in Postman:

```
base_url = http://localhost:5000/api
customer_token = <customer_jwt_token>
worker_token = <worker_jwt_token>
customer_id = 1
worker_id = 2
booking_id = 5
notification_id = 1
lat = 26.9124
lng = 75.7873
```

### Test Sequence

1. **Search Workers**
   ```
   GET {{base_url}}/workers?lat={{lat}}&lng={{lng}}
   Authorization: Bearer {{customer_token}}
   ```

2. **Get Categories**
   ```
   GET {{base_url}}/workers/categories/list
   Authorization: Bearer {{customer_token}}
   ```

3. **Get Quote**
   ```
   POST {{base_url}}/bookings/quote
   Authorization: Bearer {{customer_token}}
   Body: {"worker_id": {{worker_id}}, "duration_hours": 3}
   ```

4. **Confirm Booking**
   ```
   POST {{base_url}}/bookings/confirm
   Authorization: Bearer {{customer_token}}
   Body: {full booking details}
   ```

5. **Check Notifications (Worker)**
   ```
   GET {{base_url}}/notifications
   Authorization: Bearer {{worker_token}}
   ```

6. **Accept Booking (Worker)**
   ```
   PATCH {{base_url}}/bookings/{{booking_id}}/status
   Authorization: Bearer {{worker_token}}
   Body: {"status": "accepted"}
   ```

7. **Complete Booking (Worker)**
   ```
   PATCH {{base_url}}/bookings/{{booking_id}}/status
   Authorization: Bearer {{worker_token}}
   Body: {"status": "completed"}
   ```

---

## Required Files Modified

✅ `backend/models/worker_profile.py` - New model
✅ `backend/models/booking.py` - New model
✅ `backend/models/notification.py` - New model
✅ `backend/models/__init__.py` - Updated imports
✅ `backend/services/worker_service.py` - New service with Haversine
✅ `backend/services/booking_service.py` - New service
✅ `backend/services/notification_service.py` - New service
✅ `backend/controllers/worker_discovery_controller.py` - New controller
✅ `backend/controllers/booking_controller.py` - New controller
✅ `backend/controllers/worker_dashboard_controller.py` - New controller
✅ `backend/controllers/notification_controller.py` - New controller
✅ `backend/controllers/__init__.py` - Updated imports
✅ `backend/routes/worker_discovery_routes.py` - New routes
✅ `backend/routes/booking_routes.py` - New routes
✅ `backend/routes/worker_dashboard_routes.py` - New routes
✅ `backend/routes/notification_routes.py` - New routes
✅ `backend/app.py` - Blueprint registration
✅ `API_DOCUMENTATION.md` - Complete API docs
✅ `DATABASE_SCHEMA.md` - Database documentation
✅ `FRONTEND_INTEGRATION_GUIDE.md` - Frontend integration guide

---

## Summary

All new features are now implemented and ready for testing!

✅ Worker Discovery with location-based search  
✅ Haversine distance calculation  
✅ Booking flow with quotes and confirmations  
✅ Worker dashboard with statistics and charts  
✅ Notification system  
✅ Real-time location tracking  
✅ Complete API documentation  

See **API_DOCUMENTATION.md** for comprehensive endpoint documentation with all request/response examples.

---

## 💬 NEED HELP?

1. **Check API_DOCUMENTATION.md** - All endpoints with examples
2. **Check DATABASE_SCHEMA.md** - Database structure
3. **Check FRONTEND_INTEGRATION_GUIDE.md** - Frontend setup
4. **Check TROUBLESHOOTING** section below

---

## 💬 NEED HELP?

1. **Check error in terminal** - Often gives helpful hints
2. **Check .env file** - Most issues are wrong credentials
3. **Check README.md** - Has detailed explanations
4. **Check TESTING.md** - API testing examples

---

**All set! Your Fixify backend is ready to go! 🚀**

Keep these files handy:
- `README.md` - Full documentation
- `TESTING.md` - API testing guide
- `QUICKSTART.md` - Quick reference
- `PROJECT_OVERVIEW.md` - Architecture explanation
