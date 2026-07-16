# Nuclear Leak Detection Dashboard - User Guide

## Problem Analysis
The dashboard page was showing as blank because users were trying to access `/dashboard` directly without logging in first. When a user tries to access a protected page without authentication, Flask redirects to the login page.

## Solution: Complete the Login Flow

### Step 1: Go to Login Page
```
http://127.0.0.1:5000/login
```

### Step 2: Log In with Any Credentials
The dashboard uses **demo mode** - you can log in with ANY email and password combination:

**Example Credentials:**
- Email: `bhavu@demo.com`
- Password: `test`

Or try:
- Email: `faculty@university.edu`
- Password: `demo123`

Or any email/password you prefer!

### Step 3: You're Logged In!
After successful login, you'll automatically see the professional dashboard with:
- ✓ Header with your email and logout button
- ✓ Real-time alerts section with severity badges
- ✓ 6 sensor monitoring cards (Temperature, Pressure, Radiation, Flow Rate, Vibration, Leak Risk)
- ✓ 3 analytics charts (Sensor Trends, Correlation Matrix, Risk Distribution)
- ✓ Manual leak prediction form with real-time graph

## If Dashboard Still Shows Blank

### Check 1: Verify You're Logged In
- Look at the URL - should show `http://127.0.0.1:5000/dashboard`
- If you see `/login` in the URL, you're not logged in yet

### Check 2: Open Browser Console
1. Press `F12` to open Developer Tools
2. Click the **Console** tab
3. Look for error messages (they appear in red)

### Check 3: Review Error Messages
Common errors and solutions:

| Error | Solution |
|-------|----------|
| `Error fetching chart ...` | Reload the page (Ctrl+R) |
| `HTTP error status: 401` | Log in again, session might have expired |
| `Cannot read property of undefined` | Clear browser cache and reload |
| `CORS error` | Refresh the page |

### Check 4: Monitor Network Requests
1. Press `F12` → **Network** tab
2. Look for API requests: `/api/alerts`, `/api/charts/...`
3. Check if they return:
   - **Green status (200)** = Working
   - **Red status (401/404)** = Error

## How It Works

### 1. Session-Based Authentication
When you log in, Flask creates a session cookie that stores:
- Your email address
- Your username
- Your role

This cookie is automatically sent with all API requests.

### 2. Protected Routes
These routes require authentication:
- `/dashboard` - Main dashboard page
- `/api/user-info` - Get your user info
- `/api/alerts` - Get system alerts
- `/api/charts/*` - Get chart data
- `/api/predict/*` - Make predictions

If you're not logged in, you're redirected to `/login`.

### 3. Demo Mode
The login doesn't require specific credentials because this is configured for **faculty demonstrations**. In production, you would:
- Verify against a real user database
- Check hashed passwords
- Use more robust session management

## Test the System

### Test Login
```
curl -X POST http://127.0.0.1:5000/login \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com","password":"test"}' \
  -c cookies.txt
```

### Test API with Session
```
curl http://127.0.0.1:5000/api/alerts \
  -b cookies.txt
```

Or in PowerShell:
```powershell
$uri = "http://127.0.0.1:5000"
$session = New-Object Microsoft.PowerShell.Commands.WebRequestSession

# Login
$login = Invoke-WebRequest "$uri/login" -Method POST `
  -Headers @{'Content-Type'='application/json'} `
  -Body '{"email":"test@test.com","password":"test"}' `
  -WebSession $session -UseBasicParsing

# Test API
$alerts = Invoke-WebRequest "$uri/api/alerts" `
  -WebSession $session -UseBasicParsing
$alerts.Content | ConvertFrom-Json | Format-Table
```

## Features Explained

### 📊 Sensor Cards
- **Temperature**: Optimal range 0-200°C (warn: >250°C, danger: >300°C)
- **Pressure**: Optimal <60 bar (warn: 60-80, danger: >80)
- **Radiation**: Safe <200 mSv (warn: 200-500, danger: >500)
- **Flow Rate**: Normal >10 L/min (warn: <10)
- **Vibration**: Safe <15 Hz (warn: >15)
- **Leak Risk**: Calculated from all sensors

### 📈 Charts
1. **Sensor Trends**: Shows historical data patterns over time
2. **Correlation Matrix**: Shows how sensors relate to each other
3. **Risk Distribution**: Visualizes current risk distribution
4. **Prediction Graph**: Shows your manual prediction results

### 🚨 Alerts
The system shows real-time alerts with severity levels:
- 🔴 **CRITICAL**: Immediate action required
- 🟠 **HIGH**: Urgent attention needed
- 🟡 **MEDIUM**: Monitor closely
- 🔵 **LOW**: Minor issue
- 🟢 **NORMAL**: All systems operating safely

### 🔮 Leak Prediction
Use the form to predict leak probability based on sensor readings:
- Input 5 sensor values
- System calculates leak probability
- Shows confidence level
- Displays on real-time graph

## Troubleshooting

### Issue: "Loading Dashboard..." spinner won't disappear
**Solution:** 
1. Open console (F12)
2. Check for errors
3. Try refreshing (Ctrl+R)
4. Clear browser cache (Ctrl+Shift+Delete)

### Issue: All charts say "unavailable"
**Solution:**
- Check that you're logged in
- Verify session cookie exists (F12 → Application → Cookies)
- Restart browser and log in again

### Issue: Sensor values not updating
**Solution:**
- The dashboard updates alerts every 3 seconds
- Charts refresh every 30 seconds
- Check your internet connection
- Verify API endpoints are responding (F12 → Network)

### Issue: Can't log in
**Solution:**
- Make sure Flask server is running (should see it in task manager as python.exe)
- Check that port 5000 is not blocked by firewall
- Try a different email/password combination

## Support

If you encounter issues:
1. **Check the console (F12)** for specific error messages
2. **Share the error message** from the console
3. **Include the Network tab screenshot** showing API responses
4. **Describe what you were doing** when the error occurred

---

**System Status:** ✓ All components working
**Last Updated:** February 2026
**Environment:** Flask + Plotly + Professional HTML/CSS
