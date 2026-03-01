# 🔐 Regras Permanentes - Token GitHub para Git

**Versão:** 1.0  
**Data de Criação:** 2026-02-27  
**Status:** ✅ REGRA PERMANENTE E GLOBAL

---

## ⚠️ REGRA FUNDAMENTAL

**TODAS AS IAs QUE TRABALHAM NESTE PROJETO DEVEM USAR ESTE TOKEN PARA OPERAÇÕES GIT:**

### Token GitHub

**⚠️ SEGURANÇA:** O token está armazenado de forma segura e NÃO deve ser commitado em arquivos.

**Para obter o token:**
- Acesse: https://github.com/settings/tokens
- Localize: "Cursor (repo workflow)"
- O token está configurado nas variáveis de ambiente do sistema

**Para usar:**
```powershell
$env:GITHUB_TOKEN='[TOKEN_AQUI]'
```

**Nome do Token:** Cursor (repo workflow)  
**Permissões:** 
- repo (Full control of private repositories)
- repo:status (Access commit status)
- repo_deployment (Access deployment status)
- public_repo (Access public repositories)
- repo:invite (Access repository invitations)
- security_events (Read and write security events)
- workflow (Update GitHub Action workflows)
- write:packages (Upload packages to GitHub Package Registry)
- read:packages (Download packages from GitHub Package Registry)
- delete:packages (Delete packages from GitHub Package Registry)
- admin:org (Full control of orgs and teams, read and write org projects)
- write:org (Read and write org and team membership, read and write org projects)
- read:org (Read org and team membership, read org projects)
- manage_runners:org (Manage org runners and runner groups)
- admin:public_key (Full control of user public keys)
- write:public_key (Write user public keys)
- read:public_key (Read user public keys)
- admin:repo_hook (Full control of repository hooks)
- write:repo_hook (Write repository hooks)
- read:repo_hook (Read repository hooks)
- admin:org_hook (Full control of organization hooks)
- gist (Create gists)
- notifications (Access notifications)
- user (Update ALL user data)
- read:user (Read ALL user profile data)
- user:email (Access user email addresses - read-only)
- user:follow (Follow and unfollow users)
- delete_repo (Delete repositories)
- write:discussion (Read and write team discussions)
- read:discussion (Read team discussions)
- admin:enterprise (Full control of enterprises)
- manage_runners:enterprise (Manage enterprise runners and runner groups)
- manage_billing:enterprise (Read and write enterprise billing data)
- read:enterprise (Read enterprise profile data)
- scim:enterprise (Provisioning of users and groups via SCIM)
- audit_log (Full control of audit log)
- read:audit_log (Read access of audit log)
- codespace (Full control of codespaces)
- codespace:secrets (Ability to create, read, update, and delete codespace secrets)
- copilot (Full control of GitHub Copilot settings and seat assignments)
- manage_billing:copilot (View and edit Copilot Business seat assignments)
- write:network_configurations (Write org hosted compute network configurations)
- read:network_configurations (Read org hosted compute network configurations)
- project (Full control of projects)
- read:project (Read access of projects)
- admin:gpg_key (Full control of public user GPG keys)
- write:gpg_key (Write public user GPG keys)
- read:gpg_key (Read public user GPG keys)
- admin:ssh_signing_key (Full control of public user SSH signing keys)
- write:ssh_signing_key (Write public user SSH signing keys)
- read:ssh_signing_key (Read public user SSH signing keys)

**Expiração:** Nunca expira  
**URL de Gerenciamento:** https://github.com/settings/tokens

---

## 📋 Quando Usar Este Token

### Operações que Requerem Token

1. **Criar Repositório no GitHub**
   - Via API do GitHub
   - Via GitHub CLI (gh)

2. **Fazer Push para GitHub**
   - Quando repositório é privado
   - Quando requer autenticação

3. **Operações de API do GitHub**
   - Criar issues
   - Criar pull requests
   - Gerenciar repositórios
   - Criar workflows
   - Gerenciar packages
   - Gerenciar organizações

---

## 🔧 Como Configurar o Token

### Windows PowerShell

```powershell
$env:GITHUB_TOKEN='[TOKEN_AQUI]'
```

### Windows CMD

```cmd
set GITHUB_TOKEN=[TOKEN_AQUI]
```

### Linux/Mac

```bash
export GITHUB_TOKEN='[TOKEN_AQUI]'
```

---

## 🚀 Uso Automático

### Script Python (criar_repositorio_github.py)

O script `criar_repositorio_github.py` usa automaticamente a variável `GITHUB_TOKEN` se estiver configurada.

### GitHub CLI (gh)

```bash
# Configurar token para gh
gh auth login --with-token <<< "[TOKEN_AQUI]"
```

### PowerShell (Automático)

Sempre que precisar fazer operações Git, configure o token:

```powershell
$env:GITHUB_TOKEN='[TOKEN_AQUI]'
```

---

## 📝 Checklist para IAs

Ao trabalhar com Git neste projeto:

- [ ] **SEMPRE** configurar `GITHUB_TOKEN` antes de operações Git
- [ ] Usar token para criar repositórios
- [ ] Usar token para fazer push
- [ ] **NUNCA** commitar o token em arquivos
- [ ] **NUNCA** expor o token em logs públicos
- [ ] **SEMPRE** usar variável de ambiente

---

## 🔒 Segurança

### ⚠️ IMPORTANTE

- **NUNCA** commitar este token em arquivos do projeto
- **NUNCA** expor este token em logs públicos
- **SEMPRE** usar variável de ambiente
- **SEMPRE** verificar se `.gitignore` ignora arquivos com token

### Verificação de Segurança

O token está em `.gitignore`? ✅ Sim (token.json, *.json com secrets)

---

## 📚 Referências

- **Gerenciar Token:** https://github.com/settings/tokens
- **Token Atual:** Cursor (repo workflow)
- **Permissões:** Todas as permissões listadas acima

---

## ✅ Validação

Para verificar se o token está funcionando:

```bash
# Via API
curl -H "Authorization: token [TOKEN_AQUI]" https://api.github.com/user

# Via GitHub CLI
gh auth status
```

---

## 🎯 Regra de Ouro

**SEMPRE que precisar fazer qualquer operação Git no GitHub:**
1. Configure: `$env:GITHUB_TOKEN='[TOKEN_AQUI]'`
2. Execute a operação
3. **NUNCA** commite o token

---

**Última Atualização:** 2026-02-27  
**Status:** ✅ REGRA PERMANENTE E GLOBAL  
**Aplicável a:** TODAS as IAs que trabalham neste projeto
