# Nuclear Leak Detection System - Login & Authentication Guide

## ✅ Login System Successfully Implemented!

Your Nuclear Power Plant Leak Detection System now has a **complete authentication system** with secure login.

---

## 🔐 Login Page Features

### Access the Login Page
```
URL: http://localhost:5000
```

The system will automatically redirect you to the login page if you're not authenticated.

### Demo Credentials

Three demo user accounts are available:

| Email | Password | Role |
|-------|----------|------|
| `admin@nuclear.com` | `secure123` | Administrator |
| `operator@nuclear.com` | `operator123` | Plant Operator |
| `engineer@nuclear.com` | `engineer123` | Maintenance Engineer |

### Login UI Features

✅ **Modern, Clean Design**
- Nuclear plant-themed (blue/gray colors)
- Professional appearance
- Smooth animations
- Responsive layout (works on mobile & desktop)

✅ **User Experience**
- Email icon indicator
- Password icon indicator
- Real-time error messages
- Loading spinner during authentication
- Demo credentials display
- Input validation
- Error feedback (auto-hides after 5 seconds)

✅ **Security Features**
- HTTPS-ready design
- Session-based authentication
- Password hashing (werkzeug.security)
- Login required decorators on all routes
- Automatic session cleanup on logout

---

## 📊 Dashboard (After Login)

After successful login, users are redirected to the dashboard which displays:

### Top Navigation Bar
- **Project Title**: Nuclear Leak Detection System
- **User Email**: Shows logged-in user (e.g., "Logged in as: admin@nuclear.com")
- **Logout Button**: Red button to securely logout

### Dashboard Features (All Login-Protected)
- 🚨 Emergency Alerts (Real-time severity monitoring)
- 📊 Live Sensor Monitoring (5 sensors)
- 📈 Analytics Charts (4 interactive visualizations)
- 🤖 Leak Detection ML Models
- 🎯 Manual Prediction Tool

---

## 🔧 Authentication Architecture

### User Database
Located in `app.py` - Demo users with hashed passwords:

```python
USERS_DATABASE = {
    'admin@nuclear.com': {
        'password_hash': generate_password_hash('secure123'),
        'full_name': 'Admin User',
        'role': 'Administrator'
    },
    # ... more users
}
```

**Note**: In production, replace with a proper database (SQLAlchemy, PostgreSQL, etc.)

### Session Management
- **Secret Key**: `nuclear-leak-detection-system-secret-key-2024`
- **Session Data**: Stores user_email, user_name, user_role
- **Duration**: Browser session (cleared on logout/browser close)

### Login Flow
1. User enters email and password
2. Credentials validated against hashed passwords
3. Session created if valid
4. User redirected to `/dashboard`
5. All API endpoints require login

### Logout Flow
1. User clicks "Logout" button
2. Session cleared
3. User redirected to login page
4. All previous session data deleted

---

## 🛡️ Protected Routes

### Login/Authentication Routes
```
GET  /              → Redirects to login or dashboard
GET  /login         → Login page
POST /login         → Handle login (accepts JSON or form data)
GET  /logout        → Logout user
GET  /dashboard     → Protected dashboard page
GET  /api/user-info → Get current user info
```

### Protected API Endpoints (Require Login)
```
POST /api/predict                    → Leak prediction
POST /api/predict/single             → Single prediction
GET  /api/health                     → Health check
GET  /api/alerts                     → Get current alerts
GET  /api/charts/sensor-trends       → Sensor trends chart
GET  /api/charts/correlation-matrix  → Correlation heatmap
GET  /api/charts/risk-distribution   → Risk pie chart
GET  /api/charts/leak-prediction     → Leak prediction chart
```

All endpoints return 302 redirect to login if user is not authenticated.

---

## 📁 File Structure

```
NUCLEAR LEAK DETECTOR/
├── app.py                          (Flask backend with auth)
├── requirements.txt
├── templates/
│   ├── login.html                 (✨ NEW: Login page)
│   └── index.html                 (Updated: Dashboard with logout)
├── src/
│   ├── models/
│   ├── preprocessing/
│   └── visualization/
└── data/
```

---

## 🔄 Authentication Flow Diagram

