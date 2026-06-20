# Fixify Backend - Database Schema

## Overview

This document describes the database tables, relationships, and schema for the Fixify worker discovery and booking system.

**Database:** MySQL 8.0+  
**ORM:** SQLAlchemy with Flask-SQLAlchemy  

---

## DATABASE TABLES

### 1. users (Existing)

Stores user account information for both customers and workers.

**Table Name:** `users`

**Columns:**

| Column Name | Data Type | Constraints | Description |
|-------------|-----------|-------------|-------------|
| id | INT | PRIMARY KEY, AUTO_INCREMENT | Unique user identifier |
| full_name | VARCHAR(100) | NOT NULL | User's full name |
| email | VARCHAR(120) | NOT NULL, UNIQUE, INDEX | Email address (indexed for login) |
| phone | VARCHAR(20) | NOT NULL, UNIQUE, INDEX | Phone number (indexed for login) |
| password | VARCHAR(255) | NOT NULL | Bcrypt hashed password |
| role | VARCHAR(20) | NOT NULL | 'customer' or 'worker' |
| profession | VARCHAR(100) | NULLABLE | Worker's profession |
| experience | INT | NULLABLE | Years of experience |
| skills | JSON | NULLABLE | Array of skills: ["Plumbing", "Fixing"] |
| profile_photo | VARCHAR(500) | NULLABLE | Path to profile photo |
| short_bio | TEXT | NULLABLE | Short biography |
| available_status | BOOLEAN | DEFAULT TRUE | Availability status |
| street_name | VARCHAR(255) | NULLABLE | Street/area name |
| street | VARCHAR(255) | NULLABLE | Full street address |
| city | VARCHAR(100) | NULLABLE, INDEX | City name |
| state | VARCHAR(100) | NULLABLE, INDEX | State/province name |
| pincode | VARCHAR(20) | NULLABLE | Postal code |
| hourly_wage | INT | NULLABLE | Hourly rate (deprecated, use worker_profiles) |
| full_day_wage | INT | NULLABLE | Daily rate (deprecated, use worker_profiles) |
| daily_wages | FLOAT | NULLABLE | Daily wages (alternative) |
| hourly_wages | FLOAT | NULLABLE | Hourly wages (alternative) |
| is_verified | BOOLEAN | DEFAULT FALSE | Email verification status |
| otp | VARCHAR(6) | NULLABLE | One-time password for verification |
| otp_expiry | DATETIME | NULLABLE | OTP expiration timestamp |
| created_at | DATETIME | DEFAULT CURRENT_TIMESTAMP | Account creation timestamp |

**Indexes:**
- PRIMARY KEY: id
- UNIQUE: email, phone
- INDEX: email, phone, city, state

**SQL:**
```sql
CREATE TABLE users (
  id INT PRIMARY KEY AUTO_INCREMENT,
  full_name VARCHAR(100) NOT NULL,
  email VARCHAR(120) NOT NULL UNIQUE,
  phone VARCHAR(20) NOT NULL UNIQUE,
  password VARCHAR(255) NOT NULL,
  role VARCHAR(20) NOT NULL,
  profession VARCHAR(100),
  experience INT,
  skills JSON,
  profile_photo VARCHAR(500),
  short_bio TEXT,
  available_status BOOLEAN DEFAULT TRUE,
  street_name VARCHAR(255),
  street VARCHAR(255),
  city VARCHAR(100),
  state VARCHAR(100),
  pincode VARCHAR(20),
  hourly_wage INT,
  full_day_wage INT,
  daily_wages FLOAT,
  hourly_wages FLOAT,
  is_verified BOOLEAN DEFAULT FALSE,
  otp VARCHAR(6),
  otp_expiry DATETIME,
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
  INDEX idx_email (email),
  INDEX idx_phone (phone),
  INDEX idx_city (city),
  INDEX idx_state (state)
);
```

---

### 2. worker_profiles (New)

Detailed service information for workers, extending the users table.

**Table Name:** `worker_profiles`

**Columns:**

