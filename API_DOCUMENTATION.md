# Fixify Backend - API Documentation

## Overview

This document provides comprehensive documentation for the Fixify worker discovery and booking system API endpoints. All endpoints are secured with JWT authentication unless otherwise specified.

### Base URL
```
http://localhost:5000/api
```

### Authentication
All endpoints (except signup/login) require JWT token in the Authorization header:
```
Authorization: Bearer <jwt_token>
```

---

## 1. WORKER DISCOVERY ENDPOINTS

### 1.1 Search Workers by Location and Category

**Endpoint Name:** Get Nearby Workers

**HTTP Method:** `GET`

**URL:** `/workers`

**Purpose:** Fetch nearby workers based on customer's location and optional category filter

**Authentication Required:** Yes

**Query Parameters:**
| Parameter | Type | Required | Description | Example |
|-----------|------|----------|-------------|---------|
| lat | float | Yes | Customer latitude | 26.9124 |
| lng | float | Yes | Customer longitude | 75.7873 |
| category | string | No | Service category filter | "plumber" |
| radius_km | float | No | Search radius in kilometers (default: 10, max: 100) | 15 |
| skip | integer | No | Pagination offset (default: 0) | 0 |
| limit | integer | No | Number of results (default: 20, max: 100) | 20 |

**Request Example:**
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
    "total_count": 5,
    "returned_count": 5,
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
          "created_at": "2024-01-15T10:30:00",
          "updated_at": "2024-06-18T14:22:00",
          "worker": {
            "id": 2,
            "name": "Raj Kumar",
            "email": "raj@example.com",
            "phone": "+919876543210",
            "profile_photo": "/uploads/profile/raj.jpg",
            "skills": ["Pipe Fixing", "Water Leakage", "Installation"]
          }
        },
        "distance_km": 2.5
      }
    ]
  }
}
```

**Error Response (400):**
```json
{
  "success": false,
  "message": "Latitude and longitude are required"
}
```

**Error Response (401):**
```json
{
  "success": false,
  "message": "Authorization required"
}
```

**Frontend Usage:** Find Worker Page - displays worker cards with distance

**When to Call:** When the page loads or when customer applies filters

**Business Logic:** 
- Calculates distance using Haversine formula
- Returns workers sorted by distance (closest first)
- Then sorted by rating if distances are equal

---

### 1.2 Get Specific Worker Profile

**Endpoint Name:** Get Worker Profile Details

**HTTP Method:** `GET`

**URL:** `/workers/<worker_id>`

**Purpose:** Retrieve detailed profile of a specific worker

**Authentication Required:** Yes

**Path Parameters:**
| Parameter | Type | Description |
|-----------|------|-------------|
| worker_id | integer | User ID of the worker |

**Request Example:**
```bash
curl -X GET "http://localhost:5000/api/workers/2" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -H "Content-Type: application/json"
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
    "bio": "Professional plumber with 10 years experience. Specialized in leak detection and pipe installation.",
    "hourly_rate": 50.0,
    "address": "123 Main St, Jaipur",
    "is_available": true,
    "rating_avg": 4.8,
    "jobs_done_count": 45,
    "avg_response_minutes": 12,
    "profile_photo_url": "/uploads/profile/worker_2.jpg",
    "created_at": "2024-01-15T10:30:00",
    "updated_at": "2024-06-18T14:22:00",
    "worker": {
      "id": 2,
      "name": "Raj Kumar",
      "email": "raj@example.com",
      "phone": "+919876543210",
      "profile_photo": "/uploads/profile/raj.jpg",
      "skills": ["Pipe Fixing", "Water Leakage", "Installation"]
    }
  }
}
```

**Error Response (404):**
```json
{
  "success": false,
  "message": "Worker not found"
}
```

**Frontend Usage:** Worker Detail Page - displays full profile with reviews, availability calendar

**When to Call:** When customer clicks on a worker card to view details

---

### 1.3 Get All Service Categories

**Endpoint Name:** Get Available Categories

**HTTP Method:** `GET`

**URL:** `/workers/categories/list`

**Purpose:** Retrieve all available service categories

**Authentication Required:** Yes

**Request Example:**
```bash
curl -X GET "http://localhost:5000/api/workers/categories/list" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -H "Content-Type: application/json"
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
      "Cleaner",
      "Mechanic",
      "AC Technician"
    ],
    "total_count": 7
  }
}
```

**Frontend Usage:** Filter dropdown on Find Worker page

**When to Call:** When the Find Worker page loads or when user wants to filter by category

---

## 2. BOOKING ENDPOINTS

### 2.1 Generate Quote (No Booking Creation)

**Endpoint Name:** Get Booking Quote

**HTTP Method:** `POST`

**URL:** `/bookings/quote`

**Purpose:** Calculate pricing for a service without creating a booking

**Authentication Required:** Yes

**Request Body:**
```json
{
  "worker_id": 2,
  "duration_hours": 3
}
```

**Request Example:**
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

**Error Response (404):**
```json
{
  "success": false,
  "message": "Worker not found"
}
```

**Error Response (400):**
```json
{
  "success": false,
  "message": "duration_hours must be a positive number"
}
```

**Frontend Usage:** Quote display in booking form - shows breakdown of costs

**When to Call:** When customer selects duration before confirming booking

**Business Logic:**
- Calculates: `service_cost = hourly_rate × duration_hours`
- Calculates: `service_fee = service_cost × 10%`
- Calculates: `total_amount = service_cost + service_fee`
- Platform fee is 10% of service cost

---

### 2.2 Confirm and Create Booking

**Endpoint Name:** Confirm Booking

**HTTP Method:** `POST`

**URL:** `/bookings/confirm`

**Purpose:** Create a new booking for a service

**Authentication Required:** Yes

**Request Body:**
```json
{
  "worker_id": 2,
  "full_name": "John Doe",
  "phone": "+919999999999",
  "service_address": "456 Park Ave, Jaipur",
  "customer_latitude": 26.9100,
  "customer_longitude": 75.7850,
  "issue_description": "Water leaking from the bathroom tap. Needs replacement.",
  "preferred_date": "2024-12-25",
  "preferred_time": "14:30",
  "duration_hours": 2
}
```

**Request Example:**
```bash
curl -X POST "http://localhost:5000/api/bookings/confirm" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "worker_id": 2,
    "full_name": "John Doe",
    "phone": "+919999999999",
    "service_address": "456 Park Ave, Jaipur",
    "customer_latitude": 26.9100,
    "customer_longitude": 75.7850,
    "issue_description": "Water leaking from the bathroom tap",
    "preferred_date": "2024-12-25",
    "preferred_time": "14:30",
    "duration_hours": 2
  }'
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
    "issue_description": "Water leaking from the bathroom tap",
    "preferred_date": "2024-12-25",
    "preferred_time": "14:30",
    "duration_hours": 2,
    "service_rate": 50.0,
    "service_fee": 10.0,
    "total_amount": 110.0,
    "status": "pending",
    "created_at": "2024-06-18T15:45:00",
    "updated_at": "2024-06-18T15:45:00",
    "customer": {
      "id": 1,
      "name": "John Doe",
      "email": "john@example.com",
      "phone": "+919999999999"
    },
    "worker": {
      "id": 2,
      "name": "Raj Kumar",
      "email": "raj@example.com",
      "phone": "+919876543210"
    }
  }
}
```

**Error Response (400):**
```json
{
  "success": false,
  "message": "Missing required fields: issue_description, preferred_date"
}
```

**Error Response (404):**
```json
{
  "success": false,
  "message": "Worker profile not found"
}
```

**Frontend Usage:** Confirmation page - after customer enters all details

**When to Call:** When customer confirms booking after entering all details

**Business Logic:**
- Creates booking with status "pending"
- Calculates total amount using quote logic
- Creates notification for worker
- Timestamps the booking creation time
- Stores customer location and service address

---

### 2.3 Get Booking Details

**Endpoint Name:** Get Booking Details

**HTTP Method:** `GET`

**URL:** `/bookings/<booking_id>`

**Purpose:** Retrieve details of a specific booking

**Authentication Required:** Yes

**Path Parameters:**
| Parameter | Type | Description |
|-----------|------|-------------|
| booking_id | integer | Booking ID |

**Request Example:**
```bash
curl -X GET "http://localhost:5000/api/bookings/5" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -H "Content-Type: application/json"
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
    "issue_description": "Water leaking from the bathroom tap",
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

