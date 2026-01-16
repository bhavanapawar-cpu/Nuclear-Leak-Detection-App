# After Python Installation - Next Steps

## If You Just Downloaded Python

If you've downloaded the Python installer but haven't run it yet:

### Step 1: Run the Installer
1. **Find the downloaded file** (usually in Downloads folder)
   - File name: `python-3.x.x-amd64.exe` or similar
2. **Double-click** to run the installer
3. **IMPORTANT**: Check the box that says **"Add Python to PATH"** at the bottom
4. Click **"Install Now"**
5. Wait for installation to complete

### Step 2: Restart Your Terminal/IDE
- **Close** this terminal/IDE completely
- **Reopen** it
- This is necessary for PATH changes to take effect

### Step 3: Verify Installation
Open a **NEW** PowerShell or Command Prompt and run:
```bash
python --version
```

You should see something like: `Python 3.11.x` or `Python 3.10.x`

### Step 4: Run the Pipeline
Once Python is verified, you can run:
```bash
# Option 1: Use the automated script
.\run_all_steps.bat

# Option 2: Run commands manually
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python load_excel_data.py
python preprocess_transform.py
python data_mining_pipeline.py
```

## If Python is Already Installed

If you've already installed Python but it's not being found:

### Check Installation Location
Python might be installed but not in PATH. Common locations:
- `C:\Program Files\Python3x\`
- `C:\Users\YourName\AppData\Local\Programs\Python\Python3x\`
- `C:\Python3x\`

### Add Python to PATH Manually
1. Find where Python is installed
2. Open System Properties → Environment Variables
3. Edit "Path" variable
4. Add Python installation folder and Scripts folder:
   - `C:\Program Files\Python3x\`
   - `C:\Program Files\Python3x\Scripts\`
5. Click OK and restart terminal

### Or Use Full Path
If you know where Python is installed, you can use the full path:
```bash
"C:\Program Files\Python311\python.exe" --version
"C:\Program Files\Python311\python.exe" -m pip install -r requirements.txt
```

## Quick Test

Try these commands in a NEW terminal:

```bash
# Test 1: Check Python
python --version

# Test 2: Check pip
python -m pip --version

# Test 3: Try installing a package
python -m pip install numpy
```

If all three work, you're ready to run the pipeline!

## Still Having Issues?

1. **Restart your computer** - Sometimes PATH changes need a full restart
2. **Reinstall Python** - Make sure "Add to PATH" is checked
3. **Use Anaconda** - Alternative: Install Anaconda which includes Python and many packages

## Once Python Works

After Python is working, simply run:
```bash
.\run_all_steps.bat
```

This will execute all steps automatically!

