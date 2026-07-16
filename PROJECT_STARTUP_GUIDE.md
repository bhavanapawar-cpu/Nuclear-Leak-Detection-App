# Nuclear Leak Detector - Complete Startup Guide

This guide walks you through starting the entire project from scratch.

---

## 🚀 Quick Start (5 Minutes)

### Step 1: Open PowerShell & Navigate to Project
```powershell
cd "C:\Users\BHAVANA PAWAR\OneDrive\Documents\NUCLEAR LEAK  DETECTOR"
```

### Step 2: Activate Virtual Environment
```powershell
.\.venv\Scripts\Activate.ps1
```

You should see `(.venv)` in your terminal.

### Step 3: Install Dependencies (First Time Only)
```powershell
pip install -r requirements.txt
```

### Step 4: Start Everything
```powershell
python run_complete_pipeline.py
```

### Step 5: Start the Dashboard Server
```powershell
python run_server.py
```

### Step 6: Open Dashboard
- **Open your browser** and go to: `http://localhost:5000/visualizations`
- You'll see all 20 visualization charts

---

## 📊 Step-by-Step Detailed Instructions

### Phase 1: Setup (One-Time)

#### 1.1 Verify Python Installation
```powershell
python --version
```
Expected output: Python 3.8+

#### 1.2 Create Virtual Environment (if not done)
```powershell
python -m venv .venv
```

#### 1.3 Activate Virtual Environment
```powershell
.\.venv\Scripts\Activate.ps1
```

#### 1.4 Upgrade Pip
```powershell
python -m pip install --upgrade pip
```

#### 1.5 Install All Dependencies
```powershell
pip install -r requirements.txt
```

**Key packages installed:**
- pandas, numpy, scikit-learn (data processing & ML)
- matplotlib, seaborn, plotly (visualizations)
- flask (web server)
- scipy, xgboost, lightgbm (advanced analysis)

#### 1.6 Verify Installation
```powershell
python test_system.py
```

---

### Phase 2: Generate Data & Train Models

Run this command once to create everything:

```powershell
python run_complete_pipeline.py
```

**What this does:**
1. ✅ Generates 20,160 samples of synthetic nuclear sensor data
2. ✅ Preprocesses and cleans the data
3. ✅ Trains machine learning models
4. ✅ Generates all 20 visualizations
5. ✅ Creates results and reports

**Expected Time:** 5-15 minutes

**You'll see output like:**
```
============================================================
NUCLEAR LEAK DETECTION - COMPLETE PIPELINE
============================================================

[1/5] Generating synthetic data...
[2/5] Preprocessing data...
[3/5] Training models...
[4/5] Generating visualizations...
[5/5] Complete!

All pipeline steps completed successfully!
```

---

### Phase 3: Start the Web Dashboard

#### Option A: Quick Start (Simple)
```powershell
python run_server.py
```

#### Option B: Run in Background (Advanced)
```powershell
# Open new PowerShell window
.\.venv\Scripts\python.exe -m flask run
```

**Server will start at:**
```
WARNING in app.run(): This is a development server. 
Do not use it in a production deployment. 
Use a production WSGI server instead.
 * Running on http://127.0.0.1:5000 (Press CTRL+C to quit)
```

---

### Phase 4: Access the Dashboard

#### Open your browser and visit:
```
http://localhost:5000/visualizations
```

#### You'll see:
- ✅ Correlation heatmaps
- ✅ Risk level distributions
- ✅ PCA analysis (4 charts)
- ✅ Feature importance
- ✅ Model comparison (ROC curves)
- ✅ Classification accuracy
- ✅ Regression analysis
- ✅ 4 more advanced visualizations

---

## 🔄 Workflow: Complete End-to-End

### First Time Setup
```powershell
# 1. Navigate
cd "C:\Users\BHAVANA PAWAR\OneDrive\Documents\NUCLEAR LEAK  DETECTOR"

# 2. Activate environment
.\.venv\Scripts\Activate.ps1

# 3. Install (one-time)
pip install -r requirements.txt

# 4. Generate data & train
python run_complete_pipeline.py

# 5. Start server
python run_server.py

# 6. Open browser → http://localhost:5000/visualizations
```

