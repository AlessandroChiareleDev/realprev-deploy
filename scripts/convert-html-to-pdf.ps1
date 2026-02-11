# Converte HTML para PDF usando Chrome/Edge
param(
    [string]$HtmlFile,
    [string]$PdfFile
)

Write-Host "`n=== Convertendo HTML para PDF ===" -ForegroundColor Cyan

if (-not (Test-Path $HtmlFile)) {
    Write-Host "Erro: Arquivo não encontrado: $HtmlFile" -ForegroundColor Red
    exit 1
}

# Buscar Chrome ou Edge
$browsers = @(
    "C:\Program Files\Google\Chrome\Application\chrome.exe",
    "C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    "C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    "C:\Program Files\Microsoft\Edge\Application\msedge.exe"
)

$browser = $null
foreach ($b in $browsers) {
    if (Test-Path $b) {
        $browser = $b
        break
    }
}

if (-not $browser) {
    Write-Host "Abrindo no navegador padrão para impressão manual..." -ForegroundColor Yellow
    Write-Host "Use: Ctrl+P → Salvar como PDF" -ForegroundColor Yellow
    Start-Process $HtmlFile
    exit 0
}

Write-Host "Usando: $browser" -ForegroundColor Green

# Converter usando headless Chrome/Edge
$fullHtml = Resolve-Path $HtmlFile
$fullPdf = $PdfFile

& $browser --headless --disable-gpu --print-to-pdf="$fullPdf" "file:///$fullHtml"

if (Test-Path $fullPdf) {
    $size = [math]::Round((Get-Item $fullPdf).Length / 1KB, 2)
    Write-Host "`n✓ PDF gerado: $fullPdf ($size KB)" -ForegroundColor Green
    Start-Process $fullPdf
} else {
    Write-Host "Falha na conversão. Abrindo HTML para impressão manual..." -ForegroundColor Yellow
    Start-Process $HtmlFile
}
