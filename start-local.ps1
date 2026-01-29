# ============================================================
# Script de Inicialização do Sistema eSocial (Ambiente Local)
# Versão: 2.0.0 - Sem Docker
# ============================================================

param(
    [switch]$SkipMongoDB,
    [switch]$BackendOnly,
    [switch]$FrontendOnly
)

$ErrorActionPreference = "Continue"
$Host.UI.RawUI.WindowTitle = "eSocial System Launcher"

Write-Host ""
Write-Host "╔═══════════════════════════════════════════════════════════╗" -ForegroundColor Cyan
Write-Host "║     🚀 Sistema eSocial S-2500/S-2501 - Inicialização     ║" -ForegroundColor Cyan
Write-Host "║              (Ambiente Local - Sem Docker)                ║" -ForegroundColor Cyan
Write-Host "╚═══════════════════════════════════════════════════════════╝" -ForegroundColor Cyan
Write-Host ""

# Caminhos
$ProjectRoot = "C:\Users\NITRO\Documents\GitHub\Projeto"
$BackendPath = "$ProjectRoot\python-backend"
$FrontendPath = "$ProjectRoot\frontend"
$PythonExe = "$BackendPath\venv\Scripts\python.exe"
$NpmCmd = "C:\Program Files\nodejs\npm.cmd"
$MongoshExe = "C:\Users\NITRO\AppData\Local\Programs\mongosh\mongosh.exe"

# Função para verificar porta
function Test-Port {
    param([int]$Port)
    try {
        $connection = Get-NetTCPConnection -LocalPort $Port -ErrorAction SilentlyContinue
        return $connection -ne $null
    } catch {
        return $false
    }
}

# 1. Verificar MongoDB
if (-not $SkipMongoDB -and -not $FrontendOnly) {
    Write-Host "📦 Verificando MongoDB..." -ForegroundColor Yellow
    
    $mongoService = Get-Service MongoDB -ErrorAction SilentlyContinue
    
    if ($mongoService -eq $null) {
        Write-Host "   ❌ MongoDB não instalado!" -ForegroundColor Red
        exit 1
    }
    
    if ($mongoService.Status -ne 'Running') {
        Write-Host "   ⏳ Iniciando MongoDB..." -ForegroundColor Yellow
        Start-Service MongoDB -ErrorAction SilentlyContinue
        Start-Sleep -Seconds 2
    }
    
    if ((Get-Service MongoDB).Status -eq 'Running') {
        Write-Host "   ✅ MongoDB rodando (porta 27017)" -ForegroundColor Green
        
        # Verificar conexão
        if (Test-Path $MongoshExe) {
            $pingResult = & $MongoshExe --quiet --eval "db.adminCommand('ping').ok" 2>$null
            if ($pingResult -eq "1") {
                Write-Host "   ✅ Conexão MongoDB OK" -ForegroundColor Green
            }
        }
    } else {
        Write-Host "   ❌ Falha ao iniciar MongoDB" -ForegroundColor Red
    }
}

# 2. Verificar arquivos necessários
Write-Host ""
Write-Host "📂 Verificando arquivos..." -ForegroundColor Yellow

$filesToCheck = @(
    @{Path="$PythonExe"; Name="Python venv"},
    @{Path="$BackendPath\main.py"; Name="Backend main.py"},
    @{Path="$BackendPath\.env"; Name="Backend .env"},
    @{Path="$FrontendPath\package.json"; Name="Frontend package.json"}
)

$allFilesOk = $true
foreach ($file in $filesToCheck) {
    if (Test-Path $file.Path) {
        Write-Host "   ✅ $($file.Name)" -ForegroundColor Green
    } else {
        Write-Host "   ❌ $($file.Name) não encontrado" -ForegroundColor Red
        $allFilesOk = $false
    }
}

if (-not $allFilesOk) {
    Write-Host ""
    Write-Host "❌ Arquivos necessários não encontrados. Verifique a instalação." -ForegroundColor Red
    exit 1
}

