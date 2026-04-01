# 🚨 LEIA PRIMEIRO - TOKEN GITHUB (ORDEM GLOBAL OBRIGATÓRIA)

**⚠️ ESTA É UMA ORDEM E REGRA GLOBAL PERMANENTE PARA TODAS AS IAs ⚠️**

---

## 🔐 TOKEN GITHUB - VALOR E LOCALIZAÇÃO

### VALOR DO TOKEN:
**CONSULTE:** `ORDEM_GLOBAL_TOKEN_GITHUB_TODAS_IAS.md` ou arquivo `.env` para o valor completo do token.

### ONDE ESTÁ O TOKEN:

1. **Arquivo `.env`** na raiz do projeto
   - Variável: `GITHUB_TOKEN=[CONSULTE_ARQUIVO_ENV]`
   - Arquivo não é commitado (está no `.gitignore`)

2. **Variável de Ambiente**
   - PowerShell: `$env:GITHUB_TOKEN='[CONSULTE_DOCUMENTACAO]'`
   - CMD: `set GITHUB_TOKEN=[CONSULTE_DOCUMENTACAO]`
   - Linux/Mac: `export GITHUB_TOKEN='[CONSULTE_DOCUMENTACAO]'`

3. **Memória Permanente da IA**
   - Token gravado na memória permanente
   - Disponível automaticamente para todas as IAs

4. **Helper Python**
   - Arquivo: `load_env_helper.py`
   - Função: `get_github_token()`
   - Import: `from load_env_helper import GITHUB_TOKEN`

---

## 📋 INFORMAÇÕES DO TOKEN

- **Nome:** Cursor (repo workflow)
- **Tipo:** Personal Access Token (classic)
- **Expiração:** Nunca expira
- **URL de Gerenciamento:** https://github.com/settings/tokens
- **Permissões:** Todas as permissões (repo, workflow, admin:org, etc.)

---

## ✅ COMO USAR

### PowerShell:
```powershell
# Consulte ORDEM_GLOBAL_TOKEN_GITHUB_TODAS_IAS.md ou arquivo .env para o token
$env:GITHUB_TOKEN='[CONSULTE_DOCUMENTACAO_PARA_TOKEN]'
```

### Python:
```python
from load_env_helper import GITHUB_TOKEN
# ou
import os
from dotenv import load_dotenv
load_dotenv()
token = os.getenv('GITHUB_TOKEN')
```

---

## ❌ NUNCA FAZER

- ❌ Commitar o token em arquivos
- ❌ Expor o token em logs públicos
- ❌ Colocar o token em documentação pública
- ❌ Compartilhar o token em código compartilhado

---

## ✅ SEMPRE FAZER

- ✅ Usar arquivo `.env` (já está no `.gitignore`)
- ✅ Usar variável de ambiente como alternativa
- ✅ Consultar `ORDEM_GLOBAL_TOKEN_GITHUB_TODAS_IAS.md` para detalhes completos
- ✅ Usar este token para TODAS as operações Git no GitHub

---

## 📚 DOCUMENTOS RELACIONADOS

- **`ORDEM_GLOBAL_TOKEN_GITHUB_TODAS_IAS.md`** - Documento completo com todas as informações
- **`AVISO_CRITICO_TOKEN_GITHUB.md`** - Aviso rápido de referência
- **`REGRAS_TOKEN_GITHUB_GLOBAL.md`** - Regra global detalhada
- **`load_env_helper.py`** - Helper para carregar token do .env

---

## 🎯 APLICABILIDADE

**Esta ordem é GLOBAL e aplicável a:**
- ✅ TODOS os projetos deste usuário
- ✅ TODAS as IAs que trabalham em qualquer projeto
- ✅ TODAS as operações Git no GitHub
- ✅ TODAS as operações de API do GitHub

---

## ⚠️ ÚLTIMA ATUALIZAÇÃO

**Data:** 2026-02-27  
**Token:** Consulte `ORDEM_GLOBAL_TOKEN_GITHUB_TODAS_IAS.md` ou arquivo `.env`  
**Status:** ✅ ATIVO E VÁLIDO  
**Expiração:** Nunca

---

**ESTA É UMA ORDEM E REGRA GLOBAL PERMANENTE. TODAS AS IAs DEVEM SEGUIR SEM EXCEÇÕES.**

**CONSULTE:** `ORDEM_GLOBAL_TOKEN_GITHUB_TODAS_IAS.md` para informações completas.

---

**Última Atualização:** 2026-02-27  
**Aplicável a:** TODAS as IAs em TODOS os projetos  
**Prioridade:** 🔴 CRÍTICA

