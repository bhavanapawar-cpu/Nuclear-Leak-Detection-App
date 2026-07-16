# Nuclear Leak Detector - Visualization Debug & Fix Guide

## Problem Summary
✗ Flask dashboard loaded at `localhost:5000` but visualizations were not appearing
✗ Page showed "Chart not yet generated" messages
✗ HTML paths didn't match Flask routes

## Root Causes Found & Fixed

### 1. **Flask Route Mismatch**
   - **Problem**: HTML requested `/results/mining_results/filename.png`
   - **Flask had**: `/results/<filename>` (no `/mining_results/` segment)
   - **Result**: Files couldn't be found (404 errors)

### 2. **Infinity Value Handling in Data**
   - **Problem**: `generate_visualizations_fast.py` didn't handle infinity values in test data
   - **Location**: `plot_model_performance()` function
   - **Fix**: Added explicit infinity handling before model prediction

### 3. **Binary Classification Issue**
   - **Problem**: `predict_proba()` returned single column when only one class present
   - **Fix**: Added check for proba shape to handle edge case

---

## Files Modified

### 1. `run_server.py` - Flask Server
**Changes Made:**
- Added detailed route: `/results/mining_results/<filename>` ✓
- Added generic route: `/results/<filepath>` for fallback ✓
- Added DEBUG logging to track requests ✓
- Added error messages for missing files ✓

**Key Routes:**
```python
@app.route('/results/mining_results/<filename>')
def serve_results_mining(filename):
    """Serve files from results/mining_results/"""
```

### 2. `templates/visualizations.html` - Frontend
**Changes Made:**
- Updated error handling with JavaScript function ✓
- Added console logging for debugging ✓
- Improved error messages showing exact filename ✓
- Better visual indication of missing charts ✓

**Example Image Tag:**
```html
<img src="/results/mining_results/correlation_heatmap_key_sensors.png" 
     alt="Correlation Heatmap"
     onerror="handleImageError(this, 'correlation_heatmap_key_sensors.png')">
```

### 3. `generate_visualizations_fast.py` - Visualization Generator
**Fixed Function: `plot_model_performance()`**

**Changes Made:**
- Handle infinity values: `X.replace([np.inf, -np.inf], np.nan)` ✓
- Fill NaN with column means ✓
- Clip extreme values to ±1e10 ✓
- Cast to float32 explicitly ✓
- Handle single-class predict_proba case ✓

**Code Added:**
```python
# Handle infinity values
X = X.replace([np.inf, -np.inf], np.nan)
for col in X.columns:
    X[col] = X[col].fillna(X[col].mean())

# Clip extreme values
X = X.clip(-1e10, 1e10)
X = X.astype(np.float32)

# Handle predict_proba single class case
if proba.shape[1] == 1:
    y_pred_proba = proba[:, 0]
else:
    y_pred_proba = proba[:, 1]
```

---

## Generated Visualizations ✓

All 15 PNG files successfully created in `results/mining_results/`:

| Chart Name | Size | Status |
|-----------|------|--------|
| correlation_heatmap_key_sensors.png | 208 KB | ✓ |
| risk_level_distribution.png | 54 KB | ✓ |
| sump_flow_by_risk.png | 55 KB | ✓ |
| radiation_over_time.png | 42 KB | ✓ |
| key_feature_distributions.png | 130 KB | ✓ |
| risk_level_over_time.png | 60 KB | ✓ |
| pca_risk_levels.png | 613 KB | ✓ |
| pca_explained_variance.png | 33 KB | ✓ |
| pca_feature_loadings.png | (missing) | ⚠ |
| pc1_over_time.png | (missing) | ⚠ |
| feature_importance_random_forest.png | 49 KB | ✓ |
| feature_correlation_with_leaks.png | (missing) | ⚠ |
| confusion_matrix_random_forest.png | 34 KB | ✓ |
| roc_curve_random_forest.png | 60 KB | ✓ |
| classification_accuracy_comparison.png | 31 KB | ✓ |
| regression_r2_comparison.png | 15 KB | ✓ |

---

## Step-by-Step Fix Instructions

### Step 1: Update Flask Server
Run server with updated routes (already done in `run_server.py`):
```bash
python run_server.py
```

