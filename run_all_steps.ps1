# PowerShell script to run all steps of the Nuclear Leak Detection pipeline
# This script will execute all commands step by step

Write-Host "============================================================" -ForegroundColor Cyan
Write-Host "NUCLEAR LEAK DETECTION - COMPLETE PIPELINE EXECUTION" -ForegroundColor Cyan
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host ""

# Check if Python is available
Write-Host "Step 1: Checking Python installation..." -ForegroundColor Yellow
try {
    $pythonVersion = python --version 2>&1
    Write-Host $pythonVersion -ForegroundColor Green
} catch {
    Write-Host "ERROR: Python is not installed or not in PATH!" -ForegroundColor Red
    Write-Host ""
    Write-Host "Please install Python 3.8+ from: https://www.python.org/downloads/" -ForegroundColor Yellow
    Write-Host "Make sure to check 'Add Python to PATH' during installation." -ForegroundColor Yellow
    Write-Host ""
    Read-Host "Press Enter to exit"
    exit 1
}
Write-Host ""

# Upgrade pip
Write-Host "Step 2: Upgrading pip..." -ForegroundColor Yellow
python -m pip install --upgrade pip
if ($LASTEXITCODE -ne 0) {
    Write-Host "ERROR: pip upgrade failed!" -ForegroundColor Red
    Read-Host "Press Enter to exit"
    exit 1
}
Write-Host ""

# Install dependencies
Write-Host "Step 3: Installing dependencies..." -ForegroundColor Yellow
Write-Host "This may take a few minutes..." -ForegroundColor Gray
python -m pip install -r requirements.txt
if ($LASTEXITCODE -ne 0) {
    Write-Host "ERROR: Dependency installation failed!" -ForegroundColor Red
    Read-Host "Press Enter to exit"
    exit 1
}
Write-Host ""

# Load or generate data
Write-Host "Step 4: Loading Excel data (or generating synthetic data)..." -ForegroundColor Yellow
if (Test-Path "nuclear_coolant_dataset.xlsx") {
    Write-Host "Found Excel file. Loading data..." -ForegroundColor Green
    python load_excel_data.py
    if ($LASTEXITCODE -ne 0) {
        Write-Host "WARNING: Excel loading failed. Generating synthetic data instead..." -ForegroundColor Yellow
        python generate_dataset.py
    }
} else {
    Write-Host "No Excel file found. Generating synthetic data..." -ForegroundColor Gray
    python generate_dataset.py
}
if ($LASTEXITCODE -ne 0) {
    Write-Host "ERROR: Data loading/generation failed!" -ForegroundColor Red
    Read-Host "Press Enter to exit"
    exit 1
}
Write-Host ""

# Preprocess data
Write-Host "Step 5: Preprocessing and transforming data..." -ForegroundColor Yellow
python preprocess_transform.py
if ($LASTEXITCODE -ne 0) {
    Write-Host "ERROR: Preprocessing failed!" -ForegroundColor Red
    Read-Host "Press Enter to exit"
    exit 1
}
Write-Host ""

# Run data mining pipeline
Write-Host "Step 6: Running data mining pipeline..." -ForegroundColor Yellow
Write-Host "This may take 5-15 minutes depending on your system..." -ForegroundColor Gray
python data_mining_pipeline.py
if ($LASTEXITCODE -ne 0) {
    Write-Host "ERROR: Data mining pipeline failed!" -ForegroundColor Red
    Read-Host "Press Enter to exit"
    exit 1
}
Write-Host ""

Write-Host "============================================================" -ForegroundColor Green
Write-Host "PIPELINE COMPLETED SUCCESSFULLY!" -ForegroundColor Green
Write-Host "============================================================" -ForegroundColor Green
Write-Host ""
Write-Host "Results are available in:" -ForegroundColor Cyan
Write-Host "  - data/raw/ - Raw data files" -ForegroundColor White
Write-Host "  - data/processed/ - Processed data" -ForegroundColor White
Write-Host "  - data/models/ - Trained models" -ForegroundColor White
Write-Host "  - results/mining_results/ - All visualizations and metrics" -ForegroundColor White
Write-Host ""
Read-Host "Press Enter to exit"

