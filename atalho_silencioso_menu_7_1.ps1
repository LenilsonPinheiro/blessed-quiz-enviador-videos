# Atalho silencioso: Menu agendamento [7] Agendamento Triplo Balanceado, depois [1] Modo Normal (sem sync automática).
# Duplo clique ou atalho .lnk apontando para este arquivo (ExecutionPolicy Bypass se necessário).

if ($args -notcontains '-Inner') {
    Start-Process -FilePath "$env:SystemRoot\System32\WindowsPowerShell\v1.0\powershell.exe" -ArgumentList @(
        '-NoProfile',
        '-ExecutionPolicy', 'Bypass',
        '-WindowStyle', 'Hidden',
        '-File', "`"$PSCommandPath`"",
        '-Inner'
    ) -WindowStyle Hidden | Out-Null
    exit 0
}

$Root = Split-Path -Parent $MyInvocation.MyCommand.Path
$PyScript = Join-Path $Root 'BlessedQuizz_Short_youtube_sender_Choicer_V26_MultiSource.py'
if (-not (Test-Path -LiteralPath $PyScript)) {
    $fallbackRoot = 'g:\Outros computadores\DELL ALIENWARE\python\PROJETO Blessed_Quiz\ENVIADOR DE VIDEOS'
    $alt = Join-Path $fallbackRoot 'BlessedQuizz_Short_youtube_sender_Choicer_V26_MultiSource.py'
    if (Test-Path -LiteralPath $alt) { $PyScript = $alt }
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

if (-not (Test-Path -LiteralPath $PyScript)) {
    exit 1
}

# Duas linhas = primeiro input() menu agendamento, segundo = menu sincronização
"7`n1`n" | & $Python $PyScript
exit $LASTEXITCODE
