# ALL TERMINAL COMMANDS - NUCLEAR LEAK DETECTOR

## 📌 COPY-PASTE READY COMMANDS

---

## 🚀 FASTEST START (4 Commands)

```powershell
cd "c:\Users\BHAVANA PAWAR\OneDrive\Documents\NUCLEAR LEAK  DETECTOR"
.\.venv\Scripts\python.exe generate_visualizations_fast.py
.\.venv\Scripts\python.exe app.py
```

Then open browser: **http://127.0.0.1:5000/visualizations**

---

## 1️⃣ SETUP & NAVIGATION

### Navigate to Project
```powershell
cd "c:\Users\BHAVANA PAWAR\OneDrive\Documents\NUCLEAR LEAK  DETECTOR"
```

### Activate Virtual Environment
```powershell
.\.venv\Scripts\Activate.ps1
```

### Check Current Directory
```powershell
Get-Location
```

---

## 2️⃣ START FLASK DASHBOARD SERVER

### Start Flask Server
```powershell
.\.venv\Scripts\python.exe app.py
```

**Expected Output:**
```
* Running on http://127.0.0.1:5000
* Running on http://192.168.0.101:5000
INFO:werkzeug:Press CTRL+C to quit
```

### Stop Flask Server
```powershell
Ctrl+C
```

### Restart Flask Server (Kill Old + Start New)
```powershell
Get-Process python -ErrorAction SilentlyContinue | Stop-Process -Force
Start-Sleep 2
.\.venv\Scripts\python.exe app.py
```

---

## 3️⃣ GENERATE VISUALIZATIONS

### Generate All 19 Charts
```powershell
.\.venv\Scripts\python.exe generate_visualizations_fast.py
```

### Clear All Old Charts (CAREFUL!)
```powershell
Remove-Item "results\mining_results\*.png" -Force
```

### Regenerate Charts (Clear + Generate)
```powershell
Remove-Item "results\mining_results\*.png" -Force
.\.venv\Scripts\python.exe generate_visualizations_fast.py
```

---

## 4️⃣ VERIFY VISUALIZATIONS

### Verify All Charts Are Accessible
```powershell
.\.venv\Scripts\python.exe verify_charts.py
```

### List All Generated PNG Files
```powershell
Get-ChildItem "results\mining_results" -Filter "*.png"
```

### Count Charts
```powershell
(Get-ChildItem "results\mining_results" -Filter "*.png" | Measure-Object).Count
```

### Total Size of All Charts
```powershell
(Get-ChildItem "results\mining_results" -Recurse | Measure-Object -Property Length -Sum).Sum / 1MB
```

---

## 5️⃣ ACCESS DASHBOARD & VISUALIZATIONS

### Open Dashboard Page
```
http://127.0.0.1:5000/dashboard
```

### Open Visualizations Page (ALL CHARTS)
```
http://127.0.0.1:5000/visualizations
```

### Open Login Page
```
http://127.0.0.1:5000/login
```

### Open Alerts API
```
http://127.0.0.1:5000/api/alerts
```

---

## 6️⃣ TEST ROUTES (PowerShell)

### Test Dashboard Route
```powershell
(Invoke-WebRequest -Uri "http://127.0.0.1:5000/dashboard" -UseBasicParsing).StatusCode
```

### Test Visualizations Route
```powershell
(Invoke-WebRequest -Uri "http://127.0.0.1:5000/visualizations" -UseBasicParsing).StatusCode
```

### Test Single Chart File
```powershell
$resp = Invoke-WebRequest -Uri "http://127.0.0.1:5000/results/mining_results/correlation_heatmap_key_sensors.png" -UseBasicParsing
Write-Host "Status: $($resp.StatusCode)"
Write-Host "Size: $($resp.Content.Length / 1024) KB"
```

### Test All Routes
```powershell
@("/dashboard", "/visualizations", "/login", "/api/alerts") | ForEach-Object {
    $status = (Invoke-WebRequest -Uri "http://127.0.0.1:5000$_" -UseBasicParsing).StatusCode
    Write-Host "$_ : $status"
}
```

---

## 7️⃣ PYTHON SCRIPTS

### Run Complete Pipeline
```powershell
.\.venv\Scripts\python.exe run_complete_pipeline.py
```

### Generate Visualizations
```powershell
.\.venv\Scripts\python.exe generate_visualizations_fast.py
```

### Quick Visualizations
```powershell
.\.venv\Scripts\python.exe quick_viz.py
```

### Verify Charts
```powershell
.\.venv\Scripts\python.exe verify_charts.py
```

### Test API
```powershell
.\.venv\Scripts\python.exe test_api.py
```

### Test System
```powershell
.\.venv\Scripts\python.exe test_system.py
```

### Debug Routes
```powershell
.\.venv\Scripts\python.exe debug_routes.py
```

---

## 8️⃣ TROUBLESHOOTING

### Check if Flask is Running
```powershell
Get-Process python | Where-Object {$_.Name -eq 'python'}
```

### Check if Port 5000 is Open
```powershell
Test-NetConnection 127.0.0.1 -Port 5000
```

### List All Flask Routes
```powershell
.\.venv\Scripts\python.exe -c "from app import app; [print(rule.rule) for rule in app.url_map.iter_rules()]"
```

### Kill All Python Processes
```powershell
Get-Process python -ErrorAction SilentlyContinue | Stop-Process -Force
```

### Force Restart Flask
```powershell
Get-Process python -ErrorAction SilentlyContinue | Stop-Process -Force -ErrorAction SilentlyContinue
Start-Sleep 3
.\.venv\Scripts\python.exe app.py
```

### View Flask Server Logs
```powershell
Get-Content flask_output.txt -Tail 30
```

