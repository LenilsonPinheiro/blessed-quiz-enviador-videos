@echo off
chcp 65001 >nul
echo ================================================================
echo CRIACAO AUTOMATICA DE TAREFAS AGENDADAS COM ELEVACAO
echo ================================================================
echo.

:: Verificar se ja esta executando como admin
net session >nul 2>&1
if %errorlevel% == 0 (
    echo Executando como Administrador...
    goto :criar_tarefas
)

:: Tentar elevar privilegios
echo Solicitando privilegios de Administrador...
powershell -Command "Start-Process '%~f0' -Verb RunAs"
exit /b

:criar_tarefas
cd /d "G:\Outros computadores\DELL ALIENWARE\python\Blessed_Quiz\ENVIADOR DE VIDEOS"

set "BATCH_FILE=executar_opcao_7_e_5.bat"
set "TASK_BASE=BlessedQuiz_AutoUpload"

echo.
echo Criando tarefa 1: Apos Login...
schtasks /Delete /TN "%TASK_BASE%_AposLogin" /F 2>nul
schtasks /Create /TN "%TASK_BASE%_AposLogin" /TR "%CD%\%BATCH_FILE%" /SC ONLOGON /RL HIGHEST /F
if %ERRORLEVEL% EQU 0 (
    echo [OK] Tarefa Apos Login criada!
    set /a SUCCESS+=1
) else (
    echo [ERRO] Falha ao criar tarefa Apos Login
)

echo.
echo Criando tarefa 2: Diaria 12:00...
schtasks /Delete /TN "%TASK_BASE%_12h00" /F 2>nul
schtasks /Create /TN "%TASK_BASE%_12h00" /TR "%CD%\%BATCH_FILE%" /SC DAILY /ST 12:00 /RL HIGHEST /F
if %ERRORLEVEL% EQU 0 (
    echo [OK] Tarefa 12:00 criada!
    set /a SUCCESS+=1
) else (
    echo [ERRO] Falha ao criar tarefa 12:00
)

echo.
echo Criando tarefa 3: Diaria 15:55...
schtasks /Delete /TN "%TASK_BASE%_15h55" /F 2>nul
schtasks /Create /TN "%TASK_BASE%_15h55" /TR "%CD%\%BATCH_FILE%" /SC DAILY /ST 15:55 /RL HIGHEST /F
if %ERRORLEVEL% EQU 0 (
    echo [OK] Tarefa 15:55 criada!
    set /a SUCCESS+=1
) else (
    echo [ERRO] Falha ao criar tarefa 15:55
)

echo.
echo ================================================================
echo RESUMO
echo ================================================================
echo Tarefas criadas: %SUCCESS%/3
echo.

if %SUCCESS% EQU 3 (
    echo TODAS AS TAREFAS FORAM CRIADAS COM SUCESSO!
    echo.
    echo Verificando tarefas...
    schtasks /Query /TN "%TASK_BASE%_AposLogin" 2>nul && echo [OK] Tarefa Apos Login existe
    schtasks /Query /TN "%TASK_BASE%_12h00" 2>nul && echo [OK] Tarefa 12:00 existe
    schtasks /Query /TN "%TASK_BASE%_15h55" 2>nul && echo [OK] Tarefa 15:55 existe
) else (
    echo ALGUMAS TAREFAS NAO FORAM CRIADAS.
    echo Verifique os erros acima.
)

echo.
echo ================================================================
pause

