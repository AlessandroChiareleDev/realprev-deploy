# ========================================
# GERAR DOCUMENTOS - Sistema eSocial
# ========================================
# Uso: .\GERAR-DOCUMENTOS.ps1
#      .\GERAR-DOCUMENTOS.ps1 -Force (regenerar tudo)
# ========================================

param(
    [switch]$Force = $false
)

Write-Host "`n========================================" -ForegroundColor Cyan
Write-Host "  GERADOR DE DOCUMENTOS - eSocial" -ForegroundColor Cyan
if ($Force) {
    Write-Host "  (Modo: FORÇAR REGENERAÇÃO)" -ForegroundColor Yellow
}
Write-Host "========================================`n" -ForegroundColor Cyan

# Criar pasta se não existir
if (-not (Test-Path ".\docs\pdf")) {
    New-Item -ItemType Directory -Path ".\docs\pdf" | Out-Null
    Write-Host "✓ Pasta docs\pdf criada" -ForegroundColor Green
}

# Função para verificar se arquivo foi modificado
function Test-FileModified {
    param($SourceFile, $OutputFile)
    
    if (-not (Test-Path $OutputFile)) {
        return $true  # Arquivo de saída não existe, precisa gerar
    }
    
    $sourceTime = (Get-Item $SourceFile).LastWriteTime
    $outputTime = (Get-Item $OutputFile).LastWriteTime
    
    return $sourceTime -gt $outputTime  # Source mais recente que output
}

# Lista de documentos para converter
$documentos = @(
    @{
        Nome = "Fluxograma Completo"
        Entrada = ".\docs\FLUXOGRAMA_COMPLETO_SISTEMA.md"
        Saida = ".\docs\pdf\FLUXOGRAMA_SISTEMA.html"
    },
    @{
        Nome = "Documentação Técnica"
        Entrada = ".\docs\DOCUMENTACAO_TECNICA_ESOCIAL.md"
        Saida = ".\docs\pdf\DOCUMENTACAO_TECNICA.html"
    }
)

$sucesso = 0
$falhas = 0
$atualizados = 0
$semAlteracao = 0

foreach ($doc in $documentos) {
    Write-Host "Verificando: $($doc.Nome)..." -ForegroundColor Yellow
    
    if (-not (Test-Path $doc.Entrada)) {
        Write-Host "  ✗ Arquivo não encontrado: $($doc.Entrada)" -ForegroundColor Red
        $falhas++
        continue
    }
    
    # Verificar se precisa atualizar
    $modificado = Test-FileModified -SourceFile $doc.Entrada -OutputFile $doc.Saida
    
    if (-not $modificado -and -not $Force) {
        Write-Host "  ⏭ Sem alterações desde última geração" -ForegroundColor Gray
        $semAlteracao++
        continue
    }
    
    if (Test-Path $doc.Saida) {
        if ($Force) {
            Write-Host "  🔄 Forçando regeneração..." -ForegroundColor Magenta
        } else {
            Write-Host "  📝 Arquivo modificado - Atualizando..." -ForegroundColor Cyan
        }
        $atualizados++
    } else {
        Write-Host "  ✨ Primeira geração..." -ForegroundColor Cyan
    }
    
    try {
        # Converter usando Pandoc
        pandoc $doc.Entrada -o $doc.Saida `
            --standalone `
            --toc `
            --number-sections `
            --css=https://cdn.jsdelivr.net/npm/github-markdown-css@5/github-markdown.min.css `
            2>$null
        
        if (Test-Path $doc.Saida) {
            $tamanho = [math]::Round((Get-Item $doc.Saida).Length / 1KB, 2)
            $dataModif = (Get-Item $doc.Entrada).LastWriteTime.ToString("dd/MM/yyyy HH:mm")
            Write-Host "  ✓ Gerado: $($doc.Saida) ($tamanho KB)" -ForegroundColor Green
            Write-Host "  📅 Última modificação: $dataModif" -ForegroundColor Gray
            $sucesso++
        } else {
            Write-Host "  ✗ Falha na geração" -ForegroundColor Red
            $falhas++
        }
    } catch {
        Write-Host "  ✗ Erro: $_" -ForegroundColor Red
        $falhas++
    }
}

# Resumo
Write-Host "`n========================================" -ForegroundColor Cyan
Write-Host "  RESUMO" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan

if ($sucesso -gt 0) {
    Write-Host "✓ Gerados/Atualizados: $sucesso documento(s)" -ForegroundColor Green
}
if ($atualizados -gt 0) {
    Write-Host "📝 Atualizados: $atualizados documento(s)" -ForegroundColor Cyan
}
if ($semAlteracao -gt 0) {
    Write-Host "⏭ Sem alterações: $semAlteracao documento(s)" -ForegroundColor Gray
}
if ($falhas -gt 0) {
    Write-Host "✗ Falhas: $falhas documento(s)" -ForegroundColor Red
}

# Abrir documentos?
if ($sucesso -gt 0) {
    Write-Host "`n📂 Abrir documentos agora? (S/N): " -ForegroundColor Yellow -NoNewline
    $resposta = Read-Host
    
    if ($resposta -eq 'S' -or $resposta -eq 's') {
        foreach ($doc in $documentos) {
            if (Test-Path $doc.Saida) {
                Start-Process $doc.Saida
            }
        }
        Write-Host "`n✓ Documentos abertos no navegador!" -ForegroundColor Green
        Write-Host "`n💡 Para salvar como PDF:" -ForegroundColor Cyan
        Write-Host "  1. Ctrl + P (Imprimir)" -ForegroundColor White
        Write-Host "  2. Destino → Salvar como PDF" -ForegroundColor White
        Write-Host "  3. Salvar em: docs\pdf\" -ForegroundColor White
    }
}

Write-Host "`n📍 Documentos em: docs\pdf\" -ForegroundColor Cyan
Write-Host ""
