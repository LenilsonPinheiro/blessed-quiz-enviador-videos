# Wrapper para o Agendador de Tarefas: escolhe menus conforme o dia da semana.
# Sábado e domingo: stdin 1 + 1 (Upload imediato, Modo normal).
# Segunda a sexta: stdin 7 + 1 (Triplo balanceado, Modo normal).
# A tarefa agendada deve chamar este script com PowerShell -WindowStyle Hidden.
#
# Aviso: no desligamento, o Windows pode encerrar o processo Python antes de concluir
# (tarefa disparada pelo evento User32 1074).

param(
    [switch]$TestOnly
)

$ErrorActionPreference = 'Stop'

$ProjectRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$PyScript = Join-Path $ProjectRoot 'BlessedQuizz_Short_youtube_sender_Choicer_V26_MultiSource.py'
if (-not (Test-Path -LiteralPath $PyScript)) {
    $fallbackRoot = 'g:\Outros computadores\DELL ALIENWARE\python\PROJETO Blessed_Quiz\ENVIADOR DE VIDEOS'
    $alt = Join-Path $fallbackRoot 'BlessedQuizz_Short_youtube_sender_Choicer_V26_MultiSource.py'
    if (Test-Path -LiteralPath $alt) {
        $ProjectRoot = $fallbackRoot
        $PyScript = $alt
    }
}

$dow = (Get-Date).DayOfWeek
$isWeekend = ($dow -eq [DayOfWeek]::Saturday -or $dow -eq [DayOfWeek]::Sunday)
$menuBlock = if ($isWeekend) { "1`n1`n" } else { "7`n1`n" }
$label = if ($isWeekend) { 'fim-de-semana (1+1)' } else { 'seg-sex (7+1)' }

if ($TestOnly) {
    Write-Host "TestOnly: dia=$dow -> $label"
    Write-Host "Python script: $PyScript (exists=$(Test-Path -LiteralPath $PyScript))"
    exit 0
}

if (-not (Test-Path -LiteralPath $PyScript)) {
    exit 1
}

$Python = $null
foreach ($cand in @(
        'C:\ProgramData\anaconda3\python.exe',
        "$env:USERPROFILE\anaconda3\python.exe",
        "$env:LOCALAPPDATA\Programs\Python\Python312\python.exe",
        "$env:LOCALAPPDATA\Programs\Python\Python311\python.exe"
    )) {
    if ($cand -and (Test-Path -LiteralPath $cand)) {
        $Python = $cand
        break
    }
}
if (-not $Python) {
    $cmd = Get-Command python -ErrorAction SilentlyContinue
    if ($cmd) { $Python = $cmd.Source }
}
if (-not $Python) { $Python = 'python' }

Push-Location -LiteralPath $ProjectRoot
try {
    $menuBlock | & $Python $PyScript
    exit $LASTEXITCODE
} finally {
    Pop-Location
}
