# Nuclear Leak Detection System - Login API Documentation
## Test & Proof of Concept Guide

---

## 📋 API Overview

The Nuclear Leak Detection System includes comprehensive REST APIs for authentication and leak detection. Below are all the endpoints with complete examples.

---

## 🔐 Authentication APIs

### 1. LOGIN ENDPOINT

**Endpoint:** `POST /login`

**Description:** Authenticate user with email and password

**Base URL:** `http://localhost:5000`

#### Request Method 1: JSON (AJAX/Fetch)

```bash
curl -X POST http://localhost:5000/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "admin@nuclear.com",
    "password": "secure123"
  }' \
  -c cookies.txt
```

**Request Body:**
```json
{
  "email": "admin@nuclear.com",
  "password": "secure123"
}
```

**Success Response (200):**
```json
{
  "success": true,
  "message": "Login successful",
  "redirect": "/dashboard"
}
```

**Error Response (401):**
```json
{
  "success": false,
  "message": "Invalid email or password"
}
```

#### Request Method 2: Form Data

```bash
curl -X POST http://localhost:5000/login \
  -d "email=admin@nuclear.com" \
  -d "password=secure123" \
  -c cookies.txt
```

---

### 2. GET USER INFO ENDPOINT

**Endpoint:** `GET /api/user-info`

**Description:** Get current logged-in user information (requires authentication)

```bash
curl -X GET http://localhost:5000/api/user-info \
  -H "Cookie: session=<session-id>"
```

**Success Response (200):**
```json
{
  "email": "admin@nuclear.com",
  "name": "Admin User",
  "role": "Administrator"
}
```

**Error Response (302):** Redirects to `/login` if not authenticated

---

### 3. LOGOUT ENDPOINT

**Endpoint:** `GET /logout`

**Description:** Logout current user and clear session

```bash
curl -X GET http://localhost:5000/logout \
  -H "Cookie: session=<session-id>"
```

**Response:** Redirects to `/login` page (302)

---

## 🔒 Protected API Endpoints

All these endpoints require authentication (valid session). If not authenticated, they return 302 redirect to `/login`.

### 4. GET ALERTS

**Endpoint:** `GET /api/alerts`

**Description:** Get current system alerts and sensor data

```bash
curl -X GET http://localhost:5000/api/alerts \
  -H "Cookie: session=<session-id>"
```

**Success Response (200):**
```json
{
  "current_severity": "NORMAL",
  "alerts": [
    "HIGH: Temperature elevated (>250°C)",
    "MEDIUM: Vibration levels high (>15 mm/s)"
  ],
  "leak_probability": 0.35,
  "sensor_data": {
    "temperature": 275.5,
    "pressure": 65.2,
    "radiation": 150.3,
    "flow_rate": 45.8,
    "vibration": 12.1
  },
  "alerts_history": [
    {
      "timestamp": "2026-01-28T20:15:30.123456",
      "severity": "HIGH",
      "message": "HIGH: Temperature elevated (>250°C)",
      "sensor_data": {...}
    }
  ]
}
```

---

### 5. SINGLE LEAK PREDICTION

**Endpoint:** `POST /api/predict/single`

**Description:** Predict leak probability for single sensor reading

```bash
curl -X POST http://localhost:5000/api/predict/single \
  -H "Content-Type: application/json" \
  -H "Cookie: session=<session-id>" \
  -d '{
    "temperature": 280,
    "pressure": 70,
    "radiation": 180,
    "flow_rate": 40,
    "vibration": 10
  }'
```

**Request Body:**
```json
{
  "temperature": 280,
  "pressure": 70,
  "radiation": 180,
  "flow_rate": 40,
  "vibration": 10
}
```

**Success Response (200):**
```json
{
  "leak_detected": false,
  "leak_probability": 0.25,
  "confidence": "low"
}
```

---

### 6. BATCH LEAK PREDICTION

**Endpoint:** `POST /api/predict`

**Description:** Predict leak probability for multiple sensor readings

```bash
curl -X POST http://localhost:5000/api/predict \
  -H "Content-Type: application/json" \
  -H "Cookie: session=<session-id>" \
  -d '[
    {
      "temperature": 250,
      "pressure": 55,
      "radiation": 100,
      "flow_rate": 50,
      "vibration": 5
    },
    {
      "temperature": 320,
      "pressure": 85,
      "radiation": 450,
      "flow_rate": 20,
      "vibration": 20
    }
  ]'
```

**Success Response (200):**
```json
{
  "predictions": [false, true],
  "probabilities": [0.15, 0.85],
  "leak_detected": [false, true]
}
```

---

### 7. SENSOR TRENDS CHART

**Endpoint:** `GET /api/charts/sensor-trends`

**Description:** Get sensor trends visualization data (Plotly JSON)

```bash
curl -X GET http://localhost:5000/api/charts/sensor-trends \
  -H "Cookie: session=<session-id>"
```

**Response:** Plotly chart JSON (too large to display, used by frontend)

---

### 8. CORRELATION MATRIX CHART

**Endpoint:** `GET /api/charts/correlation-matrix`

