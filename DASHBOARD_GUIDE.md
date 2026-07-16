# Nuclear Leak Detection Dashboard - Complete Guide

## 🚨 Emergency Alerts & Dashboard Overview

Your web-based Nuclear Leak Detection Dashboard is now **RUNNING** and accessible at:
```
http://localhost:5000
```

---

## 📊 Dashboard Features

### 1. **Emergency Alerts Section** (Top Priority)
- **Real-time Severity Display**: Shows system status with color-coded severity levels
  - 🟢 **NORMAL** (Green) - All systems operating normally
  - 🔵 **LOW** (Blue) - Minor anomalies detected
  - 🟡 **MEDIUM** (Yellow) - Elevated readings, requires monitoring
  - 🟠 **HIGH** (Orange) - Critical parameters approaching limits
  - 🔴 **CRITICAL** (Red) - Immediate action required!

- **Alert Notifications**: 
  - Displays real-time alerts with severity indicators
  - Shows timestamp for each alert
  - Auto-refreshes every 3 seconds
  - Alerts are color-coded and animated for critical conditions
  - Maximum 50 most recent alerts stored

- **Alert Categories**:
  - Temperature alerts (thresholds: >250°C = HIGH, >300°C = CRITICAL)
  - Pressure alerts (thresholds: >60 bar = HIGH, >80 bar = CRITICAL)
  - Radiation alerts (thresholds: >200 mSv = HIGH, >500 mSv = CRITICAL)
  - Flow rate anomalies (<10 L/min)
  - Vibration alerts (>15 mm/s)

---

### 2. **Key Sensor Metrics Cards** (Live Data)
Real-time display of critical sensor readings:

| Sensor | Current Value | Status Indicator |
|--------|---------------|------------------|
| Temperature | °C | ✓ Normal / 🟠 High / 🔴 Critical |
| Pressure | bar | ✓ Normal / 🟠 High / 🔴 Critical |
| Radiation | mSv | ✓ Normal / 🟠 High / 🔴 Critical |
| Flow Rate | L/min | ✓ Normal / 🟡 Low |
| Vibration | mm/s | ✓ Normal / 🟡 High |
| Leak Detection | % | ✓ Low Risk / ⚠️ High Risk / 🚨 Critical |

---

### 3. **Analytics Dashboard Charts**

#### 📈 **Sensor Trends Over Time**
- Displays multi-sensor time series data
- Shows real-time leak probability overlay
- Helps identify patterns and anomalies
- Updates every 30 seconds

#### 🔗 **Sensor Correlation Matrix**
- Heatmap showing relationships between sensors
- Color scale: -1 (negative correlation) to +1 (positive correlation)
- Helps identify which sensors respond together
- Useful for understanding system interdependencies

#### 📊 **Risk Level Distribution** 
- Pie chart showing breakdown of risk categories
- Color-coded segments (Normal, Low, Medium, High, Critical)
- Shows percentage and count for each risk level
- At-a-glance system health overview

#### 🎯 **Leak Detection Analysis**
- Leak probability over time (line chart)
- Comparison of predicted vs actual leaks
- Machine learning model confidence visualization
- Historical accuracy tracking

---

## ⚙️ How Severity Levels Are Determined

The system uses **multi-factor analysis** to determine overall severity:

### Severity Assessment Algorithm:
```
NORMAL (Default)
  ↓
LOW (If any sensor slightly elevated)
  ↓
MEDIUM (Multiple sensors elevated OR flow anomalies)
  ↓
HIGH (Critical parameters approaching limits)
  ↓
CRITICAL (Any critical threshold exceeded OR leak detected)
```

### Critical Thresholds:
- **Temperature**: >250°C (HIGH), >300°C (CRITICAL)
- **Pressure**: >60 bar (HIGH), >80 bar (CRITICAL)
- **Radiation**: >200 mSv (HIGH), >500 mSv (CRITICAL)
- **Leak Probability**: >30% (HIGH RISK), >70% (CRITICAL)

---

## 🔧 Manual Prediction Tool

At the bottom of the dashboard, test custom sensor readings:
1. Enter values for all 5 sensors
2. Click "Predict Leak" button
3. System returns:
   - Leak detected (Yes/No)
   - Leak probability percentage
   - Confidence level (Low/Medium/High)

---

## 📱 Real-Time Update Schedule

- **Alerts & Sensor Values**: Updated every **3 seconds**
- **Analytics Charts**: Refreshed every **30 seconds**
- **Dashboard**: Continuously responsive with smooth animations

---

## 🚀 Running the Dashboard

### Start the Application:
```powershell
cd "c:\Users\BHAVANA PAWAR\OneDrive\Documents\NUCLEAR LEAK  DETECTOR"
.\.venv\Scripts\python.exe app.py
```

### Access the Dashboard:
```
Open browser and navigate to: http://localhost:5000
```

### Stop the Application:
```
Press Ctrl+C in the terminal
```

---

## 📂 Key Files

- **`app.py`**: Flask backend with API endpoints
- **`templates/index.html`**: Dashboard frontend (enhanced with severity alerts)
- **`src/models/`**: ML models for leak detection
- **`src/preprocessing/`**: Data cleaning and feature engineering
- **`src/visualization/`**: Visualization utilities

---

## 🔌 API Endpoints

### Get Current Alerts
```
GET /api/alerts
Returns: current_severity, alerts[], sensor_data, leak_probability
```

### Single Prediction
```
POST /api/predict/single
Body: {temperature, pressure, radiation, flow_rate, vibration}
Returns: leak_detected, leak_probability, confidence
```

### Sensor Trends Chart
```
GET /api/charts/sensor-trends
Returns: Plotly JSON for sensor time series visualization
```

### Risk Distribution
```
GET /api/charts/risk-distribution
Returns: Plotly JSON for pie chart
```

---

## ⚡ Features Summary

✅ **Real-time Emergency Alerts** - Color-coded by severity
✅ **Live Sensor Monitoring** - 5 critical sensors tracked
✅ **Leak Detection ML Model** - Probability-based predictions
✅ **Analytics Dashboard** - 4 interactive Plotly charts
✅ **Auto-refresh** - Updates every 3-30 seconds
✅ **Responsive Design** - Works on desktop, tablet, mobile
✅ **Manual Testing** - Test custom sensor values
✅ **Alert History** - Stores last 50 alerts
✅ **Severity Classification** - 5-level alert system (Normal → Critical)
✅ **Fallback Detector** - Rule-based if ML model unavailable

---

## 🎓 Next Steps

1. **Monitor Real-Time Data**: Watch the dashboard for live updates
2. **Understand Patterns**: Review correlation matrix for sensor relationships
3. **Test Predictions**: Use manual prediction tool to validate system
4. **Review Reports**: Check `results/mining_results/` for detailed analysis
5. **Integrate Alerts**: Connect alert system to notification services if needed

---

## ✨ System Status: OPERATIONAL

The Nuclear Leak Detection Dashboard is running successfully with:
- ✓ Real-time alert monitoring
- ✓ Live sensor data visualization
- ✓ ML-based leak prediction
- ✓ Comprehensive analytics
- ✓ Emergency severity classification

**Access Dashboard**: http://localhost:5000

---

*Last Updated: January 27, 2026*
*Dashboard Version: 2.0 (Enhanced with Severity Alerts)*
