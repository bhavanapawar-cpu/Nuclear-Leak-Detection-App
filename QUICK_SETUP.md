# Quick Setup Guide - Get Python Working

## Current Status
✅ Python installer downloaded  
❌ Python not yet accessible in terminal

## What You Need to Do

### Option 1: Install Python (If You Haven't Run the Installer)

1. **Find the downloaded Python installer**
   - Usually in: `Downloads\python-3.x.x-amd64.exe`

2. **Run the installer**
   - Double-click the `.exe` file
   - **CRITICAL**: Check ✅ **"Add Python to PATH"** at the bottom
   - Click "Install Now"
   - Wait for completion

3. **Restart your terminal/IDE**
   - Close Cursor/VS Code completely
   - Reopen it
   - This is essential for PATH to update

4. **Test Python**
   ```bash
   python --version
   ```
   Should show: `Python 3.x.x`

### Option 2: If Python is Already Installed

If you've already installed Python but it's not working:

1. **Restart your computer** (PATH changes sometimes need a full restart)

2. **Or manually add to PATH:**
   - Press `Win + R`, type `sysdm.cpl`, press Enter
   - Go to "Advanced" tab → "Environment Variables"
   - Under "System variables", find "Path" → Edit
   - Add these (adjust version number):
     - `C:\Program Files\Python311\`
     - `C:\Program Files\Python311\Scripts\`
   - Click OK, restart terminal

## Once Python Works

After Python is accessible, I'll automatically run all these commands:

```bash
# Step 1: Upgrade pip
python -m pip install --upgrade pip

# Step 2: Install dependencies
python -m pip install -r requirements.txt

# Step 3: Load your Excel data
python load_excel_data.py

# Step 4: Preprocess data
python preprocess_transform.py

# Step 5: Run data mining pipeline
python data_mining_pipeline.py
```

## Or Use the Automated Script

Once Python works, simply double-click:
- **`run_all_steps.bat`** - This will run everything automatically!

## Need Help?

1. **Check if Python is installed:**
   - Open File Explorer
   - Go to: `C:\Program Files\Python*` or `C:\Users\YourName\AppData\Local\Programs\Python*`
   - If you see a Python folder, it's installed but not in PATH

2. **Reinstall Python:**
   - Download again from: https://www.python.org/downloads/
   - Make sure "Add to PATH" is checked
   - Restart computer after installation

3. **Use Anaconda instead:**
   - Download: https://www.anaconda.com/products/individual
   - Anaconda includes Python and many packages
   - Use "Anaconda Prompt" instead of regular terminal

---

**After Python is working, let me know and I'll run all the commands for you!**

Or you can run: `.\run_all_steps.bat` yourself.

