# Fixify Frontend Integration Guide

## Overview

This guide provides comprehensive instructions for integrating the Fixify worker discovery and booking system into your React frontend.

**Frontend Stack:** React, Axios, React Router  
**Backend Base URL:** `http://localhost:5000/api`

---

## TABLE OF CONTENTS

1. [Setup and Installation](#setup-and-installation)
2. [Authentication Flow](#authentication-flow)
3. [API Client Configuration](#api-client-configuration)
4. [Component Examples](#component-examples)
5. [Pages and Flows](#pages-and-flows)
6. [Error Handling](#error-handling)
7. [Real-Time Features](#real-time-features)
8. [Testing](#testing)

---

## SETUP AND INSTALLATION

### 1. Install Dependencies

```bash
npm install axios react-router-dom react-toastify
# For maps
npm install leaflet react-leaflet
# For date/time pickers
npm install react-datepicker
```

### 2. Create Environment Variables

Create `.env.local` file in your React project root:

```
REACT_APP_API_BASE_URL=http://localhost:5000/api
REACT_APP_API_TIMEOUT=30000
```

### 3. Configure Axios Client

Create `src/api/axiosConfig.js`:

```javascript
import axios from 'axios';

const API = axios.create({
  baseURL: process.env.REACT_APP_API_BASE_URL || 'http://localhost:5000/api',
  timeout: parseInt(process.env.REACT_APP_API_TIMEOUT || 30000),
  headers: {
    'Content-Type': 'application/json'
  }
});

// Request interceptor to add JWT token
API.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('jwt_token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => Promise.reject(error)
);

// Response interceptor to handle errors
API.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      // Token expired or invalid
      localStorage.removeItem('jwt_token');
      localStorage.removeItem('user');
      window.location.href = '/login';
    }
    return Promise.reject(error);
  }
);

export default API;
```

---

## AUTHENTICATION FLOW

### Login/Signup

These endpoints are already implemented. Store the JWT token:

```javascript
// After successful login
const { data } = await API.post('/auth/login', {
  email: 'user@example.com',
  password: 'password123'
});

localStorage.setItem('jwt_token', data.data.token);
localStorage.setItem('user', JSON.stringify(data.data.user));
```

### Check User Role

```javascript
const user = JSON.parse(localStorage.getItem('user'));
const isWorker = user?.role === 'worker';
const isCustomer = user?.role === 'customer';
```

---

## API CLIENT CONFIGURATION

### Create Service Layer

Create `src/services/workerService.js`:

```javascript
import API from '../api/axiosConfig';

export const workerService = {
  // Search workers
  searchWorkers: (lat, lng, category = null, radiusKm = 10) => {
    const params = new URLSearchParams({
      lat,
      lng,
      radius_km: radiusKm,
      ...(category && { category })
    });
    return API.get(`/workers?${params}`);
  },

  // Get specific worker
  getWorker: (workerId) => API.get(`/workers/${workerId}`),

  // Get all categories
  getCategories: () => API.get('/workers/categories/list'),

  // Get quote
  getQuote: (workerId, durationHours) =>
    API.post('/bookings/quote', {
      worker_id: workerId,
      duration_hours: durationHours
    }),

  // Confirm booking
  confirmBooking: (bookingData) =>
    API.post('/bookings/confirm', bookingData),

  // Get booking details
  getBooking: (bookingId) => API.get(`/bookings/${bookingId}`),

  // Update booking status
  updateBookingStatus: (bookingId, status) =>
    API.patch(`/bookings/${bookingId}/status`, { status })
};

export const workerDashboardService = {
  // Dashboard overview
  getDashboardOverview: (periodDays = 7) =>
    API.get(`/worker/dashboard/overview?period_days=${periodDays}`),

  // Get worker's bookings
  getWorkerBookings: (status = 'all', skip = 0, limit = 20) =>
    API.get(`/worker/bookings?status=${status}&skip=${skip}&limit=${limit}`),

  // Get worker profile
  getWorkerProfile: () => API.get('/worker/profile'),

  // Update worker profile
  updateWorkerProfile: (profileData) =>
    API.put('/worker/profile', profileData),

  // Update availability
  updateAvailability: (isAvailable) =>
    API.patch('/worker/availability', { is_available: isAvailable }),

  // Update location
  updateLocation: (latitude, longitude) =>
    API.patch('/worker/location', { latitude, longitude })
};

export const notificationService = {
  // Get notifications
  getNotifications: (unreadOnly = false, skip = 0, limit = 20) =>
    API.get(`/notifications?unread_only=${unreadOnly}&skip=${skip}&limit=${limit}`),

  // Get unread count
  getUnreadCount: () => API.get('/notifications/unread-count'),

  // Mark as read
  markAsRead: (notificationId) =>
    API.patch(`/notifications/${notificationId}/read`),

  // Mark all as read
  markAllAsRead: () => API.patch('/notifications/read-all'),

  // Delete notification
  deleteNotification: (notificationId) =>
    API.delete(`/notifications/${notificationId}`)
};
```

---

## COMPONENT EXAMPLES

### 1. Geolocation Hook

Create `src/hooks/useGeolocation.js`:

```javascript
import { useState, useEffect } from 'react';

export const useGeolocation = () => {
  const [location, setLocation] = useState(null);
  const [error, setError] = useState(null);
  const [loading, setLoading] = useState(false);

  const getLocation = () => {
    setLoading(true);
    if (navigator.geolocation) {
      navigator.geolocation.getCurrentPosition(
        (position) => {
          const { latitude, longitude } = position.coords;
          setLocation({ latitude, longitude });
          setError(null);
          setLoading(false);
        },
        (err) => {
          setError(err.message);
          setLoading(false);
        }
      );
    } else {
      setError('Geolocation not supported');
      setLoading(false);
    }
  };

  return { location, error, loading, getLocation };
};
```

### 2. Worker Search Component

Create `src/pages/FindWorker.jsx`:

```javascript
import React, { useState, useEffect } from 'react';
import { useGeolocation } from '../hooks/useGeolocation';
import { workerService } from '../services/workerService';
import { toast } from 'react-toastify';

export default function FindWorker() {
  const { location, loading: geoLoading, error: geoError, getLocation } = useGeolocation();
  const [workers, setWorkers] = useState([]);
  const [categories, setCategories] = useState([]);
  const [selectedCategory, setSelectedCategory] = useState('');
  const [radius, setRadius] = useState(10);
  const [loading, setLoading] = useState(false);

  // Load categories on mount
  useEffect(() => {
    const loadCategories = async () => {
      try {
        const response = await workerService.getCategories();
        setCategories(response.data.data.categories);
      } catch (error) {
        toast.error('Failed to load categories');
      }
    };
    loadCategories();
  }, []);

  // Get user's location on mount
  useEffect(() => {
    getLocation();
  }, []);

  // Search workers when location changes
  useEffect(() => {
    if (location) {
      searchWorkers();
    }
  }, [location, selectedCategory, radius]);

  const searchWorkers = async () => {
    if (!location) {
      toast.error('Location not available');
      return;
    }

    setLoading(true);
    try {
      const response = await workerService.searchWorkers(
        location.latitude,
        location.longitude,
        selectedCategory || null,
        radius
      );
      setWorkers(response.data.data.workers);
    } catch (error) {
      toast.error('Failed to search workers');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="find-worker-page">
      <h1>Find a Worker</h1>

      {/* Location Status */}
      {geoLoading && <p>Getting your location...</p>}
      {geoError && <p className="error">Error: {geoError}</p>}
      {location && <p>Location: {location.latitude}, {location.longitude}</p>}

      {/* Filters */}
      <div className="filters">
        <select
          value={selectedCategory}
          onChange={(e) => setSelectedCategory(e.target.value)}
          className="filter-select"
        >
          <option value="">All Categories</option>
          {categories.map((cat) => (
            <option key={cat} value={cat}>
              {cat}
            </option>
          ))}
        </select>

        <input
          type="range"
          min="1"
          max="50"
          value={radius}
          onChange={(e) => setRadius(parseInt(e.target.value))}
          className="radius-slider"
        />
        <span>{radius} km</span>

        <button onClick={searchWorkers} disabled={loading} className="btn-search">
          {loading ? 'Searching...' : 'Search'}
        </button>
      </div>

      {/* Workers List */}
      <div className="workers-grid">
        {workers.map((workerItem) => (
          <WorkerCard
            key={workerItem.worker.id}
            worker={workerItem.worker}
            distance={workerItem.distance_km}
          />
        ))}
      </div>

      {workers.length === 0 && !loading && (
        <p>No workers found. Try expanding your search radius.</p>
      )}
    </div>
  );
}

function WorkerCard({ worker, distance }) {
  return (
    <div className="worker-card">
      <img src={worker.profile_photo || '/default-avatar.png'} alt={worker.name} />
      <h3>{worker.name}</h3>
      <p className="profession">{worker.skills?.join(', ')}</p>
      <div className="rating">⭐ {worker.rating_avg || 'New'}</div>
      <p className="distance">{distance} km away</p>
      <button className="btn-primary">View Profile</button>
    </div>
  );
}
```

### 3. Worker Profile Component

Create `src/pages/WorkerProfile.jsx`:

```javascript
import React, { useState, useEffect } from 'react';
import { useParams } from 'react-router-dom';
import { workerService } from '../services/workerService';
import { toast } from 'react-toastify';

export default function WorkerProfile() {
  const { workerId } = useParams();
  const [worker, setWorker] = useState(null);
  const [loading, setLoading] = useState(true);
  const [durationHours, setDurationHours] = useState(1);
  const [quote, setQuote] = useState(null);

  useEffect(() => {
    loadWorker();
  }, [workerId]);

  const loadWorker = async () => {
    try {
      const response = await workerService.getWorker(parseInt(workerId));
      setWorker(response.data.data);
    } catch (error) {
      toast.error('Failed to load worker profile');
    } finally {
      setLoading(false);
    }
  };

  const getQuote = async () => {
    try {
      const response = await workerService.getQuote(
        worker.user_id,
        durationHours
      );
      setQuote(response.data.data);
    } catch (error) {
      toast.error('Failed to generate quote');
    }
  };

  if (loading) return <div>Loading...</div>;
  if (!worker) return <div>Worker not found</div>;

  return (
    <div className="worker-profile-page">
      <div className="profile-header">
        <img src={worker.profile_photo_url} alt={worker.worker.name} />
        <div className="profile-info">
          <h1>{worker.worker.name}</h1>
          <p className="category">{worker.category}</p>
          <div className="rating">⭐ {worker.rating_avg} ({worker.jobs_done_count} jobs)</div>
          <p className="bio">{worker.bio}</p>
        </div>
      </div>

      <div className="quote-section">
        <h2>Get a Quote</h2>
        <div className="duration-input">
          <label>How long do you need? (hours)</label>
          <input
            type="number"
            min="0.5"
            step="0.5"
            value={durationHours}
            onChange={(e) => setDurationHours(parseFloat(e.target.value))}
          />
          <button onClick={getQuote} className="btn-primary">
            Get Quote
          </button>
        </div>

        {quote && (
          <div className="quote-details">
            <div className="quote-row">
              <span>Service Rate:</span>
              <span>₹{quote.service_rate}/hour</span>
            </div>
            <div className="quote-row">
              <span>Duration:</span>
              <span>{quote.duration_hours} hours</span>
            </div>
            <div className="quote-row">
              <span>Service Cost:</span>
              <span>₹{quote.service_cost}</span>
            </div>
            <div className="quote-row">
              <span>Platform Fee (10%):</span>
              <span>₹{quote.service_fee}</span>
            </div>
            <div className="quote-row total">
              <span>Total Amount:</span>
              <span>₹{quote.total_amount}</span>
            </div>
            <button
              onClick={() => window.location.href = `/booking/create/${worker.user_id}`}
              className="btn-success"
            >
              Book Now
            </button>
          </div>
        )}
      </div>
    </div>
  );
}
```

### 4. Booking Creation Component

Create `src/pages/CreateBooking.jsx`:

```javascript
import React, { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import DatePicker from 'react-datepicker';
import { workerService } from '../services/workerService';
import { useGeolocation } from '../hooks/useGeolocation';
import { toast } from 'react-toastify';
import 'react-datepicker/dist/react-datepicker.css';

export default function CreateBooking() {
  const { workerId } = useParams();
  const navigate = useNavigate();
  const { location, getLocation } = useGeolocation();
  const user = JSON.parse(localStorage.getItem('user'));

  const [formData, setFormData] = useState({
    full_name: user?.full_name || '',
    phone: user?.phone || '',
    service_address: '',
    preferred_date: new Date(Date.now() + 86400000), // Tomorrow
    preferred_time: '14:00',
    duration_hours: 2,
    issue_description: ''
  });

  const [loading, setLoading] = useState(false);

  useEffect(() => {
    getLocation();
  }, []);

  const handleChange = (e) => {
    const { name, value } = e.target;
    setFormData((prev) => ({
      ...prev,
      [name]: value
    }));
  };

  const handleSubmit = async (e) => {
    e.preventDefault();

    if (!location) {
      toast.error('Location not available');
      return;
    }

    setLoading(true);
    try {
      const bookingData = {
        worker_id: parseInt(workerId),
        full_name: formData.full_name,
        phone: formData.phone,
        service_address: formData.service_address,
        customer_latitude: location.latitude,
        customer_longitude: location.longitude,
        issue_description: formData.issue_description,
        preferred_date: formData.preferred_date.toISOString().split('T')[0],
        preferred_time: formData.preferred_time,
        duration_hours: parseFloat(formData.duration_hours)
      };

      const response = await workerService.confirmBooking(bookingData);
      toast.success('Booking confirmed!');
      navigate(`/bookings/${response.data.data.id}`);
    } catch (error) {
      toast.error(error.response?.data?.message || 'Failed to create booking');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="create-booking-page">
      <h1>Book Service</h1>

      <form onSubmit={handleSubmit} className="booking-form">
        <div className="form-group">
          <label>Your Name</label>
          <input
            type="text"
            name="full_name"
            value={formData.full_name}
            onChange={handleChange}
            required
          />
        </div>

        <div className="form-group">
          <label>Your Phone</label>
          <input
            type="tel"
            name="phone"
            value={formData.phone}
            onChange={handleChange}
            required
          />
        </div>

        <div className="form-group">
          <label>Service Address</label>
          <textarea
            name="service_address"
            value={formData.service_address}
            onChange={handleChange}
            required
            rows="3"
          />
        </div>

        <div className="form-group">
          <label>Issue Description</label>
          <textarea
            name="issue_description"
            value={formData.issue_description}
            onChange={handleChange}
            required
            rows="4"
            placeholder="Describe the issue in detail"
          />
        </div>

        <div className="form-row">
          <div className="form-group">
            <label>Preferred Date</label>
            <DatePicker
              selected={formData.preferred_date}
              onChange={(date) =>
                setFormData((prev) => ({ ...prev, preferred_date: date }))
              }
              minDate={new Date()}
              dateFormat="yyyy-MM-dd"
            />
          </div>

          <div className="form-group">
            <label>Preferred Time</label>
            <input
              type="time"
              name="preferred_time"
              value={formData.preferred_time}
              onChange={handleChange}
              required
            />
          </div>
        </div>

        <div className="form-group">
          <label>Duration (hours)</label>
          <input
            type="number"
            name="duration_hours"
            min="0.5"
            step="0.5"
            value={formData.duration_hours}
            onChange={handleChange}
            required
          />
        </div>

        <button
          type="submit"
          disabled={loading}
          className="btn-success"
        >
          {loading ? 'Booking...' : 'Confirm Booking'}
        </button>
      </form>
    </div>
  );
}
```

---

## PAGES AND FLOWS

### Customer Flow

```
Login
  ↓
Find Worker (FindWorker.jsx)
  ↓
View Worker Profile (WorkerProfile.jsx)
  ↓
Create Booking (CreateBooking.jsx)
  ↓
View Booking Status (BookingDetails.jsx)
  ↓
Track Worker Location (RealTime)
  ↓
Rate Worker (After Completion)
```

### Worker Flow

```
Login/Setup Profile (WorkerSetup.jsx)
  ↓
Worker Dashboard (WorkerDashboard.jsx)
  ↓
View Pending Bookings
  ↓
Accept/Decline Booking
  ↓
Track Earnings (Charts)
  ↓
Manage Availability (On/Off)
  ↓
Update Location (Real-time)
```

---

## ERROR HANDLING

Create `src/hooks/useErrorHandler.js`:

```javascript
import { useCallback } from 'react';
import { toast } from 'react-toastify';

export const useErrorHandler = () => {
  const handleError = useCallback((error) => {
    const message = error.response?.data?.message || 'An error occurred';
    const statusCode = error.response?.status;

    switch (statusCode) {
      case 401:
        toast.error('Session expired. Please login again.');
        localStorage.removeItem('jwt_token');
        window.location.href = '/login';
        break;
      case 403:
        toast.error('You do not have permission to perform this action.');
        break;
      case 404:
        toast.error('Resource not found.');
        break;
      case 400:
        toast.error(message);
        break;
      default:
        toast.error(message || 'Something went wrong');
    }
  }, []);

  return { handleError };
};
```

---

## REAL-TIME FEATURES

### Notification Polling

Create `src/hooks/useNotificationPoll.js`:

```javascript
import { useState, useEffect } from 'react';
import { notificationService } from '../services/workerService';

export const useNotificationPoll = (pollInterval = 30000) => {
  const [unreadCount, setUnreadCount] = useState(0);

  useEffect(() => {
    const fetchUnreadCount = async () => {
      try {
        const response = await notificationService.getUnreadCount();
        setUnreadCount(response.data.data.unread_count);
      } catch (error) {
        // Silently fail
      }
    };

    fetchUnreadCount();
    const interval = setInterval(fetchUnreadCount, pollInterval);

    return () => clearInterval(interval);
  }, [pollInterval]);

  return { unreadCount };
};
```

### Worker Location Tracking

Create `src/hooks/useLocationTracking.js`:

```javascript
import { useEffect } from 'react';
import { workerDashboardService } from '../services/workerService';

export const useLocationTracking = (enabled = true, interval = 30000) => {
  useEffect(() => {
    if (!enabled) return;

    const updateLocation = () => {
      if (navigator.geolocation) {
        navigator.geolocation.getCurrentPosition((position) => {
          const { latitude, longitude } = position.coords;
          workerDashboardService.updateLocation(latitude, longitude).catch(() => {
            // Silently fail
          });
        });
      }
    };

    updateLocation();
    const intervalId = setInterval(updateLocation, interval);

    return () => clearInterval(intervalId);
  }, [enabled, interval]);
};
```

---

## TESTING

### Mock API Responses

Create `src/utils/mockData.js`:

```javascript
export const mockWorkers = [
  {
    worker: {
      id: 1,
      name: 'Raj Kumar',
      email: 'raj@example.com',
      phone: '+919876543210',
      profile_photo: '/avatars/raj.jpg',
      skills: ['Plumbing', 'Leakage Fixing']
    },
    distance_km: 2.5
  }
];

export const mockBooking = {
  id: 1,
  customer_id: 1,
  worker_id: 2,
  full_name: 'John Doe',
  phone: '+919999999999',
  service_address: '456 Park Ave',
  issue_description: 'Water leaking',
  preferred_date: '2024-12-25',
  preferred_time: '14:30',
  duration_hours: 2,
  service_rate: 50,
  service_fee: 10,
  total_amount: 110,
  status: 'pending'
};
```

### Jest Tests

```javascript
// src/__tests__/workerService.test.js
import { workerService } from '../services/workerService';
import API from '../api/axiosConfig';

jest.mock('../api/axiosConfig');

describe('workerService', () => {
  it('should search workers', async () => {
    API.get.mockResolvedValue({
      data: { data: { workers: [] } }
    });

    const result = await workerService.searchWorkers(26.9, 75.8);
    expect(API.get).toHaveBeenCalled();
  });
});
```

---

## DEPLOYMENT CHECKLIST

- [ ] Update `REACT_APP_API_BASE_URL` to production URL
- [ ] Update `REACT_APP_API_TIMEOUT` if needed
- [ ] Enable HTTPS only
- [ ] Test all endpoints with production backend
- [ ] Setup error logging (Sentry)
- [ ] Configure analytics
- [ ] Test on mobile browsers
- [ ] Optimize bundle size
- [ ] Verify geolocation permissions
- [ ] Test notification polling on mobile

---

## COMMON ISSUES AND SOLUTIONS

### Geolocation Not Working
- Ensure HTTPS or localhost
- Check user permissions
- Handle fallback locations

### CORS Errors
- Verify backend CORS settings
- Check `FRONTEND_URL` in backend `.env`
- Ensure correct headers

### JWT Token Expired
- Implement token refresh mechanism
- Clear localStorage on 401
- Redirect to login

### Real-Time Updates Lag
- Increase polling frequency with caution
- Consider WebSocket for production
- Implement exponential backoff

---

## BEST PRACTICES

1. **Always validate input** before sending to API
2. **Use error boundaries** for better error handling
3. **Implement optimistic updates** for better UX
4. **Cache responses** to reduce API calls
5. **Use React Context** for global state management
6. **Implement loading states** for all async operations
7. **Show user feedback** for all actions
8. **Handle network failures** gracefully
9. **Test on slow networks** (throttle in DevTools)
10. **Monitor API performance** in production

---

## RESOURCES

- Axios Documentation: https://axios-http.com/
- React Router: https://reactrouter.com/
- Geolocation API: https://developer.mozilla.org/en-US/docs/Web/API/Geolocation_API
- React Hooks: https://react.dev/reference/react/hooks

---

## SUPPORT

For API-related issues, refer to the [API_DOCUMENTATION.md](./API_DOCUMENTATION.md)  
For backend setup, refer to the [SETUP_CHECKLIST.md](./SETUP_CHECKLIST.md)

---

**Version:** 1.0.0  
**Last Updated:** June 18, 2024
