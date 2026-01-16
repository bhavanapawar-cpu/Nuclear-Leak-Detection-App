@echo off
REM Batch script to run all steps of the Nuclear Leak Detection pipeline
REM This script will execute all commands step by step

echo ============================================================
echo NUCLEAR LEAK DETECTION - COMPLETE PIPELINE EXECUTION
echo ============================================================
echo.

REM Check if Python is available
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH!
    echo.
    echo Please install Python 3.8+ from: https://www.python.org/downloads/
    echo Make sure to check "Add Python to PATH" during installation.
    echo.
    pause
    exit /b 1
)

echo Step 1: Checking Python installation...
python --version
if errorlevel 1 (
    echo ERROR: Python check failed!
    pause
    exit /b 1
)
echo.

echo Step 2: Upgrading pip...
python -m pip install --upgrade pip
if errorlevel 1 (
    echo ERROR: pip upgrade failed!
    pause
    exit /b 1
)
echo.

echo Step 3: Installing dependencies...
python -m pip install -r requirements.txt
if errorlevel 1 (
    echo ERROR: Dependency installation failed!
    pause
    exit /b 1
)
echo.

echo Step 4: Loading Excel data (or generating synthetic data)...
REM Try to load Excel data first
if exist "nuclear_coolant_dataset.xlsx" (
    echo Found Excel file. Loading data...
    python load_excel_data.py
    if errorlevel 1 (
        echo WARNING: Excel loading failed. Generating synthetic data instead...
        python generate_dataset.py
    )
) else (
    echo No Excel file found. Generating synthetic data...
    python generate_dataset.py
)
if errorlevel 1 (
    echo ERROR: Data loading/generation failed!
    pause
    exit /b 1
)
echo.

echo Step 5: Preprocessing and transforming data...
python preprocess_transform.py
if errorlevel 1 (
    echo ERROR: Preprocessing failed!
    pause
    exit /b 1
)
echo.

echo Step 6: Running data mining pipeline...
echo This may take 5-15 minutes depending on your system...
python data_mining_pipeline.py
if errorlevel 1 (
    echo ERROR: Data mining pipeline failed!
    pause
    exit /b 1
)
echo.

echo ============================================================
echo PIPELINE COMPLETED SUCCESSFULLY!
echo ============================================================
echo.
echo Results are available in:
echo   - data/raw/ - Raw data files
echo   - data/processed/ - Processed data
echo   - data/models/ - Trained models
echo   - results/mining_results/ - All visualizations and metrics
echo.
pause

