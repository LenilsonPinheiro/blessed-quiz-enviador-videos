param([switch]$Silencioso)

$here = $PSScriptRoot
if (-not $here) { $here = Split-Path -Parent $MyInvocation.MyCommand.Path }
$alvo = Join-Path $here 'atalho_silencioso_menu_1_1.ps1'
if (-not (Test-Path -LiteralPath $alvo)) {
    Write-Host "ERRO: nao encontrado: $alvo" -ForegroundColor Red
    exit 1
}

if ($Silencioso) {
    & $alvo
    exit $LASTEXITCODE
}

Write-Host 'Blessed Quiz — menu 1 + 1 (nesta janela)...' -ForegroundColor Cyan
& $alvo -ShowWindow
exit $LASTEXITCODE
