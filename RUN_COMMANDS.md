# Commands to Run - Step by Step Guide

## Prerequisites
**IMPORTANT**: Python must be installed first. See `SETUP_PYTHON.md` for installation instructions.

## Step-by-Step Execution

### Step 0: Install Python (If Not Already Installed)
1. Download Python from https://www.python.org/downloads/
2. Install with "Add to PATH" checked
3. Restart your terminal

### Step 1: Install Dependencies
```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

**Expected output**: All packages install successfully

---

### Step 2: Choose Data Source

#### Option A: Use Your Excel Data (Recommended if you have real data)
```bash
python load_excel_data.py
```
This will:
- Load `nuclear_coolant_dataset.xlsx`
- Convert it to CSV format
- Save to `data/raw/nuclear_sensors_raw.csv`

#### Option B: Generate Synthetic Data
```bash
python generate_dataset.py
```
This will:
- Generate 14 days of synthetic nuclear plant data
- Create `data/raw/nuclear_sensors_raw.csv`
- Create `data/raw/nuclear_events_table.csv`

**Expected output**: 
```
DATASET GENERATION SUMMARY
============================================================
Total samples: 20,160
Total features: 23
...
```

---

### Step 3: Preprocess and Transform Data
```bash
python preprocess_transform.py
```

This will:
- Clean the data
- Apply transformations
- Perform PCA
- Save processed data to `data/processed/`

**Expected output**:
```
PREPROCESSING SUMMARY
============================================================
Original features: XX
Final features: XX
PCA components: XX (95.XX% variance)
...
```

---

### Step 4: Run Data Mining Pipeline
```bash
python data_mining_pipeline.py
```

This will:
- Train all ML models
- Perform classification, regression, and association rule mining
- Generate all visualizations
- Save results to `results/mining_results/`

**Expected output**:
```
TASK 1: Binary Classification - Leak Detection
============================================================
Training classification models...
...
Binary Classification Results:
...

TASK 2: Multi-class Classification - Risk Level
...

TASK 3: Regression - Leak Rate Prediction
...

TASK 4: Association Rule Mining
...

Creating Advanced Visualizations
...
```

**This step takes the longest** (5-15 minutes depending on your system)

---

### Step 5: View Results

After completion, check:
- **Results**: `results/mining_results/` - All visualizations and metrics
- **Models**: `data/models/` - Trained ML models
- **Processed Data**: `data/processed/` - Cleaned and transformed data

---

## Run Everything at Once (Alternative)

Instead of running steps 2-4 individually, you can run:

```bash
python run_complete_pipeline.py
```

This runs all steps automatically.

---

## Troubleshooting

### Error: "Python was not found"
- Install Python (see SETUP_PYTHON.md)
- Restart terminal after installation
- Verify: `python --version`

### Error: "Module not found"
- Install dependencies: `pip install -r requirements.txt`
- Check if you're in the correct directory

### Error: "File not found"
- Make sure to run commands in order
- Check that previous steps completed successfully

### Error: "Memory error"
- Close other applications
- Reduce dataset size in `generate_dataset.py` (change `days=14` to `days=7`)

---

## Expected Runtime

- **Step 1** (Install dependencies): 2-5 minutes
- **Step 2** (Generate/Load data): 30 seconds - 2 minutes
- **Step 3** (Preprocess): 1-3 minutes
- **Step 4** (Data mining): 5-15 minutes
- **Total**: ~10-25 minutes

---

## Verification

After running all steps, verify:

1. **Data files exist:**
   - `data/raw/nuclear_sensors_raw.csv` ✓
   - `data/processed/nuclear_sensors_processed.csv` ✓

2. **Models exist:**
   - `data/models/binary_*.pkl` ✓
   - `data/models/regression_*.pkl` ✓

3. **Visualizations exist:**
   - `results/mining_results/*.png` (multiple files) ✓
   - `results/mining_results/*.csv` (metrics files) ✓

---

## Next Steps

After successful execution:
1. Review visualizations in `results/mining_results/`
2. Check model performance metrics
3. Analyze feature importance
4. Review association rules

