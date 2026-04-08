@echo off
REM Silencioso (segundo plano). Caminho do projeto — ajuste se mudar de disco/pasta.
set "PROJ=g:\Outros computadores\DELL ALIENWARE\python\PROJETO Blessed_Quiz\ENVIADOR DE VIDEOS"
set "PS1=%PROJ%\atalho_silencioso_menu_7_1.ps1"
if not exist "%PS1%" (
    echo Ficheiro nao encontrado: %PS1%
    pause
    exit /b 1
)
cd /d "%PROJ%"
"%SystemRoot%\System32\WindowsPowerShell\v1.0\powershell.exe" -NoProfile -ExecutionPolicy Bypass -WindowStyle Hidden -File "%PS1%"
exit /b 0
