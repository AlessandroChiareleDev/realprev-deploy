@echo off
REM ========================================
REM GERAR DOCUMENTOS - Sistema eSocial
REM Versao Windows (duplo clique)
REM ========================================

echo.
echo ========================================
echo   GERADOR DE DOCUMENTOS - eSocial
echo ========================================
echo.

REM Executar script PowerShell
powershell.exe -ExecutionPolicy Bypass -File "%~dp0GERAR-DOCUMENTOS.ps1"

if %ERRORLEVEL% EQU 0 (
    echo.
    echo ========================================
    echo   Documentos gerados com sucesso!
    echo ========================================
) else (
    echo.
    echo ========================================
    echo   Erro na geracao
    echo ========================================
)

echo.
pause
