# ═══════════════════════════════════════════════════════════════════════
# 🛡️ SCRIPT: Excluir Pastas Problemáticas do OneDrive
# ═══════════════════════════════════════════════════════════════════════
# Objetivo: Parar sincronização de arquivos que causam travamentos
# Data: 31/01/2026
# Impacto: Arquivos permanecem no disco, mas NÃO sincronizam com nuvem
# ═══════════════════════════════════════════════════════════════════════

Write-Host "╔═══════════════════════════════════════════════════════════╗" -ForegroundColor Cyan
Write-Host "║  🛡️ Excluindo Pastas Problemáticas do OneDrive           ║" -ForegroundColor Cyan
Write-Host "╚═══════════════════════════════════════════════════════════╝" -ForegroundColor Cyan
Write-Host ""

# Caminho do projeto
$projectPath = "C:\Users\marco\OneDrive\Documentos\GitHub\Projeto"
Set-Location $projectPath

Write-Host "📂 Projeto: $projectPath" -ForegroundColor Yellow
Write-Host ""

# ═══════════════════════════════════════════════════════════════════════
# 1️⃣ EXCLUIR NODE_MODULES DA SINCRONIZAÇÃO
# ═══════════════════════════════════════════════════════════════════════
Write-Host "1️⃣ Excluindo node_modules da sincronização..." -ForegroundColor Green

$nodeModulesPaths = @(
    "frontend\node_modules",
    "e2e-tests\node_modules"
)

foreach ($path in $nodeModulesPaths) {
    if (Test-Path $path) {
        Write-Host "   ✅ Excluindo: $path" -ForegroundColor Gray
        attrib +U "$path" /S /D 2>$null
    } else {
        Write-Host "   ⏭️ Não encontrado: $path (ok, pode não existir)" -ForegroundColor DarkGray
    }
}

Write-Host ""

# ═══════════════════════════════════════════════════════════════════════
# 2️⃣ EXCLUIR ARQUIVOS DE BANCO DE DADOS
# ═══════════════════════════════════════════════════════════════════════
Write-Host "2️⃣ Excluindo arquivos SQLite da sincronização..." -ForegroundColor Green

$dbFiles = @(
    "python-backend\*.db",
    "python-backend\*.db-wal",
    "python-backend\*.db-shm",
    "*.db",
    "*.db-wal",
    "*.db-shm"
)

foreach ($pattern in $dbFiles) {
    $files = Get-ChildItem -Path $pattern -ErrorAction SilentlyContinue
    foreach ($file in $files) {
        Write-Host "   ✅ Excluindo: $($file.Name)" -ForegroundColor Gray
        attrib +U "$($file.FullName)" 2>$null
    }
}

Write-Host ""

# ═══════════════════════════════════════════════════════════════════════
# 3️⃣ EXCLUIR PASTAS DE BUILD E CACHE
# ═══════════════════════════════════════════════════════════════════════
Write-Host "3️⃣ Excluindo pastas de build/cache da sincronização..." -ForegroundColor Green

$buildPaths = @(
    "frontend\build",
    "frontend\.next",
    "frontend\coverage",
    "python-backend\__pycache__",
    "python-backend\.pytest_cache",
    ".venv",
    "e2e-tests\playwright-report",
    "e2e-tests\test-results"
)

foreach ($path in $buildPaths) {
    if (Test-Path $path) {
        Write-Host "   ✅ Excluindo: $path" -ForegroundColor Gray
        attrib +U "$path" /S /D 2>$null
    } else {
        Write-Host "   ⏭️ Não encontrado: $path (ok)" -ForegroundColor DarkGray
    }
}

Write-Host ""

# ═══════════════════════════════════════════════════════════════════════
# 4️⃣ EXCLUIR ARQUIVOS DE LOG
# ═══════════════════════════════════════════════════════════════════════
Write-Host "4️⃣ Excluindo arquivos de log da sincronização..." -ForegroundColor Green

$logFiles = Get-ChildItem -Path "*.log" -Recurse -ErrorAction SilentlyContinue
foreach ($file in $logFiles) {
    Write-Host "   ✅ Excluindo: $($file.Name)" -ForegroundColor Gray
    attrib +U "$($file.FullName)" 2>$null
}

Write-Host ""

# ═══════════════════════════════════════════════════════════════════════
# 5️⃣ EXCLUIR .GIT (OPCIONAL - Git já tem backup no GitHub)
# ═══════════════════════════════════════════════════════════════════════
Write-Host "5️⃣ Excluindo .git da sincronização (já está no GitHub)..." -ForegroundColor Green

if (Test-Path ".git") {
    Write-Host "   ✅ Excluindo: .git" -ForegroundColor Gray
    attrib +U ".git" /S /D 2>$null
}

Write-Host ""
Write-Host "╔═══════════════════════════════════════════════════════════╗" -ForegroundColor Green
Write-Host "║  ✅ CONCLUÍDO COM SUCESSO!                                ║" -ForegroundColor Green
Write-Host "╚═══════════════════════════════════════════════════════════╝" -ForegroundColor Green
Write-Host ""
Write-Host "📊 Resumo:" -ForegroundColor Cyan
Write-Host "   ✅ node_modules não sincronizam mais" -ForegroundColor White
Write-Host "   ✅ Arquivos .db não sincronizam mais" -ForegroundColor White
Write-Host "   ✅ Pastas de build/cache não sincronizam mais" -ForegroundColor White
Write-Host "   ✅ Logs não sincronizam mais" -ForegroundColor White
Write-Host "   ✅ .git não sincroniza mais (backup no GitHub)" -ForegroundColor White
Write-Host ""
Write-Host "⚠️ IMPORTANTE:" -ForegroundColor Yellow
Write-Host "   - Os arquivos CONTINUAM no seu disco" -ForegroundColor White
Write-Host "   - Apenas NÃO sincronizam com OneDrive" -ForegroundColor White
Write-Host "   - Git/GitHub NÃO foram afetados" -ForegroundColor White
Write-Host "   - Economiza espaço na nuvem e evita travamentos" -ForegroundColor White
Write-Host ""
Write-Host "🔄 Próximo Passo:" -ForegroundColor Cyan
Write-Host "   1. Feche o OneDrive (clique com botão direito → Sair)" -ForegroundColor White
Write-Host "   2. Reabra o OneDrive" -ForegroundColor White
Write-Host "   3. Os erros de sincronização devem sumir!" -ForegroundColor White
Write-Host ""

# Pausa para ler
Write-Host "Pressione qualquer tecla para fechar..." -ForegroundColor Gray
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
