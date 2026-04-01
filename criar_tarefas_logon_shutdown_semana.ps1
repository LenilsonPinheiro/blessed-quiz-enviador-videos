# Cria tarefa no Agendador do Windows (logon, opcional boot, opcional evento 1074).
# Segunda–sexta: 7+1. Sábado–domingo: 1+1.
# Resiliência: Register-ScheduledTask -> schtasks /XML -> atalho na pasta Iniciar do utilizador.

[CmdletBinding()]
param(
    [switch]$LogonOnly,
    [switch]$IncludeBootTrigger,
    [string]$ExportXml,
    [switch]$VerifyOnly
)

$ErrorActionPreference = 'Stop'

$TaskName = 'BlessedQuiz_MultiSource_LogOnShutdown'
$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$wrapperPath = Join-Path $scriptDir 'BlessedQuiz_wrapper_menu_por_dia.ps1'
$fallbackLnkName = 'BlessedQuiz_MultiSource_menu_dia.lnk'

if (-not (Test-Path -LiteralPath $wrapperPath)) {
    Write-Error "Arquivo ausente: $wrapperPath"
    exit 1
}

function Remove-FallbackStartupShortcut {
    $startupPath = [Environment]::GetFolderPath('Startup')
    $lnk = Join-Path $startupPath $fallbackLnkName
    if (Test-Path -LiteralPath $lnk) {
        Remove-Item -LiteralPath $lnk -Force -ErrorAction SilentlyContinue
    }
}

function Install-FallbackStartupShortcut {
    $startupPath = [Environment]::GetFolderPath('Startup')
    $lnk = Join-Path $startupPath $fallbackLnkName
    $wsh = New-Object -ComObject WScript.Shell
    $sc = $wsh.CreateShortcut($lnk)
    $sc.TargetPath = "$env:SystemRoot\System32\WindowsPowerShell\v1.0\powershell.exe"
    $sc.Arguments = "-NoProfile -ExecutionPolicy Bypass -WindowStyle Hidden -File `"$wrapperPath`""
    $sc.WorkingDirectory = $scriptDir
    $sc.Description = 'Blessed Quiz: menu por dia (reserva se a tarefa agendada falhar)'
    $sc.Save()
    return $lnk
}

function Build-TaskDefinitionCom {
    param(
        [switch]$LogonOnly,
        [switch]$IncludeBootTrigger
    )
    $service = New-Object -ComObject Schedule.Service
    $service.Connect()
    $taskDef = $service.NewTask(0)

    $taskDef.RegistrationInfo.Description = 'Blessed Quiz MultiSource: logon + desligamento; seg-sex menu 7+1, fim de semana 1+1.'
    $taskDef.RegistrationInfo.Author = 'ENVIADOR DE VIDEOS'

    $taskDef.Settings.Enabled = $true
    $taskDef.Settings.AllowDemandStart = $true
    $taskDef.Settings.StartWhenAvailable = $true
    $taskDef.Settings.DisallowStartIfOnBatteries = $false
    $taskDef.Settings.StopIfGoingOnBatteries = $false
    $taskDef.Settings.MultipleInstances = 2
    $taskDef.Settings.ExecutionTimeLimit = 'PT0S'

    $userId = [System.Security.Principal.WindowsIdentity]::GetCurrent().Name
    $principal = $taskDef.Principal
    $principal.UserId = $userId
    $principal.LogonType = 3
    $principal.RunLevel = 0

    $tLogon = $taskDef.Triggers.Create(9)
    $tLogon.Enabled = $true

    if ($IncludeBootTrigger) {
        $tBoot = $taskDef.Triggers.Create(8)
        $tBoot.Enabled = $true
        try {
            $tBoot.Delay = 'PT120S'
        } catch { }
    }

    if (-not $LogonOnly) {
        $tEvent = $taskDef.Triggers.Create(0)
        $tEvent.Enabled = $true
        $tEvent.Subscription = '<QueryList><Query Id="0" Path="System"><Select Path="System">*[System[Provider[@Name=''User32''] and EventID=1074]]</Select></Query></QueryList>'
    }

    $action = $taskDef.Actions.Create(0)
    $action.Path = "$env:SystemRoot\System32\WindowsPowerShell\v1.0\powershell.exe"
    $action.Arguments = "-NoProfile -ExecutionPolicy Bypass -WindowStyle Hidden -File `"$wrapperPath`""
    $action.WorkingDirectory = $scriptDir

    return $taskDef
}

Write-Host "=== Tarefa: $TaskName ===" -ForegroundColor Cyan
Write-Host "Wrapper: $wrapperPath" -ForegroundColor Gray
if ($LogonOnly) { Write-Host "Modo: apenas logon (sem evento de desligamento)." -ForegroundColor Yellow }
if ($IncludeBootTrigger) { Write-Host "Inclui gatilho de arranque (boot) com atraso ~2 min se suportado." -ForegroundColor Yellow }

$taskDef = Build-TaskDefinitionCom -LogonOnly:$LogonOnly -IncludeBootTrigger:$IncludeBootTrigger
$xmlOut = $taskDef.XmlText

