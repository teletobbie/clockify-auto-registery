# Clockify Auto Logger - PowerShell Script

Write-Host "====================================" -ForegroundColor Cyan
Write-Host "CLOCKIFY AUTO LOGGER" -ForegroundColor Cyan
Write-Host "====================================" -ForegroundColor Cyan
Write-Host ""

# Check if venv exists
if (-not (Test-Path "venv\Scripts\Activate.ps1")) {
    Write-Host "Virtual environment not found. Creating it now..." -ForegroundColor Yellow
    python -m venv venv
    if ($LASTEXITCODE -ne 0) {
        Write-Host "Failed to create virtual environment" -ForegroundColor Red
        Read-Host "Press Enter to exit"
        exit 1
    }
    Write-Host "Virtual environment created successfully!" -ForegroundColor Green
    Write-Host ""
}

# Activate venv and run script
& ".\venv\Scripts\Activate.ps1"
python clockify_auto_log.py

# Keep window open if there was an error
if ($LASTEXITCODE -ne 0) {
    Write-Host ""
    Write-Host "Script encountered an error." -ForegroundColor Red
    Read-Host "Press Enter to exit"
}
