<#
.SYNOPSIS
    Educational setup script for the E-Commerce Learning Project.
    Guides you through creating a Python virtual environment,
    installing dependencies, and running the app.

.DESCRIPTION
    This script teaches you the typical Python project setup workflow:
    1. Check Python is installed
    2. Create a virtual environment (best practice for isolating dependencies)
    3. Activate the virtual environment
    4. Install required packages from requirements.txt
    5. Run the Flask application

.NOTES
    Run this from the project root: .\scripts\setup.ps1
#>

Write-Host "============================================" -ForegroundColor Cyan
Write-Host "  E-Commerce Learning Project - Setup"        -ForegroundColor Cyan
Write-Host "============================================" -ForegroundColor Cyan
Write-Host ""

# ─── Step 1: Check Python ─────────────────────────────────────────
Write-Host "[1/5] Checking Python installation..." -ForegroundColor Yellow

$pythonCmd = Get-Command python -ErrorAction SilentlyContinue
if (-not $pythonCmd) {
    Write-Host "ERROR: Python is not installed or not on PATH." -ForegroundColor Red
    Write-Host "Download it from https://www.python.org/downloads/" -ForegroundColor Red
    Write-Host "Make sure to check 'Add Python to PATH' during installation." -ForegroundColor Red
    exit 1
}

$pyVersion = python --version
Write-Host "  ✓ Found: $pyVersion" -ForegroundColor Green
Write-Host ""

# ─── Step 2: Create virtual environment ──────────────────────────
Write-Host "[2/5] Creating virtual environment..." -ForegroundColor Yellow
Write-Host "  What's happening: 'venv' creates an isolated Python environment" -ForegroundColor DarkGray
Write-Host "  so dependencies don't conflict with other projects." -ForegroundColor DarkGray

if (Test-Path -LiteralPath ".venv") {
    Write-Host "  ✓ .venv already exists, skipping creation." -ForegroundColor Green
}
else {
    python -m venv .venv
    if ($LASTEXITCODE -ne 0) {
        Write-Host "ERROR: Failed to create virtual environment." -ForegroundColor Red
        exit 1
    }
    Write-Host "  ✓ Created .venv/ directory." -ForegroundColor Green
}
Write-Host ""

# ─── Step 3: Activate virtual environment ─────────────────────────
Write-Host "[3/5] Activating virtual environment..." -ForegroundColor Yellow
Write-Host "  What's happening: 'Activate.ps1' sets your terminal to use" -ForegroundColor DarkGray
Write-Host "  the Python interpreter and pip inside .venv/." -ForegroundColor DarkGray

.\.venv\Scripts\Activate.ps1
if (-not $?) {
    Write-Host "ERROR: Activation failed." -ForegroundColor Red
    Write-Host "If you see an execution policy error, run:" -ForegroundColor Red
    Write-Host "  Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass" -ForegroundColor Yellow
    exit 1
}
Write-Host "  ✓ Virtual environment activated." -ForegroundColor Green
Write-Host ""

# ─── Step 4: Install requirements ─────────────────────────────────
Write-Host "[4/5] Installing dependencies from requirements.txt..." -ForegroundColor Yellow
Write-Host "  What's happening: 'pip install' reads requirements.txt and" -ForegroundColor DarkGray
Write-Host "  downloads each package from PyPI (Python Package Index)." -ForegroundColor DarkGray

pip install -r requirements.txt
if ($LASTEXITCODE -ne 0) {
    Write-Host "ERROR: pip install failed." -ForegroundColor Red
    exit 1
}
Write-Host "  ✓ All dependencies installed." -ForegroundColor Green
Write-Host ""

# ─── Step 5: Run the app ──────────────────────────────────────────
Write-Host "[5/5] Starting the Flask application..." -ForegroundColor Yellow
Write-Host "  Your API will be available at: http://localhost:5000" -ForegroundColor Cyan
Write-Host "  Press Ctrl+C to stop the server." -ForegroundColor DarkGray
Write-Host ""
Write-Host "============================================" -ForegroundColor Cyan
Write-Host ""

python app.py
