# Quick Start Script for API Development
# Using Python 3.12 with all dependencies installed

Write-Host "=== API Development Quick Start ===" -ForegroundColor Cyan
Write-Host ""

$venvPython = "C:/Users/deonb/OneDrive/Documents/Api_Development/.venv312/Scripts/python.exe"

# Run the application
Write-Host "Starting Flask application..." -ForegroundColor Yellow
Write-Host "API will be available at: http://localhost:5000" -ForegroundColor Cyan
Write-Host "Press Ctrl+C to stop the server" -ForegroundColor Gray
Write-Host ""

& $venvPython app.py
