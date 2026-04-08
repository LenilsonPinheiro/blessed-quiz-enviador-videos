# Copia os .cmd para a(s) pasta(s) da Area de Trabalho (duplo clique funciona sem .\ nem PATH).

$ErrorActionPreference = 'Stop'
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
# .cmd com caminho absoluto para G: — podem ficar na Area de Trabalho.
$files = @(
    'Executar_BlessedQuiz_Menu_7_e_1.cmd',
    'Executar_BlessedQuiz_Menu_1_e_1.cmd',
    'ABRIR_Menu7_1_VISIVEL.cmd',
    'ABRIR_Menu1_1_VISIVEL.cmd',
    'LEIA_ISTO_ATALHOS.txt'
)

$destinations = New-Object System.Collections.Generic.HashSet[string]
[void]$destinations.Add([Environment]::GetFolderPath('Desktop'))
$classic = Join-Path $env:USERPROFILE 'Desktop'
[void]$destinations.Add($classic)
$oneDrive = Join-Path $env:USERPROFILE 'OneDrive\Desktop'
if (Test-Path -LiteralPath $oneDrive) { [void]$destinations.Add($oneDrive) }

foreach ($dst in $destinations) {
    if (-not $dst -or -not (Test-Path -LiteralPath $dst)) { continue }
    foreach ($f in $files) {
        $src = Join-Path $here $f
        Copy-Item -LiteralPath $src -Destination (Join-Path $dst $f) -Force
        Write-Host "Copiado: $(Join-Path $dst $f)" -ForegroundColor Green
    }
}

Write-Host "`nUse duplo clique nos ficheiros .cmd na Area de Trabalho." -ForegroundColor Cyan
Write-Host "No PowerShell, para o .ps1 use caminho completo ou .\\ ficheiro:" -ForegroundColor Yellow
Write-Host '  & "g:\Outros computadores\DELL ALIENWARE\python\PROJETO Blessed_Quiz\ENVIADOR DE VIDEOS\atalho_silencioso_menu_7_1.ps1"' -ForegroundColor Gray
