# Installation Guide

## Prerequisites

- Python 3.8 or higher
- pip (Python package installer)
- Git (optional, for version control)

## Step-by-Step Installation

### 1. Navigate to Project Directory

```bash
cd "NUCLEAR LEAK  DETECTOR"
```

### 2. Create Virtual Environment (Recommended)

**Windows:**
```bash
python -m venv venv
venv\Scripts\activate
```

**Linux/Mac:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Verify Installation

Run the test script to verify everything is working:

```bash
python test_system.py
```

### 5. Generate Sample Data and Train Models

```bash
python main.py
```

This will:
- Generate sample nuclear plant sensor data
- Clean and preprocess the data
- Engineer features
- Train multiple ML models
- Evaluate models
- Generate visualizations
- Save results

### 6. Run Web Application (Optional)

```bash
python app.py
```

Then open your browser and navigate to:
```
http://localhost:5000
```

## Troubleshooting

### Issue: Python not found
- Make sure Python is installed and added to PATH
- Try using `python3` instead of `python`
- On Windows, you may need to install Python from python.org

### Issue: pip install fails
- Upgrade pip: `python -m pip install --upgrade pip`
- Try installing packages individually
- Check your internet connection

### Issue: Import errors
- Make sure you're in the project root directory
- Verify all dependencies are installed: `pip list`
- Check that you activated the virtual environment

### Issue: Model training is slow
- Reduce the number of samples in `main.py`
- Use fewer features in feature engineering
- Train only specific models

## Project Structure

After installation, your project should have:

```
NUCLEAR LEAK  DETECTOR/
├── data/
│   ├── raw/           # Raw data files
│   ├── processed/     # Processed data
│   └── models/        # Trained models
├── results/           # Results and visualizations
├── src/              # Source code
├── templates/        # Web templates
├── requirements.txt  # Dependencies
├── config.py        # Configuration
├── main.py          # Main script
├── app.py           # Web application
└── test_system.py   # Test script
```

## Next Steps

1. Review the documentation PDFs in the project root
2. Customize `config.py` for your specific needs
3. Add your own data to `data/raw/`
4. Train models with your data
5. Deploy the web application

## Support

For issues or questions, please refer to the documentation PDFs or create an issue in the project repository.

