# 🧪 Guia de Testes - Blessed Quiz

⚠️ **AVISO OBRIGATÓRIO**: Antes de modificar qualquer arquivo de teste, leia `AVISOS_OBRIGATORIOS_IA.md`

---

## 📋 Estrutura de Testes

### Arquivos de Teste

- **`test_all_programs.py`**: ⭐ **OBRIGATÓRIO** - Testes para TODOS os programas do projeto
- **`test_tests.py`**: ⭐ **OBRIGATÓRIO** - Meta-testes (testes dos testes)
- **`test_documentation.py`**: ⭐ **OBRIGATÓRIO** - Validação de documentação
- **`test_report_generator.py`**: Testes completos para `report_generator.py`
  - Funções de normalização e parsing de títulos
  - Validação de dados
  - Operações com DataFrames
  - Operações com banco de dados
  - Integração com YouTube API
  - Geração de relatórios
  - Operações de limpeza
  - Tratamento de erros
  - Testes de integração

- **`test_blessed_quiz_sender.py`**: Testes para gerador de vídeos
  - Estrutura de vídeos gerados
  - Convenção de nomes
  - Estrutura de pastas
  - Sincronização com banco de dados
  - Consistência com report_generator

- **`test_integration.py`**: Testes de integração end-to-end
  - Fluxo completo do sistema
  - Recuperação de erros
  - Logs e relatórios

- **`test_libraries.py`**: Validação de dependências
  - Verificação de todas as bibliotecas instaladas

- **`test_video_generation.py`**: Testes de geração de vídeos
  - Diferentes formatos e idiomas
  - Validação de metadados
  - Validação de qualidade
  - Compatibilidade de formato

- **`conftest.py`**: Fixtures compartilhadas
  - Banco de dados temporário
  - Dados de exemplo
  - Mocks de serviços

---

## 🚀 Como Executar

### Executar TODOS os Testes (Recomendado)

```bash
# Script automatizado que executa todos os testes
python tests/run_all_tests.py

# Com cobertura
python tests/run_all_tests.py --coverage
```

### Executar Todos os Testes (pytest direto)

```bash
pytest tests/ -v
```

### Executar Testes Específicos

```bash
# Apenas testes do report_generator
pytest tests/test_report_generator.py -v

# Apenas testes do gerador de vídeos
pytest tests/test_blessed_quiz_sender.py -v

# Apenas testes de integração
pytest tests/test_integration.py -v
```

### Executar com Cobertura

```bash
# Cobertura básica
pytest tests/ --cov=report_generator --cov-report=term

# Cobertura com relatório HTML
pytest tests/ --cov=report_generator --cov-report=html

# Abrir relatório HTML
# Windows: start htmlcov/index.html
# Linux/Mac: open htmlcov/index.html
```

### Executar Testes Específicos por Nome

```bash
# Testes que contêm "title" no nome
pytest tests/ -k "title" -v

# Testes que contêm "database" no nome
pytest tests/ -k "database" -v
```

---

## 📊 Cobertura de Testes

### Meta de Cobertura

- **Mínimo**: 70%
- **Ideal**: > 80%
- **Excelente**: > 90%

### Verificar Cobertura Atual

```bash
pytest tests/ --cov=report_generator --cov-report=term-missing
```

---

## 🐛 Debugging de Testes

### Executar com Output Detalhado

```bash
pytest tests/ -v -s
```

### Executar Apenas Testes que Falharam

```bash
pytest tests/ --lf
```

### Executar com PDB (Debugger)

```bash
pytest tests/ --pdb
```

---

## ✅ Checklist Antes de Commitar

- [ ] **TODOS os testes passam**: `python tests/run_all_tests.py`
- [ ] **Testes de documentação passam**: `pytest tests/test_documentation.py -v`
- [ ] **Meta-testes passam**: `pytest tests/test_tests.py -v`
- [ ] Cobertura de testes > 70%: `pytest tests/ --cov`
- [ ] Novos testes criados para novas funcionalidades
- [ ] Testes atualizados para funcionalidades modificadas
- [ ] **TODA documentação atualizada** (README.md, README_REPORT_GENERATOR.md, etc.)
- [ ] Avisos obrigatórios presentes em novos arquivos

---

## 📝 Adicionando Novos Testes

### Template de Teste

```python
def test_nova_funcionalidade():
    """Testa nova funcionalidade X"""
    # Arrange (preparar)
    dados_teste = criar_dados_teste()
    
    # Act (executar)
    resultado = funcao_teste(dados_teste)
    
    # Assert (validar)
    assert resultado == esperado
    assert condicao_adicional
```

### Boas Práticas

1. **Um teste, uma funcionalidade**
2. **Nome descritivo**: `test_o_que_esta_testando`
3. **Arrange-Act-Assert**: Estrutura clara
4. **Isolamento**: Testes não devem depender uns dos outros
5. **Fixtures**: Use fixtures para setup comum
6. **Mocks**: Use mocks para dependências externas

---

## 🔧 Manutenção de Testes

### Quando Atualizar Testes

- ✅ Nova funcionalidade adicionada
- ✅ Funcionalidade modificada
- ✅ Bug corrigido (adicionar teste de regressão)
- ✅ Refatoração que muda comportamento

### Quando Não Atualizar Testes

- ❌ Apenas mudanças de estilo/formatação
- ❌ Comentários adicionados
- ❌ Documentação atualizada

---

**Última atualização**: 27/12/2025  
**Versão**: 1.0