| Column Name | Data Type | Constraints | Description |
|-------------|-----------|-------------|-------------|
| id | INT | PRIMARY KEY, AUTO_INCREMENT | Profile identifier |
| user_id | INT | NOT NULL, UNIQUE, FK(users.id), INDEX | Foreign key to users table |
| category | VARCHAR(100) | NOT NULL, INDEX | Service category (Plumber, Electrician, etc.) |
| bio | TEXT | NULLABLE | Worker biography/description |
| hourly_rate | FLOAT | NOT NULL, DEFAULT 0.0 | Service rate per hour |
| latitude | FLOAT | NULLABLE, INDEX | Worker's latitude for location search |
| longitude | FLOAT | NULLABLE, INDEX | Worker's longitude for location search |
| address | VARCHAR(500) | NULLABLE | Full address of worker |
| is_available | BOOLEAN | DEFAULT TRUE, INDEX | Current availability status |
| rating_avg | FLOAT | DEFAULT 0.0 | Average rating from customers (0-5) |
| jobs_done_count | INT | DEFAULT 0 | Total number of completed jobs |
| avg_response_minutes | INT | DEFAULT 0 | Average response time in minutes |
| profile_photo_url | VARCHAR(500) | NULLABLE | URL to profile photo |
| created_at | DATETIME | DEFAULT CURRENT_TIMESTAMP | Profile creation timestamp |
| updated_at | DATETIME | DEFAULT CURRENT_TIMESTAMP, ON UPDATE CURRENT_TIMESTAMP | Last update timestamp |

**Foreign Keys:**
- user_id → users.id (ON DELETE CASCADE)

**Indexes:**
- PRIMARY KEY: id
- UNIQUE: user_id
- INDEX: user_id, category, is_available, latitude, longitude

**SQL:**
```sql
CREATE TABLE worker_profiles (
  id INT PRIMARY KEY AUTO_INCREMENT,
  user_id INT NOT NULL UNIQUE,
  category VARCHAR(100) NOT NULL,
  bio TEXT,
  hourly_rate FLOAT NOT NULL DEFAULT 0.0,
  latitude FLOAT,
  longitude FLOAT,
  address VARCHAR(500),
  is_available BOOLEAN DEFAULT TRUE,
  rating_avg FLOAT DEFAULT 0.0,
  jobs_done_count INT DEFAULT 0,
  avg_response_minutes INT DEFAULT 0,
  profile_photo_url VARCHAR(500),
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
  INDEX idx_user_id (user_id),
  INDEX idx_category (category),
  INDEX idx_is_available (is_available),
  INDEX idx_latitude (latitude),
  INDEX idx_longitude (longitude)
);
```

**Relationships:**
- One-to-One with users table
- One-to-Many with bookings table (worker_id → user_id)

---

### 3. bookings (New)

Service booking records between customers and workers.

**Table Name:** `bookings`

**Columns:**

| Column Name | Data Type | Constraints | Description |
|-------------|-----------|-------------|-------------|
| id | INT | PRIMARY KEY, AUTO_INCREMENT | Booking identifier |
| customer_id | INT | NOT NULL, FK(users.id), INDEX | Customer user ID |
| worker_id | INT | NOT NULL, FK(users.id), INDEX | Worker user ID |
| full_name | VARCHAR(100) | NOT NULL | Customer's full name (snapshot) |
| phone | VARCHAR(20) | NOT NULL | Customer's phone (snapshot) |
| service_address | VARCHAR(500) | NOT NULL | Service location address |
| customer_latitude | FLOAT | NOT NULL | Customer location latitude |
| customer_longitude | FLOAT | NOT NULL | Customer location longitude |
| issue_description | TEXT | NOT NULL | Description of the issue/service |
| preferred_date | DATE | NOT NULL | Requested service date |
| preferred_time | VARCHAR(10) | NOT NULL | Requested service time (HH:MM format) |
| duration_hours | FLOAT | NOT NULL | Expected service duration |
| service_rate | FLOAT | NOT NULL | Hourly rate agreed for this booking |
| service_fee | FLOAT | DEFAULT 0.0 | Platform fee (10% of service cost) |
| total_amount | FLOAT | NOT NULL | Total booking amount |
| status | VARCHAR(20) | NOT NULL, DEFAULT 'pending', INDEX | Booking status |
| created_at | DATETIME | DEFAULT CURRENT_TIMESTAMP, INDEX | Booking creation timestamp |
| updated_at | DATETIME | DEFAULT CURRENT_TIMESTAMP, ON UPDATE CURRENT_TIMESTAMP | Last status change timestamp |

**Foreign Keys:**
- customer_id → users.id (ON DELETE CASCADE)
- worker_id → users.id (ON DELETE CASCADE)

**Indexes:**
- PRIMARY KEY: id
- INDEX: customer_id, worker_id, status, created_at

