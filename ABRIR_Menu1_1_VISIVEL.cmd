@echo off
chcp 65001 >nul
title Blessed Quiz — Menu 1+1
cd /d "%~dp0"
echo === Blessed Quiz (menu 1 + 1) ===
set "PWSH=C:\Program Files\PowerShell\7\pwsh.exe"
if exist "%PWSH%" (
  "%PWSH%" -NoProfile -ExecutionPolicy Bypass -NoLogo -File "%~dp0Menu1_1_Aqui.ps1"
) else (
  "%SystemRoot%\System32\WindowsPowerShell\v1.0\powershell.exe" -NoProfile -ExecutionPolicy Bypass -File "%~dp0Menu1_1_Aqui.ps1"
)
echo.
echo Codigo de saida: %ERRORLEVEL%
pause
exit /b %ERRORLEVEL%
