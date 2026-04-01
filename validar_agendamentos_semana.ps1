# Validação local (sem registar tarefas): wrapper + XML do agendador.

$ErrorActionPreference = 'Stop'
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location -LiteralPath $here

Write-Host '--- Wrapper -TestOnly ---' -ForegroundColor Cyan
& (Join-Path $here 'BlessedQuiz_wrapper_menu_por_dia.ps1') -TestOnly
if ($LASTEXITCODE -ne 0) { throw "Wrapper TestOnly exit $LASTEXITCODE" }

Write-Host "`n--- criar_tarefas_logon_shutdown_semana -VerifyOnly (3 variantes) ---" -ForegroundColor Cyan
& (Join-Path $here 'criar_tarefas_logon_shutdown_semana.ps1') -VerifyOnly
& (Join-Path $here 'criar_tarefas_logon_shutdown_semana.ps1') -VerifyOnly -LogonOnly
& (Join-Path $here 'criar_tarefas_logon_shutdown_semana.ps1') -VerifyOnly -IncludeBootTrigger

Write-Host "`n--- instalar_agendamentos_com_boot_e_shutdown -VerifyOnly ---" -ForegroundColor Cyan
& (Join-Path $here 'instalar_agendamentos_com_boot_e_shutdown.ps1') -VerifyOnly

Write-Host "`nTodas as validações locais passaram." -ForegroundColor Green
Write-Host 'Para criar a tarefa: PowerShell (admin) > .\instalar_agendamentos_com_boot_e_shutdown.ps1' -ForegroundColor Yellow
