# ============================================================================
# Script: Gerar Pacote para Registro INPI
# Descrição: Cria arquivo ZIP com código-fonte limpo para registro no INPI
# Autor: Sistema eSocial S-2500/S-2501
# Data: 12/02/2026
# ============================================================================

Write-Host "`n============================================" -ForegroundColor Cyan
Write-Host "  GERAR PACOTE PARA REGISTRO INPI" -ForegroundColor Cyan
Write-Host "  Sistema eSocial S-2500/S-2501" -ForegroundColor Cyan
Write-Host "============================================`n" -ForegroundColor Cyan

# Configurações
$ProjectRoot = "C:\Dev\Projeto"
$TempFolder = "C:\Dev\Projeto\Registro no INPI\temp-inpi"
$OutputZip = "C:\Dev\Projeto\Registro no INPI\sistema-esocial-s2500-s2501.zip"
$MaxSizeMB = 50

# Verificar se pasta do projeto existe
if (!(Test-Path $ProjectRoot)) {
    Write-Host "❌ ERRO: Pasta do projeto não encontrada: $ProjectRoot" -ForegroundColor Red
    exit 1
}

# Criar pasta temporária limpa
Write-Host "📁 Criando pasta temporária..." -ForegroundColor Yellow
if (Test-Path $TempFolder) {
    Remove-Item -Recurse -Force $TempFolder
}
New-Item -ItemType Directory -Path $TempFolder | Out-Null

# Pastas e arquivos essenciais para incluir
$IncludePaths = @(
    "frontend\src",
    "frontend\public",
    "frontend\index.html",
    "frontend\package.json",
    "frontend\vite.config.js",
    "frontend\.eslintrc.cjs",
    "frontend\README.md",
    "python-backend\*.py",
    "python-backend\requirements.txt",
    "python-backend\README.md",
    "e2e-tests\tests",
    "e2e-tests\playwright.config.js",
    "e2e-tests\package.json",
    "docs\*.md",
    "scripts\*.ps1",
    "scripts\*.py",
    "README.md",
    "docker-compose.yml",
    "GUIA_INSTALACAO_COMPLETO.md"
)

# Padrões de exclusão (regex)
$ExcludePatterns = @(
    "node_modules",
    "__pycache__",
    "\.venv",
    "venv",
    "env",
    "\.env",
    "dist",
    "build",
    "\.git",
    "\.vscode",
    "\.idea",
    "\.pytest_cache",
    "\.coverage",
    "\.log$",
    "\.pyc$",
    "\.pyo$",
    "\.pyd$",
    "\.db$",
    "\.sqlite$",
    "\.pfx$",
    "\.pem$",
    "\.key$",
    "test-results",
    "playwright-report"
)

Write-Host "📦 Copiando arquivos essenciais...`n" -ForegroundColor Yellow

