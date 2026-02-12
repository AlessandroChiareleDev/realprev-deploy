# ============================================================
# Script de Inicializacao do Sistema eSocial (Ambiente Local)
# ============================================================
# Stack: FastAPI + SQLite + React (sem Docker, sem MongoDB)
# ============================================================

Write-Host ""
Write-Host "=== Sistema eSocial S-2500/S-2501 ===" -ForegroundColor Cyan
Write-Host ""

$rootDir = Split-Path -Parent $MyInvocation.MyCommand.Path

# 1. Backend
Write-Host "[1/2] Backend..." -ForegroundColor Yellow
$port8001 = Get-NetTCPConnection -LocalPort 8001 -ErrorAction SilentlyContinue
if ($port8001) {
    Write-Host "  OK Backend ja rodando (8001)" -ForegroundColor Green
} else {
    Start-Process powershell -ArgumentList '-NoExit', '-Command', "cd '$rootDir\python-backend'; .\venv\Scripts\python.exe -m uvicorn main:app --host 0.0.0.0 --port 8001 --reload"
    Write-Host "  OK Backend iniciado (8001)" -ForegroundColor Green
}

# 2. Frontend
Write-Host "[2/2] Frontend..." -ForegroundColor Yellow
$port5173 = Get-NetTCPConnection -LocalPort 5173 -ErrorAction SilentlyContinue
if ($port5173) {
    Write-Host "  OK Frontend ja rodando (5173)" -ForegroundColor Green
} else {
    Start-Process powershell -ArgumentList '-NoExit', '-Command', "cd '$rootDir\frontend'; npm run dev"
    Write-Host "  OK Frontend iniciado (5173)" -ForegroundColor Green
}

# Resumo
Write-Host ""
Write-Host "=== PRONTO ===" -ForegroundColor Green
Write-Host "Frontend: http://localhost:5173" -ForegroundColor Cyan
Write-Host "Backend:  http://localhost:8001" -ForegroundColor Cyan
Write-Host "Swagger:  http://localhost:8001/docs" -ForegroundColor Cyan
Write-Host "Banco:    SQLite (python-backend/s2501.db)" -ForegroundColor Cyan
Write-Host ""
