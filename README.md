# Nuclear Plant Leak Detection System

A comprehensive data mining and machine learning system for detecting leaks in nuclear power plants using sensor data analysis.

## Project Overview

This project implements a complete nuclear leak detection system that:
- Processes sensor data from nuclear plant monitoring systems
- Applies advanced data mining techniques
- Uses machine learning models to detect anomalies and leaks
- Provides visualization and reporting capabilities
- Offers a web-based interface for monitoring

## Features

- **Data Preprocessing**: Comprehensive data cleaning, normalization, and feature engineering
- **Machine Learning Models**: Multiple ML algorithms for leak detection
- **Real-time Monitoring**: Web-based dashboard for real-time monitoring
- **Visualization**: Interactive charts and graphs for data analysis
- **Reporting**: Automated report generation

## Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd "NUCLEAR LEAK  DETECTOR"
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

## Quick Start

### Complete End-to-End Pipeline (Recommended)

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Run the complete pipeline:**
   ```bash
   python run_complete_pipeline.py
   ```
   This will:
   - Generate 14 days of synthetic nuclear plant sensor data (20,160 samples)
   - Preprocess and transform the data (event-aware cleaning, PCA)
   - Train all ML models (classification, regression, association rules)
   - Generate all visualizations and reports

### Individual Steps

Alternatively, run each step individually:

1. **Generate synthetic dataset:**
   ```bash
   python generate_dataset.py
   ```
   Creates: `data/raw/nuclear_sensors_raw.csv` and `data/raw/nuclear_events_table.csv`

2. **Preprocess and transform data:**
   ```bash
   python preprocess_transform.py
   ```
   Creates: `data/processed/nuclear_sensors_processed.csv`

3. **Run data mining pipeline:**
   ```bash
   python data_mining_pipeline.py
   ```
   Creates: All models, visualizations, and results in `results/mining_results/`

### Other Scripts

- **Run the original analysis:**
   ```bash
   python main.py
   ```

- **Start the web application:**
   ```bash
   python app.py
   ```
   Then open http://localhost:5000 in your browser

- **Run tests:**
   ```bash
   python test_system.py
   ```

## Usage

### Training Models
```bash
python train_models.py
```
or
```bash
python main.py
```

### Running the Web Application
```bash
python app.py
```

### Running Analysis
```bash
python main.py
```

For more detailed usage instructions, see `QUICKSTART.md` and `INSTALLATION.md`.

## Project Structure

```
NUCLEAR LEAK  DETECTOR/
├── data/
│   ├── raw/           # Raw sensor data
│   ├── processed/     # Processed data
│   └── models/        # Trained models
├── src/
│   ├── preprocessing/  # Data preprocessing modules
│   ├── models/        # ML model implementations
│   ├── visualization/ # Visualization utilities
│   └── utils/         # Utility functions
├── app.py             # Flask web application
├── main.py            # Main analysis script
├── train_models.py    # Model training script
└── requirements.txt   # Python dependencies
```

## Documentation

See the PDF documents in the project root for detailed technical documentation:
- `Nuclear_Plant_Data_Mining_Technical_Summary.pdf`
- `Data MIning.pdf`
- `walkthru.pdf`
- `Results_Summary.pdf`

## Key Components

### Data Generation (`generate_dataset.py`)
- **14 days of synthetic data**: 20,160 samples at 1-minute intervals
- **23 primary sensors**: Temperature, pressure, flow, radiation, vibration, levels, chemistry
- **8 true leaks + 5 false alarms**: Realistic event simulation
- **Data quality issues**: 2% missingness, sensor outages, drift, radiation spikes
- **Domain indices**: Radiation, hydraulic imbalance, thermal stress

### Data Preprocessing (`preprocess_transform.py`)
- **Event-aware cleaning**: Preserves leak signals while removing noise
- **Missing data repair**: Forward/backward fill (≤5 min), interpolation (≤30 min)
- **Outlier detection**: IQR and Rolling MAD methods
- **Drift correction**: Median-shift logic
- **Savitzky-Golay filter**: Noise smoothing while preserving edges
- **Yeo-Johnson transform**: Normalization for skewed distributions
- **PCA**: Dimensionality reduction (95% variance retention)

### Data Mining (`data_mining_pipeline.py`)
- **Binary Classification**: Leak vs No Leak (Decision Tree, Random Forest, Logistic Regression, SVM, KNN)
- **Multi-class Classification**: Risk Level prediction (Normal → High Risk)
- **Regression**: Leak rate prediction in LPM (Linear, Ridge, Random Forest Regression)
- **Association Rule Mining**: Apriori algorithm for pattern discovery
- **Comprehensive evaluation**: Accuracy, Precision, Recall, F1, ROC-AUC, R², RMSE

### Visualization
- PCA scatter plots with risk level clusters
- Confusion matrices for classification
- Model comparison charts
- Regression scatter plots
- Feature importance rankings
- Association rule visualizations

### Web Application
- Real-time sensor monitoring
- Manual prediction interface
- RESTful API endpoints
- Interactive dashboard

## Configuration

Edit `config.py` to customize:
- Model hyperparameters
- Feature engineering settings
- Sensor thresholds
- Flask application settings

## Requirements

- Python 3.8+
- See `requirements.txt` for full list of dependencies

## License

This project is for educational and research purposes.