# Copiar arquivos
foreach ($Path in $IncludePaths) {
    $FullPath = Join-Path $ProjectRoot $Path
    
    # Se contém wildcard (*)
    if ($Path -like "*`**") {
        $ParentPath = Split-Path $Path -Parent
        $Pattern = Split-Path $Path -Leaf
        
        if (Test-Path (Join-Path $ProjectRoot $ParentPath)) {
            $Files = Get-ChildItem -Path (Join-Path $ProjectRoot $ParentPath) -Filter $Pattern -File
            foreach ($File in $Files) {
                $RelativePath = $File.FullName.Replace($ProjectRoot, "").TrimStart("\")
                $DestPath = Join-Path $TempFolder $RelativePath
                $DestDir = Split-Path $DestPath -Parent
                
                if (!(Test-Path $DestDir)) {
                    New-Item -ItemType Directory -Path $DestDir -Force | Out-Null
                }
                
                Copy-Item -Path $File.FullName -Destination $DestPath -Force
                Write-Host "  ✅ $RelativePath" -ForegroundColor Green
            }
        }
    }
    # Se é diretório
    elseif (Test-Path $FullPath -PathType Container) {
        $RelativePath = $Path
        $DestPath = Join-Path $TempFolder $RelativePath
        
        # Criar diretório destino
        if (!(Test-Path $DestPath)) {
            New-Item -ItemType Directory -Path $DestPath -Force | Out-Null
        }
        
        # Copiar recursivamente, excluindo padrões
        Get-ChildItem -Path $FullPath -Recurse -File | ForEach-Object {
            $ShouldExclude = $false
            foreach ($Pattern in $ExcludePatterns) {
                if ($_.FullName -match $Pattern) {
                    $ShouldExclude = $true
                    break
                }
            }
            
            if (!$ShouldExclude) {
                $FileRelativePath = $_.FullName.Replace($ProjectRoot, "").TrimStart("\")
                $FileDestPath = Join-Path $TempFolder $FileRelativePath
                $FileDestDir = Split-Path $FileDestPath -Parent
                
                if (!(Test-Path $FileDestDir)) {
                    New-Item -ItemType Directory -Path $FileDestDir -Force | Out-Null
                }
                
                Copy-Item -Path $_.FullName -Destination $FileDestPath -Force
            }
        }
        Write-Host "  ✅ $RelativePath\" -ForegroundColor Green
    }
    # Se é arquivo
    elseif (Test-Path $FullPath -PathType Leaf) {
        $RelativePath = $Path
        $DestPath = Join-Path $TempFolder $RelativePath
        $DestDir = Split-Path $DestPath -Parent
        
        if (!(Test-Path $DestDir)) {
            New-Item -ItemType Directory -Path $DestDir -Force | Out-Null
        }
        
        Copy-Item -Path $FullPath -Destination $DestPath -Force
        Write-Host "  ✅ $RelativePath" -ForegroundColor Green
    }
}

# Criar arquivo README-INPI.txt na raiz do pacote
$ReadmeContent = @"
============================================
SISTEMA ESOCIAL S-2500/S-2501
Registro INPI - Código-Fonte
============================================

Data de Geração: $(Get-Date -Format "dd/MM/yyyy HH:mm:ss")
Versão: 1.0.0

CONTEÚDO DESTE PACOTE:
----------------------

1. frontend/
   Código-fonte do frontend (React 18 + Vite + Material-UI)
   
2. python-backend/
   Código-fonte do backend (FastAPI + Python)
   
3. e2e-tests/
   Testes end-to-end (Playwright)
   
4. docs/
   Documentação técnica do sistema
   
5. scripts/
   Scripts auxiliares de administração
   
6. Arquivos raiz:
   - README.md (descrição geral do projeto)
   - docker-compose.yml (configuração de containers)
   - GUIA_INSTALACAO_COMPLETO.md (guia de instalação)

OBSERVAÇÕES:
------------

- Este pacote contém APENAS o código-fonte essencial
- Dependências (node_modules, .venv) foram removidas
  Para instalá-las: npm install (frontend) e pip install -r requirements.txt (backend)
- Dados sensíveis foram removidos (.env, certificados, senhas)
- Arquivos de build/dist foram excluídos

INSTALAÇÃO:
-----------

Consulte o arquivo GUIA_INSTALACAO_COMPLETO.md na raiz deste pacote.

TECNOLOGIAS:
------------

Frontend:
  - React 18.2.0
  - Material-UI 5.x
  - Vite 5.x
  - Axios

Backend:
  - Python 3.11+
  - FastAPI 0.109+
  - MongoDB 7.x

AUTOR:
------

[Nome do Titular]
[Data de Criação]

REGISTRO INPI:
--------------

Número do Pedido: BR __ ____ ______-_
Data do Depósito: ___/___/2026

============================================
"@

Set-Content -Path (Join-Path $TempFolder "README-INPI.txt") -Value $ReadmeContent -Encoding UTF8

Write-Host "`n📊 Calculando tamanho..." -ForegroundColor Yellow

# Calcular tamanho da pasta temp
$TempSize = (Get-ChildItem -Path $TempFolder -Recurse | Measure-Object -Property Length -Sum).Sum / 1MB

Write-Host "  Tamanho total: $("{0:N2}" -f $TempSize) MB" -ForegroundColor Cyan

# Verificar se excede limite
if ($TempSize -gt $MaxSizeMB) {
    Write-Host "`n⚠️  AVISO: Tamanho excede 50 MB!" -ForegroundColor Red
    Write-Host "  Tamanho atual: $("{0:N2}" -f $TempSize) MB" -ForegroundColor Red
    Write-Host "  Limite INPI: $MaxSizeMB MB" -ForegroundColor Red
    Write-Host "`n  Sugestões:" -ForegroundColor Yellow
    Write-Host "  1. Remover arquivos de documentação menos essenciais" -ForegroundColor White
    Write-Host "  2. Remover testes E2E (opcional)" -ForegroundColor White
    Write-Host "  3. Comprimir mais com 7-Zip" -ForegroundColor White
    Write-Host "`n  Continuar mesmo assim? (S/N): " -ForegroundColor Yellow -NoNewline
    $Continue = Read-Host
    if ($Continue -ne "S" -and $Continue -ne "s") {
        Write-Host "`n❌ Operação cancelada." -ForegroundColor Red
        Remove-Item -Recurse -Force $TempFolder
        exit 1
    }
}

# Remover ZIP antigo se existir
if (Test-Path $OutputZip) {
    Write-Host "`n🗑️  Removendo ZIP anterior..." -ForegroundColor Yellow
    Remove-Item -Force $OutputZip
}

# Criar arquivo ZIP
Write-Host "`n📦 Criando arquivo ZIP..." -ForegroundColor Yellow
try {
    Compress-Archive -Path "$TempFolder\*" -DestinationPath $OutputZip -CompressionLevel Optimal
    Write-Host "  ✅ ZIP criado com sucesso!" -ForegroundColor Green
} catch {
    Write-Host "  ❌ ERRO ao criar ZIP: $_" -ForegroundColor Red
    Remove-Item -Recurse -Force $TempFolder
    exit 1
}

# Limpar pasta temporária
Write-Host "`n🧹 Limpando arquivos temporários..." -ForegroundColor Yellow
Remove-Item -Recurse -Force $TempFolder

# Verificar tamanho do ZIP
$ZipSize = (Get-Item $OutputZip).Length / 1MB
Write-Host "`n============================================" -ForegroundColor Green
Write-Host "  ✅ PACOTE CRIADO COM SUCESSO!" -ForegroundColor Green
Write-Host "============================================" -ForegroundColor Green
Write-Host "`n📄 Arquivo: sistema-esocial-s2500-s2501.zip" -ForegroundColor Cyan
Write-Host "📏 Tamanho: $("{0:N2}" -f $ZipSize) MB" -ForegroundColor Cyan
Write-Host "📍 Local: $OutputZip" -ForegroundColor Cyan

if ($ZipSize -gt $MaxSizeMB) {
    Write-Host "`n⚠️  ATENÇÃO: Tamanho excede limite do INPI (50 MB)!" -ForegroundColor Red
} else {
    Write-Host "`n✅ Tamanho dentro do limite do INPI (< 50 MB)" -ForegroundColor Green
}

Write-Host "`n📋 Próximos passos:" -ForegroundColor Yellow
Write-Host "  1. Calcular hash SHA-512: .\calcular-hash.ps1" -ForegroundColor White
Write-Host "  2. Preencher arquivo: 03-RESUMO-HASH.md" -ForegroundColor White
Write-Host "  3. Protocolar no site do INPI" -ForegroundColor White

Write-Host "`n============================================`n" -ForegroundColor Cyan
