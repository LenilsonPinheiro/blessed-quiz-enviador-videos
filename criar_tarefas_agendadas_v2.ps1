# Script PowerShell para criar tarefas agendadas usando schtasks.exe
# Executa o script Python com opção 7 e depois opção 5

$ErrorActionPreference = "Stop"

# Configurações
$scriptPath = "G:\Outros computadores\DELL ALIENWARE\python\Blessed_Quiz\ENVIADOR DE VIDEOS\BlessedQuizz_Short_youtube_sender_Choicer_V26.py"
$pythonPath = "C:\Users\lenil\AppData\Local\Programs\Python\Python313\python.exe"
$workingDir = "G:\Outros computadores\DELL ALIENWARE\python\Blessed_Quiz\ENVIADOR DE VIDEOS"
$taskNameBase = "BlessedQuiz_AutoUpload"

Write-Host "`n=== CRIANDO TAREFAS AGENDADAS (v2) ===" -ForegroundColor Cyan
Write-Host "Script: $scriptPath" -ForegroundColor Yellow
Write-Host "Python: $pythonPath`n" -ForegroundColor Yellow

# Criar arquivo batch que executa as opções 7 e 5
$batchFile = Join-Path $workingDir "executar_opcao_7_e_5.bat"
$batchContent = @"
@echo off
chcp 65001 >nul
cd /d "$workingDir"
echo 7 > input.txt
echo 5 >> input.txt
"$pythonPath" "$scriptPath" < input.txt
del input.txt
"@

try {
    $batchContent | Out-File -FilePath $batchFile -Encoding UTF8 -Force
    Write-Host "✓ Arquivo batch criado: $batchFile" -ForegroundColor Green
}
catch {
    Write-Host "✗ ERRO ao criar arquivo batch: $_" -ForegroundColor Red
    exit 1
}

# Função para criar tarefa usando schtasks.exe
function Criar-TarefaSchtasks {
    param(
        [string]$NomeTarefa,
        [string]$Descricao,
        [string]$Horario,
        [string]$TriggerType
    )
    
    Write-Host "`nCriando tarefa: $NomeTarefa" -ForegroundColor Green
    Write-Host "  Descricao: $Descricao" -ForegroundColor Gray
    Write-Host "  Horario: $Horario" -ForegroundColor Gray
    
    # Remover tarefa existente se houver
    $existingTask = schtasks /Query /TN $NomeTarefa 2>$null
    if ($LASTEXITCODE -eq 0) {
        Write-Host "  Removendo tarefa existente..." -ForegroundColor Yellow
        schtasks /Delete /TN $NomeTarefa /F 2>$null | Out-Null
    }
    
    # Construir comando schtasks baseado no tipo
    $cmd = ""
    if ($TriggerType -eq "Login") {
        # Trigger: Após login
        $cmd = "schtasks /Create /TN `"$NomeTarefa`" /TR `"$batchFile`" /SC ONLOGON /RL HIGHEST /F"
    }
    elseif ($TriggerType -eq "Horario") {
        # Trigger: Horário específico diário
        $timeParts = $Horario.Split(':')
        $hour = $timeParts[0]
        $minute = $timeParts[1]
        $cmd = "schtasks /Create /TN `"$NomeTarefa`" /TR `"$batchFile`" /SC DAILY /ST $Horario /RL HIGHEST /F"
    }
    
    # Executar comando
    try {
        $result = Invoke-Expression $cmd 2>&1
        if ($LASTEXITCODE -eq 0) {
            Write-Host "  ✓ Tarefa criada com sucesso!" -ForegroundColor Green
            
            # Adicionar descrição usando PowerShell (se possível)
            try {
                $task = Get-ScheduledTask -TaskName $NomeTarefa -ErrorAction SilentlyContinue
                if ($task) {
                    $task.Description = $Descricao
                    Set-ScheduledTask -TaskName $NomeTarefa -Description $Descricao -ErrorAction SilentlyContinue | Out-Null
                }
            } catch {
                # Ignorar erro de descrição
            }
            
            return $true
        } else {
            Write-Host "  ✗ Erro ao criar tarefa: $result" -ForegroundColor Red
            return $false
        }
    }
    catch {
        Write-Host "  ✗ Erro ao executar comando: $_" -ForegroundColor Red
        return $false
    }
}

# Criar tarefas agendadas

# 1. Tarefa após login
$success1 = Criar-TarefaSchtasks `
    -NomeTarefa "${taskNameBase}_AposLogin" `
    -Descricao "Executa Blessed Quiz Upload (Opcao 7 e 5) apos login do usuario" `
    -Horario "" `
    -TriggerType "Login"

# 2. Tarefa às 12:00
$success2 = Criar-TarefaSchtasks `
    -NomeTarefa "${taskNameBase}_12h00" `
    -Descricao "Executa Blessed Quiz Upload (Opcao 7 e 5) diariamente as 12:00" `
    -Horario "12:00" `
    -TriggerType "Horario"

# 3. Tarefa às 15:55
$success3 = Criar-TarefaSchtasks `
    -NomeTarefa "${taskNameBase}_15h55" `
    -Descricao "Executa Blessed Quiz Upload (Opcao 7 e 5) diariamente as 15:55" `
    -Horario "15:55" `
    -TriggerType "Horario"

# Resumo
Write-Host "`n" -NoNewline
Write-Host ("=" * 80) -ForegroundColor Cyan
Write-Host "RESUMO DAS TAREFAS CRIADAS" -ForegroundColor Cyan
Write-Host ("=" * 80) -ForegroundColor Cyan
Write-Host ""

if ($success1) {
    Write-Host "✓ Tarefa 1: Apos Login - CRIADA" -ForegroundColor Green
} else {
    Write-Host "✗ Tarefa 1: Apos Login - FALHOU" -ForegroundColor Red
}

if ($success2) {
    Write-Host "✓ Tarefa 2: Diaria 12:00 - CRIADA" -ForegroundColor Green
} else {
    Write-Host "✗ Tarefa 2: Diaria 12:00 - FALHOU" -ForegroundColor Red
}

if ($success3) {
    Write-Host "✓ Tarefa 3: Diaria 15:55 - CRIADA" -ForegroundColor Green
} else {
    Write-Host "✗ Tarefa 3: Diaria 15:55 - FALHOU" -ForegroundColor Red
}

Write-Host ""
Write-Host "Para visualizar as tarefas criadas:" -ForegroundColor Yellow
Write-Host "  schtasks /Query /TN ${taskNameBase}_AposLogin" -ForegroundColor White
Write-Host "  schtasks /Query /TN ${taskNameBase}_12h00" -ForegroundColor White
Write-Host "  schtasks /Query /TN ${taskNameBase}_15h55" -ForegroundColor White
Write-Host ""
Write-Host "Para remover as tarefas:" -ForegroundColor Yellow
Write-Host "  schtasks /Delete /TN ${taskNameBase}_AposLogin /F" -ForegroundColor White
Write-Host "  schtasks /Delete /TN ${taskNameBase}_12h00 /F" -ForegroundColor White
Write-Host "  schtasks /Delete /TN ${taskNameBase}_15h55 /F" -ForegroundColor White
Write-Host ""
Write-Host ("=" * 80) -ForegroundColor Cyan
Write-Host ""