**Valid Status Values:**
- `pending` - Booking just created, awaiting worker response
- `accepted` - Worker accepted the booking
- `declined` - Worker declined the booking
- `completed` - Service completed
- `cancelled` - Booking cancelled

**SQL:**
```sql
CREATE TABLE bookings (
  id INT PRIMARY KEY AUTO_INCREMENT,
  customer_id INT NOT NULL,
  worker_id INT NOT NULL,
  full_name VARCHAR(100) NOT NULL,
  phone VARCHAR(20) NOT NULL,
  service_address VARCHAR(500) NOT NULL,
  customer_latitude FLOAT NOT NULL,
  customer_longitude FLOAT NOT NULL,
  issue_description TEXT NOT NULL,
  preferred_date DATE NOT NULL,
  preferred_time VARCHAR(10) NOT NULL,
  duration_hours FLOAT NOT NULL,
  service_rate FLOAT NOT NULL,
  service_fee FLOAT DEFAULT 0.0,
  total_amount FLOAT NOT NULL,
  status VARCHAR(20) NOT NULL DEFAULT 'pending',
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  FOREIGN KEY (customer_id) REFERENCES users(id) ON DELETE CASCADE,
  FOREIGN KEY (worker_id) REFERENCES users(id) ON DELETE CASCADE,
  INDEX idx_customer_id (customer_id),
  INDEX idx_worker_id (worker_id),
  INDEX idx_status (status),
  INDEX idx_created_at (created_at)
);
```

**Relationships:**
- Many-to-Many between users (customers) and users (workers)
- One-to-Many with notifications table

---

### 4. notifications (New)

In-app notification system for users.

**Table Name:** `notifications`

**Columns:**

| Column Name | Data Type | Constraints | Description |
|-------------|-----------|-------------|-------------|
| id | INT | PRIMARY KEY, AUTO_INCREMENT | Notification identifier |
| user_id | INT | NOT NULL, FK(users.id), INDEX | Recipient user ID |
| booking_id | INT | NULLABLE, FK(bookings.id), INDEX | Related booking ID |
| message | TEXT | NOT NULL | Notification message |
| is_read | BOOLEAN | DEFAULT FALSE, INDEX | Read status |
| created_at | DATETIME | DEFAULT CURRENT_TIMESTAMP, INDEX | Notification creation timestamp |

**Foreign Keys:**
- user_id → users.id (ON DELETE CASCADE)
- booking_id → bookings.id (ON DELETE CASCADE)

**Indexes:**
- PRIMARY KEY: id
- INDEX: user_id, booking_id, is_read, created_at

**SQL:**
```sql
CREATE TABLE notifications (
  id INT PRIMARY KEY AUTO_INCREMENT,
  user_id INT NOT NULL,
  booking_id INT,
  message TEXT NOT NULL,
  is_read BOOLEAN DEFAULT FALSE,
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
  FOREIGN KEY (booking_id) REFERENCES bookings(id) ON DELETE CASCADE,
  INDEX idx_user_id (user_id),
  INDEX idx_booking_id (booking_id),
  INDEX idx_is_read (is_read),
  INDEX idx_created_at (created_at)
);
```

**Relationships:**
- Many-to-One with users table
- Many-to-One with bookings table

---

## DATABASE RELATIONSHIPS

### Entity-Relationship Diagram (Text Format)

```
┌──────────────────┐
│     users        │
├──────────────────┤
│ id (PK)          │◄──┐
│ email            │   │
│ phone            │   │
│ role             │   │
│ ...              │   │
└──────────────────┘   │
        ▲              │
        │              │
        │ 1:1          │ FK
        │              │
        │              │
  ┌─────┴──────────────┴──────────────┐
  │                                   │
  ▼                                   ▼
┌──────────────────┐        ┌──────────────────┐
│ worker_profiles  │        │   bookings       │
├──────────────────┤        ├──────────────────┤
│ id (PK)          │        │ id (PK)          │
│ user_id (FK,UNQ)─┼────┐   │ customer_id (FK)─┼──┐
│ category         │    │   │ worker_id (FK)   │  │
│ hourly_rate      │    │   │ status           │  │
│ ...              │    │   │ ...              │  │
└──────────────────┘    │   └──────────────────┘  │
                        │           ▲             │
                        │           │             │
                        │           │ 1:M         │
                        │           │             │
                        │           │             │
                        │   ┌───────┴─────────────┘
                        │   │
                        │   ▼
                        │ ┌──────────────────┐
                        │ │ notifications    │
                        │ ├──────────────────┤
                        │ │ id (PK)          │
                        │ │ user_id (FK)─────┼──┐
                        │ │ booking_id (FK)──┼──┘
                        │ │ message          │
                        │ │ is_read          │
                        │ └──────────────────┘
                        │
                        └─────────────────────────┘
                              Direct foreign key
```

