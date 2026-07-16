# Nuclear Leak Detector - Quick Command Reference

## One-Time Setup

### 1. Ensure Virtual Environment is Active
```powershell
cd "c:\Users\BHAVANA PAWAR\OneDrive\Documents\NUCLEAR LEAK  DETECTOR"
.\.venv\Scripts\Activate.ps1
```

### 2. Install/Update Required Packages (if needed)
```powershell
pip install flask flask-cors numpy scipy scikit-learn pandas matplotlib seaborn plotly
```

---

## Running the Application (Standard Workflow)

### Terminal 1 - Start Flask Web Server
```powershell
cd "c:\Users\BHAVANA PAWAR\OneDrive\Documents\NUCLEAR LEAK  DETECTOR"
python run_server.py
```

**Expected Output:**
```
============================================================
NUCLEAR LEAK DETECTION - WEB SERVER
============================================================

Server starting on: http://localhost:5000
Visualizations page: http://localhost:5000/visualizations

Press CTRL+C to stop the server
```

### Terminal 2 - Generate All Visualizations (One-Time or When Data Updates)
```powershell
cd "c:\Users\BHAVANA PAWAR\OneDrive\Documents\NUCLEAR LEAK  DETECTOR"
python generate_visualizations_fast.py
```

**Expected Output:**
```
============================================================
NUCLEAR LEAK DETECTION - FAST VISUALIZATION GENERATION
============================================================

INFO:__main__:Loaded data: (20160, 15)
INFO:__main__:Generating correlation heatmap...
INFO:__main__:Saved correlation heatmap
INFO:__main__:Generating risk distribution...
INFO:__main__:Saved risk distribution
... (more visualizations) ...
All visualizations generated successfully!
Results saved to: C:\...\results\mining_results
```

### Browser - View Visualizations
```
http://localhost:5000/visualizations
```

---

## Debugging Commands

### Check If Port 5000 is in Use
```powershell
netstat -ano | findstr :5000
```

### Kill Process on Port 5000 (if stuck)
```powershell
# Find Process ID
$proc = Get-Process | Where-Object { $_.Name -like "*python*" }

# Kill it
Stop-Process -Id $proc.Id -Force
```

### List All Generated Charts
```powershell
dir "results\mining_results" | ForEach-Object { $_.Name }
```

### Check File Sizes
```powershell
dir "results\mining_results" | Select-Object Name, Length | Format-Table
```

### Test Single Chart Load
```powershell
# Using Invoke-WebRequest (PowerShell's curl equivalent)
Invoke-WebRequest -Uri "http://localhost:5000/results/mining_results/correlation_heatmap_key_sensors.png" -OutFile test_image.png

# Or using curl if installed
curl.exe http://localhost:5000/results/mining_results/correlation_heatmap_key_sensors.png -o test_image.png
```

### View Flask Logs with More Detail
```powershell
# Add this to run_server.py before app.run():
# app.logger.setLevel(logging.DEBUG)
```

---

## Browser Developer Tools

### Open DevTools
Press: `F12`

### Check Network Tab for 404 Errors
1. Open DevTools (F12)
2. Go to "Network" tab
3. Refresh page (F5)
4. Look for red entries (404 errors)
5. Click on failed requests to see details

### Check Console for JavaScript Errors
1. Open DevTools (F12)
2. Go to "Console" tab
3. Should see: "Visualizations page loaded"
4. Should see: "Expected chart directory: /results/mining_results/"

---

## Common Issues & Fixes

### Issue: "Failed to load image" messages on page

**Fix:**
```powershell
# Terminal 1: Make sure server is still running
python run_server.py

# Terminal 2: Regenerate visualizations
python generate_visualizations_fast.py

# Browser: Refresh page (Ctrl+F5 for hard refresh)
```

### Issue: Port 5000 already in use

**Fix:**
```powershell
# Find and kill the process
netstat -ano | findstr :5000
taskkill /PID [PID_NUMBER] /F
```

### Issue: Charts generated but not showing

**Fix:**
```powershell
# Verify files exist
dir "results\mining_results"

# Test direct access
curl.exe http://localhost:5000/results/mining_results/correlation_heatmap_key_sensors.png
```

### Issue: "Input X contains infinity" error

**Fix (automatic in updated code):**
The latest `generate_visualizations_fast.py` handles this automatically with:
```python
X = X.replace([np.inf, -np.inf], np.nan)
for col in X.columns:
    X[col] = X[col].fillna(X[col].mean())
X = X.clip(-1e10, 1e10)
```

