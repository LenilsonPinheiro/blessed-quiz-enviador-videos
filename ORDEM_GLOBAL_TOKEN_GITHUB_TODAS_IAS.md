# ⚠️ ORDEM GLOBAL OBRIGATÓRIA - TOKEN GITHUB PARA TODAS AS IAs

**TIPO:** ORDEM E REGRA GLOBAL PERMANENTE  
**DATA:** 2026-02-27  
**STATUS:** ✅ OBRIGATÓRIO PARA TODAS AS IAs  
**PRIORIDADE:** 🔴 CRÍTICA

---

## 🚨 ORDEM DIRETA DO USUÁRIO

**ESTA É UMA ORDEM E UMA REGRA GLOBAL PERMANENTE.**

**TODAS AS IAs QUE TRABALHAM EM QUALQUER PROJETO DESTE USUÁRIO DEVEM:**

1. **SEMPRE** usar este token para operações Git no GitHub
2. **SEMPRE** consultar este documento antes de operações Git
3. **SEMPRE** seguir esta regra sem exceções

---

## 🔐 TOKEN GITHUB - INFORMAÇÕES COMPLETAS

### Valor do Token

**⚠️ IMPORTANTE:** O token está no arquivo `.env` (não commitado) e na memória permanente da IA.

**Para obter o token:**
1. Consulte o arquivo `.env` na raiz do projeto
2. Ou consulte a memória permanente da IA
3. Ou use a variável de ambiente `GITHUB_TOKEN`

### Onde Está o Token

#### 1. Arquivo `.env` (PRINCIPAL - RECOMENDADO)

**Localização:** Raiz do projeto  
**Arquivo:** `.env` (não commitado, está no `.gitignore`)  
**Variável:** `GITHUB_TOKEN=[CONSULTE_ARQUIVO_ENV]`

**⚠️ IMPORTANTE:** O arquivo `.env` está no `.gitignore` e NUNCA deve ser commitado.

**Como usar:**
```python
import os
from pathlib import Path
from dotenv import load_dotenv

# Carregar .env
load_dotenv()

# Obter token
token = os.getenv('GITHUB_TOKEN')
```

#### 2. Variável de Ambiente do Sistema

**Windows PowerShell:**
```powershell
# Preferir ficheiro .env na raiz do projeto. Para sessão atual apenas:
$env:GITHUB_TOKEN = '<cole aqui o PAT gerado em GitHub — nunca commite>'
```

**Windows CMD:**
```cmd
set GITHUB_TOKEN=<cole o PAT apenas na sua máquina>
```

**Linux/Mac:**
```bash
export GITHUB_TOKEN='<cole o PAT apenas na sua máquina>'
```

#### 3. Memória Permanente da IA

O token está gravado na memória permanente da IA e está disponível automaticamente.

#### 4. Helper Python (`load_env_helper.py`)

**Arquivo:** `load_env_helper.py`  
**Função:** `get_github_token()`

**Como usar:**
```python
from load_env_helper import GITHUB_TOKEN

# Token já está disponível
print(GITHUB_TOKEN)  # Token carregado do .env ou memória permanente
```

---

## 📋 Informações do Token

**Nome:** Cursor (repo workflow)  
**Tipo:** Personal Access Token (classic)  
**Expiração:** Nunca expira  
**URL de Gerenciamento:** https://github.com/settings/tokens

**Permissões Completas:**
- ✅ repo (Full control of private repositories)
- ✅ repo:status (Access commit status)
- ✅ repo_deployment (Access deployment status)
- ✅ public_repo (Access public repositories)
- ✅ repo:invite (Access repository invitations)
- ✅ security_events (Read and write security events)
- ✅ workflow (Update GitHub Action workflows)
- ✅ write:packages (Upload packages to GitHub Package Registry)
- ✅ read:packages (Download packages from GitHub Package Registry)
- ✅ delete:packages (Delete packages from GitHub Package Registry)
- ✅ admin:org (Full control of orgs and teams, read and write org projects)
- ✅ write:org (Read and write org and team membership, read and write org projects)
- ✅ read:org (Read org and team membership, read org projects)
- ✅ manage_runners:org (Manage org runners and runner groups)
- ✅ admin:public_key (Full control of user public keys)
- ✅ write:public_key (Write user public keys)
- ✅ read:public_key (Read user public keys)
- ✅ admin:repo_hook (Full control of repository hooks)
- ✅ write:repo_hook (Write repository hooks)
- ✅ read:repo_hook (Read repository hooks)
- ✅ admin:org_hook (Full control of organization hooks)
- ✅ gist (Create gists)
- ✅ notifications (Access notifications)
- ✅ user (Update ALL user data)
- ✅ read:user (Read ALL user profile data)
- ✅ user:email (Access user email addresses - read-only)
- ✅ user:follow (Follow and unfollow users)
- ✅ delete_repo (Delete repositories)
- ✅ write:discussion (Read and write team discussions)
- ✅ read:discussion (Read team discussions)
- ✅ admin:enterprise (Full control of enterprises)
- ✅ manage_runners:enterprise (Manage enterprise runners and runner groups)
- ✅ manage_billing:enterprise (Read and write enterprise billing data)
- ✅ read:enterprise (Read enterprise profile data)
- ✅ scim:enterprise (Provisioning of users and groups via SCIM)
- ✅ audit_log (Full control of audit log)
- ✅ read:audit_log (Read access of audit log)
- ✅ codespace (Full control of codespaces)
- ✅ codespace:secrets (Ability to create, read, update, and delete codespace secrets)
- ✅ copilot (Full control of GitHub Copilot settings and seat assignments)
- ✅ manage_billing:copilot (View and edit Copilot Business seat assignments)
- ✅ write:network_configurations (Write org hosted compute network configurations)
- ✅ read:network_configurations (Read org hosted compute network configurations)
- ✅ project (Full control of projects)
- ✅ read:project (Read access of projects)
- ✅ admin:gpg_key (Full control of public user GPG keys)
- ✅ write:gpg_key (Write public user GPG keys)
- ✅ read:gpg_key (Read public user GPG keys)
- ✅ admin:ssh_signing_key (Full control of public user SSH signing keys)
- ✅ write:ssh_signing_key (Write public user SSH signing keys)
- ✅ read:ssh_signing_key (Read public user SSH signing keys)

