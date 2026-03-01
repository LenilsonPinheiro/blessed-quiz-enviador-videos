<#
.SYNOPSIS
    Agenda a execução de um script Python no Agendador de Tarefas do Windows.

.DESCRIPTION
    Este script PowerShell cria e registra uma tarefa no Agendador de Tarefas do Windows
    para executar um programa ou script Python de forma recorrente e automática.

    Ele foi projetado para ser facilmente adaptável. Você pode alterar as variáveis na
    seção 'ÁREA DE CONFIGURAÇÃO' para agendar qualquer outro programa.

.NOTES
    Autor: Gemini
    Versão: 2.0
    Instruções:
    1. Altere as variáveis na 'ÁREA DE CONFIGURAÇÃO' conforme necessário.
    2. Abra o PowerShell como Administrador.
    3. Navegue até a pasta onde este script está salvo.
    4. Execute o script com o comando: .\agendar_enviador.ps1
#>

# ===================================================================================
# ============================ ÁREA DE CONFIGURAÇÃO =================================
# ===================================================================================
# Altere as variáveis abaixo para adaptar este agendador para qualquer outro programa.

# --- Variáveis Principais da Tarefa ---

# O nome que a tarefa terá no Agendador de Tarefas do Windows.
# Use um nome descritivo e sem espaços ou caracteres especiais.
$TaskName = "Enviador_Automatico_Youtube"

# Uma descrição detalhada do que a tarefa faz. Isso aparecerá no Agendador de Tarefas.
$TaskDescription = "Executa o script de envio de vídeos para o YouTube a cada hora e na inicialização."

# --- Variáveis do Programa a ser Executado ---

# O caminho completo para o executável do programa que você quer agendar.
# Para um script Python, geralmente usamos "python.exe" ou "pythonw.exe".
# Se o python não estiver no PATH do sistema, você deve colocar o caminho completo.
# Exemplo: "C:\Users\SeuUsuario\AppData\Local\Programs\Python\Python39\python.exe"
$ExecutablePath = "python.exe"

# Os argumentos que serão passados para o executável.
# Para um script Python, este é o caminho completo para o seu arquivo .py.
$ScriptArguments = "g:\Outros computadores\DELL ALIENWARE\python\Blessed_Quiz\ENVIADOR DE VIDEOS\BlessedQuizz_Short_youtube_sender_Choicer_V26.py"

# O diretório de trabalho da tarefa.
# É MUITO IMPORTANTE definir isso para a pasta onde o seu script está.
# Isso garante que o script encontre quaisquer outros arquivos (config.json, .log, etc.) que ele precise.
$WorkingDirectory = "g:\Outros computadores\DELL ALIENWARE\python\Blessed_Quiz\ENVIADOR DE VIDEOS"

# ===================================================================================
# ======================= FIM DA ÁREA DE CONFIGURAÇÃO ===============================
# ===================================================================================
# A partir daqui, o script usa as variáveis acima para construir e registrar a tarefa.
# Não é necessário alterar nada abaixo desta linha para um uso normal.
# ===================================================================================


# --- ETAPA 1: Definir a Ação da Tarefa ---
# A "Ação" é o que a tarefa realmente faz. Neste caso, ela executa um programa.
Write-Host "1. Definindo a ação da tarefa..." -ForegroundColor Cyan

# O comando 'New-ScheduledTaskAction' cria o objeto de ação.
# -Execute: O programa a ser executado (definido em $ExecutablePath).
# -Argument: Os argumentos para o programa (definido em $ScriptArguments).
# -WorkingDirectory: O diretório onde o programa será iniciado (definido em $WorkingDirectory).
$Action = New-ScheduledTaskAction -Execute $ExecutablePath -Argument $ScriptArguments -WorkingDirectory $WorkingDirectory


# --- ETAPA 2: Definir os Gatilhos da Tarefa ---
# Os "Gatilhos" (Triggers) são as condições que fazem a tarefa iniciar (ex: em um horário específico, na inicialização, etc.).
Write-Host "2. Definindo os gatilhos de execução..." -ForegroundColor Cyan

# Gatilho 1: Execução recorrente a cada hora.
# 'New-ScheduledTaskTrigger' cria um gatilho.
# -Once: Define que a base do gatilho é um evento único (que então se repetirá).
# -At ((Get-Date).AddMinutes(1)): Define que a primeira execução ocorrerá 1 minuto a partir de agora.
# -RepetitionInterval (New-TimeSpan -Hours 1): Define que, após a primeira execução, a tarefa deve se repetir a cada 1 hora. A repetição é infinita por padrão.
$HourlyTrigger = New-ScheduledTaskTrigger -Once -At ((Get-Date).AddMinutes(1)) -RepetitionInterval (New-TimeSpan -Hours 1)

