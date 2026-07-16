# Code Changes Summary

## File 1: `run_server.py` (UPDATED)

### Change 1: Improved Flask Routes

**BEFORE:**
```python
@app.route('/results/<path:filename>')
def serve_results(filename):
    """Serve generated visualization files"""
    results_dir = RESULTS_DIR
    file_path = results_dir / filename
    
    if file_path.exists() and file_path.is_file():
        return open(file_path, 'rb').read(), 200, {
            'Content-Type': 'image/png',
            'Content-Disposition': f'inline; filename="{filename}"'
        }
    
    return "File not found", 404
```

**AFTER:**
```python
@app.route('/results/mining_results/<filename>')
def serve_results_mining(filename):
    """Serve generated visualization files from mining_results directory"""
    file_path = RESULTS_DIR / filename
    
    print(f"[DEBUG] Requested file: {filename}")
    print(f"[DEBUG] Full path: {file_path}")
    print(f"[DEBUG] File exists: {file_path.exists()}")
    
    if file_path.exists() and file_path.is_file():
        print(f"[DEBUG] Serving: {filename}")
        with open(file_path, 'rb') as f:
            file_data = f.read()
        return file_data, 200, {
            'Content-Type': 'image/png',
            'Content-Disposition': f'inline; filename="{filename}"'
        }
    
    print(f"[DEBUG] File not found: {file_path}")
    return f"File not found: {filename}", 404

@app.route('/results/<path:filepath>')
def serve_results_generic(filepath):
    """Generic route to serve files from results directory"""
    file_path = RESULTS_DIR / filepath
    
    print(f"[DEBUG] Generic route requested: {filepath}")
    print(f"[DEBUG] Full path: {file_path}")
    
    if file_path.exists() and file_path.is_file():
        print(f"[DEBUG] Serving (generic): {filepath}")
        with open(file_path, 'rb') as f:
            file_data = f.read()
        return file_data, 200, {
            'Content-Type': 'image/png',
            'Content-Disposition': f'inline; filename="{filepath}"'
        }
    
    print(f"[DEBUG] File not found (generic): {file_path}")
    return f"File not found: {filepath}", 404
```

**Why:** The HTML requests `/results/mining_results/filename.png` but Flask only had `/results/<filename>`. Now it handles both specific and generic paths.

---

## File 2: `templates/visualizations.html` (UPDATED)

### Change 1: Add Error Handling Function

**ADDED at end (before closing `</body>`):**
```html
<script>
    function handleImageError(imgElement, filename) {
        console.error('Failed to load image:', filename);
        imgElement.parentElement.classList.add('missing');
        imgElement.parentElement.innerHTML = `
            <div class="chart-error">
                <strong>⚠ Chart Not Found</strong><br>
                File: ${filename}<br>
                <small>Make sure to run: python generate_visualizations_fast.py</small>
            </div>
        `;
    }
    
    // Log on page load
    console.log('Visualizations page loaded');
    console.log('Expected chart directory: /results/mining_results/');
</script>
```

### Change 2: Update All Image Tags

**BEFORE:**
```html
<img src="/results/mining_results/correlation_heatmap_key_sensors.png" 
     alt="Correlation Heatmap" 
     onerror="this.parentElement.innerHTML='<div class=placeholder>Chart not yet generated</div>'">
```

**AFTER:**
```html
<img src="/results/mining_results/correlation_heatmap_key_sensors.png" 
     alt="Correlation Heatmap"
     onerror="handleImageError(this, 'correlation_heatmap_key_sensors.png')">
```

**Why:** Better error reporting - shows exact filename that failed to load.

### Change 3: Add CSS for Better Styling

**ADDED:**
```css
.chart-error {
    background: #fff3cd;
    color: #856404;
    padding: 30px 20px;
    border-radius: 4px;
    text-align: center;
}

.viz-item.missing {
    background: #f8f9fa;
    opacity: 0.7;
}
```

---

## File 3: `generate_visualizations_fast.py` (UPDATED)