**Error Response (403):**
```json
{
  "success": false,
  "message": "You do not have permission to view this booking"
}
```

**Error Response (404):**
```json
{
  "success": false,
  "message": "Booking not found"
}
```

**Frontend Usage:** Booking details page - both customer and worker can view

**When to Call:** When user clicks on a booking to view details

---

### 2.4 Update Booking Status

**Endpoint Name:** Update Booking Status

**HTTP Method:** `PATCH`

**URL:** `/bookings/<booking_id>/status`

**Purpose:** Update the status of a booking (accept, decline, complete, cancel)

**Authentication Required:** Yes

**Path Parameters:**
| Parameter | Type | Description |
|-----------|------|-------------|
| booking_id | integer | Booking ID |

**Request Body:**
```json
{
  "status": "accepted"
}
```

**Valid Status Values:**
- `pending` - Initial status when booking is created
- `accepted` - Worker accepts the booking
- `declined` - Worker declines the booking
- `completed` - Service is completed
- `cancelled` - Booking is cancelled

**Request Example (Worker Accepts):**
```bash
curl -X PATCH "http://localhost:5000/api/bookings/5/status" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "status": "accepted"
  }'
```

**Response (200 OK):**
```json
{
  "success": true,
  "message": "Booking status updated to accepted",
  "data": {
    "id": 5,
    "customer_id": 1,
    "worker_id": 2,
    "full_name": "John Doe",
    "phone": "+919999999999",
    "service_address": "456 Park Ave, Jaipur",
    "customer_latitude": 26.9100,
    "customer_longitude": 75.7850,
    "issue_description": "Water leaking from the bathroom tap",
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

**Error Response (403):**
```json
{
  "success": false,
  "message": "You don't have permission to update this booking"
}
```

**Error Response (400):**
```json
{
  "success": false,
  "message": "Invalid booking status"
}
```

**Frontend Usage:**
- Worker Dashboard - buttons to Accept/Decline pending requests
- Worker Dashboard - button to mark as Completed when job done
- Both parties - button to Cancel if needed

**When to Call:**
- Worker: Immediately after viewing a pending booking
- Worker: After service is completed
- Both: To cancel if necessary

**Business Logic:**
- Only customer or worker can update (permission check)
- Status transitions follow logical flow
- Automatically creates notification for the other party
- Updates timestamp of status change

---

## 3. WORKER DASHBOARD ENDPOINTS

### 3.1 Get Dashboard Overview

**Endpoint Name:** Get Worker Dashboard Statistics

**HTTP Method:** `GET`

**URL:** `/worker/dashboard/overview`

**Purpose:** Get dashboard statistics for a worker including earnings and job metrics

**Authentication Required:** Yes

**Query Parameters:**
| Parameter | Type | Required | Description | Example |
|-----------|------|----------|-------------|---------|
| period_days | integer | No | Number of days for statistics (default: 7, max: 365) | 7 |

**Request Example:**
```bash
curl -X GET "http://localhost:5000/api/worker/dashboard/overview?period_days=7" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -H "Content-Type: application/json"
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
      },
      {
        "date": "2024-06-14",
        "earnings": 200.0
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

**Frontend Usage:** Worker Dashboard - displays key metrics and charts

**When to Call:** When worker opens their dashboard

---

### 3.2 Get Worker Bookings

**Endpoint Name:** Get Worker's Bookings

**HTTP Method:** `GET`

**URL:** `/worker/bookings`

**Purpose:** Get all bookings for the logged-in worker

**Authentication Required:** Yes

**Query Parameters:**
| Parameter | Type | Required | Description | Example |
|-----------|------|----------|-------------|---------|
| status | string | No | Filter by status (pending, accepted, completed, all) | pending |
| skip | integer | No | Pagination offset (default: 0) | 0 |
| limit | integer | No | Number of results (default: 20, max: 100) | 20 |

**Request Example:**
```bash
curl -X GET "http://localhost:5000/api/worker/bookings?status=pending" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -H "Content-Type: application/json"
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
        "service_address": "456 Park Ave, Jaipur",
        "customer_latitude": 26.9100,
        "customer_longitude": 75.7850,
        "issue_description": "Water leaking from the bathroom tap",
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
    ]
  }
}
```

**Frontend Usage:** Worker Dashboard - lists all bookings with filters

**When to Call:** When worker views their bookings or changes status filter

---

### 3.3 Get Worker Profile

**Endpoint Name:** Get Current Worker Profile

**HTTP Method:** `GET`

**URL:** `/worker/profile`

**Purpose:** Get the logged-in worker's profile details

**Authentication Required:** Yes

**Request Example:**
```bash
curl -X GET "http://localhost:5000/api/worker/profile" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -H "Content-Type: application/json"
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
      "profile_photo": "/uploads/profile/raj.jpg",
      "skills": ["Pipe Fixing", "Water Leakage", "Installation"]
    }
  }
}
```

**Error Response (404):**
```json
{
  "success": false,
  "message": "Worker profile not found. Create one first."
}
```

**Frontend Usage:** Worker Profile Page - displays profile information

**When to Call:** When worker opens their profile page

---

### 3.4 Update Worker Profile

**Endpoint Name:** Update Worker Profile

**HTTP Method:** `PUT`

**URL:** `/worker/profile`

**Purpose:** Update worker profile information

**Authentication Required:** Yes

**Request Body:**
```json
{
  "category": "Electrician",
  "bio": "Expert electrician with 12 years experience in residential and commercial work",
  "hourly_rate": 60.0,
  "latitude": 26.9124,
  "longitude": 75.7873,
  "address": "New address"
}
```

**Request Example:**
```bash
curl -X PUT "http://localhost:5000/api/worker/profile" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "category": "Electrician",
    "bio": "Expert electrician with 12 years experience",
    "hourly_rate": 60.0,
    "latitude": 26.9124,
    "longitude": 75.7873,
    "address": "456 Elm St, Jaipur"
  }'
```

**Response (200 OK):**
```json
{
  "success": true,
  "message": "Worker profile updated successfully",
  "data": {
    "id": 1,
    "user_id": 2,
    "category": "Electrician",
    "bio": "Expert electrician with 12 years experience",
    "hourly_rate": 60.0,
    "address": "456 Elm St, Jaipur",
    "is_available": true,
    "rating_avg": 4.8,
    "jobs_done_count": 45,
    "avg_response_minutes": 12,
    "profile_photo_url": "/uploads/profile/worker_2.jpg"
  }
}
```

**Frontend Usage:** Worker Edit Profile Page - form to update profile

**When to Call:** When worker edits their profile information

---

### 3.5 Update Availability Status

**Endpoint Name:** Update Worker Availability

**HTTP Method:** `PATCH`

**URL:** `/worker/availability`

**Purpose:** Toggle worker availability on/off

**Authentication Required:** Yes

**Request Body:**
```json
{
  "is_available": true
}
```

**Request Example:**
```bash
curl -X PATCH "http://localhost:5000/api/worker/availability" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "is_available": true
  }'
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

**Frontend Usage:** Worker Dashboard - toggle button to go online/offline

**When to Call:** When worker wants to activate/deactivate their profile

---

### 3.6 Update Worker Location

**Endpoint Name:** Update Worker Location

**HTTP Method:** `PATCH`

**URL:** `/worker/location`

**Purpose:** Update worker's current GPS coordinates

**Authentication Required:** Yes

**Request Body:**
```json
{
  "latitude": 26.9124,
  "longitude": 75.7873
}
```

**Request Example:**
```bash
curl -X PATCH "http://localhost:5000/api/worker/location" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "latitude": 26.9124,
    "longitude": 75.7873
  }'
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

