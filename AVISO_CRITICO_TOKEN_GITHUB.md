# 🚨 AVISO CRÍTICO - TOKEN GITHUB PARA TODAS AS IAs

**⚠️ LEIA ISTO PRIMEIRO ANTES DE QUALQUER OPERAÇÃO GIT ⚠️**

---

## 🔐 TOKEN GITHUB

**VALOR DO TOKEN:**
Consulte `ORDEM_GLOBAL_TOKEN_GITHUB_TODAS_IAS.md` ou `README_TOKEN_GITHUB_PRIMEIRO.md` para o valor completo do token.

**ONDE ESTÁ:**
1. **Arquivo `.env`** na raiz do projeto (variável `GITHUB_TOKEN`)
2. **Variável de ambiente** `GITHUB_TOKEN`
3. **Memória permanente da IA**
4. **Helper Python** `load_env_helper.py`

**COMO USAR:**
```powershell
# PowerShell
# Consulte ORDEM_GLOBAL_TOKEN_GITHUB_TODAS_IAS.md para o valor do token
$env:GITHUB_TOKEN='[CONSULTE_DOCUMENTACAO_PARA_TOKEN]'
```

```python
# Python
from load_env_helper import GITHUB_TOKEN
# ou
import os
from dotenv import load_dotenv
load_dotenv()
token = os.getenv('GITHUB_TOKEN')
```

**NUNCA:**
- ❌ Commitar o token em arquivos
- ❌ Expor o token em logs públicos
- ❌ Colocar o token em documentação pública

**SEMPRE:**
- ✅ Usar arquivo `.env` (já está no `.gitignore`)
- ✅ Usar variável de ambiente
- ✅ Consultar `ORDEM_GLOBAL_TOKEN_GITHUB_TODAS_IAS.md` para detalhes

---

**CONSULTE:** `ORDEM_GLOBAL_TOKEN_GITHUB_TODAS_IAS.md` para informações completas.

---

**Última Atualização:** 2026-02-27  
**Status:** ✅ ATIVO

