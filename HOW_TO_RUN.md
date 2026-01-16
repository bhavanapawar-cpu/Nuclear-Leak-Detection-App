# How to Run - Complete Guide

This guide provides step-by-step instructions for running the Nuclear Plant Leak Detection system.

## Prerequisites

- Python 3.8 or higher
- pip package manager
- 4GB+ RAM recommended
- Windows 10/11, Linux, or macOS

## Installation

### Step 1: Install Dependencies

```bash
pip install -r requirements.txt
```

This installs all required packages including:
- pandas, numpy, scikit-learn
- matplotlib, seaborn, plotly
- scipy (for Savitzky-Golay filter)
- mlxtend (for association rule mining)
- flask (for web application)

### Step 2: Verify Installation

```bash
python test_system.py
```

## Running the Complete Pipeline

### Option 1: Run Everything at Once (Recommended)

```bash
python run_complete_pipeline.py
```

This single command will:
1. Generate synthetic nuclear plant data (14 days, 20,160 samples)
2. Preprocess and transform the data
3. Train all ML models
4. Generate all visualizations

**Expected runtime**: 5-15 minutes depending on your system

### Option 2: Run Steps Individually

#### Step 1: Generate Synthetic Dataset

```bash
python generate_dataset.py
```

**Outputs:**
- `data/raw/nuclear_sensors_raw.csv` - Raw sensor telemetry
- `data/raw/nuclear_events_table.csv` - Leak events table

**What it does:**
- Creates 14 days of realistic sensor data
- Simulates 8 true leaks and 5 false alarms
- Adds noise, drift, missing data, and outages
- Generates 23 sensor features

#### Step 2: Preprocess and Transform

```bash
python preprocess_transform.py
```

**Outputs:**
- `data/processed/nuclear_sensors_processed.csv` - Cleaned and transformed data
- `data/processed/pca_model.pkl` - PCA model
- `data/processed/scaler.pkl` - Standard scaler

**What it does:**
- Range validation
- Missing data repair (event-aware)
- Outlier detection and capping
- Sensor drift correction
- Savitzky-Golay filtering
- Domain index creation
- Yeo-Johnson transformation
- PCA dimensionality reduction

#### Step 3: Data Mining Pipeline

```bash
python data_mining_pipeline.py
```

**Outputs:**
- `data/models/` - All trained ML models
- `results/mining_results/` - All visualizations and metrics

**What it does:**
- Binary classification (Leak Detection)
- Multi-class classification (Risk Level)
- Regression (Leak Rate Prediction)
- Association rule mining
- Model evaluation and comparison
- Visualization generation

## Understanding the Results

### Data Files

1. **Raw Data** (`data/raw/`)
   - `nuclear_sensors_raw.csv`: Original synthetic sensor data
   - `nuclear_events_table.csv`: Table of leak events

2. **Processed Data** (`data/processed/`)
   - `nuclear_sensors_processed.csv`: Cleaned and feature-engineered data
   - `pca_model.pkl`: Trained PCA model
   - `scaler.pkl`: Standard scaler

3. **Trained Models** (`data/models/`)
   - Binary classification models
   - Multi-class classification models
   - Regression models

### Results and Visualizations (`results/mining_results/`)

1. **Classification Results:**
   - `binary_classification_results.csv` - Binary leak detection metrics
   - `multiclass_classification_results.csv` - Risk level prediction metrics
   - `binary_confusion_matrix.png` - Confusion matrix
   - `binary_model_comparison.png` - Model performance comparison
   - `binary_feature_importance.png` - Top important features

2. **Regression Results:**
   - `regression_results.csv` - Regression metrics (R², RMSE, MAE)
   - `regression_scatter.png` - Predicted vs Actual scatter plot
   - `regression_feature_importance.png` - Feature importance

3. **Visualizations:**
   - `pca_visualization.png` - PCA scatter plot with risk clusters
   - `association_rules.csv` - Discovered association rules

## Expected Results

Based on the project report, you should see:

- **Binary Classification**: ~100% accuracy (Random Forest)
- **ROC-AUC**: ≈1.00 (perfect discrimination)
- **Regression R²**: 0.997 (near-perfect leak rate estimation)
- **Top Features**: Radiation, particulate, sump flow, imbalance indices
- **Association Rules**: Lift >1.1 for radiation + flow co-occurrence

## Troubleshooting

### Issue: "File not found" errors

**Solution**: Make sure to run scripts in order:
1. `generate_dataset.py` first
2. Then `preprocess_transform.py`
3. Finally `data_mining_pipeline.py`

### Issue: Memory errors

**Solution**: 
- Close other applications
- Reduce dataset size in `generate_dataset.py` (change `days=14` to `days=7`)
- Use fewer features in preprocessing

### Issue: Slow performance

**Solution**:
- SVM training is slow on large datasets (automatically samples if >10,000 rows)
- Consider reducing number of models to train
- Use fewer PCA components

### Issue: Import errors

**Solution**:
```bash
pip install --upgrade -r requirements.txt
```

## Running the Web Application

After training models, you can run the web interface:

```bash
python app.py
```

Then open: http://localhost:5000

## Next Steps

1. Review the generated visualizations in `results/mining_results/`
2. Check model performance metrics in CSV files
3. Examine association rules for pattern discovery
4. Customize parameters in `config.py` for your needs
5. Add your own real sensor data to `data/raw/`

## Project Structure After Running

```
NUCLEAR LEAK  DETECTOR/
├── data/
│   ├── raw/
│   │   ├── nuclear_sensors_raw.csv
│   │   └── nuclear_events_table.csv
│   ├── processed/
│   │   ├── nuclear_sensors_processed.csv
│   │   ├── pca_model.pkl
│   │   └── scaler.pkl
│   └── models/
│       ├── binary_*.pkl
│       ├── multiclass_*.pkl
│       └── regression_*.pkl
└── results/
    └── mining_results/
        ├── *.csv (metrics)
        ├── *.png (visualizations)
        └── association_rules.csv
```

## Support

For detailed technical information, refer to:
- `Nuclear_Plant_Data_Mining_Technical_Summary.pdf`
- `Data MIning.pdf`
- `walkthru.pdf`
- `Results_Summary.pdf`