# Gatilho 2: Execução na inicialização do sistema.
# -AtStartup: Um gatilho simples que dispara a tarefa sempre que o computador é ligado.
$StartupTrigger = New-ScheduledTaskTrigger -AtStartup


# --- ETAPA 3: Definir as Configurações e o Principal da Tarefa ---
Write-Host "3. Definindo as configurações avançadas..." -ForegroundColor Cyan

# O "Principal" define o contexto de segurança no qual a tarefa é executada.
# -UserId "$env:USERDOMAIN\$env:USERNAME": Executa como o usuário atual.
#   Isso é necessário para que a tarefa tenha acesso a recursos do usuário, como drives de rede mapeados (G:).
# -RunLevel Highest: Executa a tarefa com os privilégios mais altos (equivalente a "Executar como Administrador").
# Ao registrar, pode ser necessário digitar sua senha para permitir que a tarefa rode quando você não estiver logado.
$Principal = New-ScheduledTaskPrincipal -UserId "$env:USERDOMAIN\$env:USERNAME" -RunLevel Highest

# As "Configurações" definem o comportamento adicional da tarefa.
# 'New-ScheduledTaskSettingsSet' cria um conjunto de configurações.
# -AllowStartIfOnBatteries: Permite que a tarefa inicie mesmo que o computador esteja usando apenas a bateria.
# -DontStopIfGoingOnBatteries: Impede que a tarefa seja interrompida se o notebook for desconectado da tomada.
# -StartWhenAvailable: Se o computador estava desligado no horário de uma execução, a tarefa será executada assim que ele for ligado.
# -ExecutionTimeLimit (New-TimeSpan -Hours 2): Define um tempo máximo de 2 horas para a tarefa. Se ela demorar mais, será forçada a parar.
# -MultipleInstances IgnoreNew: Se a tarefa for disparada novamente enquanto uma instância já está rodando, a nova instância será ignorada.
$Settings = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -StartWhenAvailable -ExecutionTimeLimit (New-TimeSpan -Hours 2) -MultipleInstances IgnoreNew


# --- ETAPA 4: Registrar a Tarefa no Windows ---
# Este bloco de código junta todas as partes (Ação, Gatilhos, Configurações) e cria a tarefa.
Write-Host "4. Registrando a tarefa no Agendador do Windows..." -ForegroundColor Cyan

# O bloco 'try...catch' é uma boa prática para lidar com erros que possam ocorrer.
try {
    # Primeiro, tentamos remover qualquer tarefa antiga com o mesmo nome para evitar conflitos.
    # 'Get-ScheduledTask' busca a tarefa.
    # '-ErrorAction SilentlyContinue' impede que um erro seja mostrado se a tarefa não existir.
    # '|' (pipe) envia o resultado para 'Unregister-ScheduledTask', que remove a tarefa.
    # '-Confirm:$false' faz com que a remoção seja automática, sem pedir confirmação.
    Get-ScheduledTask -TaskName $TaskName -ErrorAction SilentlyContinue | Unregister-ScheduledTask -Confirm:$false

    Write-Host "Registrando a tarefa agendada '$TaskName'..." -ForegroundColor Yellow

    # Finalmente, 'Register-ScheduledTask' cria a nova tarefa.
    # Ele recebe todas as variáveis que criamos nas etapas anteriores.
    # O resultado da criação da tarefa é exibido na tela.
    Register-ScheduledTask -TaskName $TaskName -Description $TaskDescription -Action $Action -Trigger $HourlyTrigger, $StartupTrigger -Principal $Principal -Settings $Settings

    Write-Host ""
    Write-Host "Tarefa '$TaskName' registrada com sucesso!" -ForegroundColor Green
    Write-Host "Para verificar, abra o 'Agendador de Tarefas' no menu Iniciar."
} catch {
    # Se qualquer comando dentro do bloco 'try' falhar, o código dentro do 'catch' será executado.
    Write-Host "Ocorreu um erro ao registrar a tarefa agendada:" -ForegroundColor Red
    # A variável '$_' contém o erro que ocorreu. Nós exibimos a mensagem de erro.
    Write-Host $_.Exception.Message -ForegroundColor Red
}
