# ============================================================================
# start.ps1 - Script de Inicializacao RealizandoPrev
# ============================================================================
# 
# Uso:
#   .\start.ps1          # Iniciar backend + frontend
#   .\start.ps1 -Stop    # Parar processos
#
# Stack: FastAPI (SQLite) + React (Vite)
# Sem Docker, sem MongoDB - tudo local
# ============================================================================

param(
    [switch]$Stop
)

Write-Host "============================================" -ForegroundColor Cyan
Write-Host " RealizandoPrev - Sistema S-2500/S-2501" -ForegroundColor Cyan
Write-Host " Stack: FastAPI + SQLite + React" -ForegroundColor DarkCyan
Write-Host "============================================" -ForegroundColor Cyan
Write-Host ""

if ($Stop) {
    Write-Host "Parando servicos..." -ForegroundColor Yellow
    Get-Process -Name "python" -ErrorAction SilentlyContinue | Stop-Process -Force -ErrorAction SilentlyContinue
    Get-Process -Name "node" -ErrorAction SilentlyContinue | Stop-Process -Force -ErrorAction SilentlyContinue
    Write-Host "Servicos parados!" -ForegroundColor Green
    exit 0
}

$rootDir = Split-Path -Parent $MyInvocation.MyCommand.Path

# [1/2] Backend
Write-Host "[1/2] Backend (FastAPI)..." -ForegroundColor Yellow
$port8001 = Get-NetTCPConnection -LocalPort 8001 -ErrorAction SilentlyContinue
if ($port8001) {
    Write-Host "  OK Backend ja rodando (8001)" -ForegroundColor Green
} else {
    Start-Process powershell -ArgumentList '-NoExit', '-Command', "cd '$rootDir\python-backend'; .\venv\Scripts\python.exe -m uvicorn main:app --host 0.0.0.0 --port 8001 --reload"
    Write-Host "  OK Backend iniciado (8001)" -ForegroundColor Green
}

# [2/2] Frontend
Write-Host "[2/2] Frontend (React)..." -ForegroundColor Yellow
$port5173 = Get-NetTCPConnection -LocalPort 5173 -ErrorAction SilentlyContinue
if ($port5173) {
    Write-Host "  OK Frontend ja rodando (5173)" -ForegroundColor Green
} else {
    Start-Process powershell -ArgumentList '-NoExit', '-Command', "cd '$rootDir\frontend'; npm run dev"
    Write-Host "  OK Frontend iniciado (5173)" -ForegroundColor Green
}

# Resumo
Write-Host ""
Write-Host "============================================" -ForegroundColor Green
Write-Host " Sistema iniciado!" -ForegroundColor Green
Write-Host "============================================" -ForegroundColor Green
Write-Host ""
Write-Host " URLs:" -ForegroundColor Cyan
Write-Host "   Frontend:  http://localhost:5173" -ForegroundColor White
Write-Host "   Backend:   http://localhost:8001" -ForegroundColor White
Write-Host "   API Docs:  http://localhost:8001/docs" -ForegroundColor White
Write-Host "   Banco:     SQLite (python-backend/s2501.db)" -ForegroundColor White
Write-Host ""
Write-Host " Parar tudo:  .\start.ps1 -Stop" -ForegroundColor DarkGray
Write-Host ""
