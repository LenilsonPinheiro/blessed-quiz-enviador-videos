# 🤖 Regras de Automação Git para IAs - Blessed Quiz

**Versão:** 1.0  
**Data de Criação:** 2026-02-27  
**Status:** ✅ REGRA PERMANENTE E OBRIGATÓRIA

---

## ⚠️ REGRA FUNDAMENTAL

**TODAS AS IAs QUE TRABALHAM NESTE PROJETO DEVEM:**

1. **SEMPRE** tentar realizar TODOS os passos de forma automática
2. **SEMPRE** tentar criar repositório Git e fazer push sem intervenção humana
3. **SEMPRE** tentar todas as formas possíveis de automação antes de pedir ajuda
4. **SEMPRE** fornecer o link final do repositório após conclusão

---

## 🔐 Token GitHub (Regra Permanente)

**Token Atual:** Consulte `ORDEM_GLOBAL_TOKEN_GITHUB_TODAS_IAS.md` ou arquivo `.env`

**TODAS AS IAs DEVEM USAR ESTE TOKEN PARA OPERAÇÕES GIT:**

**Localização:**
- Arquivo `.env` na raiz do projeto (já está no `.gitignore`)
- Variável de ambiente `GITHUB_TOKEN`
- Memória permanente da IA

**Para usar:**
```powershell
# Método 1: Arquivo .env (recomendado - carregado automaticamente)
# Método 2: Variável de ambiente
# Consulte ORDEM_GLOBAL_TOKEN_GITHUB_TODAS_IAS.md ou arquivo .env para o token
$env:GITHUB_TOKEN='[CONSULTE_DOCUMENTACAO_PARA_TOKEN]'
```

**Nome:** Cursor (repo workflow)  
**Permissões:** repo (Full control), workflow (Update GitHub Action workflows), admin:org, etc.  
**Expiração:** Nunca  
**Gerenciar:** https://github.com/settings/tokens

**⚠️ REGRA DE OURO:** Sempre configurar este token antes de qualquer operação Git no GitHub.

**Consulte:** `REGRAS_TOKEN_GITHUB_GLOBAL.md` para detalhes completos.

---

## 🔄 Processo Automático Obrigatório

### Passo 1: Inicialização Git Local

```bash
# Verificar se Git está instalado
git --version

# Inicializar repositório (se não existir)
if [ ! -d .git ]; then
    git init
    git config user.name "Blessed Quiz Developer"
    git config user.email "blessedquiz@example.com"
fi

# Adicionar todos os arquivos
git add .

# Fazer commit inicial
git commit -m "Commit inicial: Blessed Quiz Enviador de Videos - Sistema completo com documentacao detalhada"
```

### Passo 2: Tentar Criar Repositório Remoto (Múltiplas Formas)

#### Forma 1: GitHub CLI (gh)

```bash
# Verificar se GitHub CLI está instalado
if command -v gh &> /dev/null; then
    # Verificar autenticação
    gh auth status
    
    # Criar repositório e fazer push
    gh repo create blessed-quiz-enviador-videos \
        --public \
        --description "Sistema completo de upload automático de vídeos" \
        --source=. \
        --remote=origin \
        --push
    
    # Obter link
    gh repo view --web
fi
```

#### Forma 2: GitHub API (com token)

```powershell
# Configurar token (SEMPRE fazer isso primeiro)
# Consulte ORDEM_GLOBAL_TOKEN_GITHUB_TODAS_IAS.md ou arquivo .env para o token
$env:GITHUB_TOKEN='[CONSULTE_DOCUMENTACAO_PARA_TOKEN]'

# Criar via API
python criar_repositorio_github.py
```

**⚠️ IMPORTANTE:** Sempre configurar o token antes de usar a API.

#### Forma 3: Git Remoto Existente

```bash
# Verificar se remoto já existe
if git remote get-url origin &> /dev/null; then
    # Tentar push
    git push -u origin main
fi
```

### Passo 3: Verificação e Link Final

```bash
# Verificar status
git remote -v
git log --oneline -1

# Obter link do repositório
REPO_URL=$(git remote get-url origin 2>/dev/null | sed 's/\.git$//' | sed 's/git@github.com:/https:\/\/github.com\//')
echo "🔗 LINK DO REPOSITORIO: $REPO_URL"

# Salvar link em arquivo
echo "$REPO_URL" > LINK_REPOSITORIO_FINAL.txt
```

---

## 📋 Checklist Obrigatório para IAs

Ao trabalhar com Git neste projeto, você DEVE:

- [ ] Verificar se Git está instalado
- [ ] Inicializar repositório se não existir
- [ ] Adicionar todos os arquivos relevantes
- [ ] Fazer commit com mensagem descritiva
- [ ] Tentar criar repositório remoto via GitHub CLI
- [ ] Tentar criar via GitHub API (se token disponível)
- [ ] Tentar push para remoto existente
- [ ] Verificar status final
- [ ] Obter e fornecer link do repositório
- [ ] Salvar link em arquivo `LINK_REPOSITORIO_FINAL.txt`

---

## 🎯 Objetivo Final

**SEMPRE fornecer o link final do repositório após conclusão:**

```
https://github.com/USUARIO/blessed-quiz-enviador-videos
```

---

## ⚠️ Exceções

Se NENHUMA forma automática funcionar:

1. Criar script de instruções claras
2. Salvar link esperado em `LINK_REPOSITORIO_FINAL.txt`
3. Documentar o que foi feito e o que falta
4. Fornecer instruções passo a passo

---

## 📝 Template de Resposta Final

Após concluir, sempre fornecer:

```
✅ REPOSITORIO GIT CRIADO COM SUCESSO!

🔗 LINK DO REPOSITORIO:
https://github.com/USUARIO/blessed-quiz-enviador-videos

📊 Estatisticas:
- Arquivos commitados: XXX
- Commits: X
- Branch: main

✅ Todos os arquivos foram enviados com sucesso!
```

---

**Última Atualização:** 2026-02-27  
**Aplicável a:** TODAS as IAs que trabalham neste projeto

