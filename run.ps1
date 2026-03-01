# Script para executar o enviador de vídeos
# Adiciona Poetry ao PATH se necessário e executa o script

# Adicionar Poetry ao PATH se não estiver disponível
if (-not (Get-Command poetry -ErrorAction SilentlyContinue)) {
    $poetryPath = "C:\Users\lenil\AppData\Roaming\Python\Scripts"
    if (Test-Path $poetryPath) {
        $env:Path += ";$poetryPath"
        Write-Host "Poetry adicionado ao PATH desta sessão" -ForegroundColor Green
    }
}

# Verificar se Poetry está disponível agora
if (Get-Command poetry -ErrorAction SilentlyContinue) {
    Write-Host "Executando com Poetry..." -ForegroundColor Cyan
    poetry run python BlessedQuizz_Short_youtube_sender_Choicer_V26.py
} else {
    Write-Host "Poetry não encontrado. Executando diretamente com Python..." -ForegroundColor Yellow
    python BlessedQuizz_Short_youtube_sender_Choicer_V26.py
}

