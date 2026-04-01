# 🧪 Guia de Testes - Blessed Quiz Enviador de Vídeos

**Data:** 2026-02-27  
**Status:** ✅ Projeto atualizado e pronto para testes

---

## 📋 Status do Projeto

### ✅ Estrutura Completa

- ✅ Todos os arquivos Python principais presentes
- ✅ Sistema de testes completo (14 arquivos de teste)
- ✅ Documentação completa
- ✅ Token GitHub configurado
- ✅ Ordem global estabelecida

### 📁 Arquivos Principais

- `BlessedQuizz_Short_youtube_sender_Choicer_V26.py` - Script principal (V26.6)
- `BlessedQuizz_Short_youtube_sender_Choicer_V26_MultiSource.py` - Clone com multi-unidade
- `report_generator.py` - Sistema de BI e sincronização (v7.7)
- `load_env_helper.py` - Helper para carregar token do .env

### 🧪 Arquivos de Teste

- `tests/test_all_programs.py` - Testes para todos os programas
- `tests/test_report_generator.py` - Testes do report generator
- `tests/test_blessed_quiz_sender.py` - Testes do sender principal
- `tests/test_integration.py` - Testes de integração
- `tests/test_documentation.py` - Validação de documentação
- `tests/test_tests.py` - Meta-testes
- `test_multisource_search.py` - Testes do MultiSource
- E mais 7 arquivos de teste especializados

---

## 🚀 Como Executar os Testes

### Opção 1: Executar Todos os Testes (Recomendado)

```bash
# Executar todos os testes
python -m pytest tests/ -v

# Com cobertura
python -m pytest tests/ --cov=. --cov-report=html

# Executar teste específico
python -m pytest tests/test_all_programs.py -v
```

### Opção 2: Usando o Script de Testes

```bash
# Executar script de testes completo
python tests/run_all_tests.py

# Com cobertura
python tests/run_all_tests.py --coverage
```

### Opção 3: Testes Individuais

```bash
# Testar imports básicos
python -c "from load_env_helper import GITHUB_TOKEN; print('Token carregado:', GITHUB_TOKEN[:20] + '...')"

# Testar programa principal (sem executar)
python -c "import BlessedQuizz_Short_youtube_sender_Choicer_V26; print('Import OK')"

# Testar MultiSource
python -c "import BlessedQuizz_Short_youtube_sender_Choicer_V26_MultiSource; print('MultiSource OK')"

# Testar report generator
python -c "import report_generator; print('Report Generator OK')"
```

---

## ✅ Checklist de Testes

### Testes Básicos

- [ ] **Imports:** Todos os módulos importam corretamente
- [ ] **Token GitHub:** Carrega do .env corretamente
- [ ] **Estrutura:** Todos os arquivos principais presentes
- [ ] **Dependências:** Todas as bibliotecas instaladas

### Testes de Funcionalidade

- [ ] **Programa Principal:** Executa sem erros de sintaxe
- [ ] **MultiSource:** Funcionalidades de busca funcionam
- [ ] **Report Generator:** Gera relatórios corretamente
- [ ] **Helper:** Carrega token corretamente

### Testes de Integração

- [ ] **Integração completa:** Fluxo end-to-end funciona
- [ ] **Banco de dados:** Conexões funcionam
- [ ] **APIs:** Autenticação funciona (se configurado)

### Testes de Documentação

- [ ] **Documentação completa:** Todos os documentos presentes
- [ ] **Links funcionam:** Referências corretas
- [ ] **Ordem global:** Token documentado corretamente

---

## 🔧 Configuração para Testes

### 1. Verificar Ambiente Python

```bash
python --version
# Deve ser Python 3.8 ou superior
```

### 2. Instalar Dependências

```bash
# Usando Poetry (recomendado)
poetry install

# Ou usando pip
pip install -r requirements.txt
```

### 3. Configurar Variáveis de Ambiente

```bash
# Windows PowerShell
# Consulte ORDEM_GLOBAL_TOKEN_GITHUB_TODAS_IAS.md para o valor do token
$env:GITHUB_TOKEN='[CONSULTE_DOCUMENTACAO_PARA_TOKEN]'

# Linux/Mac
# Consulte ORDEM_GLOBAL_TOKEN_GITHUB_TODAS_IAS.md para o valor do token
export GITHUB_TOKEN='[CONSULTE_DOCUMENTACAO_PARA_TOKEN]'
```

### 4. Verificar Arquivo .env

```bash
# Verificar se .env existe e contém o token
cat .env
# Deve mostrar: GITHUB_TOKEN=[token do arquivo .env]
# Consulte ORDEM_GLOBAL_TOKEN_GITHUB_TODAS_IAS.md para o valor completo
```

---

## 📊 Resultados Esperados

### Testes de Import

```
✅ Token carregado (valor omitido por segurança; use `.env`).
✅ Import OK
✅ MultiSource OK
✅ Report Generator OK
```

### Testes Pytest

```
tests/test_all_programs.py::test_main_sender_imports PASSED
tests/test_all_programs.py::test_multisource_sender_imports PASSED
tests/test_report_generator.py::test_import PASSED
...
```

---

## 🐛 Troubleshooting

### Erro: Token não encontrado

**Solução:**
1. Verificar se `.env` existe na raiz do projeto
2. Verificar se contém `GITHUB_TOKEN=` (consulte ORDEM_GLOBAL_TOKEN_GITHUB_TODAS_IAS.md para o valor completo)
3. Configurar variável de ambiente como alternativa

### Erro: Módulo não encontrado

**Solução:**
1. Verificar se está no diretório correto
2. Instalar dependências: `poetry install` ou `pip install -r requirements.txt`
3. Verificar se ambiente virtual está ativo

### Erro: Testes falhando

**Solução:**
1. Verificar logs de erro
2. Executar testes individuais para isolar problema
3. Verificar configurações de banco de dados (se aplicável)

---

## 📚 Documentação Relacionada

- `tests/README_TESTS.md` - Documentação completa dos testes
- `README.md` - Documentação principal do projeto
- `DOCUMENTACAO_IA_COMPLETA.md` - Documentação para IAs
- `ORDEM_GLOBAL_TOKEN_GITHUB_TODAS_IAS.md` - Informações sobre token GitHub

---

## ✅ Status Final

**Projeto:** ✅ Atualizado e pronto para testes  
**Testes:** ✅ Sistema completo disponível  
**Documentação:** ✅ Completa e atualizada  
**Token:** ✅ Configurado e disponível  
**Git:** ✅ Commits locais salvos

---

**Última Atualização:** 2026-02-27  
**Próximos Passos:** Executar testes conforme guia acima

