$scriptDir = "G:\Outros computadores\DELL ALIENWARE\python\Blessed_Quiz\ENVIADOR DE VIDEOS"
$batchFile = "$scriptDir\executar_opcao_7_e_5.bat"
$taskBase = "BlessedQuiz_AutoUpload"

Write-Host ""
Write-Host "CRIACAO AUTOMATICA DE TAREFAS AGENDADAS" -ForegroundColor Cyan
Write-Host ""

if (-not (Test-Path $batchFile)) {
    Write-Host "Criando arquivo batch..." -ForegroundColor Yellow
    $content = "@echo off`r`nchcp 65001 >nul`r`ncd /d `"$scriptDir`"`r`necho 7 > input.txt`r`necho 5 >> input.txt`r`n`"C:\Users\lenil\AppData\Local\Programs\Python\Python313\python.exe`" `"$scriptDir\BlessedQuizz_Short_youtube_sender_Choicer_V26.py`" < input.txt`r`ndel input.txt"
    [System.IO.File]::WriteAllText($batchFile, $content)
    Write-Host "Arquivo batch criado!" -ForegroundColor Green
}

Write-Host "Criando tarefas..." -ForegroundColor Yellow

schtasks /Delete /TN "${taskBase}_AposLogin" /F 2>$null
$r1 = schtasks /Create /TN "${taskBase}_AposLogin" /TR "`"$batchFile`"" /SC ONLOGON /RL HIGHEST /F 2>&1
if ($LASTEXITCODE -eq 0) { Write-Host "Tarefa 1: Apos Login - CRIADA" -ForegroundColor Green; $s1 = $true } else { Write-Host "Tarefa 1: FALHOU" -ForegroundColor Red; $s1 = $false }

schtasks /Delete /TN "${taskBase}_12h00" /F 2>$null
$r2 = schtasks /Create /TN "${taskBase}_12h00" /TR "`"$batchFile`"" /SC DAILY /ST 12:00 /RL HIGHEST /F 2>&1
if ($LASTEXITCODE -eq 0) { Write-Host "Tarefa 2: 12:00 - CRIADA" -ForegroundColor Green; $s2 = $true } else { Write-Host "Tarefa 2: FALHOU" -ForegroundColor Red; $s2 = $false }

schtasks /Delete /TN "${taskBase}_15h55" /F 2>$null
$r3 = schtasks /Create /TN "${taskBase}_15h55" /TR "`"$batchFile`"" /SC DAILY /ST 15:55 /RL HIGHEST /F 2>&1
if ($LASTEXITCODE -eq 0) { Write-Host "Tarefa 3: 15:55 - CRIADA" -ForegroundColor Green; $s3 = $true } else { Write-Host "Tarefa 3: FALHOU" -ForegroundColor Red; $s3 = $false }

Write-Host ""
$total = 0
if ($s1) { $total++ }
if ($s2) { $total++ }
if ($s3) { $total++ }

Write-Host "Tarefas criadas: $total/3" -ForegroundColor $(if ($total -eq 3) { "Green" } else { "Yellow" })

if ($total -lt 3) {
    Write-Host ""
    Write-Host "AVISO: Execute como Administrador!" -ForegroundColor Yellow
}

Write-Host ""
Write-Host "Verificando tarefas..." -ForegroundColor Yellow
schtasks /Query /TN "${taskBase}_AposLogin" 2>$null | Out-Null
if ($LASTEXITCODE -eq 0) { Write-Host "Tarefa 1 existe" -ForegroundColor Green } else { Write-Host "Tarefa 1 nao encontrada" -ForegroundColor Red }
schtasks /Query /TN "${taskBase}_12h00" 2>$null | Out-Null
if ($LASTEXITCODE -eq 0) { Write-Host "Tarefa 2 existe" -ForegroundColor Green } else { Write-Host "Tarefa 2 nao encontrada" -ForegroundColor Red }
schtasks /Query /TN "${taskBase}_15h55" 2>$null | Out-Null
if ($LASTEXITCODE -eq 0) { Write-Host "Tarefa 3 existe" -ForegroundColor Green } else { Write-Host "Tarefa 3 nao encontrada" -ForegroundColor Red }

Write-Host ""
