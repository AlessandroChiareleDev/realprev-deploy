# ============================================================================
# Script: Calcular Hash SHA-512
# Descrição: Gera hash SHA-512 do arquivo ZIP para registro INPI
# Autor: Sistema eSocial S-2500/S-2501
# Data: 12/02/2026
# ============================================================================

Write-Host "`n============================================" -ForegroundColor Cyan
Write-Host "  CALCULAR HASH SHA-512 PARA INPI" -ForegroundColor Cyan
Write-Host "  Sistema eSocial S-2500/S-2501" -ForegroundColor Cyan
Write-Host "============================================`n" -ForegroundColor Cyan

# Arquivo a ser hasheado
$ZipFile = "C:\Dev\Projeto\Registro no INPI\sistema-esocial-s2500-s2501.zip"
$HashOutputFile = "C:\Dev\Projeto\Registro no INPI\hash-sha512.txt"

# Verificar se arquivo ZIP existe
if (!(Test-Path $ZipFile)) {
    Write-Host "❌ ERRO: Arquivo ZIP não encontrado!" -ForegroundColor Red
    Write-Host "`n   Caminho esperado:" -ForegroundColor Yellow
    Write-Host "   $ZipFile" -ForegroundColor White
    Write-Host "`n   Execute primeiro: .\gerar-pacote-inpi.ps1`n" -ForegroundColor Yellow
    exit 1
}

# Obter informações do arquivo
$FileInfo = Get-Item $ZipFile
$FileSizeMB = $FileInfo.Length / 1MB

Write-Host "📄 Arquivo: $($FileInfo.Name)" -ForegroundColor Cyan
Write-Host "📏 Tamanho: $("{0:N2}" -f $FileSizeMB) MB" -ForegroundColor Cyan
Write-Host "📅 Data de Modificação: $($FileInfo.LastWriteTime.ToString("dd/MM/yyyy HH:mm:ss"))" -ForegroundColor Cyan
Write-Host "`n🔐 Calculando hash SHA-512..." -ForegroundColor Yellow
Write-Host "   (Isso pode levar alguns segundos...)`n" -ForegroundColor Gray

# Calcular hash SHA-512
try {
    $HashOutput = certutil -hashfile $ZipFile SHA512 2>&1
    
    if ($LASTEXITCODE -ne 0) {
        throw "Erro ao executar certutil"
    }
    
    # Extrair apenas o hash (segunda linha do output)
    $HashLines = $HashOutput -split "`r`n"
    $Hash = ""
    
    foreach ($Line in $HashLines) {
        # Pular linhas de cabeçalho e rodapé
        if ($Line -match "^[a-fA-F0-9]{64,}$") {
            $Hash += $Line.Trim()
        }
    }
    
    if ($Hash -eq "") {
        throw "Hash não encontrado no output"
    }
    
    Write-Host "✅ Hash calculado com sucesso!`n" -ForegroundColor Green
    
    # Formatar hash em blocos de 16 caracteres para melhor legibilidade
    Write-Host "============================================" -ForegroundColor Cyan
    Write-Host "  HASH SHA-512" -ForegroundColor Cyan
    Write-Host "============================================" -ForegroundColor Cyan
    
    for ($i = 0; $i -lt $Hash.Length; $i += 64) {
        $Block = $Hash.Substring($i, [Math]::Min(64, $Hash.Length - $i))
        Write-Host $Block -ForegroundColor Yellow
    }
    
    Write-Host "============================================`n" -ForegroundColor Cyan
    
    # Salvar em arquivo
    $OutputContent = @"
============================================
HASH SHA-512 - REGISTRO INPI
Sistema eSocial S-2500/S-2501
============================================

Arquivo: $($FileInfo.Name)
Tamanho: $("{0:N2}" -f $FileSizeMB) MB
Data de Geração: $(Get-Date -Format "dd/MM/yyyy HH:mm:ss")
Algoritmo: SHA-512

--------------------------------------------
HASH:
--------------------------------------------

$Hash

--------------------------------------------

INSTRUÇÕES:
1. Copie o hash acima
2. Abra o arquivo: 03-RESUMO-HASH.md
3. Cole no campo "Hash SHA-512"
4. Salve o arquivo

VERIFICAÇÃO:
Para verificar novamente, execute:
certutil -hashfile "$($FileInfo.Name)" SHA512

============================================
"@
    
    Set-Content -Path $HashOutputFile -Value $OutputContent -Encoding UTF8
    
    Write-Host "💾 Hash salvo em: hash-sha512.txt" -ForegroundColor Green
    
    # Copiar hash para clipboard (se disponível)
    try {
        Set-Clipboard -Value $Hash
        Write-Host "📋 Hash copiado para área de transferência!" -ForegroundColor Green
    } catch {
        # Clipboard não disponível (comum em ambiente sem GUI)
    }
    
    Write-Host "`n📋 Próximos passos:" -ForegroundColor Yellow
    Write-Host "  1. Abrir arquivo: 03-RESUMO-HASH.md" -ForegroundColor White
    Write-Host "  2. Colar o hash no campo indicado" -ForegroundColor White
    Write-Host "  3. Preencher demais informações" -ForegroundColor White
    Write-Host "  4. Converter para PDF antes de enviar ao INPI" -ForegroundColor White
    
    Write-Host "`n============================================`n" -ForegroundColor Cyan
    
} catch {
    Write-Host "❌ ERRO ao calcular hash: $_" -ForegroundColor Red
    Write-Host "`n   Possíveis causas:" -ForegroundColor Yellow
    Write-Host "   - Comando 'certutil' não disponível" -ForegroundColor White
    Write-Host "   - Arquivo ZIP corrompido" -ForegroundColor White
    Write-Host "   - Permissões insuficientes" -ForegroundColor White
    Write-Host "`n   Tente calcular manualmente:" -ForegroundColor Yellow
    Write-Host "   certutil -hashfile `"$ZipFile`" SHA512`n" -ForegroundColor White
    exit 1
}
