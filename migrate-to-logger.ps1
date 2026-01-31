# Script para migrar console.log para logger
# Uso: .\migrate-to-logger.ps1 -FilePath "caminho/arquivo.js"

param(
    [Parameter(Mandatory=$true)]
    [string]$FilePath
)

if (-not (Test-Path $FilePath)) {
    Write-Error "Arquivo não encontrado: $FilePath"
    exit 1
}

Write-Host "🔄 Migrando console.log para logger em: $FilePath" -ForegroundColor Cyan

$content = Get-Content $FilePath -Raw

# Contador de substituições
$logCount = ([regex]::Matches($content, "console\.log\(")).Count
$warnCount = ([regex]::Matches($content, "console\.warn\(")).Count
$debugCount = ([regex]::Matches($content, "console\.debug\(")).Count

Write-Host "📊 Encontrados:" -ForegroundColor Yellow
Write-Host "  - console.log: $logCount" -ForegroundColor White
Write-Host "  - console.warn: $warnCount" -ForegroundColor White
Write-Host "  - console.debug: $debugCount" -ForegroundColor White

# Verificar se já tem import do logger
$hasLoggerImport = $content -match "import\s+logger\s+from\s+['\"](\.\.\/)+utils\/logger['\"]"

if (-not $hasLoggerImport) {
    Write-Host "➕ Adicionando import do logger..." -ForegroundColor Green
    
    # Encontrar a última linha de import
    $lines = $content -split "`n"
    $lastImportIndex = -1
    
    for ($i = 0; $i -lt $lines.Length; $i++) {
        if ($lines[$i] -match "^import\s+") {
            $lastImportIndex = $i
        }
    }
    
    if ($lastImportIndex -ge 0) {
        # Descobrir quantos ../ são necessários
        $filePath = $FilePath -replace '\\', '/'
        $depth = ($filePath -split '/src/')[1] -split '/' | Where-Object { $_ -ne '' } | Measure-Object | Select-Object -ExpandProperty Count
        $relativePath = '../' * ($depth - 1) + 'utils/logger'
        
        $importLine = "import logger from '$relativePath';"
        $lines = @($lines[0..$lastImportIndex]) + $importLine + @($lines[($lastImportIndex + 1)..($lines.Length - 1)])
        $content = $lines -join "`n"
    }
}

# Substituir console.log por logger.log
$content = $content -replace 'console\.log\(', 'logger.log('
$content = $content -replace 'console\.warn\(', 'logger.warn('
$content = $content -replace 'console\.debug\(', 'logger.log('

# Manter console.error como está (erros sempre logam)

# Salvar arquivo
Set-Content $FilePath -Value $content -NoNewline

Write-Host "✅ Migração concluída!" -ForegroundColor Green
Write-Host "📝 Total de substituições: $($logCount + $warnCount + $debugCount)" -ForegroundColor Cyan
Write-Host ""
Write-Host "💡 Para ativar logs de debug:" -ForegroundColor Yellow
Write-Host "   Edite .env.local e configure REACT_APP_DEBUG_MODE=true" -ForegroundColor White
