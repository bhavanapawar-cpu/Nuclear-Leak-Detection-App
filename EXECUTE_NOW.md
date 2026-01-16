# Execute Pipeline Now

## Quick Start - Run Everything Automatically

I've created automated scripts that will run all commands step by step. Choose one method:

### Method 1: Double-Click Batch File (Easiest)

1. **Double-click** `run_all_steps.bat` in Windows Explorer
2. The script will:
   - Check if Python is installed
   - Install all dependencies
   - Load your Excel data (or generate synthetic data)
   - Preprocess the data
   - Run the complete data mining pipeline
   - Generate all visualizations

### Method 2: Run PowerShell Script

1. **Right-click** on `run_all_steps.ps1`
2. Select **"Run with PowerShell"**
3. If you get a security error, run this first:
   ```powershell
   Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
   ```
4. Then run the script again

### Method 3: Manual Command Line

Open PowerShell or Command Prompt in this folder and run:

```bash
# Windows Command Prompt
run_all_steps.bat

# OR PowerShell
powershell -ExecutionPolicy Bypass -File run_all_steps.ps1
```

## What the Scripts Do

The automated scripts will execute these steps in order:

1. ✅ **Check Python** - Verify Python is installed
2. ✅ **Upgrade pip** - Ensure latest package manager
3. ✅ **Install Dependencies** - Install all required packages
4. ✅ **Load Data** - Use your Excel file OR generate synthetic data
5. ✅ **Preprocess** - Clean and transform the data
6. ✅ **Data Mining** - Train models and generate visualizations

## Expected Runtime

- **Total time**: 10-25 minutes
- **Dependency installation**: 2-5 minutes
- **Data loading**: 30 seconds - 2 minutes
- **Preprocessing**: 1-3 minutes
- **Data mining**: 5-15 minutes (longest step)

## If Python is Not Installed

The scripts will detect if Python is missing and show you an error message with installation instructions.

**To install Python:**
1. Go to: https://www.python.org/downloads/
2. Download Python 3.8 or higher
3. **IMPORTANT**: Check "Add Python to PATH" during installation
4. Restart your computer
5. Run the script again

## Troubleshooting

### "Python was not found"
- Install Python (see above)
- Restart your terminal/computer after installation
- Verify: Open new terminal and type `python --version`

### "Permission denied" or "Execution Policy"
For PowerShell, run:
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

### Script stops at a step
- Check the error message
- Make sure previous steps completed
- Check that required files exist

## What You'll Get

After successful execution:

✅ **Data Files:**
- `data/raw/nuclear_sensors_raw.csv`
- `data/processed/nuclear_sensors_processed.csv`

✅ **Trained Models:**
- `data/models/binary_*.pkl`
- `data/models/regression_*.pkl`

✅ **Visualizations:**
- `results/mining_results/*.png` (all plots)
- `results/mining_results/*.csv` (metrics)

## Next Steps After Execution

1. Check `results/mining_results/` for all visualizations
2. Review model performance in CSV files
3. Examine feature importance charts
4. Analyze PCA plots and risk level distributions

---

**Ready to run?** Just double-click `run_all_steps.bat`!

