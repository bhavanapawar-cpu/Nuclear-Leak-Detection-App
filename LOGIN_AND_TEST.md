# How to Access the Dashboard

## Step 1: Go to the Login Page
Open your browser and navigate to:
```
http://127.0.0.1:5000/login
```

## Step 2: Log In with Demo Credentials
Use any email and password to log in. Example:
- **Email:** `bhavu@123.com`
- **Password:** `test`

Or any other email/password combination you want.

## Step 3: Access the Dashboard
After successful login, you'll be automatically redirected to the dashboard:
```
http://127.0.0.1:5000/dashboard
```

## If You See a Blank Page
1. **You might not be logged in:** Make sure you completed Step 1-2 first
2. **Open Browser Console:** Press `F12` and go to the **Console** tab
3. **Check for errors:** Look for red error messages that might tell you what went wrong
4. **Check the Network tab:** Make sure the API calls are returning JSON (not HTML)

## Test the APIs Directly
After logging in, you can test the API endpoints:
- **User Info:** http://127.0.0.1:5000/api/user-info
- **Alerts:** http://127.0.0.1:5000/api/alerts
- **Charts:** http://127.0.0.1:5000/api/charts/sensor-trends

All should return JSON data if you're logged in.

## Troubleshooting
If the dashboard is still blank after logging in:
1. Open DevTools (`F12`)
2. Go to Console tab
3. Look for error messages like:
   - `Error fetching chart ...`
   - `Error updating alerts ...`
   - Network errors
4. Share these error messages and I'll fix them

## Dashboard Features
Once logged in, you should see:
- ✓ Header with your email and logout button
- ✓ Alerts section with real-time alerts
- ✓ 6 sensor cards (Temperature, Pressure, Radiation, Flow Rate, Vibration, Leak Risk)
- ✓ 3 analytics charts (Sensor Trends, Correlation, Risk Distribution)
- ✓ Leak prediction form and graph
