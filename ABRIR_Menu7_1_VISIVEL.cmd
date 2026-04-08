@echo off
chcp 65001 >nul
title Blessed Quiz — Menu 7+1
cd /d "%~dp0"
echo.
echo === Blessed Quiz (menu 7 + 1) ===
echo Pasta: %CD%
echo.

set "PWSH=C:\Program Files\PowerShell\7\pwsh.exe"
if exist "%PWSH%" (
  "%PWSH%" -NoProfile -ExecutionPolicy Bypass -NoLogo -File "%~dp0Menu7_1_Aqui.ps1"
) else (
  "%SystemRoot%\System32\WindowsPowerShell\v1.0\powershell.exe" -NoProfile -ExecutionPolicy Bypass -File "%~dp0Menu7_1_Aqui.ps1"
)

set ERR=%ERRORLEVEL%
echo.
echo Codigo de saida: %ERR%
pause
exit /b %ERR%
