# Quick Start Guide

## Installation

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Run the main analysis:**
   ```bash
   python main.py
   ```

3. **Start the web application:**
   ```bash
   python app.py
   ```
   Then open http://localhost:5000 in your browser

## Basic Usage

### Training Models

```python
from src.preprocessing import DataLoader, DataCleaner, FeatureEngineer
from src.models import ModelTrainer

# Load data
loader = DataLoader()
data = loader.load_csv("your_data.csv")

# Clean data
cleaner = DataCleaner()
data_cleaned = cleaner.clean(data)

# Engineer features
feature_engineer = FeatureEngineer()
data_features = feature_engineer.engineer_features(data_cleaned)

# Train models
trainer = ModelTrainer()
X_train, X_val, X_test, y_train, y_val, y_test = trainer.prepare_data(data_features)
models = trainer.train_all_models(X_train, y_train)
```

### Making Predictions

```python
from src.models import LeakDetector

# Load detector
detector = LeakDetector(model_name='random_forest')

# Predict
result = detector.predict_single({
    'temperature': 250,
    'pressure': 50,
    'radiation': 100,
    'flow_rate': 50,
    'vibration': 5
})

print(f"Leak detected: {result['leak_detected']}")
print(f"Probability: {result['leak_probability']}")
```

### Visualization

```python
from src.visualization import DataVisualizer

visualizer = DataVisualizer()
visualizer.plot_sensor_timeseries(data)
visualizer.plot_correlation_matrix(data)
visualizer.plot_leak_analysis(data)
```

## Project Structure

- `main.py` - Main analysis pipeline
- `app.py` - Web application
- `config.py` - Configuration settings
- `src/` - Source code modules
- `data/` - Data storage
- `results/` - Output results

## Configuration

Edit `config.py` to customize:
- Model parameters
- Feature engineering settings
- Sensor thresholds
- Flask app settings

## Testing

Run the test suite:
```bash
python test_system.py
```

## Documentation

See the PDF files in the project root for detailed documentation:
- `Nuclear_Plant_Data_Mining_Technical_Summary.pdf`
- `Data MIning.pdf`
- `walkthru.pdf`
- `Results_Summary.pdf`

