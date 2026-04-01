# Instala a tarefa com: logon + arranque (boot, ~2 min) + evento de desligamento (1074).
# Menu por dia: seg–sex 7+1, sáb–dom 1+1.
# Se não for administrador, solicita UAC uma vez e reexecuta elevado (exceto com -VerifyOnly).

[CmdletBinding()]
param(
    [switch]$LogonOnly,
    [switch]$VerifyOnly,
    [string]$ExportXml,
    [switch]$ElevatedInstall,
    [switch]$NonInteractive
)

function Test-Administrator {
    ([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole(
        [Security.Principal.WindowsBuiltInRole]::Administrator)
}

$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$child = Join-Path $here 'criar_tarefas_logon_shutdown_semana.ps1'

$skipUac = $NonInteractive -or ($env:BLESSEDQUIZ_NONINTERACTIVE -eq '1')

if (-not $VerifyOnly -and -not $ElevatedInstall -and -not $skipUac) {
    if (-not (Test-Administrator)) {
        $self = $MyInvocation.MyCommand.Path
        $argList = @(
            '-NoProfile',
            '-ExecutionPolicy', 'Bypass',
            '-File', "`"$self`"",
            '-ElevatedInstall'
        )
        if ($LogonOnly) { $argList += '-LogonOnly' }
        if ($ExportXml) { $argList += '-ExportXml', "`"$ExportXml`"" }
        try {
            $proc = Start-Process -FilePath "$env:SystemRoot\System32\WindowsPowerShell\v1.0\powershell.exe" `
                -Verb RunAs -ArgumentList $argList -Wait -PassThru -ErrorAction Stop
            exit $(if ($null -ne $proc.ExitCode) { $proc.ExitCode } else { 0 })
        } catch {
            Write-Warning "UAC cancelado ou falha na elevação: $_"
            Write-Host "A instalar sem elevação (fallback pode ser usado)..." -ForegroundColor Yellow
        }
    }
} elseif ($skipUac -and -not $VerifyOnly -and -not $ElevatedInstall) {
    Write-Host "Modo não interativo: a saltar pedido UAC." -ForegroundColor Gray
}

$params = @{ IncludeBootTrigger = $true }
if ($LogonOnly) { $params['LogonOnly'] = $true }
if ($VerifyOnly) { $params['VerifyOnly'] = $true }
if ($ExportXml) { $params['ExportXml'] = $ExportXml }
& $child @params
exit $LASTEXITCODE