---

## INDEXES FOR PERFORMANCE

### Location-Based Search Optimization

**worker_profiles table:**
```sql
-- For Haversine distance calculation
INDEX idx_location (latitude, longitude) WITH PARSER ngram;
INDEX idx_availability_location (is_available, latitude, longitude);
```

### Query Performance

**bookings table:**
```sql
-- For filtering by worker and status
INDEX idx_worker_status (worker_id, status);

-- For filtering by customer
INDEX idx_customer_status (customer_id, status);

-- For time-based queries
INDEX idx_created_updated (created_at, updated_at);
```

**notifications table:**
```sql
-- For fetching user notifications
INDEX idx_user_created (user_id, created_at DESC);

-- For unread count
INDEX idx_user_unread (user_id, is_read);
```

---

## DATA TYPES AND CONSTRAINTS

### Data Type Choices

| Data Type | Usage | Reason |
|-----------|-------|--------|
| INT | IDs, counts, experience | Efficient for integers |
| VARCHAR(100) | Names, categories, emails | Flexible string length |
| VARCHAR(255) | URLs, addresses | Standard for paths |
| TEXT | Descriptions, bio | Large text content |
| JSON | Skills array | Native array support |
| FLOAT | Coordinates, rates | Decimal precision |
| DATE | Booking dates | Date-only storage |
| DATETIME | Timestamps | Full timestamp |
| BOOLEAN | Status flags | True/False values |

### Constraints

**NOT NULL:** Essential data that must always be present  
**UNIQUE:** Email, phone (prevent duplicates)  
**INDEX:** Frequently queried columns  
**FK (Foreign Key):** Referential integrity  
**DEFAULT:** Auto-fill values  

---

## MIGRATION STRATEGY

### For Fresh Installation

1. **Run database initialization:**
   ```bash
   python init_db.py
   ```
   This creates all tables automatically.

### For Existing Database with Auth Only

If you already have the `users` table from previous auth setup, run this SQL:

```sql
-- Create worker_profiles table
CREATE TABLE worker_profiles (
  id INT PRIMARY KEY AUTO_INCREMENT,
  user_id INT NOT NULL UNIQUE,
  category VARCHAR(100) NOT NULL,
  bio TEXT,
  hourly_rate FLOAT NOT NULL DEFAULT 0.0,
  latitude FLOAT,
  longitude FLOAT,
  address VARCHAR(500),
  is_available BOOLEAN DEFAULT TRUE,
  rating_avg FLOAT DEFAULT 0.0,
  jobs_done_count INT DEFAULT 0,
  avg_response_minutes INT DEFAULT 0,
  profile_photo_url VARCHAR(500),
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
  INDEX idx_user_id (user_id),
  INDEX idx_category (category),
  INDEX idx_is_available (is_available),
  INDEX idx_latitude (latitude),
  INDEX idx_longitude (longitude)
);

-- Create bookings table
CREATE TABLE bookings (
  id INT PRIMARY KEY AUTO_INCREMENT,
  customer_id INT NOT NULL,
  worker_id INT NOT NULL,
  full_name VARCHAR(100) NOT NULL,
  phone VARCHAR(20) NOT NULL,
  service_address VARCHAR(500) NOT NULL,
  customer_latitude FLOAT NOT NULL,
  customer_longitude FLOAT NOT NULL,
  issue_description TEXT NOT NULL,
  preferred_date DATE NOT NULL,
  preferred_time VARCHAR(10) NOT NULL,
  duration_hours FLOAT NOT NULL,
  service_rate FLOAT NOT NULL,
  service_fee FLOAT DEFAULT 0.0,
  total_amount FLOAT NOT NULL,
  status VARCHAR(20) NOT NULL DEFAULT 'pending',
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  FOREIGN KEY (customer_id) REFERENCES users(id) ON DELETE CASCADE,
  FOREIGN KEY (worker_id) REFERENCES users(id) ON DELETE CASCADE,
  INDEX idx_customer_id (customer_id),
  INDEX idx_worker_id (worker_id),
  INDEX idx_status (status),
  INDEX idx_created_at (created_at)
);

-- Create notifications table
CREATE TABLE notifications (
  id INT PRIMARY KEY AUTO_INCREMENT,
  user_id INT NOT NULL,
  booking_id INT,
  message TEXT NOT NULL,
  is_read BOOLEAN DEFAULT FALSE,
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
  FOREIGN KEY (booking_id) REFERENCES bookings(id) ON DELETE CASCADE,
  INDEX idx_user_id (user_id),
  INDEX idx_booking_id (booking_id),
  INDEX idx_is_read (is_read),
  INDEX idx_created_at (created_at)
);
```

