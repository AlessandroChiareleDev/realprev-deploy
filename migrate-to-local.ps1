# Script de Migração: OneDrive → Pasta Local
# Criado em: 31/01/2026
# Propósito: Mover projeto para fora do OneDrive mantendo Git/GitHub Desktop

param(
    [string]$NovaLocalizacao = "C:\Dev\Projeto"
)

Write-Host ""
Write-Host "═══════════════════════════════════════════════════════" -ForegroundColor Cyan
Write-Host "  MIGRAÇÃO: OneDrive → Pasta Local" -ForegroundColor Cyan
Write-Host "═══════════════════════════════════════════════════════" -ForegroundColor Cyan
Write-Host ""

$ProjetoAtual = "C:\Users\marco\OneDrive\Documentos\GitHub\Projeto"

# Passo 1: Verificar se projeto existe
if (-not (Test-Path $ProjetoAtual)) {
    Write-Host "❌ Projeto não encontrado em: $ProjetoAtual" -ForegroundColor Red
    exit 1
}

Write-Host "📂 Projeto atual: $ProjetoAtual" -ForegroundColor White
Write-Host "📂 Nova localização: $NovaLocalizacao" -ForegroundColor Green
Write-Host ""

# Passo 2: Criar pasta de destino
if (Test-Path $NovaLocalizacao) {
    Write-Host "⚠️  Pasta já existe: $NovaLocalizacao" -ForegroundColor Yellow
    $confirmar = Read-Host "Deseja sobrescrever? (S/N)"
    if ($confirmar -ne 'S') {
        Write-Host "❌ Migração cancelada." -ForegroundColor Red
        exit 0
    }
    Remove-Item -Recurse -Force $NovaLocalizacao -ErrorAction SilentlyContinue
}

Write-Host "📁 Criando pasta: $NovaLocalizacao..." -ForegroundColor Cyan
New-Item -ItemType Directory -Path $NovaLocalizacao -Force | Out-Null

# Passo 3: Copiar arquivos (EXCLUINDO node_modules, build, cache)
Write-Host "📦 Copiando arquivos (isso pode demorar 1-2 minutos)..." -ForegroundColor Cyan

$excludeFolders = @(
    'node_modules',
    'build',
    'dist',
    '.cache',
    '.parcel-cache',
    '__pycache__',
    '.pytest_cache',
    '.venv',
    'venv',
    'playwright-report',
    'test-results'
)

$excludeFiles = @(
    '*.log',
    '*.db',
    '*.db-wal',
    '*.db-shm'
)

# Copiar com robocopy (mais rápido e confiável)
$excludeParams = $excludeFolders | ForEach-Object { "/XD", $_ }
$excludeFilesParams = $excludeFiles | ForEach-Object { "/XF", $_ }

robocopy $ProjetoAtual $NovaLocalizacao /E /MT:8 $excludeParams $excludeFilesParams /NFL /NDL /NJH /NJS | Out-Null

if ($LASTEXITCODE -ge 8) {
    Write-Host "❌ Erro ao copiar arquivos (código: $LASTEXITCODE)" -ForegroundColor Red
    exit 1
}

Write-Host "✅ Arquivos copiados!" -ForegroundColor Green

# Passo 4: Verificar se .git foi copiado
if (Test-Path "$NovaLocalizacao\.git") {
    Write-Host "✅ Repositório Git preservado!" -ForegroundColor Green
} else {
    Write-Host "⚠️  Repositório Git não encontrado - você precisará reinicializar" -ForegroundColor Yellow
}

# Passo 5: Calcular tamanhos
$tamanhoAntigo = (Get-ChildItem $ProjetoAtual -Recurse -File -ErrorAction SilentlyContinue | 
    Measure-Object -Property Length -Sum).Sum / 1MB
$tamanhoNovo = (Get-ChildItem $NovaLocalizacao -Recurse -File -ErrorAction SilentlyContinue | 
    Measure-Object -Property Length -Sum).Sum / 1MB

Write-Host ""
Write-Host "📊 Estatísticas:" -ForegroundColor Cyan
Write-Host "  • Pasta OneDrive: $([math]::Round($tamanhoAntigo, 2)) MB" -ForegroundColor White
Write-Host "  • Pasta Local: $([math]::Round($tamanhoNovo, 2)) MB" -ForegroundColor Green
Write-Host "  • Economia: $([math]::Round($tamanhoAntigo - $tamanhoNovo, 2)) MB (sem node_modules)" -ForegroundColor Yellow
Write-Host ""

# Passo 6: Instruções finais
Write-Host "═══════════════════════════════════════════════════════" -ForegroundColor Cyan
Write-Host "  ✅ MIGRAÇÃO CONCLUÍDA!" -ForegroundColor Green
Write-Host "═══════════════════════════════════════════════════════" -ForegroundColor Cyan
Write-Host ""
Write-Host "📋 PRÓXIMOS PASSOS:" -ForegroundColor Yellow
Write-Host ""
Write-Host "1️⃣  FECHAR VS Code completamente" -ForegroundColor White
Write-Host ""
Write-Host "2️⃣  Abrir GitHub Desktop e remover repositório antigo:" -ForegroundColor White
Write-Host "    Repository → Remove → Remove (keep local files)" -ForegroundColor Gray
Write-Host ""
Write-Host "3️⃣  Adicionar novo repositório no GitHub Desktop:" -ForegroundColor White
Write-Host "    File → Add Local Repository → Browse → $NovaLocalizacao" -ForegroundColor Gray
Write-Host ""
Write-Host "4️⃣  Abrir VS Code na nova localização:" -ForegroundColor White
Write-Host "    code `"$NovaLocalizacao`"" -ForegroundColor Gray
Write-Host ""
Write-Host "5️⃣  Reinstalar dependências:" -ForegroundColor White
Write-Host "    cd $NovaLocalizacao\frontend" -ForegroundColor Gray
Write-Host "    npm install" -ForegroundColor Gray
Write-Host ""
Write-Host "6️⃣  OPCIONAL - Deletar pasta OneDrive após confirmar que tudo funciona:" -ForegroundColor White
Write-Host "    Remove-Item -Recurse -Force `"$ProjetoAtual`"" -ForegroundColor Gray
Write-Host ""
Write-Host "═══════════════════════════════════════════════════════" -ForegroundColor Cyan
Write-Host ""

# Passo 7: Perguntar se quer abrir nova pasta
$abrirVSCode = Read-Host "Deseja abrir VS Code na nova localização agora? (S/N)"
if ($abrirVSCode -eq 'S') {
    Write-Host "🚀 Abrindo VS Code em: $NovaLocalizacao" -ForegroundColor Cyan
    code "$NovaLocalizacao"
    Start-Sleep -Seconds 2
    Write-Host "✅ VS Code aberto!" -ForegroundColor Green
}

Write-Host ""
Write-Host "🎉 Migração concluída! Projeto agora está fora do OneDrive." -ForegroundColor Green
Write-Host ""