---

## 🎯 Quando Usar Este Token

### Operações que Requerem Token

1. **Criar Repositório no GitHub**
   - Via API do GitHub
   - Via GitHub CLI (gh)
   - Via scripts Python

2. **Fazer Push para GitHub**
   - Quando repositório é privado
   - Quando requer autenticação
   - Operações de push normais

3. **Operações de API do GitHub**
   - Criar issues
   - Criar pull requests
   - Gerenciar repositórios
   - Criar workflows
   - Gerenciar packages
   - Gerenciar organizações
   - Todas as operações que requerem autenticação

---

## ✅ Checklist Obrigatório para TODAS as IAs

**ANTES de qualquer operação Git no GitHub:**

- [ ] **VERIFICAR** se o token está disponível
- [ ] **CARREGAR** token do arquivo `.env` (se disponível)
- [ ] **CONFIGURAR** variável de ambiente `GITHUB_TOKEN` se necessário
- [ ] **USAR** token do arquivo `.env` ou memória permanente da IA
- [ ] **NUNCA** commitar o token em arquivos
- [ ] **NUNCA** expor o token em logs públicos
- [ ] **SEMPRE** verificar se `.env` está no `.gitignore`

---

## 🔒 Regras de Segurança OBRIGATÓRIAS

### ⚠️ NUNCA FAZER

1. **NUNCA** commitar o token em arquivos do projeto
2. **NUNCA** expor o token em logs públicos
3. **NUNCA** incluir o token em mensagens de commit
4. **NUNCA** colocar o token em documentação pública
5. **NUNCA** compartilhar o token em código compartilhado

### ✅ SEMPRE FAZER

1. **SEMPRE** usar arquivo `.env` (já está no `.gitignore`)
2. **SEMPRE** usar variável de ambiente como alternativa
3. **SEMPRE** verificar se `.env` está no `.gitignore` antes de commit
4. **SEMPRE** usar este token para operações Git no GitHub
5. **SEMPRE** consultar este documento antes de operações Git

---

## 📚 Documentos Relacionados

- `REGRAS_TOKEN_GITHUB_GLOBAL.md` - Regra global detalhada
- `REGRAS_AUTOMACAO_GIT_IA.md` - Regras de automação Git
- `load_env_helper.py` - Helper para carregar token do .env
- `.env` - Arquivo com o token (não commitado)

---

## 🌐 Aplicabilidade

**Esta regra é GLOBAL e aplicável a:**

- ✅ **TODOS** os projetos deste usuário
- ✅ **TODAS** as IAs que trabalham em qualquer projeto
- ✅ **TODAS** as operações Git no GitHub
- ✅ **TODAS** as operações de API do GitHub
- ✅ **TODOS** os scripts de automação

---

## 🎯 Resumo Executivo

**TOKEN:** Consulte arquivo `.env` ou memória permanente da IA

**ONDE ESTÁ:**
1. Arquivo `.env` na raiz do projeto (não commitado)
2. Variável de ambiente `GITHUB_TOKEN`
3. Memória permanente da IA
4. Helper Python `load_env_helper.py`

**COMO USAR:**
1. Carregar do `.env` (recomendado)
2. Usar variável de ambiente
3. Usar helper Python
4. Consultar memória permanente da IA

**REGRAS:**
- ✅ SEMPRE usar este token
- ❌ NUNCA commitar o token
- ✅ SEMPRE verificar `.gitignore`

---

## ⚠️ ÚLTIMA ATUALIZAÇÃO

**Data:** 2026-02-27  
**Token:** Consulte arquivo `.env` ou memória permanente da IA  
**Status:** ✅ ATIVO E VÁLIDO  
**Expiração:** Nunca

---

**ESTA É UMA ORDEM E REGRA GLOBAL PERMANENTE. TODAS AS IAs DEVEM SEGUIR SEM EXCEÇÕES.**

---

**Última Atualização:** 2026-02-27  
**Aplicável a:** TODAS as IAs em TODOS os projetos  
**Prioridade:** 🔴 CRÍTICA

