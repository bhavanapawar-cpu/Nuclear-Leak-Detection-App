# PowerShell script to extract PDF text using Python
$pythonCmd = $null

# Try to find Python
$pythonPaths = @(
    "python",
    "python3", 
    "py",
    "$env:LOCALAPPDATA\Programs\Python\Python*\python.exe",
    "$env:PROGRAMFILES\Python*\python.exe"
)

foreach ($path in $pythonPaths) {
    try {
        if (Test-Path $path) {
            $pythonCmd = $path
            break
        }
        $result = Get-Command $path -ErrorAction SilentlyContinue
        if ($result) {
            $pythonCmd = $path
            break
        }
    } catch {
        continue
    }
}

if (-not $pythonCmd) {
    Write-Host "Python not found. Please install Python first."
    exit 1
}

Write-Host "Using Python: $pythonCmd"

# Install pypdf if needed
Write-Host "Installing pypdf..."
& $pythonCmd -m pip install pypdf --quiet

# Run extraction script
& $pythonCmd extract_pdf_text.py