---

## Complete Workflow - All Steps

```powershell
# Step 1: Navigate to project
cd "c:\Users\BHAVANA PAWAR\OneDrive\Documents\NUCLEAR LEAK  DETECTOR"

# Step 2: Activate virtual environment
.\.venv\Scripts\Activate.ps1

# Step 3: Start Flask server (Terminal 1)
python run_server.py
# → Keep this running, don't close

# Step 4: In new terminal (Terminal 2), generate charts
cd "c:\Users\BHAVANA PAWAR\OneDrive\Documents\NUCLEAR LEAK  DETECTOR"
.\.venv\Scripts\Activate.ps1
python generate_visualizations_fast.py

# Step 5: Open browser
Start-Process "http://localhost:5000/visualizations"

# Step 6: If charts don't appear
#   - Press F12 in browser (DevTools)
#   - Check "Console" tab for errors
#   - Check "Network" tab for 404s
#   - Check Terminal 1 for [DEBUG] messages
```

---

## Files to Monitor

| File | Purpose | Commands |
|------|---------|----------|
| `run_server.py` | Flask web server | `python run_server.py` |
| `generate_visualizations_fast.py` | Chart generator | `python generate_visualizations_fast.py` |
| `templates/visualizations.html` | Web UI | View in browser at `/visualizations` |
| `results/mining_results/*.png` | Generated charts | `dir results\mining_results` |

---

## Environment Variables (Optional)

```powershell
# Set Flask debug mode (not recommended for production)
$env:FLASK_DEBUG = 1
$env:FLASK_APP = "run_server.py"

# Run with environment variable
$env:FLASK_ENV = "development"; python run_server.py
```

---

## Performance Optimization

### Speed up visualization generation (reduces quality slightly)
In `generate_visualizations_fast.py`, change DPI:
```python
plt.savefig(..., dpi=100, ...)  # Instead of dpi=150
```

### Reduce HTML load time
Remove unused chart `<div class="viz-item">` sections from `visualizations.html`

---

## Deployment Checklist

- [ ] All visualizations generated successfully
- [ ] Flask server starts without errors
- [ ] Charts load in browser at `http://localhost:5000/visualizations`
- [ ] No 404 errors in Network tab
- [ ] Update `config.py` for production settings
- [ ] Consider using Gunicorn instead of Flask dev server:
  ```powershell
  pip install gunicorn
  gunicorn -w 4 -b 0.0.0.0:5000 run_server:app
  ```

---

## Getting Help

### Check Server Logs
Look in Terminal 1 (where Flask is running) for errors:
```
[DEBUG] Requested file: correlation_heatmap_key_sensors.png
[DEBUG] Full path: C:\...\results\mining_results\correlation_heatmap_key_sensors.png
[DEBUG] File exists: True
[DEBUG] Serving: correlation_heatmap_key_sensors.png
```

### Common Log Messages

| Message | Meaning | Action |
|---------|---------|--------|
| `[DEBUG] File exists: True` | File found, serving | ✓ OK |
| `[DEBUG] File exists: False` | File missing | Run `generate_visualizations_fast.py` |
| `[DEBUG] File not found (generic)` | Route didn't match | Check Flask routes |
| `ERROR:__main__:Error generating...` | Visualization failed | Check Python error message |

---

## Quick Test

```powershell
# Test all three pieces work together

# 1. Server running?
Start-Process http://localhost:5000/

# 2. Charts exist?
(dir "results\mining_results" | Measure-Object).Count
# Should output: 15 (or more)

# 3. Can access one chart?
curl.exe http://localhost:5000/results/mining_results/correlation_heatmap_key_sensors.png -o test.png
# Should create test.png file

# 4. Page loads?
Start-Process http://localhost:5000/visualizations
# Should show charts in browser
```

---

## Useful PowerShell Aliases

Add to your PowerShell profile (`$profile`):
```powershell
# Quick project start
Set-Alias -Name nleak -Value "function { cd 'c:\Users\BHAVANA PAWAR\OneDrive\Documents\NUCLEAR LEAK  DETECTOR'; .\.venv\Scripts\Activate.ps1 }"

# Quick server start
Set-Alias -Name nlserver -Value "function { python run_server.py }"

# Quick viz generation
Set-Alias -Name nlviz -Value "function { python generate_visualizations_fast.py }"
```

Then you can just type:
```powershell
nleak          # Go to project + activate venv
nlserver       # Start server
nlviz          # Generate visualizations
```

