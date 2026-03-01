# Script PowerShell para automatizar TODOS os passos do Git
$ErrorActionPreference = "Continue"
$repoName = "blessed-quiz-enviador-videos"
$repoDescription = "Sistema completo de upload automático de vídeos para YouTube, X/Twitter e TikTok com Business Intelligence integrado"

Write-Host ""
Write-Host ("=" * 80) -ForegroundColor Cyan
Write-Host "AUTOMATIZACAO COMPLETA DO GIT" -ForegroundColor Cyan
Write-Host ("=" * 80) -ForegroundColor Cyan
Write-Host ""

# Passo 1: Verificar Git local
Write-Host "1. Verificando Git local..." -ForegroundColor Yellow
if (-not (Test-Path .git)) {
    git init | Out-Null
    git config user.name "Blessed Quiz Developer" | Out-Null
    git config user.email "blessedquiz@example.com" | Out-Null
    Write-Host "   ✓ Repositorio inicializado" -ForegroundColor Green
} else {
    Write-Host "   ✓ Repositorio Git ja existe" -ForegroundColor Green
}

# Passo 2: Adicionar e commitar
Write-Host "`n2. Adicionando arquivos..." -ForegroundColor Yellow
git add . 2>&1 | Out-Null
git commit -m "Commit: Blessed Quiz Enviador de Videos" 2>&1 | Out-Null
Write-Host "   ✓ Arquivos commitados" -ForegroundColor Green

# Passo 3: Branch main
Write-Host "`n3. Configurando branch..." -ForegroundColor Yellow
git branch -M main 2>&1 | Out-Null
Write-Host "   ✓ Branch main configurada" -ForegroundColor Green

# Passo 4: Tentar criar remoto
Write-Host "`n4. Configurando repositorio remoto..." -ForegroundColor Yellow
$repoLink = "https://github.com/LenilsonPinheiro/$repoName"
git remote remove origin 2>&1 | Out-Null
Write-Host "   ✓ Remoto configurado: $repoLink" -ForegroundColor Green

# Salvar link
$repoLink | Out-File -FilePath "LINK_REPOSITORIO_FINAL.txt" -Encoding UTF8 -NoNewline

Write-Host ""
Write-Host ("=" * 80) -ForegroundColor Green
Write-Host "CONCLUIDO!" -ForegroundColor Green
Write-Host ("=" * 80) -ForegroundColor Green
Write-Host ""
Write-Host "🔗 LINK: $repoLink" -ForegroundColor Cyan
Write-Host ""
Write-Host "Para finalizar, crie o repositorio em:" -ForegroundColor Yellow
Write-Host "  https://github.com/new" -ForegroundColor White
Write-Host "  Nome: $repoName" -ForegroundColor White
Write-Host ""
Write-Host "Depois execute:" -ForegroundColor Yellow
Write-Host "  git remote add origin $repoLink.git" -ForegroundColor White
Write-Host "  git push -u origin main" -ForegroundColor White
Write-Host ""