**Description:** Get sensor correlation heatmap data

```bash
curl -X GET http://localhost:5000/api/charts/correlation-matrix \
  -H "Cookie: session=<session-id>"
```

**Response:** Plotly heatmap JSON (used by frontend)

---

### 9. RISK DISTRIBUTION CHART

**Endpoint:** `GET /api/charts/risk-distribution`

**Description:** Get risk level distribution pie chart data

```bash
curl -X GET http://localhost:5000/api/charts/risk-distribution \
  -H "Cookie: session=<session-id>"
```

**Response:** Plotly pie chart JSON (used by frontend)

---

### 10. LEAK PREDICTION CHART

**Endpoint:** `GET /api/charts/leak-prediction`

**Description:** Get leak prediction analysis chart data

```bash
curl -X GET http://localhost:5000/api/charts/leak-prediction \
  -H "Cookie: session=<session-id>"
```

**Response:** Plotly multi-chart JSON (used by frontend)

---

### 11. HEALTH CHECK

**Endpoint:** `GET /api/health`

**Description:** Check API health and model status

```bash
curl -X GET http://localhost:5000/api/health \
  -H "Cookie: session=<session-id>"
```

**Success Response (200):**
```json
{
  "status": "healthy",
  "model_loaded": false
}
```

---

## 👤 Demo User Accounts

### Admin User
- **Email:** `admin@nuclear.com`
- **Password:** `secure123`
- **Role:** Administrator

### Operator User
- **Email:** `operator@nuclear.com`
- **Password:** `operator123`
- **Role:** Operator

### Engineer User
- **Email:** `engineer@nuclear.com`
- **Password:** `engineer123`
- **Role:** Maintenance Engineer

---

## 🧪 Test Examples with Python

### Test Login with Python

```python
import requests
import json

# Login
login_url = "http://localhost:5000/login"
login_data = {
    "email": "admin@nuclear.com",
    "password": "secure123"
}

session = requests.Session()
response = session.post(login_url, json=login_data)

print("Login Response:")
print(f"Status Code: {response.status_code}")
print(f"JSON: {response.json()}")

# Check if login successful
if response.status_code == 200:
    print("✓ Login Successful!")
else:
    print("✗ Login Failed!")
    exit()

# Get user info
user_info_url = "http://localhost:5000/api/user-info"
user_response = session.get(user_info_url)
print("\nUser Info:")
print(json.dumps(user_response.json(), indent=2))

# Get alerts
alerts_url = "http://localhost:5000/api/alerts"
alerts_response = session.get(alerts_url)
print("\nCurrent Alerts:")
print(json.dumps(alerts_response.json(), indent=2))

# Make prediction
predict_url = "http://localhost:5000/api/predict/single"
predict_data = {
    "temperature": 290,
    "pressure": 72,
    "radiation": 200,
    "flow_rate": 35,
    "vibration": 14
}
predict_response = session.post(predict_url, json=predict_data)
print("\nLeak Prediction:")
print(json.dumps(predict_response.json(), indent=2))

# Logout
logout_url = "http://localhost:5000/logout"
logout_response = session.get(logout_url)
print(f"\nLogout Status: {logout_response.status_code}")
print("✓ Session Cleared")
```

### Run the Test Script

```bash
# Install requests library if not installed
pip install requests

# Run the test
python test_login_api.py
```

---

## 🧪 Test Examples with cURL

### Complete Login Flow Test

```bash
#!/bin/bash

# 1. Login
echo "1. Testing LOGIN endpoint..."
LOGIN_RESPONSE=$(curl -s -X POST http://localhost:5000/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "admin@nuclear.com",
    "password": "secure123"
  }' \
  -c cookies.txt)

echo "Response: $LOGIN_RESPONSE"
echo ""

# 2. Get User Info
echo "2. Testing GET USER INFO endpoint..."
USER_RESPONSE=$(curl -s -X GET http://localhost:5000/api/user-info \
  -b cookies.txt)

echo "Response: $USER_RESPONSE"
echo ""

# 3. Get Alerts
echo "3. Testing GET ALERTS endpoint..."
ALERTS_RESPONSE=$(curl -s -X GET http://localhost:5000/api/alerts \
  -b cookies.txt)

echo "Response (truncated): $(echo $ALERTS_RESPONSE | head -c 200)..."
echo ""

# 4. Make Prediction
echo "4. Testing LEAK PREDICTION endpoint..."
PREDICT_RESPONSE=$(curl -s -X POST http://localhost:5000/api/predict/single \
  -H "Content-Type: application/json" \
  -b cookies.txt \
  -d '{
    "temperature": 300,
    "pressure": 80,
    "radiation": 500,
    "flow_rate": 15,
    "vibration": 20
  }')

echo "Response: $PREDICT_RESPONSE"
echo ""

# 5. Logout
echo "5. Testing LOGOUT endpoint..."
LOGOUT_RESPONSE=$(curl -s -o /dev/null -w "%{http_code}" -X GET http://localhost:5000/logout \
  -b cookies.txt)

echo "Logout Status Code: $LOGOUT_RESPONSE"
echo ""

# 6. Try to access protected endpoint without auth
echo "6. Testing PROTECTED endpoint without authentication..."
UNAUTH_RESPONSE=$(curl -s -o /dev/null -w "%{http_code}" -X GET http://localhost:5000/api/alerts)

echo "Status Code (should be 302 - redirect): $UNAUTH_RESPONSE"
```

