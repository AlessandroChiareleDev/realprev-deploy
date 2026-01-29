# ============================================================
# Script de Inicialização do Sistema eSocial (Ambiente Local)
# ============================================================

Write-Host ""
Write-Host "=== Sistema eSocial S-2500/S-2501 ===" -ForegroundColor Cyan
Write-Host ""

# 1. MongoDB
Write-Host "[1/3] MongoDB..." -ForegroundColor Yellow
$mongo = Get-Service MongoDB -ErrorAction SilentlyContinue
if ($mongo.Status -ne 'Running') {
    Start-Service MongoDB -ErrorAction SilentlyContinue
    Start-Sleep -Seconds 2
}
if ((Get-Service MongoDB).Status -eq 'Running') {
    Write-Host "  OK MongoDB (27017)" -ForegroundColor Green
} else {
    Write-Host "  ERRO MongoDB" -ForegroundColor Red
}

# 2. Backend
Write-Host "[2/3] Backend..." -ForegroundColor Yellow
$port8001 = Get-NetTCPConnection -LocalPort 8001 -ErrorAction SilentlyContinue
if ($port8001) {
    Write-Host "  OK Backend ja rodando (8001)" -ForegroundColor Green
} else {
    Start-Process powershell -ArgumentList '-NoExit', '-Command', 'cd C:\Users\NITRO\Documents\GitHub\Projeto\python-backend; .\venv\Scripts\python.exe -m uvicorn main:app --host 0.0.0.0 --port 8001 --reload'
    Write-Host "  OK Backend iniciado (8001)" -ForegroundColor Green
}

# 3. Frontend
Write-Host "[3/3] Frontend..." -ForegroundColor Yellow
$port3000 = Get-NetTCPConnection -LocalPort 3000 -ErrorAction SilentlyContinue
if ($port3000) {
    Write-Host "  OK Frontend ja rodando (3000)" -ForegroundColor Green
} else {
    Start-Process powershell -ArgumentList '-NoExit', '-File', 'C:\Users\NITRO\Documents\GitHub\Projeto\start-frontend.ps1'
    Write-Host "  OK Frontend iniciado (3000)" -ForegroundColor Green
}

# Resumo
Write-Host ""
Write-Host "=== PRONTO ===" -ForegroundColor Green
Write-Host "Frontend: http://localhost:3000" -ForegroundColor Cyan
Write-Host "Backend:  http://localhost:8001" -ForegroundColor Cyan
Write-Host "Swagger:  http://localhost:8001/docs" -ForegroundColor Cyan
Write-Host ""
