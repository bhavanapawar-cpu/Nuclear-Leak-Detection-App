"""
Configuration file for Nuclear Leak Detection System
"""
import os
from pathlib import Path

# Base directory
BASE_DIR = Path(__file__).parent

# Data paths
DATA_DIR = BASE_DIR / "data"
RAW_DATA_DIR = DATA_DIR / "raw"
PROCESSED_DATA_DIR = DATA_DIR / "processed"
MODELS_DIR = DATA_DIR / "models"
RESULTS_DIR = BASE_DIR / "results"

# Create directories if they don't exist
for directory in [DATA_DIR, RAW_DATA_DIR, PROCESSED_DATA_DIR, MODELS_DIR, RESULTS_DIR]:
    directory.mkdir(parents=True, exist_ok=True)

# Model configuration
MODEL_CONFIG = {
    'random_state': 42,
    'test_size': 0.2,
    'validation_size': 0.1,
    'cv_folds': 5,
}

# Feature engineering
FEATURE_CONFIG = {
    'window_size': 10,
    'lag_features': [1, 2, 3, 5, 10],
    'rolling_windows': [5, 10, 20, 30],
    'statistical_features': ['mean', 'std', 'min', 'max', 'median'],
}

# Model parameters
MODEL_PARAMS = {
    'random_forest': {
        'n_estimators': 100,
        'max_depth': 20,
        'min_samples_split': 5,
        'min_samples_leaf': 2,
        'random_state': 42,
    },
    'xgboost': {
        'n_estimators': 100,
        'max_depth': 6,
        'learning_rate': 0.1,
        'subsample': 0.8,
        'random_state': 42,
    },
    'lightgbm': {
        'n_estimators': 100,
        'max_depth': 6,
        'learning_rate': 0.1,
        'random_state': 42,
    },
    'svm': {
        'C': 1.0,
        'kernel': 'rbf',
        'gamma': 'scale',
        'random_state': 42,
    },
}

# Sensor thresholds (example values - adjust based on actual requirements)
SENSOR_THRESHOLDS = {
    'temperature': {'min': 0, 'max': 500},
    'pressure': {'min': 0, 'max': 100},
    'radiation': {'min': 0, 'max': 1000},
    'flow_rate': {'min': 0, 'max': 100},
    'vibration': {'min': 0, 'max': 50},
}

# Flask app configuration
FLASK_CONFIG = {
    'host': '0.0.0.0',
    'port': 5000,
    'debug': True,
}

