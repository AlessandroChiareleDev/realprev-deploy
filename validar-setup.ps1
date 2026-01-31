Write-Host "
🔍 SCRIPT DE VALIDAÇÃO - Execute após configurar o GitHub Desktop
" -ForegroundColor Cyan
Write-Host "═══════════════════════════════════════════════════════════
" -ForegroundColor Cyan

# Teste 1: Verificar se estamos no diretório correto
Write-Host "1️⃣  Verificando diretório de trabalho..." -ForegroundColor Yellow
if ($PWD.Path -eq 'C:\Dev\Projeto') {
    Write-Host "   ✅ Diretório correto: C:\Dev\Projeto
" -ForegroundColor Green
} else {
    Write-Host "   ❌ Diretório incorreto: $PWD
" -ForegroundColor Red
    Write-Host "   Execute: Set-Location C:\Dev\Projeto
" -ForegroundColor Yellow
}

# Teste 2: Verificar Git
Write-Host "2️⃣  Verificando repositório Git..." -ForegroundColor Yellow
if (Test-Path .git) {
    Write-Host "   ✅ Repositório Git presente
" -ForegroundColor Green
    $remote = git remote get-url origin 2>$null
    Write-Host "   📍 Remote: $remote
" -ForegroundColor Cyan
} else {
    Write-Host "   ❌ Repositório Git não encontrado
" -ForegroundColor Red
}

# Teste 3: Verificar servidores
Write-Host "3️⃣  Verificando servidores..." -ForegroundColor Yellow
$backend = netstat -ano | findstr ':8001 LISTENING'
$frontend = netstat -ano | findstr ':3001 LISTENING'

if ($backend) {
    Write-Host "   ✅ Backend rodando: http://localhost:8001" -ForegroundColor Green
} else {
    Write-Host "   ❌ Backend não está rodando" -ForegroundColor Red
}

if ($frontend) {
    Write-Host "   ✅ Frontend rodando: http://localhost:3001" -ForegroundColor Green
} else {
    Write-Host "   ❌ Frontend não está rodando" -ForegroundColor Red
}

Write-Host "
═══════════════════════════════════════════════════════════
" -ForegroundColor Cyan
Write-Host "✨ Validação concluída! Pressione qualquer tecla para continuar..." -ForegroundColor Yellow