**Frontend Usage:** Worker Location Tracker - updates in real-time

**When to Call:** Every 30 seconds while worker is online (real-time tracking)

**Business Logic:**
- Updates worker's latitude/longitude for location-based search
- Allows customers to find nearby available workers

---

## 4. NOTIFICATION ENDPOINTS

### 4.1 Get Notifications

**Endpoint Name:** Get User Notifications

**HTTP Method:** `GET`

**URL:** `/notifications`

**Purpose:** Retrieve notifications for the logged-in user

**Authentication Required:** Yes

**Query Parameters:**
| Parameter | Type | Required | Description | Example |
|-----------|------|----------|-------------|---------|
| unread_only | boolean | No | Only return unread (default: false) | true |
| skip | integer | No | Pagination offset (default: 0) | 0 |
| limit | integer | No | Number of results (default: 20, max: 100) | 20 |

**Request Example:**
```bash
curl -X GET "http://localhost:5000/api/notifications?unread_only=true&limit=10" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -H "Content-Type: application/json"
```

**Response (200 OK):**
```json
{
  "success": true,
  "message": "Notifications retrieved",
  "data": {
    "total_count": 3,
    "returned_count": 3,
    "skip": 0,
    "limit": 20,
    "notifications": [
      {
        "id": 1,
        "user_id": 2,
        "booking_id": 5,
        "message": "New booking request from John Doe for 2 hours on 2024-12-25",
        "is_read": false,
        "created_at": "2024-06-18T15:45:00"
      },
      {
        "id": 2,
        "user_id": 1,
        "booking_id": 5,
        "message": "Worker Raj Kumar has accepted your booking",
        "is_read": false,
        "created_at": "2024-06-18T16:10:00"
      }
    ]
  }
}
```

