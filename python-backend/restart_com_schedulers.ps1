# 🔄 Reiniciar Backend com Schedulers Reativados
# Execute este script para aplicar as mudanças nos schedulers

Write-Host "🔄 REINICIANDO BACKEND COM SCHEDULERS REATIVADOS" -ForegroundColor Cyan
Write-Host ""

# 1. Parar processo Python atual
Write-Host "🛑 Parando backend atual..." -ForegroundColor Yellow
$pythonProcess = Get-Process | Where-Object {$_.ProcessName -eq "python" -and $_.Path -like "*python-backend*"}

if ($pythonProcess) {
    Write-Host "   Processo encontrado: PID $($pythonProcess.Id)" -ForegroundColor Gray
    Stop-Process -Id $pythonProcess.Id -Force
    Start-Sleep -Seconds 2
    Write-Host "   ✅ Backend parado" -ForegroundColor Green
} else {
    Write-Host "   ⚠️ Nenhum processo Python encontrado" -ForegroundColor Yellow
}

# 2. Verificar mudanças aplicadas
Write-Host ""
Write-Host "📋 Verificando mudanças nos schedulers..." -ForegroundColor Yellow

$s2500Content = Get-Content "c:\Dev\Projeto\python-backend\scheduler_s2500.py" | Select-String "SCHEDULER_ENABLED"
$s5501Content = Get-Content "c:\Dev\Projeto\python-backend\scheduler_s5501.py" | Select-String "SCHEDULER_ENABLED"

Write-Host "   scheduler_s2500.py: $($s2500Content[0])" -ForegroundColor Gray
Write-Host "   scheduler_s5501.py: $($s5501Content[0])" -ForegroundColor Gray

if ($s2500Content -match "True" -and $s5501Content -match "True") {
    Write-Host "   ✅ Schedulers configurados como ATIVADOS" -ForegroundColor Green
} else {
    Write-Host "   ❌ ERRO: Schedulers ainda estão desabilitados!" -ForegroundColor Red
    Write-Host "   Execute: code c:\Dev\Projeto\python-backend\scheduler_s2500.py" -ForegroundColor Yellow
    Write-Host "   Execute: code c:\Dev\Projeto\python-backend\scheduler_s5501.py" -ForegroundColor Yellow
    exit 1
}

# 3. Iniciar backend
Write-Host ""
Write-Host "🚀 Iniciando backend com schedulers ativos..." -ForegroundColor Yellow
Write-Host ""

cd c:\Dev\Projeto\python-backend

# Iniciar em nova janela para ver logs
Start-Process pwsh -ArgumentList "-NoExit", "-Command", "cd c:\Dev\Projeto\python-backend; Write-Host '🚀 Backend Iniciando...' -ForegroundColor Cyan; python main.py"

# Aguardar inicialização
Write-Host "⏳ Aguardando inicialização do backend..." -ForegroundColor Gray
Start-Sleep -Seconds 5

# 4. Verificar se está rodando
Write-Host ""
Write-Host "🔍 Verificando status..." -ForegroundColor Yellow

$backendRunning = Test-NetConnection -ComputerName localhost -Port 8001 -InformationLevel Quiet -WarningAction SilentlyContinue

if ($backendRunning) {
    Write-Host "   ✅ Backend rodando na porta 8001" -ForegroundColor Green
    
    # Verificar schedulers via API
    Start-Sleep -Seconds 3
    
    try {
        $s2500Status = Invoke-RestMethod -Uri "http://localhost:8001/api/s2500/scheduler/status" -ErrorAction Stop
        $s5501Status = Invoke-RestMethod -Uri "http://localhost:8001/api/s5501/scheduler/status" -ErrorAction Stop
        
        Write-Host ""
        Write-Host "📊 STATUS DOS SCHEDULERS:" -ForegroundColor Cyan
        Write-Host "   S-2500: $($s2500Status.running ? '✅ ATIVO' : '❌ INATIVO')" -ForegroundColor $(if($s2500Status.running){'Green'}else{'Red'})
        Write-Host "   S-5501: $($s5501Status.running ? '✅ ATIVO' : '❌ INATIVO')" -ForegroundColor $(if($s5501Status.running){'Green'}else{'Red'})
        
        if ($s2500Status.running -and $s5501Status.running) {
            Write-Host ""
            Write-Host "🎉 SUCESSO! Todos os schedulers estão ATIVOS!" -ForegroundColor Green
            Write-Host ""
            Write-Host "📋 Próximos eventos agendados:" -ForegroundColor Cyan
            Write-Host "   S-2500: $($s2500Status.next_run)" -ForegroundColor Gray
            Write-Host "   S-5501: $($s5501Status.next_run)" -ForegroundColor Gray
        } else {
            Write-Host ""
            Write-Host "⚠️ ATENÇÃO: Alguns schedulers ainda estão inativos" -ForegroundColor Yellow
            Write-Host "   Verifique os logs: s2500_scheduler.log e s5501_scheduler.log" -ForegroundColor Gray
        }
        
    } catch {
        Write-Host "   ⚠️ Não foi possível consultar status dos schedulers via API" -ForegroundColor Yellow
        Write-Host "   Erro: $($_.Exception.Message)" -ForegroundColor Gray
        Write-Host ""
        Write-Host "   Aguarde mais alguns segundos e tente:" -ForegroundColor Yellow
        Write-Host "   Invoke-RestMethod http://localhost:8001/api/s2500/scheduler/status" -ForegroundColor Gray
        Write-Host "   Invoke-RestMethod http://localhost:8001/api/s5501/scheduler/status" -ForegroundColor Gray
    }
    
} else {
    Write-Host "   ❌ Backend não está respondendo na porta 8001" -ForegroundColor Red
    Write-Host "   Verifique a janela do terminal que abriu" -ForegroundColor Yellow
}

Write-Host ""
Write-Host "📝 Logs disponíveis:" -ForegroundColor Cyan
Write-Host "   S-2500: c:\Dev\Projeto\python-backend\s2500_scheduler.log" -ForegroundColor Gray
Write-Host "   S-5501: c:\Dev\Projeto\python-backend\s5501_scheduler.log" -ForegroundColor Gray
Write-Host ""
Write-Host "🔍 Para verificar status manualmente:" -ForegroundColor Cyan
Write-Host "   curl http://localhost:8001/api/s2500/scheduler/status" -ForegroundColor Gray
Write-Host "   curl http://localhost:8001/api/s5501/scheduler/status" -ForegroundColor Gray
Write-Host ""