### Search for Errors in Logs
```powershell
Select-String "ERROR\|WARNING\|404\|500" flask_output.txt
```

---

## 9️⃣ DATA & FILES

### View Processed Data
```powershell
Get-ChildItem "data\processed" -Filter "*.csv"
```

### View Generated Charts
```powershell
Get-ChildItem "results\mining_results" -Filter "*.png"
```

### View Project Structure
```powershell
Get-ChildItem -Recurse | Select-Object FullName
```

### Check Data File Size
```powershell
(Get-Item "data\processed\nuclear_sensors_processed.csv").Length / 1MB
```

---

## 🔟 ENVIRONMENT & DEPENDENCIES

### Check Python Version
```powershell
.\.venv\Scripts\python.exe --version
```

### List Installed Packages
```powershell
.\.venv\Scripts\pip.exe list
```

### Install Requirements
```powershell
.\.venv\Scripts\pip.exe install -r requirements.txt
```

### Upgrade Flask
```powershell
.\.venv\Scripts\pip.exe install --upgrade flask
```

### Upgrade Plotly
```powershell
.\.venv\Scripts\pip.exe install --upgrade plotly
```

---

## 1️⃣1️⃣ COMPLETE WORKFLOW (Step-by-Step)

### Step 1: Navigate to Project
```powershell
cd "c:\Users\BHAVANA PAWAR\OneDrive\Documents\NUCLEAR LEAK  DETECTOR"
```

### Step 2: Activate Environment (Optional)
```powershell
.\.venv\Scripts\Activate.ps1
```

### Step 3: Generate Charts
```powershell
.\.venv\Scripts\python.exe generate_visualizations_fast.py
```

### Step 4: Verify Charts
```powershell
.\.venv\Scripts\python.exe verify_charts.py
```

### Step 5: Start Flask Server
```powershell
.\.venv\Scripts\python.exe app.py
```

### Step 6: Open in Browser
```
http://127.0.0.1:5000/visualizations
```

### Step 7: View All 19 Charts
- Data Analysis: 6 charts
- PCA Analysis: 4 charts
- Feature Analysis: 2 charts
- Classification: 4 charts
- Regression: 1 chart
- Additional: 2 charts

---

## 1️⃣2️⃣ ONE-LINER COMMANDS

### Quick Start (All in One)
```powershell
cd "c:\Users\BHAVANA PAWAR\OneDrive\Documents\NUCLEAR LEAK  DETECTOR"; .\.venv\Scripts\python.exe generate_visualizations_fast.py; .\.venv\Scripts\python.exe app.py
```

### Test Everything
```powershell
.\.venv\Scripts\python.exe verify_charts.py; (Invoke-WebRequest -Uri "http://127.0.0.1:5000/visualizations" -UseBasicParsing).StatusCode
```

### Clean Restart
```powershell
Get-Process python -ErrorAction SilentlyContinue | Stop-Process -Force; Start-Sleep 2; .\.venv\Scripts\python.exe app.py
```

---

## 1️⃣3️⃣ REFERENCE TABLE

| Task | Command |
|------|---------|
| Navigate to Project | `cd "c:\Users\BHAVANA PAWAR\OneDrive\Documents\NUCLEAR LEAK  DETECTOR"` |
| Generate Charts | `.\.venv\Scripts\python.exe generate_visualizations_fast.py` |
| Verify Charts | `.\.venv\Scripts\python.exe verify_charts.py` |
| Start Dashboard | `.\.venv\Scripts\python.exe app.py` |
| Stop Server | `Ctrl+C` |
| Open Dashboard | `http://127.0.0.1:5000/dashboard` |
| Open Visualizations | `http://127.0.0.1:5000/visualizations` |
| Test Dashboard | `(Invoke-WebRequest -Uri "http://127.0.0.1:5000/dashboard" -UseBasicParsing).StatusCode` |
| Test Visualizations | `(Invoke-WebRequest -Uri "http://127.0.0.1:5000/visualizations" -UseBasicParsing).StatusCode` |
| List Charts | `Get-ChildItem "results\mining_results" -Filter "*.png"` |
| Restart Flask | `Get-Process python \| Stop-Process -Force; Start-Sleep 2; .\.venv\Scripts\python.exe app.py` |

---

## 📊 CHART TYPES (19 Total)

### Data Analysis & Exploration (6)
- correlation_heatmap_key_sensors.png
- risk_level_distribution.png
- sump_flow_by_risk.png
- radiation_over_time.png
- key_feature_distributions.png
- risk_level_over_time.png

### PCA Analysis (4)
- pca_risk_levels.png
- pca_explained_variance.png
- pca_feature_loadings.png
- pc1_over_time.png

### Feature Analysis (2)
- feature_importance_random_forest.png
- feature_correlation_with_leaks.png

### Classification (4)
- confusion_matrix_random_forest.png
- roc_curve_decision_tree.png
- roc_curve_random_forest.png
- classification_accuracy_comparison.png

### Regression (1)
- regression_r2_comparison.png

### Additional (2)
- radiation_levels_over_time.png
- sump_flow_by_risk_level.png

---

## 🔗 USEFUL URLS

| Page | URL |
|------|-----|
| Dashboard | http://127.0.0.1:5000/dashboard |
| Visualizations | http://127.0.0.1:5000/visualizations |
| Login | http://127.0.0.1:5000/login |
| Alerts API | http://127.0.0.1:5000/api/alerts |
| Health Check | http://127.0.0.1:5000/api/health |
| User Info | http://127.0.0.1:5000/api/user-info |

---

**Last Updated**: February 17, 2026  
**Project**: Nuclear Leak Detection System  
**Status**: ✅ Ready to Use
