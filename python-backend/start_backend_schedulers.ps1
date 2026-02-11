# 🚀 Iniciar Backend com Schedulers Ativos
# Execute: .\start_backend_schedulers.ps1

Write-Host ""
Write-Host "════════════════════════════════════════════════════════════════" -ForegroundColor Cyan
Write-Host " 🚀 INICIANDO BACKEND ESOCIAL COM SCHEDULERS ATIVOS" -ForegroundColor Green  
Write-Host "════════════════════════════════════════════════════════════════" -ForegroundColor Cyan
Write-Host ""

# Verificar configuração
Write-Host "📋 Verificando configuração dos schedulers..." -ForegroundColor Yellow
$s2500 = Select-String -Path "scheduler_s2500.py" -Pattern "SCHEDULER_ENABLED" | Select-Object -First 1
$s5501 = Select-String -Path "scheduler_s5501.py" -Pattern "SCHEDULER_ENABLED" | Select-Object -First 1

Write-Host "   $($s2500.Line.Trim())" -ForegroundColor Gray
Write-Host "   $($s5501.Line.Trim())" -ForegroundColor Gray
Write-Host ""

if ($s2500 -match "True" -and $s5501 -match "True") {
    Write-Host "✅ Schedulers configurados como ATIVOS" -ForegroundColor Green
} else {
    Write-Host "❌ ERRO: Schedulers ainda desabilitados!" -ForegroundColor Red
    exit 1
}

Write-Host ""
Write-Host "🔍 Aguarde os logs de inicialização..." -ForegroundColor Yellow
Write-Host "   Procure por:" -ForegroundColor Gray
Write-Host "   - '🚀 Scheduler S-2500 iniciado!'" -ForegroundColor Green
Write-Host "   - '🚀 Scheduler S-5501 iniciado!'" -ForegroundColor Green
Write-Host ""
Write-Host "════════════════════════════════════════════════════════════════" -ForegroundColor Cyan
Write-Host ""

# Iniciar backend (usando 'py' em vez de 'python' para compatibilidade Windows)
py main.py
