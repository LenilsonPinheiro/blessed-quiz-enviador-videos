@echo off
cd /d "%~dp0"
set "PWSH=C:\Program Files\PowerShell\7\pwsh.exe"
if exist "%PWSH%" (
  "%PWSH%" -NoProfile -ExecutionPolicy Bypass -File "%~dp0atalho_silencioso_menu_1_1.ps1" -ShowWindow
) else (
  "%SystemRoot%\System32\WindowsPowerShell\v1.0\powershell.exe" -NoProfile -ExecutionPolicy Bypass -File "%~dp0atalho_silencioso_menu_1_1.ps1" -ShowWindow
)
exit /b %ERRORLEVEL%
