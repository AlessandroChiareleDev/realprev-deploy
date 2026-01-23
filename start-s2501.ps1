# ===========================================
# Script de Gerenciamento - S-2501 RealizandoPrev
# ===========================================
# Uso:
#   .\start-s2501.ps1           - Inicia todos os serviços
#   .\start-s2501.ps1 -Build    - Reconstrói e inicia
#   .\start-s2501.ps1 -Stop     - Para todos os serviços
#   .\start-s2501.ps1 -Logs     - Mostra logs
#   .\start-s2501.ps1 -Status   - Mostra status dos containers
#   .\start-s2501.ps1 -Dev      - Modo desenvolvimento (sem Docker)
# ===========================================

param(
    [switch]$Build,
    [switch]$Stop,
    [switch]$Logs,
    [switch]$Status,
    [switch]$Dev,
    [switch]$Clean
)

$ErrorActionPreference = "Stop"
$ProjectRoot = $PSScriptRoot
$ComposeFile = Join-Path $ProjectRoot "docker-compose.s2501.yml"
$EnvFile = Join-Path $ProjectRoot ".env.s2501"

Write-Host ""
Write-Host "=========================================" -ForegroundColor Cyan
Write-Host "   RealizandoPrev S-2501 Manager" -ForegroundColor Cyan
Write-Host "=========================================" -ForegroundColor Cyan
Write-Host ""

# Verificar se Docker está rodando
function Test-Docker {
    try {
        docker info 2>&1 | Out-Null
        return $true
    } catch {
        Write-Host "❌ Docker não está rodando!" -ForegroundColor Red
        Write-Host "   Inicie o Docker Desktop primeiro." -ForegroundColor Yellow
        return $false
    }
}

# Mostrar status
if ($Status) {
    Write-Host "📊 Status dos Containers S-2501:" -ForegroundColor Yellow
    docker ps --filter "name=s2501" --format "table {{.Names}}\t{{.Status}}\t{{.Ports}}"
    Write-Host ""
    Write-Host "🔗 URLs de Acesso:" -ForegroundColor Green
    Write-Host "   Frontend: http://localhost:3001"
    Write-Host "   Backend:  http://localhost:8002"
    Write-Host "   API Docs: http://localhost:8002/docs"
    Write-Host "   MongoDB:  localhost:27020"
    exit 0
}

# Mostrar logs
if ($Logs) {
    Write-Host "📜 Logs dos Containers S-2501:" -ForegroundColor Yellow
    docker-compose -f $ComposeFile logs -f --tail=100
    exit 0
}

# Parar containers
if ($Stop) {
    Write-Host "🛑 Parando containers S-2501..." -ForegroundColor Yellow
    docker-compose -f $ComposeFile down
    Write-Host "✅ Containers parados!" -ForegroundColor Green
    exit 0
}

# Limpar tudo (volumes incluídos)
if ($Clean) {
    Write-Host "🧹 Limpando containers e volumes S-2501..." -ForegroundColor Yellow
    docker-compose -f $ComposeFile down -v --remove-orphans
    Write-Host "✅ Limpeza concluída!" -ForegroundColor Green
    exit 0
}

# Modo desenvolvimento (sem Docker)
if ($Dev) {
    Write-Host "🔧 Iniciando em modo desenvolvimento..." -ForegroundColor Yellow
    
    # Verificar se porta 8002 está livre
    $port8002 = Get-NetTCPConnection -LocalPort 8002 -ErrorAction SilentlyContinue
    if ($port8002) {
        Write-Host "⚠️  Porta 8002 já está em uso!" -ForegroundColor Yellow
    }
    
    # Iniciar backend
    Write-Host ""
    Write-Host "🚀 Iniciando Backend (porta 8002)..." -ForegroundColor Cyan
    $backendPath = Join-Path $ProjectRoot "python-backend"
    Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$backendPath'; python -m uvicorn main:app --host 0.0.0.0 --port 8002 --reload"
    
    Start-Sleep -Seconds 3
    
    # Iniciar frontend
    Write-Host "🚀 Iniciando Frontend (porta 3001)..." -ForegroundColor Cyan
    $frontendPath = Join-Path $ProjectRoot "frontend"
    Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$frontendPath'; $env:PORT=3001; $env:REACT_APP_API_URL='http://localhost:8002'; npm start"
    
    Write-Host ""
    Write-Host "✅ Serviços iniciados em modo desenvolvimento!" -ForegroundColor Green
    Write-Host ""
    Write-Host "🔗 URLs de Acesso:" -ForegroundColor Yellow
    Write-Host "   Frontend: http://localhost:3001"
    Write-Host "   Backend:  http://localhost:8002"
    Write-Host "   API Docs: http://localhost:8002/docs"
    exit 0
}

# Verificar Docker
if (-not (Test-Docker)) {
    exit 1
}

# Iniciar com ou sem build
if ($Build) {
    Write-Host "🔨 Construindo e iniciando containers S-2501..." -ForegroundColor Yellow
    docker-compose -f $ComposeFile --env-file $EnvFile up --build -d
} else {
    Write-Host "🚀 Iniciando containers S-2501..." -ForegroundColor Yellow
    docker-compose -f $ComposeFile --env-file $EnvFile up -d
}

# Aguardar serviços ficarem prontos
Write-Host ""
Write-Host "⏳ Aguardando serviços..." -ForegroundColor Yellow
Start-Sleep -Seconds 10

# Verificar saúde dos serviços
Write-Host ""
Write-Host "🔍 Verificando serviços..." -ForegroundColor Yellow

# Backend health
try {
    $health = Invoke-RestMethod -Uri "http://localhost:8002/health" -Method GET -TimeoutSec 5
    Write-Host "✅ Backend: $($health.status)" -ForegroundColor Green
} catch {
    Write-Host "⚠️  Backend: Ainda iniciando..." -ForegroundColor Yellow
}

# MongoDB
try {
    $mongoTest = docker exec s2501-mongodb mongosh --eval "db.adminCommand('ping')" 2>&1
    if ($mongoTest -match "ok") {
        Write-Host "✅ MongoDB: Conectado" -ForegroundColor Green
    }
} catch {
    Write-Host "⚠️  MongoDB: Ainda iniciando..." -ForegroundColor Yellow
}

# Frontend
try {
    $frontend = Invoke-WebRequest -Uri "http://localhost:3001" -Method GET -TimeoutSec 5 -UseBasicParsing
    if ($frontend.StatusCode -eq 200) {
        Write-Host "✅ Frontend: Online" -ForegroundColor Green
    }
} catch {
    Write-Host "⚠️  Frontend: Ainda iniciando..." -ForegroundColor Yellow
}

Write-Host ""
Write-Host "=========================================" -ForegroundColor Green
Write-Host "   🎉 S-2501 Iniciado com Sucesso!" -ForegroundColor Green
Write-Host "=========================================" -ForegroundColor Green
Write-Host ""
Write-Host "🔗 URLs de Acesso:" -ForegroundColor Cyan
Write-Host "   Frontend:  http://localhost:3001" -ForegroundColor White
Write-Host "   Backend:   http://localhost:8002" -ForegroundColor White
Write-Host "   API Docs:  http://localhost:8002/docs" -ForegroundColor White
Write-Host "   MongoDB:   localhost:27020" -ForegroundColor White
Write-Host ""
Write-Host "📝 Comandos úteis:" -ForegroundColor Yellow
Write-Host "   .\start-s2501.ps1 -Logs    # Ver logs"
Write-Host "   .\start-s2501.ps1 -Status  # Ver status"
Write-Host "   .\start-s2501.ps1 -Stop    # Parar tudo"
Write-Host ""