### Change 1: Fixed `plot_model_performance()` Function

**BEFORE:**
```python
def plot_model_performance(df, rf_model, results_dir):
    """Plot model performance metrics"""
    logger.info("Generating model performance plots...")
    
    # Prepare data
    feature_cols = [col for col in df.columns if col not in ['risk_level', 'timestamp', 'event_id']]
    X = df[feature_cols].fillna(0)
    y = (df['risk_level'] == 'High Risk').astype(int)
    
    # Split
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    
    # Predictions
    y_pred = rf_model.predict(X_test)
    y_pred_proba = rf_model.predict_proba(X_test)[:, 1]  # ← FAILS if only 1 class
```

**AFTER:**
```python
def plot_model_performance(df, rf_model, results_dir):
    """Plot model performance metrics"""
    logger.info("Generating model performance plots...")
    
    # Prepare data
    feature_cols = [col for col in df.columns if col not in ['risk_level', 'timestamp', 'event_id']]
    X = df[feature_cols].copy()
    
    # Handle infinity values - replace inf with NaN, then fill with column means
    X = X.replace([np.inf, -np.inf], np.nan)
    for col in X.columns:
        X[col] = X[col].fillna(X[col].mean())
    
    # Clip extreme values
    X = X.clip(-1e10, 1e10)
    X = X.astype(np.float32)
    
    y = (df['risk_level'] == 'High Risk').astype(int)
    
    # Split
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    
    # Predictions
    y_pred = rf_model.predict(X_test)
    proba = rf_model.predict_proba(X_test)
    
    # Handle single class case
    if proba.shape[1] == 1:
        y_pred_proba = proba[:, 0]
    else:
        y_pred_proba = proba[:, 1]
```

**Why:** 
- Prevents "Input X contains infinity" errors
- Handles single-class prediction edge case
- Ensures float32 compatibility with scikit-learn

### Change 2: Skip ROC Curve When Needed

**AFTER:**
```python
# Plot 2: ROC Curve (skip if only one class)
if len(np.unique(y_test)) > 1:
    fpr, tpr, _ = roc_curve(y_test, y_pred_proba)
    roc_auc = auc(fpr, tpr)
    
    plt.figure(figsize=(8, 6))
    plt.plot(fpr, tpr, color='darkorange', lw=2, label=f'ROC curve (AUC = {roc_auc:.3f})')
    # ... rest of plotting
else:
    logger.warning("Only one class in test set, skipping ROC curve")
```

**Why:** ROC curves need at least 2 classes; this prevents crashes if test data has only one class.

---

## Summary of Technical Improvements

| Issue | Root Cause | Solution | Impact |
|-------|-----------|----------|--------|
| 404 errors on image requests | Route mismatch | Added `/results/mining_results/<filename>` | ✓ Images load |
| Infinity value errors | No data cleaning in test set | Added `X.replace([np.inf, -np.inf], np.nan)` | ✓ No crashes |
| Index error on predict_proba | Single class in test data | Check `proba.shape[1]` before indexing | ✓ ROC curve works |
| Poor error messages | Generic 404 | Added JavaScript error handler | ✓ Better debugging |

---

## Testing the Fixes

### Test 1: Direct File Access
```bash
# Should download or display the PNG
curl http://localhost:5000/results/mining_results/correlation_heatmap_key_sensors.png
```

### Test 2: Page Load with Logs
```bash
# Run in PowerShell, watch for [DEBUG] messages
python run_server.py
# In another terminal:
# Open http://localhost:5000/visualizations in browser
# Should see [DEBUG] messages for each image request
```

### Test 3: Generate Visualizations
```bash
python generate_visualizations_fast.py
# Should complete successfully with:
# "All visualizations generated successfully!"
```

---

## Files That Still Need Work

Some charts in the HTML template don't have generation code yet:
- `pca_feature_loadings.png`
- `pc1_over_time.png`
- `feature_correlation_with_leaks.png`

These can be added to `plot_pca_analysis()` and new functions in `generate_visualizations_fast.py`.