### Subsequent Times (Just Run)
```powershell
# Everything is already set up, just activate & run:
.\.venv\Scripts\Activate.ps1
python run_server.py

# Then open: http://localhost:5000/visualizations
```

---

## 📁 Project Structure

```
NUCLEAR LEAK DETECTOR/
├── .venv/                          # Virtual environment
├── data/
│   ├── raw/                        # Raw sensor data
│   └── processed/                  # Cleaned/processed data
├── results/
│   └── mining_results/             # 20 visualization PNGs
├── src/
│   ├── models/                     # ML model files
│   ├── preprocessing/              # Data cleaning & processing
│   └── visualization/              # Chart generation
├── templates/
│   ├── visualizations.html         # Dashboard page
│   ├── login.html                  # Login page
│   └── index.html                  # Home page
├── static/
│   └── css/                        # Styling
├── requirements.txt                # Python dependencies
├── run_complete_pipeline.py        # Run everything at once
├── run_server.py                   # Start web server
├── generate_visualizations_fast.py # Generate charts
└── README.md                       # Full documentation
```

---

## 🛠 Individual Components (If Needed)

### Generate Data Only
```powershell
python generate_dataset.py
```

### Preprocess Data Only
```powershell
python preprocess_transform.py
```

### Train Models Only
```powershell
python train_models.py
```

### Generate Visualizations Only
```powershell
python generate_visualizations_fast.py
```

### Run Tests
```powershell
python test_system.py
```

---

## 🐛 Troubleshooting

### Problem: "Module not found"
```powershell
# Make sure you're in the virtual environment
.\.venv\Scripts\Activate.ps1

# Reinstall
pip install -r requirements.txt
```

### Problem: "Address already in use" (Port 5000)
```powershell
# Restart PowerShell and try again, or use different port:
python -m flask run --port 5001
# Then go to: http://localhost:5001/visualizations
```

### Problem: "Charts not showing"
```powershell
# Regenerate visualizations
python generate_visualizations_fast.py

# Then restart server
python run_server.py
```

### Problem: Permission Denied
```powershell
# Run PowerShell as Administrator
# Right-click PowerShell → Run as Administrator
```

---

## ✅ Verification Checklist

- [ ] Python 3.8+ installed
- [ ] Virtual environment activated (see `.venv` in terminal)
- [ ] Dependencies installed (pip list shows all packages)
- [ ] Data generated (check `data/processed/`)
- [ ] Visualizations created (check `results/mining_results/` - should have 20 PNG files)
- [ ] Server running (terminal shows Flask running message)
- [ ] Dashboard loads (browser shows charts at http://localhost:5000/visualizations)

---

## 📊 What You Get

After completing this guide, you'll have:

1. **Full Nuclear Leak Detection System**
   - 20,160 synthetic nuclear plant sensor readings
   - 8+ trained machine learning models
   - Real-time data analysis capabilities

2. **Interactive Dashboard**
   - 20 professional visualizations
   - Risk analysis charts
   - Model performance metrics
   - Feature importance analysis

3. **Complete Documentation**
   - Training logs
   - Model evaluation metrics
   - Data preprocessing reports
   - Visualization guides

---

## 🔗 Next Steps

After startup:
1. Explore the dashboard at `http://localhost:5000/visualizations`
2. Review the analysis results
3. Check the documentation in `results/` folder
4. Modify parameters in config.py if needed
5. Customize data generation in generate_dataset.py

---

## 💡 Tips

- **Keep the server running** in one PowerShell window
- **Open another PowerShell** for running commands
- **Bookmark** http://localhost:5000/visualizations for quick access
- **Check logs** in terminal for any errors or warnings
- **Regenerate visuals** anytime: `python generate_visualizations_fast.py`

---

## 🆘 Need Help?

1. Check terminal output for error messages
2. Review README.md for detailed documentation
3. Check HOW_TO_RUN.md for step-by-step instructions
4. Run test_system.py to verify everything works
5. Check results/ folder for generated outputs

---

**You're all set! 🎉 Start with the Quick Start section and enjoy your Nuclear Leak Detector dashboard!**
