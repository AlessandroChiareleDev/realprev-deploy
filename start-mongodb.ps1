# Script para iniciar MongoDB via Docker
# Sistema eSocial S-2500/S-2501

Write-Host "🚀 Iniciando MongoDB via Docker..." -ForegroundColor Cyan

# Verificar se container já existe
$existing = docker ps -a --filter "name=mongodb-s2500" --format "{{.Names}}"

if ($existing -eq "mongodb-s2500") {
    Write-Host "📦 Container mongodb-s2500 já existe. Iniciando..." -ForegroundColor Yellow
    docker start mongodb-s2500
} else {
    Write-Host "📦 Criando novo container MongoDB..." -ForegroundColor Green
    
    # Criar volume para persistência de dados
    docker volume create mongodb-s2500-data
    
    # Iniciar MongoDB na porta padrão 27017
    docker run -d `
        --name mongodb-s2500 `
        -p 27017:27017 `
        -v mongodb-s2500-data:/data/db `
        -e MONGO_INITDB_DATABASE=esocial `
        --restart unless-stopped `
        mongo:7.0
}

Write-Host ""
Write-Host "⏳ Aguardando MongoDB iniciar..." -ForegroundColor Yellow
Start-Sleep -Seconds 3

# Verificar status
$status = docker ps --filter "name=mongodb-s2500" --format "{{.Status}}"

if ($status -like "*Up*") {
    Write-Host "✅ MongoDB está rodando!" -ForegroundColor Green
    Write-Host ""
    Write-Host "📊 Informações:" -ForegroundColor Cyan
    Write-Host "   - Container: mongodb-s2500"
    Write-Host "   - Porta: 27017"
    Write-Host "   - Volume: mongodb-s2500-data"
    Write-Host "   - Connection String: mongodb://localhost:27017/esocial"
    Write-Host ""
    Write-Host "🔧 Comandos úteis:" -ForegroundColor Yellow
    Write-Host "   - Parar: docker stop mongodb-s2500"
    Write-Host "   - Logs: docker logs mongodb-s2500 -f"
    Write-Host "   - Reiniciar: docker restart mongodb-s2500"
} else {
    Write-Host "❌ Erro ao iniciar MongoDB" -ForegroundColor Red
    Write-Host "Verifique se Docker Desktop está em execução"
}