**Frontend Usage:** Notification Center - displays all notifications

**When to Call:** When user opens notification page or periodically to sync

---

### 4.2 Get Unread Count

**Endpoint Name:** Get Unread Notification Count

**HTTP Method:** `GET`

**URL:** `/notifications/unread-count`

**Purpose:** Get count of unread notifications

**Authentication Required:** Yes

**Request Example:**
```bash
curl -X GET "http://localhost:5000/api/notifications/unread-count" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -H "Content-Type: application/json"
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

**Frontend Usage:** Notification Badge - shows number on bell icon

**When to Call:** On page load and periodically (every 30 seconds)

---

### 4.3 Mark Notification as Read

**Endpoint Name:** Mark Notification as Read

**HTTP Method:** `PATCH`

**URL:** `/notifications/<notification_id>/read`

**Purpose:** Mark a single notification as read

**Authentication Required:** Yes

**Path Parameters:**
| Parameter | Type | Description |
|-----------|------|-------------|
| notification_id | integer | Notification ID |

**Request Example:**
```bash
curl -X PATCH "http://localhost:5000/api/notifications/1/read" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -H "Content-Type: application/json"
```

**Response (200 OK):**
```json
{
  "success": true,
  "message": "Notification marked as read"
}
```

**Frontend Usage:** Click on notification to mark as read

**When to Call:** When user views a notification

---

### 4.4 Mark All Notifications as Read

**Endpoint Name:** Mark All Notifications as Read

**HTTP Method:** `PATCH`

**URL:** `/notifications/read-all`

**Purpose:** Mark all notifications as read for the user

**Authentication Required:** Yes

**Request Example:**
```bash
curl -X PATCH "http://localhost:5000/api/notifications/read-all" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -H "Content-Type: application/json"
```

**Response (200 OK):**
```json
{
  "success": true,
  "message": "Marked 3 notifications as read",
  "data": {
    "marked_count": 3
  }
}
```

**Frontend Usage:** "Mark all as read" button in notification center

**When to Call:** When user clicks "Mark all as read"

---

### 4.5 Delete Notification

**Endpoint Name:** Delete Notification

**HTTP Method:** `DELETE`

**URL:** `/notifications/<notification_id>`

**Purpose:** Delete a notification

**Authentication Required:** Yes

**Path Parameters:**
| Parameter | Type | Description |
|-----------|------|-------------|
| notification_id | integer | Notification ID |

**Request Example:**
```bash
curl -X DELETE "http://localhost:5000/api/notifications/1" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -H "Content-Type: application/json"
```

**Response (200 OK):**
```json
{
  "success": true,
  "message": "Notification deleted"
}
```

**Frontend Usage:** Delete button next to each notification

**When to Call:** When user clicks delete on a notification

---

## COMPLETE BOOKING FLOW EXAMPLE

### Customer Search → View Worker → Request Quote → Confirm Booking → Worker Accepts → Complete Job

#### Step 1: Customer Searches for Workers
```bash
# GET /api/workers?lat=26.9124&lng=75.7873&category=plumber
# Returns list of nearby plumbers sorted by distance
```

#### Step 2: Customer Views Worker Details
```bash
# GET /api/workers/2
# Shows full profile, rating, reviews, etc.
```

#### Step 3: Customer Gets Quote
```bash
# POST /api/bookings/quote
# { "worker_id": 2, "duration_hours": 3 }
# Returns pricing breakdown - does NOT create booking
```

#### Step 4: Customer Confirms Booking
```bash
# POST /api/bookings/confirm
# { "worker_id": 2, "full_name": "John", "phone": "+919999", ... }
# Creates booking with status "pending"
# Creates notification for worker
```

#### Step 5: Worker Sees Notification
```bash
# GET /api/notifications
# Worker sees new booking request
```

#### Step 6: Worker Views Booking Details
```bash
# GET /api/bookings/5
# Shows customer info, issue description, pricing
```

#### Step 7: Worker Accepts Booking
```bash
# PATCH /api/bookings/5/status
# { "status": "accepted" }
# Updates status and notifies customer
```

#### Step 8: Customer Sees Acceptance Notification
```bash
# GET /api/notifications
# Customer sees "Worker accepted your booking"
```

#### Step 9: Worker Completes Service
```bash
# PATCH /api/bookings/5/status
# { "status": "completed" }
# Updates status and creates completion notification
```

#### Step 10: System Creates Payment/Review
```bash
# Payment processed based on total_amount
# Both parties can now leave ratings/reviews
```

---

## ERROR CODES

| Code | Message | Meaning |
|------|---------|---------|
| 200 | OK | Request successful |
| 201 | Created | Resource created successfully |
| 400 | Bad Request | Invalid request data |
| 401 | Unauthorized | JWT token missing or invalid |
| 403 | Forbidden | User doesn't have permission |
| 404 | Not Found | Resource not found |
| 500 | Internal Server Error | Server-side error |

---

## COMMON ERROR RESPONSES

### Missing JWT Token
```json
{
  "success": false,
  "message": "Authorization required"
}
```

### Expired JWT Token
```json
{
  "success": false,
  "message": "Token has expired"
}
```

### Invalid JSON
```json
{
  "success": false,
  "message": "Invalid data format"
}
```

### Permission Denied
```json
{
  "success": false,
  "message": "You do not have permission to access this resource"
}
```

---

## BEST PRACTICES

1. **Always include JWT token** in Authorization header for all authenticated endpoints
2. **Validate coordinates** (latitude: -90 to 90, longitude: -180 to 180)
3. **Use pagination** for list endpoints to avoid large responses
4. **Cache category list** on frontend to reduce API calls
5. **Implement polling** for notifications (recommended: 30-second intervals)
6. **Handle all error codes** with appropriate user feedback
7. **Update worker location** frequently (every 30 seconds) when online
8. **Validate date format** (YYYY-MM-DD) before sending
9. **Validate time format** (HH:MM) before sending
10. **Show loading states** during API calls for better UX

---

## RATE LIMITING (Future Implementation)

Currently no rate limiting. Recommended limits for production:
- `/api/workers` - 100 requests per minute
- `/api/bookings` - 50 requests per minute
- `/api/notifications` - 200 requests per minute

---

## POSTMAN COLLECTION SETUP

Import these as environment variables in Postman:
```
{
  "base_url": "http://localhost:5000/api",
  "jwt_token": "<your_jwt_token>",
  "worker_id": 2,
  "booking_id": 5,
  "customer_lat": 26.9124,
  "customer_lng": 75.7873
}
```

Then use `{{base_url}}` and `{{jwt_token}}` in your requests.

---

## WEBHOOK SUPPORT (Future)

Plan to implement webhooks for:
- New booking notifications
- Booking status changes
- New messages
- Payment confirmations

---

## VERSION

API Version: 1.0.0
Last Updated: June 18, 2024

For support or questions, contact the development team.