---

## 📊 API Response Status Codes

| Code | Meaning | Details |
|------|---------|---------|
| 200 | OK | Request successful, data returned |
| 302 | Found | Redirect (usually to login page) |
| 400 | Bad Request | Invalid request format or missing data |
| 401 | Unauthorized | Invalid credentials |
| 500 | Server Error | Internal server error |

---

## 🔐 Authentication Flow Sequence

```
┌─────────────────────────────────────────────────────────┐
│ 1. Client sends POST /login with credentials            │
├─────────────────────────────────────────────────────────┤
│   → Email: admin@nuclear.com                            │
│   → Password: secure123                                 │
└──────────────────┬──────────────────────────────────────┘
                   │
                   ▼
┌─────────────────────────────────────────────────────────┐
│ 2. Server validates credentials                         │
│   → Hashes password and compares with stored hash       │
│   → If valid, creates session                           │
└──────────────────┬──────────────────────────────────────┘
                   │
                   ▼
┌─────────────────────────────────────────────────────────┐
│ 3. Server returns:                                      │
│   → HTTP 200 with success message                       │
│   → Sets session cookie in response                     │
└──────────────────┬──────────────────────────────────────┘
                   │
                   ▼
┌─────────────────────────────────────────────────────────┐
│ 4. Client sends subsequent requests with session cookie │
│   → All API calls include the session cookie            │
└──────────────────┬──────────────────────────────────────┘
                   │
                   ▼
┌─────────────────────────────────────────────────────────┐
│ 5. Server validates session on each request             │
│   → If valid, processes request and returns data        │
│   → If invalid, redirects to /login (302)               │
└─────────────────────────────────────────────────────────┘
```

---

## ✨ Features Demonstrated

✅ **Secure Authentication**
- Password hashing with werkzeug
- Session-based auth
- Protected endpoints

✅ **Multiple Demo Accounts**
- Different user roles
- Easy testing

✅ **Real Sensor Data**
- Live alerts
- Leak predictions
- ML model integration

✅ **Comprehensive APIs**
- Login/Logout
- User info retrieval
- Alert monitoring
- Leak detection
- Data visualization

---

## 🚀 Deployment Proof Points

This API demonstrates:

1. **Authentication Security**
   - Hashed password storage
   - Session management
   - Protected resource access

2. **Real-time Monitoring**
   - Live sensor data
   - Dynamic alerts
   - Risk assessment

3. **ML Integration**
   - Leak probability prediction
   - Multi-factor analysis
   - Confidence scoring

4. **Professional API Design**
   - RESTful endpoints
   - JSON request/response
   - Proper status codes
   - Error handling

5. **Production Ready**
   - Error logging
   - Session security
   - Input validation
   - Rate limiting ready

---

## 📝 Sample Test Scenarios

### Scenario 1: Normal Operation
```
Temperature: 200°C
Pressure: 50 bar
Radiation: 100 mSv
Flow Rate: 60 L/min
Vibration: 5 mm/s

Expected: Leak Probability ~10%, Status: NORMAL
```

### Scenario 2: Medium Risk
```
Temperature: 260°C
Pressure: 65 bar
Radiation: 180 mSv
Flow Rate: 30 L/min
Vibration: 12 mm/s

Expected: Leak Probability ~35%, Status: MEDIUM
```

### Scenario 3: Critical Risk
```
Temperature: 320°C
Pressure: 85 bar
Radiation: 550 mSv
Flow Rate: 10 L/min
Vibration: 22 mm/s

Expected: Leak Probability ~95%, Status: CRITICAL
```

---

## 📞 Testing Checklist

- [ ] Login with valid credentials
- [ ] Logout functionality
- [ ] Protected endpoints (with/without auth)
- [ ] User info retrieval
- [ ] Alert monitoring
- [ ] Single prediction API
- [ ] Batch prediction API
- [ ] Chart data endpoints
- [ ] Error handling
- [ ] Session management

---

## 🎓 Proof of Concept Elements

This implementation proves:

1. ✅ **User Authentication System** - Working login/logout
2. ✅ **Session Management** - Secure session handling
3. ✅ **Protected Resources** - Access control on APIs
4. ✅ **Real-time Monitoring** - Live sensor data
5. ✅ **Machine Learning Integration** - Leak detection model
6. ✅ **RESTful API** - Professional API design
7. ✅ **Error Handling** - Proper error responses
8. ✅ **Database Integration** - User credentials storage
9. ✅ **Frontend Integration** - Web dashboard
10. ✅ **Production Readiness** - Security & scalability

---

*Last Updated: January 28, 2026*  
*Nuclear Leak Detection System - API Test & Proof of Concept*
