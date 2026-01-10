# ============================================================================
# start.ps1 - Script de Inicialização RealizandoPrev
# ============================================================================
# 
# Uso:
#   .\start.ps1              # Iniciar todos os serviços
#   .\start.ps1 -Build       # Rebuild e iniciar
#   .\start.ps1 -Stop        # Parar todos os serviços
#   .\start.ps1 -Logs        # Ver logs
#   .\start.ps1 -Status      # Ver status dos containers
#
# ============================================================================

param(
    [switch]$Build,
    [switch]$Stop,
    [switch]$Logs,
    [switch]$Status,
    [switch]$Dev
)

$ProjectName = "realizandoprev"

Write-Host "============================================" -ForegroundColor Cyan
Write-Host " RealizandoPrev - Sistema S-2500/S-2501" -ForegroundColor Cyan
Write-Host "============================================" -ForegroundColor Cyan
Write-Host ""

# Verificar se Docker está instalado
if (-not (Get-Command docker -ErrorAction SilentlyContinue)) {
    Write-Host "ERRO: Docker não está instalado!" -ForegroundColor Red
    Write-Host "Instale o Docker Desktop: https://www.docker.com/products/docker-desktop" -ForegroundColor Yellow
    exit 1
}

# Verificar se Docker está rodando
$dockerStatus = docker info 2>&1
if ($LASTEXITCODE -ne 0) {
    Write-Host "ERRO: Docker não está rodando!" -ForegroundColor Red
    Write-Host "Inicie o Docker Desktop e tente novamente." -ForegroundColor Yellow
    exit 1
}

if ($Stop) {
    Write-Host "Parando todos os servicos..." -ForegroundColor Yellow
    docker-compose -p $ProjectName down
    Write-Host "Servicos parados!" -ForegroundColor Green
    exit 0
}

if ($Status) {
    Write-Host "Status dos containers:" -ForegroundColor Yellow
    docker-compose -p $ProjectName ps
    Write-Host ""
    Write-Host "Logs recentes:" -ForegroundColor Yellow
    docker-compose -p $ProjectName logs --tail=20
    exit 0
}

if ($Logs) {
    Write-Host "Mostrando logs (Ctrl+C para sair)..." -ForegroundColor Yellow
    docker-compose -p $ProjectName logs -f
    exit 0
}

if ($Dev) {
    Write-Host "Modo DESENVOLVIMENTO (sem Docker)" -ForegroundColor Magenta
    Write-Host ""
    Write-Host "Iniciando MongoDB via Docker..." -ForegroundColor Yellow
    docker-compose -p $ProjectName up -d mongodb
    
    Write-Host ""
    Write-Host "Aguardando MongoDB ficar pronto..." -ForegroundColor Yellow
    Start-Sleep -Seconds 5
    
    Write-Host ""
    Write-Host "Para iniciar o backend manualmente:" -ForegroundColor Cyan
    Write-Host "  cd python-backend" -ForegroundColor White
    Write-Host "  python -m uvicorn main:app --port 8001 --reload" -ForegroundColor White
    
    Write-Host ""
    Write-Host "Para iniciar o frontend manualmente:" -ForegroundColor Cyan
    Write-Host "  cd frontend" -ForegroundColor White
    Write-Host "  npm start" -ForegroundColor White
    
    exit 0
}

# Iniciar serviços
if ($Build) {
    Write-Host "Reconstruindo e iniciando servicos..." -ForegroundColor Yellow
    docker-compose -p $ProjectName up --build -d
} else {
    Write-Host "Iniciando servicos..." -ForegroundColor Yellow
    docker-compose -p $ProjectName up -d
}

# Aguardar serviços ficarem prontos
Write-Host ""
Write-Host "Aguardando servicos ficarem prontos..." -ForegroundColor Yellow
Start-Sleep -Seconds 10

# Verificar status
Write-Host ""
Write-Host "Status dos containers:" -ForegroundColor Cyan
docker-compose -p $ProjectName ps

Write-Host ""
Write-Host "============================================" -ForegroundColor Green
Write-Host " Sistema iniciado com sucesso!" -ForegroundColor Green
Write-Host "============================================" -ForegroundColor Green
Write-Host ""
Write-Host " URLs disponiveis:" -ForegroundColor Cyan
Write-Host "   Frontend:  http://localhost:3000" -ForegroundColor White
Write-Host "   Backend:   http://localhost:8001" -ForegroundColor White
Write-Host "   API Docs:  http://localhost:8001/docs" -ForegroundColor White
Write-Host "   MongoDB:   mongodb://localhost:27017" -ForegroundColor White
Write-Host ""
Write-Host " Comandos uteis:" -ForegroundColor Cyan
Write-Host "   .\start.ps1 -Logs    # Ver logs" -ForegroundColor White
Write-Host "   .\start.ps1 -Status  # Ver status" -ForegroundColor White
Write-Host "   .\start.ps1 -Stop    # Parar tudo" -ForegroundColor White
Write-Host ""