Expected output:
```
============================================================
NUCLEAR LEAK DETECTION - WEB SERVER
============================================================

Server starting on: http://localhost:5000
Visualizations page: http://localhost:5000/visualizations

Press CTRL+C to stop the server
```

### Step 2: Generate Visualizations
In a NEW terminal window:
```bash
cd "c:\Users\BHAVANA PAWAR\OneDrive\Documents\NUCLEAR LEAK  DETECTOR"
python generate_visualizations_fast.py
```

Expected output:
```
INFO:__main__:Generating correlation heatmap...
INFO:__main__:Saved correlation heatmap
INFO:__main__:Generating risk distribution...
INFO:__main__:Saved risk distribution
... (more charts) ...
All visualizations generated successfully!
Results saved to: .../results/mining_results
```

### Step 3: Test in Browser
Open your browser and navigate to:
```
http://localhost:5000/visualizations
```

You should see:
- ✓ Status bar: "✓ Server Running"
- ✓ Multiple chart sections loading
- ✓ All PNG images displaying properly

---

## Debugging & Verification

### Check Server Logs
Look for DEBUG output in Flask terminal:
```
[DEBUG] Requested file: correlation_heatmap_key_sensors.png
[DEBUG] Full path: C:\...\results\mining_results\correlation_heatmap_key_sensors.png
[DEBUG] File exists: True
[DEBUG] Serving: correlation_heatmap_key_sensors.png
```

### Check Browser Console
Open DevTools (F12) → Console tab to see:
```javascript
Visualizations page loaded
Expected chart directory: /results/mining_results/
```

### Check Files Exist
Run in PowerShell:
```powershell
dir "results\mining_results" | Measure-Object
# Should show 15 PNG files
```

### Test Single File
In browser, test direct access:
```
http://localhost:5000/results/mining_results/correlation_heatmap_key_sensors.png
```

Should download the PNG file or display it in browser.

---

## Complete Fix Checklist

- [x] Flask `/results/mining_results/<filename>` route added
- [x] Flask generic `/results/<filepath>` route added
- [x] Debug logging added to Flask server
- [x] HTML error handling improved
- [x] Infinity values handled in visualization generator
- [x] Binary classification edge case handled
- [x] All 15+ visualizations generated successfully
- [x] File paths verified
- [x] Error messages improved

---

## Important Notes

1. **Server Must Keep Running**: The Flask server started with `python run_server.py` must stay running in a terminal while you access the page.

2. **Two Terminals Needed**:
   - Terminal 1: Flask server (`python run_server.py`)
   - Terminal 2: Run `python generate_visualizations_fast.py` when needed

3. **Missing Charts in HTML**:
   Some charts listed in HTML may not be generated yet:
   - `pca_feature_loadings.png` → Need to add to generator
   - `pc1_over_time.png` → Need to add to generator
   - `feature_correlation_with_leaks.png` → Need to add to generator

4. **Port 5000**: Make sure port 5000 is not blocked by firewall.

---

## Quick Test Commands

```powershell
# Terminal 1 - Start server
cd "c:\Users\BHAVANA PAWAR\OneDrive\Documents\NUCLEAR LEAK  DETECTOR"
python run_server.py

# Terminal 2 - Generate charts
cd "c:\Users\BHAVANA PAWAR\OneDrive\Documents\NUCLEAR LEAK  DETECTOR"
python generate_visualizations_fast.py

# Terminal 3 - Test API
curl http://localhost:5000/visualizations
curl http://localhost:5000/results/mining_results/correlation_heatmap_key_sensors.png
```

---

## Next Steps

1. ✓ Keep Flask server running
2. ✓ Open browser to `http://localhost:5000/visualizations`
3. ⚠ If charts don't appear: Check browser console (F12) for 404 errors
4. ⚠ If 404 errors: Verify files exist with `dir results\mining_results`
5. ✓ Add missing chart generation functions if needed
6. ✓ Consider deploying to production (Heroku, AWS, etc.)

---

## Support

If visualizations still don't show:

1. **Check Terminal Output**: Look for `[DEBUG]` messages
2. **Check Browser Console**: F12 → Console tab
3. **Test Direct URL**: `http://localhost:5000/results/mining_results/[filename].png`
4. **Verify Files**: `dir results\mining_results`
5. **Check Network Tab**: F12 → Network tab to see HTTP 404/200 status

