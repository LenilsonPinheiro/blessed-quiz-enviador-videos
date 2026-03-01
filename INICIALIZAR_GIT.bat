@echo off
chcp 65001 >nul
echo ================================================================
echo INICIALIZACAO DO REPOSITORIO GIT
echo Blessed Quiz - Enviador de Videos
echo ================================================================
echo.

cd /d "%~dp0"

echo Verificando se Git esta instalado...
git --version >nul 2>&1
if %ERRORLEVEL% NEQ 0 (
    echo ERRO: Git nao esta instalado!
    echo Por favor, instale o Git de: https://git-scm.com/
    pause
    exit /b 1
)

echo Git encontrado!
echo.

echo Verificando se ja existe um repositorio Git...
if exist ".git" (
    echo AVISO: Repositorio Git ja existe!
    echo.
    echo Opcoes:
    echo   1. Continuar e adicionar arquivos ao repositorio existente
    echo   2. Cancelar
    echo.
    set /p opcao="Escolha (1 ou 2): "
    if "!opcao!"=="2" (
        echo Operacao cancelada.
        pause
        exit /b 0
    )
) else (
    echo Inicializando novo repositorio Git...
    git init
    if %ERRORLEVEL% NEQ 0 (
        echo ERRO: Falha ao inicializar repositorio Git!
        pause
        exit /b 1
    )
    echo Repositorio Git inicializado com sucesso!
    echo.
)

echo Configurando .gitignore...
if exist ".gitignore" (
    echo .gitignore ja existe.
) else (
    echo .gitignore nao encontrado. Criando...
    echo Verifique se o arquivo .gitignore foi criado corretamente.
)

echo.
echo Adicionando arquivos ao repositorio...
git add .
if %ERRORLEVEL% NEQ 0 (
    echo ERRO: Falha ao adicionar arquivos!
    pause
    exit /b 1
)

echo.
echo Arquivos adicionados com sucesso!
echo.

echo ================================================================
echo PROXIMOS PASSOS:
echo ================================================================
echo.
echo 1. Configure o Git (se ainda nao fez):
echo    git config --global user.name "Seu Nome"
echo    git config --global user.email "seu.email@exemplo.com"
echo.
echo 2. Faca o commit inicial:
echo    git commit -m "Commit inicial: Blessed Quiz Enviador de Videos"
echo.
echo 3. Adicione o repositorio remoto (GitHub/GitLab/etc):
echo    git remote add origin https://github.com/seu-usuario/blessed-quiz-enviador.git
echo.
echo 4. Faca o push inicial:
echo    git push -u origin main
echo.
echo ================================================================
echo.

set /p fazer_commit="Deseja fazer o commit inicial agora? (S/N): "
if /i "!fazer_commit!"=="S" (
    echo.
    echo Fazendo commit inicial...
    git commit -m "Commit inicial: Blessed Quiz Enviador de Videos - Documentacao completa e sistema funcional"
    if %ERRORLEVEL% EQU 0 (
        echo.
        echo Commit realizado com sucesso!
        echo.
        echo Repositorio pronto para uso!
    ) else (
        echo.
        echo AVISO: Falha ao fazer commit. Verifique as configuracoes do Git.
    )
) else (
    echo.
    echo Commit nao realizado. Execute manualmente quando estiver pronto.
)

echo.
echo ================================================================
echo INICIALIZACAO CONCLUIDA!
echo ================================================================
echo.
pause

