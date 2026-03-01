@echo off
chcp 65001 >nul
echo ================================================================
echo EXECUTANDO TESTES COMPLETOS DO SISTEMA
echo ================================================================
echo.

cd /d "G:\Outros computadores\DELL ALIENWARE\python\Blessed_Quiz\ENVIADOR DE VIDEOS"

echo [1/2] Testando autenticacao Google/YouTube...
echo.
python test_google_login.py
if %ERRORLEVEL% NEQ 0 (
    echo.
    echo ERRO: Teste de autenticacao falhou!
    pause
    exit /b 1
)

echo.
echo ================================================================
echo.

echo [2/2] Executando testes completos do sistema...
echo.
python test_completo_sistema.py
if %ERRORLEVEL% NEQ 0 (
    echo.
    echo ERRO: Alguns testes falharam!
    pause
    exit /b 1
)

echo.
echo ================================================================
echo TODOS OS TESTES CONCLUIDOS!
echo ================================================================
pause

