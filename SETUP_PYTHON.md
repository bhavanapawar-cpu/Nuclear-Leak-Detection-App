# Python Setup Required

## Current Status
Python is not currently installed or accessible on your system.

## Installation Steps

### Option 1: Install Python from python.org (Recommended)

1. **Download Python:**
   - Go to: https://www.python.org/downloads/
   - Download Python 3.8 or higher (3.9, 3.10, or 3.11 recommended)

2. **Install Python:**
   - Run the installer
   - **IMPORTANT**: Check "Add Python to PATH" during installation
   - Click "Install Now"

3. **Verify Installation:**
   - Open a new PowerShell/Command Prompt
   - Run: `python --version`
   - Should show: `Python 3.x.x`

4. **Install Dependencies:**
   ```bash
   python -m pip install --upgrade pip
   pip install -r requirements.txt
   ```

### Option 2: Install Anaconda (Easier for Data Science)

1. **Download Anaconda:**
   - Go to: https://www.anaconda.com/products/individual
   - Download the Windows installer

2. **Install Anaconda:**
   - Run the installer
   - Follow the installation wizard
   - Anaconda includes Python and many data science packages

3. **Open Anaconda Prompt:**
   - Search for "Anaconda Prompt" in Start Menu
   - Navigate to project directory
   - Install remaining dependencies: `pip install -r requirements.txt`

## After Installation

Once Python is installed, you can run:

```bash
# Step 1: Install dependencies
pip install -r requirements.txt

# Step 2: Generate dataset (or use your Excel file)
python generate_dataset.py

# Step 3: Preprocess data
python preprocess_transform.py

# Step 4: Run data mining pipeline
python data_mining_pipeline.py

# Or run everything at once:
python run_complete_pipeline.py
```

## Using Your Excel Data

I noticed you have `nuclear_coolant_dataset.xlsx` in your folder. 
After Python is installed, I can help you create a script to use this real data instead of generating synthetic data.

## Troubleshooting

### "Python not found" after installation
- Restart your terminal/IDE
- Check if Python is in PATH: `echo $env:PATH` (PowerShell)
- Reinstall Python with "Add to PATH" checked

### "pip not found"
- Try: `python -m pip install -r requirements.txt`
- Or: `python3 -m pip install -r requirements.txt`

### Permission errors
- Run terminal as Administrator
- Or use: `pip install --user -r requirements.txt`

