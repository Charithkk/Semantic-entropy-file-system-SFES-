# ============================================
# SEFS Quick Start Script
# Run this to start both backend and frontend
# ============================================

Write-Host "============================================" -ForegroundColor Cyan
Write-Host "  🧠 SEFS - Semantic Entropy File System" -ForegroundColor Cyan
Write-Host "============================================" -ForegroundColor Cyan
Write-Host ""

# Check if backend dependencies are installed
Write-Host "📦 Checking backend dependencies..." -ForegroundColor Yellow
$pipPath = Join-Path $PSScriptRoot "venv\Scripts\pip.exe"
$pythonPath = Join-Path $PSScriptRoot "venv\Scripts\python.exe"

if (-not (Test-Path $pythonPath)) {
    Write-Host "❌ Virtual environment not found!" -ForegroundColor Red
    Write-Host "Creating virtual environment..." -ForegroundColor Yellow
    python -m venv venv
}

$pipCheck = & $pipPath show fastapi 2>$null
if (-not $pipCheck) {
    Write-Host "❌ Backend dependencies not installed in venv!" -ForegroundColor Red
    Write-Host "Installing backend dependencies..." -ForegroundColor Yellow
    & $pipPath install -r backend/requirements.txt
    if ($LASTEXITCODE -ne 0) {
        Write-Host "❌ Failed to install backend dependencies!" -ForegroundColor Red
        exit 1
    }
    Write-Host "✅ Backend dependencies installed!" -ForegroundColor Green
}
else {
    Write-Host "✅ Backend dependencies already installed!" -ForegroundColor Green
}

# Check if frontend dependencies are installed
Write-Host "📦 Checking frontend dependencies..." -ForegroundColor Yellow
Push-Location frontend
if (-not (Test-Path "node_modules")) {
    Write-Host "❌ Frontend dependencies not installed!" -ForegroundColor Red
    Write-Host "Installing frontend dependencies..." -ForegroundColor Yellow
    npm install
    if ($LASTEXITCODE -ne 0) {
        Write-Host "❌ Failed to install frontend dependencies!" -ForegroundColor Red
        Pop-Location
        exit 1
    }
    Write-Host "✅ Frontend dependencies installed!" -ForegroundColor Green
}
else {
    Write-Host "✅ Frontend dependencies already installed!" -ForegroundColor Green
}
Pop-Location

Write-Host ""
Write-Host "============================================" -ForegroundColor Cyan
Write-Host "  🚀 Starting SEFS..." -ForegroundColor Cyan
Write-Host "============================================" -ForegroundColor Cyan
Write-Host ""

# Start backend in new window
Write-Host "🔵 Starting Backend using venv..." -ForegroundColor Blue
$backendPath = Join-Path $PSScriptRoot "backend"
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$backendPath'; & '$pythonPath' main.py"

Start-Sleep -Seconds 3

# Start frontend in new window
Write-Host "🟢 Starting Frontend..." -ForegroundColor Green
$frontendPath = Join-Path $PSScriptRoot "frontend"
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$frontendPath'; npm run dev"

Write-Host ""
Write-Host "============================================" -ForegroundColor Cyan
Write-Host "  ✅ SEFS is starting!" -ForegroundColor Green
Write-Host "============================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Backend:  http://localhost:8000" -ForegroundColor White
Write-Host "Frontend: http://localhost:5173" -ForegroundColor White
Write-Host ""
Write-Host "📂 Drop files into: $PSScriptRoot\SEFS_ROOT" -ForegroundColor Yellow
Write-Host ""
Write-Host "Press any key to exit this window..." -ForegroundColor Gray
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
