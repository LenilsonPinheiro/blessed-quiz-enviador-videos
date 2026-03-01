@echo off
chcp 65001 >nul
echo ================================================================
echo CRIANDO TAREFAS AGENDADAS - BLESSED QUIZ AUTO UPLOAD
echo ================================================================
echo.
echo IMPORTANTE: Execute este arquivo como ADMINISTRADOR!
echo Pressione qualquer tecla para continuar ou Ctrl+C para cancelar...
pause >nul

set "SCRIPT_DIR=G:\Outros computadores\DELL ALIENWARE\python\Blessed_Quiz\ENVIADOR DE VIDEOS"
set "BATCH_FILE=%SCRIPT_DIR%\executar_opcao_7_e_5.bat"
set "TASK_BASE=BlessedQuiz_AutoUpload"

echo.
echo Criando tarefa 1: Apos Login...
schtasks /Create /TN "%TASK_BASE%_AposLogin" /TR "%BATCH_FILE%" /SC ONLOGON /RL HIGHEST /F
if %ERRORLEVEL% EQU 0 (
    echo [OK] Tarefa "Apos Login" criada com sucesso!
) else (
    echo [ERRO] Falha ao criar tarefa "Apos Login"
)

echo.
echo Criando tarefa 2: Diaria 12:00...
schtasks /Create /TN "%TASK_BASE%_12h00" /TR "%BATCH_FILE%" /SC DAILY /ST 12:00 /RL HIGHEST /F
if %ERRORLEVEL% EQU 0 (
    echo [OK] Tarefa "12:00" criada com sucesso!
) else (
    echo [ERRO] Falha ao criar tarefa "12:00"
)

echo.
echo Criando tarefa 3: Diaria 15:55...
schtasks /Create /TN "%TASK_BASE%_15h55" /TR "%BATCH_FILE%" /SC DAILY /ST 15:55 /RL HIGHEST /F
if %ERRORLEVEL% EQU 0 (
    echo [OK] Tarefa "15:55" criada com sucesso!
) else (
    echo [ERRO] Falha ao criar tarefa "15:55"
)

echo.
echo ================================================================
echo RESUMO
echo ================================================================
echo.
echo Verificando tarefas criadas...
schtasks /Query /TN "%TASK_BASE%_AposLogin" 2>nul && echo [OK] Tarefa Apos Login existe
schtasks /Query /TN "%TASK_BASE%_12h00" 2>nul && echo [OK] Tarefa 12:00 existe
schtasks /Query /TN "%TASK_BASE%_15h55" 2>nul && echo [OK] Tarefa 15:55 existe
echo.
echo ================================================================
echo Tarefas criadas! Verifique no Agendador de Tarefas do Windows.
echo ================================================================
pause