```
┌─────────────────┐
│  Visit URL      │
│  localhost:5000 │
└────────┬────────┘
         │
         ▼
┌──────────────────────┐
│ Check Session        │
│ (user_email exists?) │
└────────┬─────────────┘
         │
    ┌────┴────┐
    │          │
    ▼          ▼
   YES        NO
    │          │
    │          ▼
    │    ┌──────────────┐
    │    │ Login Page   │
    │    │ (login.html) │
    │    └──────┬───────┘
    │           │
    │           ▼
    │    ┌──────────────────┐
    │    │ Verify Email &   │
    │    │ Password         │
    │    └──────┬───────────┘
    │           │
    │      ┌────┴────┐
    │      │          │
    │      ▼          ▼
    │    VALID     INVALID
    │      │          │
    │      ▼          ▼
    │   CREATE    SHOW ERROR
    │  SESSION    REDIRECT
    │      │      TO LOGIN
    │      └────┬─────┘
    │           │
    ▼           ▼
┌──────────────────────┐
│ Dashboard (Logout)   │
│ (index.html)         │
└──────────────────────┘
```

---

## 🔐 Security Considerations

### Current Implementation
✅ Password hashing with werkzeug.security  
✅ Session-based authentication  
✅ Login required decorators on API  
✅ Automatic session cleanup  
✅ Input validation  

### Production Recommendations
🔄 Use HTTPS/SSL encryption  
🔄 Store passwords in a database (SQLAlchemy)  
🔄 Implement CSRF protection (Flask-WTF)  
🔄 Add rate limiting on login attempts  
🔄 Use environment variables for secrets  
🔄 Implement password reset functionality  
🔄 Add two-factor authentication (2FA)  
🔄 Use a proper session store (Redis)  

---

## 🧪 Testing Login

### Test Credentials
```
Email: admin@nuclear.com
Password: secure123
```

### Test Login/Logout Workflow

1. **Open Browser**
   - Go to `http://localhost:5000`

2. **Login Page Appears**
   - See login form with email and password fields
   - Demo credentials shown

3. **Enter Credentials**
   - Email: `admin@nuclear.com`
   - Password: `secure123`
   - Click "Sign In"

4. **Redirected to Dashboard**
   - See "Logged in as: admin@nuclear.com"
   - All dashboard features available
   - Logout button visible

5. **Click Logout**
   - User logged out
   - Redirected to login page
   - Session cleared

6. **Try to Access Dashboard Directly**
   - Visit `http://localhost:5000/dashboard` without logging in
   - Automatically redirected to login page

---

## 📝 Code Examples

### Verify Credentials
```python
def verify_user(email, password):
    """Verify user credentials"""
    user = USERS_DATABASE.get(email)
    if user and check_password_hash(user['password_hash'], password):
        return True
    return False
```

### Login Required Decorator
```python
@login_required
def get_alerts():
    # Only logged-in users can access
    return jsonify(alerts)
```

### Create Session
```python
session['user_email'] = email
session['user_name'] = user['full_name']
session['user_role'] = user['role']
```

---

## 🚀 Quick Start

1. **Start Flask Server**
   ```bash
   cd "NUCLEAR LEAK DETECTOR"
   .\.venv\Scripts\python.exe app.py
   ```

2. **Open Browser**
   ```
   http://localhost:5000
   ```

3. **Login with Demo Credentials**
   - Email: `admin@nuclear.com`
   - Password: `secure123`

4. **Access Dashboard**
   - View alerts, sensors, and charts
   - Click "Logout" to exit

---

## 📞 Support

### Common Issues

**Q: Login page shows error "Invalid email or password"**
- Verify email is exactly: `admin@nuclear.com`
- Verify password is exactly: `secure123`
- Check email format matches (case-insensitive)

**Q: Can't access dashboard after login**
- Check if browser has cookies enabled
- Clear browser cookies and try again
- Verify session secret key is set in app.py

**Q: Logout doesn't work**
- Check if JavaScript is enabled
- Verify /logout route is accessible
- Check browser console for errors

---

## ✨ Summary

Your Nuclear Leak Detection System now features:

✅ Professional login page with demo credentials  
✅ Secure password hashing  
✅ Session-based authentication  
✅ Protected dashboard and API endpoints  
✅ User logout functionality  
✅ Modern, responsive UI  
✅ Error handling and validation  
✅ Logging for security audits  

**Status: FULLY OPERATIONAL**

---

*Last Updated: January 28, 2026*  
*System: Nuclear Leak Detection - v2.0 (With Authentication)*