# 3. Iniciar Backend
if (-not $FrontendOnly) {
    Write-Host ""
    Write-Host "🐍 Iniciando Backend FastAPI..." -ForegroundColor Yellow
    
    if (Test-Port 8001) {
        Write-Host "   ⚠️ Porta 8001 já em uso - Backend pode já estar rodando" -ForegroundColor Yellow
    } else {
        Start-Process powershell -ArgumentList "-NoExit", "-Command", @"
`$Host.UI.RawUI.WindowTitle = 'eSocial Backend (8001)'
Write-Host '🐍 Backend FastAPI - Porta 8001' -ForegroundColor Cyan
Write-Host '================================' -ForegroundColor Cyan
cd '$BackendPath'
& '$PythonExe' -m uvicorn main:app --host 0.0.0.0 --port 8001 --reload
"@
        Write-Host "   ✅ Backend iniciado em nova janela" -ForegroundColor Green
    }
    
    # Aguardar backend
    Write-Host "   ⏳ Aguardando backend..." -ForegroundColor Yellow
    $maxRetries = 10
    $retry = 0
    while ($retry -lt $maxRetries) {
        Start-Sleep -Seconds 2
        try {
            $response = Invoke-RestMethod -Uri "http://localhost:8001/status" -TimeoutSec 2 -ErrorAction SilentlyContinue
            if ($response.status -eq "ok") {
                Write-Host "   ✅ Backend respondendo!" -ForegroundColor Green
                break
            }
        } catch {}
        $retry++
    }
}

# 4. Iniciar Frontend
if (-not $BackendOnly) {
    Write-Host ""
    Write-Host "⚛️ Iniciando Frontend React..." -ForegroundColor Yellow
    
    if (Test-Port 3000) {
        Write-Host "   ⚠️ Porta 3000 já em uso - Frontend pode já estar rodando" -ForegroundColor Yellow
    } else {
        Start-Process powershell -ArgumentList "-NoExit", "-Command", @"
`$Host.UI.RawUI.WindowTitle = 'eSocial Frontend (3000)'
Write-Host '⚛️ Frontend React - Porta 3000' -ForegroundColor Cyan
Write-Host '==============================' -ForegroundColor Cyan
cd '$FrontendPath'
& '$NpmCmd' start
"@
        Write-Host "   ✅ Frontend iniciado em nova janela" -ForegroundColor Green
    }
}

# 5. Resumo final
Write-Host ""
Write-Host "╔═══════════════════════════════════════════════════════════╗" -ForegroundColor Green
Write-Host "║              🎉 Sistema Iniciado com Sucesso!             ║" -ForegroundColor Green
Write-Host "╚═══════════════════════════════════════════════════════════╝" -ForegroundColor Green
Write-Host ""
Write-Host "   📍 URLs do Sistema:" -ForegroundColor White
Write-Host "      • Frontend:  http://localhost:3000" -ForegroundColor Cyan
Write-Host "      • Backend:   http://localhost:8001" -ForegroundColor Cyan
Write-Host "      • Swagger:   http://localhost:8001/docs" -ForegroundColor Cyan
Write-Host "      • MongoDB:   mongodb://localhost:27017" -ForegroundColor Cyan
Write-Host ""
Write-Host "   💡 Dicas:" -ForegroundColor White
Write-Host "      • Para parar: feche as janelas do terminal" -ForegroundColor Gray
Write-Host "      • Logs backend: janela 'eSocial Backend'" -ForegroundColor Gray
Write-Host "      • Logs frontend: janela 'eSocial Frontend'" -ForegroundColor Gray
Write-Host ""

# Abrir navegador
$openBrowser = Read-Host "Abrir navegador? (S/n)"
if ($openBrowser -ne "n" -and $openBrowser -ne "N") {
    Start-Sleep -Seconds 3
    Start-Process "http://localhost:3000"
}
