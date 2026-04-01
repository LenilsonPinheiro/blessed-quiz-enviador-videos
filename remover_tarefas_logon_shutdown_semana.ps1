# Remove a tarefa agendada, entrada schtasks e atalho de fallback na pasta Iniciar.

$ErrorActionPreference = 'SilentlyContinue'
$TaskName = 'BlessedQuiz_MultiSource_LogOnShutdown'
$fallbackLnkName = 'BlessedQuiz_MultiSource_menu_dia.lnk'

Get-ScheduledTask -TaskName $TaskName | Unregister-ScheduledTask -Confirm:$false
if ($?) {
    Write-Host "Tarefa removida: $TaskName" -ForegroundColor Green
} else {
    schtasks.exe /Delete /TN $TaskName /F 2>$null | Out-Null
    if ($LASTEXITCODE -eq 0) {
        Write-Host "Tarefa removida (schtasks): $TaskName" -ForegroundColor Green
    } else {
        Write-Host "Tarefa não encontrada ou sem permissão: $TaskName" -ForegroundColor Yellow
    }
}

$lnk = Join-Path ([Environment]::GetFolderPath('Startup')) $fallbackLnkName
if (Test-Path -LiteralPath $lnk) {
    Remove-Item -LiteralPath $lnk -Force
    Write-Host "Atalho de fallback removido: $lnk" -ForegroundColor Green
}
