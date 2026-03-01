# -*- coding: utf-8 -*-
# Script PowerShell para criar tarefas agendadas no Windows
# Executa o script Python com opção 7 e depois opção 5

$ErrorActionPreference = "Stop"

# Configurações
$scriptPath = "G:\Outros computadores\DELL ALIENWARE\python\Blessed_Quiz\ENVIADOR DE VIDEOS\BlessedQuizz_Short_youtube_sender_Choicer_V26.py"
$pythonPath = "C:\Users\lenil\AppData\Local\Programs\Python\Python313\python.exe"
$workingDir = "G:\Outros computadores\DELL ALIENWARE\python\Blessed_Quiz\ENVIADOR DE VIDEOS"
$taskNameBase = "BlessedQuiz_AutoUpload"

# Verificar se o script existe
if (-not (Test-Path $scriptPath)) {
    Write-Host "ERRO: Script nao encontrado em: $scriptPath" -ForegroundColor Red
    exit 1
}

# Verificar se o Python existe
if (-not (Test-Path $pythonPath)) {
    Write-Host "ERRO: Python nao encontrado em: $pythonPath" -ForegroundColor Red
    exit 1
}

Write-Host "`n=== CRIANDO TAREFAS AGENDADAS ===" -ForegroundColor Cyan
Write-Host "Script: $scriptPath" -ForegroundColor Yellow
Write-Host "Python: $pythonPath`n" -ForegroundColor Yellow

# Função para criar tarefa agendada
function Criar-Tarefa {
    param(
        [string]$NomeTarefa,
        [string]$Descricao,
        [string]$Horario,
        [string]$TriggerType
    )
    
    Write-Host "Criando tarefa: $NomeTarefa" -ForegroundColor Green
    Write-Host "  Descricao: $Descricao" -ForegroundColor Gray
    Write-Host "  Horario: $Horario" -ForegroundColor Gray
    Write-Host "  Tipo: $TriggerType`n" -ForegroundColor Gray
    
    # Remover tarefa existente se houver
    $existingTask = Get-ScheduledTask -TaskName $NomeTarefa -ErrorAction SilentlyContinue
    if ($existingTask) {
        Write-Host "  Removendo tarefa existente..." -ForegroundColor Yellow
        Unregister-ScheduledTask -TaskName $NomeTarefa -Confirm:$false -ErrorAction SilentlyContinue
    }
    
    # Criar ação (executar Python com o script)
    $action = New-ScheduledTaskAction -Execute $pythonPath -Argument "`"$scriptPath`"" -WorkingDirectory $workingDir
    
    # Criar trigger baseado no tipo
    $trigger = $null
    if ($TriggerType -eq "Login") {
        # Trigger: Após login do usuário
        $trigger = New-ScheduledTaskTrigger -AtLogOn
        $trigger.UserId = $env:USERNAME
    }
    elseif ($TriggerType -eq "Horario") {
        # Trigger: Horário específico diário
        $trigger = New-ScheduledTaskTrigger -Daily -At $Horario
    }
    
    # Configurações da tarefa
    $settings = New-ScheduledTaskSettingsSet `
        -AllowStartIfOnBatteries `
        -DontStopIfGoingOnBatteries `
        -StartWhenAvailable `
        -RunOnlyIfNetworkAvailable `
        -RestartCount 3 `
        -RestartInterval (New-TimeSpan -Minutes 5)
    
    # Criar principal (usuário atual com privilégios mais altos)
    $principal = New-ScheduledTaskPrincipal -UserId $env:USERNAME -LogonType Interactive -RunLevel Highest
    
    # Registrar tarefa
    try {
        Register-ScheduledTask `
            -TaskName $NomeTarefa `
            -Action $action `
            -Trigger $trigger `
            -Settings $settings `
            -Principal $principal `
            -Description $Descricao `
            -Force | Out-Null
        
        Write-Host "  ✓ Tarefa criada com sucesso!`n" -ForegroundColor Green
        return $true
    }
    catch {
        Write-Host "  ✗ Erro ao criar tarefa: $_`n" -ForegroundColor Red
        return $false
    }
}

# Criar arquivo batch temporário que executa as opções 7 e 5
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
    Write-Host "Arquivo batch criado: $batchFile" -ForegroundColor Green
}
catch {
    Write-Host "ERRO ao criar arquivo batch: $_" -ForegroundColor Red
    exit 1
}

# Atualizar ação para usar o batch file
$action = New-ScheduledTaskAction -Execute "cmd.exe" -Argument "/c `"$batchFile`"" -WorkingDirectory $workingDir

# Criar tarefas agendadas

# 1. Tarefa após login
$success1 = Criar-Tarefa `
    -NomeTarefa "${taskNameBase}_AposLogin" `
    -Descricao "Executa Blessed Quiz Upload (Opcao 7 e 5) apos login do usuario" `
    -Horario "" `
    -TriggerType "Login"

# 2. Tarefa às 12:00
$success2 = Criar-Tarefa `
    -NomeTarefa "${taskNameBase}_12h00" `
    -Descricao "Executa Blessed Quiz Upload (Opcao 7 e 5) diariamente as 12:00" `
    -Horario "12:00" `
    -TriggerType "Horario"

# 3. Tarefa às 15:55
$success3 = Criar-Tarefa `
    -NomeTarefa "${taskNameBase}_15h55" `
    -Descricao "Executa Blessed Quiz Upload (Opcao 7 e 5) diariamente as 15:55" `
    -Horario "15:55" `
    -TriggerType "Horario"

# Resumo
Write-Host "`n{'='*80}" -ForegroundColor Cyan
Write-Host "RESUMO DAS TAREFAS CRIADAS" -ForegroundColor Cyan
Write-Host "{'='*80}`n" -ForegroundColor Cyan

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

Write-Host "`nPara visualizar as tarefas criadas, execute:" -ForegroundColor Yellow
Write-Host "  Get-ScheduledTask -TaskName '${taskNameBase}*'" -ForegroundColor White
Write-Host "`nPara remover as tarefas, execute:" -ForegroundColor Yellow
Write-Host "  Get-ScheduledTask -TaskName '${taskNameBase}*' | Unregister-ScheduledTask -Confirm:`$false" -ForegroundColor White
Write-Host "`n{'='*80}`n" -ForegroundColor Cyan

