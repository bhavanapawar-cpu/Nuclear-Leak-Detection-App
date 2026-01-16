# Script to check Python installation
Write-Host "Checking for Python installation..." -ForegroundColor Cyan

# Check common Python locations
$pythonPaths = @(
    "python",
    "python3",
    "py",
    "$env:LOCALAPPDATA\Programs\Python\Python*\python.exe",
    "$env:PROGRAMFILES\Python*\python.exe",
    "$env:USERPROFILE\Anaconda3\python.exe",
    "$env:USERPROFILE\Miniconda3\python.exe"
)

$found = $false
foreach ($path in $pythonPaths) {
    try {
        if (Test-Path $path -ErrorAction SilentlyContinue) {
            Write-Host "Found Python at: $path" -ForegroundColor Green
            $found = $true
            $pythonCmd = $path
            break
        }
        $result = Get-Command $path -ErrorAction SilentlyContinue
        if ($result) {
            Write-Host "Found Python command: $path" -ForegroundColor Green
            $found = $true
            $pythonCmd = $path
            break
        }
    } catch {
        continue
    }
}

if (-not $found) {
    Write-Host "`nPython not found!" -ForegroundColor Red
    Write-Host "Please install Python 3.8+ from:" -ForegroundColor Yellow
    Write-Host "  - https://www.python.org/downloads/" -ForegroundColor Yellow
    Write-Host "  - Or use Anaconda: https://www.anaconda.com/products/individual" -ForegroundColor Yellow
    Write-Host "`nAfter installation, make sure to:" -ForegroundColor Yellow
    Write-Host "  1. Add Python to PATH during installation" -ForegroundColor Yellow
    Write-Host "  2. Restart your terminal/IDE" -ForegroundColor Yellow
    exit 1
} else {
    Write-Host "`nPython found! Testing..." -ForegroundColor Green
    & $pythonCmd --version
    Write-Host "`nYou can use this command to run scripts:" -ForegroundColor Cyan
    Write-Host "  & '$pythonCmd' script_name.py" -ForegroundColor White
}

