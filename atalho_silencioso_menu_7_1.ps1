# Menu [7] + [1]. -ShowWindow = nesta consola. Sem = processo oculto (Inner).
param(
    [switch]$ShowWindow,
    [switch]$Inner
)

$thisScript = $PSCommandPath
if (-not $thisScript) { $thisScript = $MyInvocation.MyCommand.Path }
if (-not $thisScript) {
    Write-Host 'ERRO: nao foi possivel determinar o caminho deste .ps1.' -ForegroundColor Red
    Write-Host 'Corra: powershell -ExecutionPolicy Bypass -File "...\atalho_silencioso_menu_7_1.ps1" -ShowWindow' -ForegroundColor Yellow
    exit 2
}

$Root = Split-Path -Parent $thisScript

if (-not $ShowWindow -and -not $Inner) {
    $pwsh = 'C:\Program Files\PowerShell\7\pwsh.exe'
    $hostExe = if (Test-Path -LiteralPath $pwsh) { $pwsh } else { "$env:SystemRoot\System32\WindowsPowerShell\v1.0\powershell.exe" }
    # Um argumento por elemento — nao embrulhar o caminho em aspas extra (quebrava o Start-Process)
    Start-Process -FilePath $hostExe -WorkingDirectory $Root -WindowStyle Hidden -ArgumentList @(
        '-NoProfile',
        '-ExecutionPolicy', 'Bypass',
        '-WindowStyle', 'Hidden',
        '-File', $thisScript,
        '-Inner'
    ) | Out-Null
    exit 0
}

$PyScript = Join-Path $Root 'BlessedQuizz_Short_youtube_sender_Choicer_V26_MultiSource.py'
if (-not (Test-Path -LiteralPath $PyScript)) {
    $fallbackRoot = 'g:\Outros computadores\DELL ALIENWARE\python\PROJETO Blessed_Quiz\ENVIADOR DE VIDEOS'
    $alt = Join-Path $fallbackRoot 'BlessedQuizz_Short_youtube_sender_Choicer_V26_MultiSource.py'
    if (Test-Path -LiteralPath $alt) { $PyScript = $alt; $Root = $fallbackRoot }
}

$Python = $null
foreach ($cand in @(
        'C:\ProgramData\anaconda3\python.exe',
        "$env:USERPROFILE\anaconda3\python.exe",
        "$env:LOCALAPPDATA\Programs\Python\Python313\python.exe",
        "$env:LOCALAPPDATA\Programs\Python\Python312\python.exe",
        "$env:LOCALAPPDATA\Programs\Python\Python311\python.exe"
    )) {
    if ($cand -and (Test-Path -LiteralPath $cand)) { $Python = $cand; break }
}
if (-not $Python) {
    $cmd = Get-Command python -ErrorAction SilentlyContinue
    if ($cmd) { $Python = $cmd.Source }
}
if (-not $Python) { $Python = 'python' }

if (-not (Test-Path -LiteralPath $PyScript)) {
    Write-Host "ERRO: Python script nao encontrado: $PyScript" -ForegroundColor Red
    exit 1
}

$exitCode = 1
Push-Location -LiteralPath $Root
try {
    "7`n1`n" | & $Python $PyScript
    $exitCode = $LASTEXITCODE
    if ($null -eq $exitCode) { $exitCode = 0 }
} finally {
    Pop-Location
}
exit $exitCode
