# 🔐 Regra Global Permanente - Token GitHub

**Versão:** 2.0  
**Data de Criação:** 2026-02-27  
**Última Atualização:** 2026-02-27  
**Status:** ✅ REGRA PERMANENTE E GLOBAL PARA TODAS AS IAs

---

## ⚠️ REGRA FUNDAMENTAL

**TODAS AS IAs QUE TRABALHAM EM QUALQUER PROJETO DEVEM USAR ESTE TOKEN:**

### Token GitHub Atualizado

**Token:** Consulte arquivo `.env` ou memória permanente da IA

**Nome do Token:** Cursor (repo workflow)  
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

## 📁 Localização do Token

### Arquivo .env

O token está armazenado no arquivo `.env` na raiz do projeto:

```
.env
├── GITHUB_TOKEN=[CONSULTE_ARQUIVO_ENV]
```

**⚠️ IMPORTANTE:** O arquivo `.env` está no `.gitignore` e **NUNCA** deve ser commitado.

---

## 🔧 Como Usar o Token

### Método 1: Arquivo .env (Recomendado)

O token está automaticamente disponível via arquivo `.env`:

```python
import os
from dotenv import load_dotenv

# Carregar variáveis do .env
load_dotenv()

# Usar o token
token = os.getenv('GITHUB_TOKEN')
```

### Método 2: Variável de Ambiente (PowerShell)

```powershell
# Consulte arquivo .env ou documentação para o token
$env:GITHUB_TOKEN='[CONSULTE_DOCUMENTACAO_PARA_TOKEN]'
```

### Método 3: Variável de Ambiente (CMD)

```cmd
# Consulte arquivo .env ou documentação para o token
set GITHUB_TOKEN=[CONSULTE_DOCUMENTACAO_PARA_TOKEN]
```

### Método 4: Variável de Ambiente (Linux/Mac)

```bash
# Consulte arquivo .env ou documentação para o token
export GITHUB_TOKEN='[CONSULTE_DOCUMENTACAO_PARA_TOKEN]'
```

---

## 🚀 Uso em Scripts

### Python

```python
import os
from pathlib import Path
from dotenv import load_dotenv

# Carregar .env
env_path = Path('.') / '.env'
load_dotenv(dotenv_path=env_path)

# Obter token
# Token será carregado do .env ou memória permanente da IA
GITHUB_TOKEN = os.getenv('GITHUB_TOKEN')  # Consulte .env ou documentação

# Usar em operações Git
import subprocess
result = subprocess.run(
    ['git', 'push'],
    env={**os.environ, 'GITHUB_TOKEN': GITHUB_TOKEN}
)
```

### PowerShell

```powershell
# Carregar do .env (se disponível) ou usar diretamente
# Consulte arquivo .env ou documentação para o token
$env:GITHUB_TOKEN='[CONSULTE_DOCUMENTACAO_PARA_TOKEN]'

# Usar em operações Git
git push
```

---

## 📋 Checklist para IAs

Ao trabalhar com Git em **QUALQUER PROJETO**:

- [ ] **SEMPRE** usar token: `[defina GITHUB_TOKEN no .env — nunca commite o PAT]`
- [ ] **SEMPRE** carregar do `.env` quando disponível
- [ ] **SEMPRE** configurar variável de ambiente antes de operações Git
- [ ] **NUNCA** commitar o token em arquivos
- [ ] **NUNCA** expor o token em logs públicos
- [ ] **SEMPRE** verificar se `.env` está no `.gitignore`
- [ ] **SEMPRE** usar variável de ambiente como fallback

---

## 🔒 Segurança

### ⚠️ REGRAS DE SEGURANÇA

1. **NUNCA** commitar o token em arquivos do projeto
2. **NUNCA** expor o token em logs públicos
3. **SEMPRE** usar arquivo `.env` (já está no `.gitignore`)
4. **SEMPRE** usar variável de ambiente como alternativa
5. **SEMPRE** verificar se `.env` está no `.gitignore` antes de commit

### Verificação de Segurança

- ✅ `.env` está no `.gitignore`
- ✅ Token não está em arquivos commitados
- ✅ Token está em memória permanente da IA
- ✅ Token está disponível via variável global

---

## 🎯 Regra de Ouro

**SEMPRE que precisar fazer qualquer operação Git no GitHub:**

1. **PRIMEIRO:** Tentar carregar do arquivo `.env`
2. **SEGUNDO:** Usar variável de ambiente `GITHUB_TOKEN`
3. **TERCEIRO:** Usar token direto: `[defina GITHUB_TOKEN no .env — nunca commite o PAT]`
4. **NUNCA:** Commitar o token em arquivos

---

## 📚 Referências

- **Gerenciar Token:** https://github.com/settings/tokens
- **Token Atual:** Cursor (repo workflow)
- **Token:** Consulte arquivo `.env` ou memória permanente da IA
- **Permissões:** Todas as permissões listadas acima
- **Expiração:** Nunca expira

---

## ✅ Validação

Para verificar se o token está funcionando:

```bash
# Via API
# Consulte arquivo .env ou documentação para o token
curl -H "Authorization: token [CONSULTE_DOCUMENTACAO_PARA_TOKEN]" https://api.github.com/user

# Via GitHub CLI
gh auth status
```

---

## 🌐 Aplicabilidade

Esta regra é **GLOBAL** e aplicável a:

- ✅ Todos os projetos deste usuário
- ✅ Todas as IAs que trabalham em qualquer projeto
- ✅ Todas as operações Git no GitHub
- ✅ Todas as operações de API do GitHub
- ✅ Todos os scripts de automação

---

**Última Atualização:** 2026-02-27  
**Status:** ✅ REGRA PERMANENTE E GLOBAL  
**Aplicável a:** TODAS as IAs em TODOS os projetos  
**Token:** Consulte arquivo `.env` ou memória permanente da IA

