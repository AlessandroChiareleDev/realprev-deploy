# Instalação Pandoc - Método Direto
$ErrorActionPreference = "Continue"

Write-Host "`n=== Instalando Pandoc ===" -ForegroundColor Cyan

# URL da versão estável
$version = "3.1.11.1"
$url = "https://github.com/jgm/pandoc/releases/download/$version/pandoc-$version-windows-x86_64.msi"
$installer = "$env:TEMP\pandoc-installer.msi"

try {
    Write-Host "Baixando Pandoc $version..." -ForegroundColor Yellow
    Invoke-WebRequest -Uri $url -OutFile $installer -UseBasicParsing
    
    Write-Host "Instalando..." -ForegroundColor Yellow
    Start-Process msiexec.exe -ArgumentList "/i `"$installer`" /quiet /norestart" -Wait
    
    Write-Host "Limpando..." -ForegroundColor Yellow
    Remove-Item $installer -Force -ErrorAction SilentlyContinue
    
    # Atualizar PATH
    $env:Path = [System.Environment]::GetEnvironmentVariable("Path","Machine") + ";" + [System.Environment]::GetEnvironmentVariable("Path","User")
    
    Write-Host "`n✓ Instalação concluída!" -ForegroundColor Green
    Write-Host "Aguardando PATH atualizar..." -ForegroundColor Yellow
    Start-Sleep -Seconds 3
    
} catch {
    Write-Host "Erro: $_" -ForegroundColor Red
    exit 1
}