---

## DATABASE QUERIES (Common)

### Find Nearby Workers

```sql
SELECT wp.* FROM worker_profiles wp
WHERE wp.is_available = TRUE
  AND wp.category LIKE 'plumber'
  AND wp.latitude IS NOT NULL
  AND wp.longitude IS NOT NULL
ORDER BY wp.rating_avg DESC
LIMIT 20;
```

**Note:** Actual distance calculation is done in application code using Haversine formula.

### Get Worker's Pending Bookings

```sql
SELECT b.* FROM bookings b
WHERE b.worker_id = 2
  AND b.status = 'pending'
ORDER BY b.created_at DESC;
```

### Get User's Unread Notifications

```sql
SELECT n.* FROM notifications n
WHERE n.user_id = 1
  AND n.is_read = FALSE
ORDER BY n.created_at DESC
LIMIT 20;
```

### Calculate Worker Earnings

```sql
SELECT 
  SUM(b.total_amount) as total_earnings,
  COUNT(CASE WHEN b.status = 'completed' THEN 1 END) as completed_jobs,
  AVG(TIMESTAMPDIFF(MINUTE, b.created_at, b.updated_at)) as avg_response_minutes
FROM bookings b
WHERE b.worker_id = 2
  AND b.created_at >= DATE_SUB(NOW(), INTERVAL 7 DAY);
```

---

## BACKUP AND MAINTENANCE

### Regular Backup

```bash
# Backup all databases
mysqldump -u fixify_user -p fixify_db > fixify_backup_$(date +%Y%m%d_%H%M%S).sql

# Restore from backup
mysql -u fixify_user -p fixify_db < fixify_backup_2024_06_18.sql
```

### Cleanup Old Notifications

```sql
-- Delete notifications older than 90 days
DELETE FROM notifications
WHERE created_at < DATE_SUB(NOW(), INTERVAL 90 DAY);
```

### Cleanup Cancelled Bookings

```sql
-- Archive cancelled bookings (optional)
INSERT INTO bookings_archive SELECT * FROM bookings
WHERE status = 'cancelled'
  AND updated_at < DATE_SUB(NOW(), INTERVAL 30 DAY);

DELETE FROM bookings
WHERE status = 'cancelled'
  AND updated_at < DATE_SUB(NOW(), INTERVAL 30 DAY);
```

---

## PERFORMANCE CONSIDERATIONS

### Query Optimization Tips

1. **Always use indexes** for WHERE clauses
2. **Use LIMIT** to avoid large resultsets
3. **Denormalize carefully** for frequent aggregations
4. **Cache** category lists and ratings
5. **Archive** old notifications periodically

### Scaling Strategies

1. **Sharding:** Distribute users by region
2. **Replication:** Master-slave for read scaling
3. **Caching:** Redis for frequently accessed data
4. **Connection Pooling:** Use connection pool for efficiency

---

## DATA PRIVACY

### Fields Requiring Protection

- `password` - Always hashed with bcrypt
- `otp` - Delete after verification
- `customer_latitude/longitude` - Only shared with assigned worker
- `phone` - Only visible to assigned worker

### GDPR Compliance

Users can request data export and deletion:
- Export: Join all tables for user's data
- Deletion: Cascade delete with ON DELETE CASCADE

---

## VERSION HISTORY

| Version | Date | Changes |
|---------|------|---------|
| 1.0 | 2024-06-18 | Initial schema with worker discovery and bookings |

---

## USEFUL COMMANDS

### Check Table Structure
```sql
DESCRIBE worker_profiles;
SHOW COLUMNS FROM bookings;
SHOW INDEXES FROM notifications;
```

### Check Table Size
```sql
SELECT 
  table_name,
  ROUND(((data_length + index_length) / 1024 / 1024), 2) as size_mb
FROM information_schema.tables
WHERE table_schema = 'fixify_db';
```

### Monitor Long-Running Queries
```sql
SHOW PROCESSLIST;
```

---

For schema modifications or questions, refer to the Flask-SQLAlchemy documentation or contact the development team.