$checks = @(
    @{ Name = 'LogonTrigger'; Ok = ($xmlOut -match 'LogonTrigger') }
)
if (-not $LogonOnly) {
    $checks += @{ Name = 'EventTrigger+1074'; Ok = ($xmlOut -match 'EventTrigger' -and $xmlOut -match '1074') }
}
if ($IncludeBootTrigger) {
    $checks += @{ Name = 'BootTrigger'; Ok = ($xmlOut -match 'BootTrigger') }
}
$checks += @{ Name = 'WrapperPath'; Ok = ($xmlOut -match [regex]::Escape('BlessedQuiz_wrapper_menu_por_dia.ps1')) }

$allOk = ($checks | ForEach-Object { $_.Ok } | Where-Object { -not $_ } | Measure-Object).Count -eq 0
foreach ($c in $checks) {
    $col = if ($c.Ok) { 'Green' } else { 'Red' }
    Write-Host ("  [{0}] {1}" -f $(if ($c.Ok) { 'OK' } else { 'FALTA' }), $c.Name) -ForegroundColor $col
}
if (-not $allOk) {
    Write-Error 'Validação do XML falhou.'
    exit 1
}

if ($ExportXml) {
    $xmlOut | Out-File -LiteralPath $ExportXml -Encoding unicode -Force
    Write-Host "XML gravado em: $ExportXml" -ForegroundColor Green
}

if ($VerifyOnly) {
    Write-Host "`nVerifyOnly: XML válido; nenhuma tarefa foi registada." -ForegroundColor Green
    exit 0
}

Get-ScheduledTask -TaskName $TaskName -ErrorAction SilentlyContinue | Unregister-ScheduledTask -Confirm:$false

$registered = $false
$lastErr = $null

try {
    Register-ScheduledTask -TaskName $TaskName -Xml $xmlOut -Force -ErrorAction Stop | Out-Null
    $registered = $true
    Write-Host "`nTarefa registada com sucesso (Register-ScheduledTask)." -ForegroundColor Green
} catch {
    $lastErr = $_
    Write-Host "`nRegister-ScheduledTask falhou: $_" -ForegroundColor Yellow
}

if (-not $registered) {
    $tmpXml = Join-Path $env:TEMP ("BlessedQuiz_task_{0}.xml" -f [guid]::NewGuid().ToString('N'))
    try {
        $xmlOut | Out-File -LiteralPath $tmpXml -Encoding unicode -Force
        schtasks.exe /Create /TN $TaskName /XML $tmpXml /F 2>&1 | Out-String | Write-Host
        if ($LASTEXITCODE -eq 0) {
            $registered = $true
            Write-Host "Tarefa registada com sucesso (schtasks /XML)." -ForegroundColor Green
        }
    } catch {
        Write-Host "schtasks /XML falhou: $_" -ForegroundColor Yellow
    } finally {
        Remove-Item -LiteralPath $tmpXml -Force -ErrorAction SilentlyContinue
    }
}

if ($registered) {
    Remove-FallbackStartupShortcut
    $fallbackXml = Join-Path $scriptDir 'BlessedQuiz_MultiSource_LogOnShutdown_export.xml'
    if (Test-Path -LiteralPath $fallbackXml) {
        Remove-Item -LiteralPath $fallbackXml -Force -ErrorAction SilentlyContinue
    }
} else {
    $fallbackXml = Join-Path $scriptDir 'BlessedQuiz_MultiSource_LogOnShutdown_export.xml'
    $xmlOut | Out-File -LiteralPath $fallbackXml -Encoding unicode -Force
    Write-Host "XML de recurso gravado em: $fallbackXml" -ForegroundColor Yellow
    try {
        $lnk = Install-FallbackStartupShortcut
        Write-Host "Fallback: atalho de logon criado em: $lnk" -ForegroundColor Cyan
        Write-Host "(Cada início de sessão executa o wrapper; não cobre desligamento nem boot do sistema.)" -ForegroundColor Gray
        Write-Host "`nInstalação parcial concluída (atalho ativo). Para tarefa completa, execute o instalador e aceite o UAC." -ForegroundColor Yellow
        exit 0
    } catch {
        Write-Host "Fallback de atalho falhou: $_" -ForegroundColor Red
    }
    Write-Host "`nResumo: sem tarefa nem atalho. Importe o XML ou execute com UAC." -ForegroundColor Yellow
    exit 1
}

Write-Host "`nVerificação:" -ForegroundColor Cyan
Get-ScheduledTask -TaskName $TaskName | Format-List TaskName, State, TaskPath
(Get-ScheduledTask -TaskName $TaskName).Triggers | Format-Table @{L = 'Type'; E = { $_.CimClass.CimClassName } }, Enabled -AutoSize

Write-Host "Teste manual: Start-ScheduledTask -TaskName '$TaskName'" -ForegroundColor Yellow
Write-Host "Remover: .\remover_tarefas_logon_shutdown_semana.ps1" -ForegroundColor Yellow
