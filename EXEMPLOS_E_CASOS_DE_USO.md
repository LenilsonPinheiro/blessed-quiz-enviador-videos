# Exemplos e Casos de Uso - Blessed Quiz V26

Este documento apresenta exemplos práticos e casos de uso para o sistema Blessed Quiz V26 com integração do Report Generator.

---

## 📋 Índice

1. [Casos de Uso Comuns](#casos-de-uso-comuns)
2. [Exemplos de Configuração](#exemplos-de-configuração)
3. [Cenários de Execução](#cenários-de-execução)
4. [Troubleshooting com Exemplos](#troubleshooting-com-exemplos)

---

## 🎯 Casos de Uso Comuns

### Caso 1: Operação Normal Diária

**Objetivo**: Enviar vídeos novos e manter sistema sincronizado

**Configuração**:
```python
ENABLE_REPORT_GENERATOR = True
REPORT_EXECUTION_MODE = "auto"
REPORT_AFTER_UPLOADS = True
REPORT_AFTER_UPLOADS_MIN_VIDEOS = 5
REPORT_AT_END = True
REPORT_AFTER_SYNC = True
```

**O que acontece**:
1. Script envia vídeos normalmente
2. Após 5+ uploads, executa Report Generator em modo "quick" (relatório rápido)
3. Após sincronização, executa Report Generator em modo "health" (verificação)
4. No final, executa Report Generator em modo "full" (relatório completo)

**Resultado**: Relatórios automáticos sem intervenção manual

---

### Caso 2: Sincronização Massiva

**Objetivo**: Sincronizar muitos vídeos que estão faltando nas playlists

**Configuração**:
```python
ENABLE_AUTO_PLAYLIST_FIX_IN_SANITIZATION = True
SANITIZATION_SYNC_STRATEGY = "full_sync_day"
SKIP_UPLOADS_ON_FULL_SYNC_DAY = True
ENABLE_REPORT_GENERATOR = True
REPORT_EXECUTION_MODE = "auto"
REPORT_AFTER_SYNC = True
```

**Execução**:
1. Escolher opção 2 no menu (Sincronização Completa)
2. Script pula uploads e foca apenas em sincronização
3. Após sincronização, executa Report Generator em modo "health"
4. Gera relatório de saúde do sistema

**Resultado**: Até 20 vídeos sincronizados por dia + relatório de verificação

---

### Caso 3: Balanceamento Upload + Sincronização

**Objetivo**: Enviar alguns vídeos novos e sincronizar alguns existentes

**Configuração**:
```python
ENABLE_AUTO_PLAYLIST_FIX_IN_SANITIZATION = True
SANITIZATION_SYNC_STRATEGY = "hybrid_10_videos"
ENABLE_REPORT_GENERATOR = True
REPORT_EXECUTION_MODE = "auto"
```

**Execução**:
1. Escolher opção 3 no menu (Híbrido 10 vídeos)
2. Script envia até 10 vídeos novos
3. Sincroniza até 10 vídeos (respeitando limite de 20 total)
4. Executa Report Generator após cada operação

**Resultado**: 10 uploads + 10 sincronizações + relatórios automáticos

---

### Caso 4: Apenas Análise (Sem Ações)

**Objetivo**: Gerar relatórios sem executar ações de limpeza/sincronização

**Configuração**:
```python
ENABLE_REPORT_GENERATOR = True
REPORT_EXECUTION_MODE = "quick"
REPORT_AT_END = True
REPORT_CLEANUP_ACTIONS = {
    "clean_failed": False,
    "clean_success": False,
    "move_confirmed": False,
    "sync_db": False
}
```

**O que acontece**:
- Report Generator executa apenas análise e geração de PDF
- Não executa limpeza ou sincronização
- Consome pouca quota (~100 unidades)

**Resultado**: Relatório PDF com análises, sem modificações no sistema

---

### Caso 5: Monitoramento de Quota

**Objetivo**: Executar análises quando quota está baixa

**Configuração**:
```python
ENABLE_REPORT_GENERATOR = True
REPORT_WHEN_QUOTA_LOW = True
REPORT_QUOTA_THRESHOLD = 5000
REPORT_EXECUTION_MODE = "quick"
```

**O que acontece**:
- Durante uploads, quando quota < 5000, executa Report Generator
- Modo "quick" consome pouca quota (~100 unidades)
- Gera relatório rápido para análise

**Resultado**: Análises mesmo quando quota está baixa

---

## ⚙️ Exemplos de Configuração

### Configuração 1: Máxima Automação

```python
# Report Generator sempre ativo
ENABLE_REPORT_GENERATOR = True
REPORT_EXECUTION_MODE = "auto"

# Executar em todos os pontos
REPORT_AFTER_UPLOADS = True
REPORT_AFTER_UPLOADS_MIN_VIDEOS = 3  # Mínimo baixo
REPORT_AFTER_SYNC = True
REPORT_AT_END = True
REPORT_WHEN_QUOTA_LOW = True

# Ações completas no final
REPORT_CLEANUP_ACTIONS = {
    "clean_failed": True,
    "clean_success": False,  # Preserva .mp3
    "move_confirmed": True,
    "sync_db": True
}
```

**Uso**: Operação diária normal com máxima visibilidade

---

### Configuração 2: Economia de Quota

```python
# Report Generator apenas no final
ENABLE_REPORT_GENERATOR = True
REPORT_EXECUTION_MODE = "quick"  # Apenas relatório, sem ações

# Executar apenas no final
REPORT_AFTER_UPLOADS = False
REPORT_AFTER_SYNC = False
REPORT_AT_END = True
REPORT_WHEN_QUOTA_LOW = False

# Sem ações de limpeza
REPORT_CLEANUP_ACTIONS = {
    "clean_failed": False,
    "clean_success": False,
    "move_confirmed": False,
    "sync_db": False
}
```

**Uso**: Quando precisa economizar quota para uploads

---

### Configuração 3: Foco em Sincronização

```python
# Report Generator após sincronização
ENABLE_REPORT_GENERATOR = True
REPORT_EXECUTION_MODE = "health"  # Verificação de saúde

# Executar após sincronização
REPORT_AFTER_UPLOADS = False
REPORT_AFTER_SYNC = True
REPORT_AT_END = False
REPORT_WHEN_QUOTA_LOW = False
```

**Uso**: Quando focado em sincronização de playlists

---

## 🎬 Cenários de Execução

### Cenário 1: Primeira Execução do Dia

**Situação**: Início do dia, quota completa (35.000 unidades)

**Fluxo**:
1. Script inicia
2. Executa sanitização pré-processamento
3. Se houver sincronização, executa Report Generator (modo "health")
4. Inicia uploads
5. Após 5+ uploads, executa Report Generator (modo "quick")
6. Continua uploads até quota ou fim de vídeos
7. Executa sanitização pós-processamento
8. Executa Report Generator final (modo "full")

**Resultado**: Sistema totalmente sincronizado e analisado

---

### Cenário 2: Quota Baixa Durante Execução

**Situação**: Durante uploads, quota cai para < 5000 unidades

**Fluxo**:
1. Script detecta quota < 5000
2. Executa Report Generator (modo "quick") - consome ~100 unidades
3. Continua uploads até quota exceder ou fim de vídeos
4. Executa Report Generator final (modo "full")

**Resultado**: Análises mesmo com quota baixa

---

### Cenário 3: Sincronização Completa

**Situação**: Escolhida opção 2 (Sincronização Completa)

**Fluxo**:
1. Script pula uploads (SKIP_UPLOADS_ON_FULL_SYNC_DAY = True)
2. Executa sanitização com sincronização (até 20 vídeos)
3. Executa Report Generator (modo "health")
4. Executa sanitização pós-processamento
5. Executa Report Generator final (modo "full")

**Resultado**: Até 20 vídeos sincronizados + relatórios de verificação

---

### Cenário 4: Múltiplos Ciclos de Upload

**Situação**: Modo contínuo com múltiplos ciclos

**Fluxo**:
1. Ciclo 1: 6 vídeos enviados → Report Generator (modo "quick")
2. Ciclo 2: 4 vídeos enviados → Report Generator (modo "quick")
3. Ciclo 3: 0 vídeos (sem mais vídeos) → Para
4. Executa sanitização pós-processamento
5. Executa Report Generator final (modo "full")

**Resultado**: Relatórios após cada ciclo + relatório final completo

---

## 🔧 Troubleshooting com Exemplos

### Problema 1: Report Generator Não Executa

**Sintoma**: Report Generator não é executado mesmo com configuração ativa

**Verificações**:
```python
# Verificar se está habilitado
ENABLE_REPORT_GENERATOR = True  # Deve ser True

# Verificar condições
REPORT_AFTER_UPLOADS_MIN_VIDEOS = 5  # Se enviou < 5, não executa
REPORT_QUOTA_THRESHOLD = 5000  # Se quota > 5000, não executa em modo "quota_low"
```

**Solução**: Ajustar configurações conforme necessário

---

### Problema 2: Report Generator Consome Muita Quota

**Sintoma**: Quota esgotada rapidamente após executar Report Generator

**Causa**: Modo "full" com todas as ações ativadas

**Solução**:
```python
# Usar modo "quick" ou "health"
REPORT_EXECUTION_MODE = "quick"  # Apenas relatório, sem ações

# Ou desabilitar ações específicas
REPORT_CLEANUP_ACTIONS = {
    "clean_failed": False,  # Desabilitar limpeza
    "clean_success": False,
    "move_confirmed": False,
    "sync_db": False  # Desabilitar sincronização
}
```

---

### Problema 3: Report Generator Falha com Erro

**Sintoma**: Report Generator retorna erro ao executar

**Verificações**:
1. Verificar se `report_generator.py` existe no diretório
2. Verificar se dependências estão instaladas:
   ```bash
   poetry install
   ```
3. Verificar logs em `youtube_uploader_v26.log`

**Solução**: 
- Instalar dependências faltantes
- Verificar permissões de arquivo
- Verificar se banco de dados está acessível

---

### Problema 4: Relatórios Não São Gerados

**Sintoma**: Report Generator executa mas não gera PDF

**Causa**: Modo "sync_only" ou `--no-report` ativo

**Solução**:
```python
# Usar modo que gera relatório
REPORT_EXECUTION_MODE = "quick"  # ou "health" ou "full"
# NÃO usar "sync_only" se quiser relatório
```

---

## 📊 Exemplos de Saída

### Exemplo 1: Execução Após Uploads

```
=== Resumo do Ciclo #1 ===
  Uploads neste ciclo: 6
  Total de uploads: 6
  Quota usada: 10,206 / 35,000 (29.2%)

📊 Executando Report Generator (modo: quick)...
✓ Report Generator executado com sucesso
Últimas mensagens:
  [OK] Relatorio gerado com sucesso: Relatorio_BI_Blessed_Quiz.pdf
  Total de Vídeos Publicados: 1,053
  Total de Visualizações: 125,430
```

### Exemplo 2: Execução Após Sincronização

```
[SANITIZE POST] Saneamento concluído.
Vídeos verificados: 1146, Corrigidos na playlist: 12

📊 Executando Report Generator (modo: health)...
✓ Report Generator executado com sucesso
Últimas mensagens:
  [OK] Relatorio gerado com sucesso: Relatorio_BI_Blessed_Quiz.pdf
  [AVISO] ATENCAO: 0 envios fantasmas encontrados
  Qualidade dos Dados: 95.2/100
```

### Exemplo 3: Execução Final

```
📊 Executando Report Generator Final (modo: full)...
✓ Report Generator executado com sucesso
Últimas mensagens:
  [OK] Relatorio gerado com sucesso: Relatorio_BI_Blessed_Quiz.pdf
  Limpeza de envios falhos: 3 pastas removidas, 3 registros revertidos
  Vídeos confirmados movidos: 5 vídeos movidos para 'Sended'
  Sincronização do banco de dados: 12 vídeos atualizados
```

---

## 🎓 Dicas de Uso

### Dica 1: Comece com Modo "auto"

O modo "auto" escolhe automaticamente o melhor modo baseado no contexto:
- Após uploads → "quick" (rápido)
- Após sincronização → "health" (verificação)
- No final → "full" (completo)

### Dica 2: Ajuste Mínimo de Vídeos

Se quiser relatórios mais frequentes:
```python
REPORT_AFTER_UPLOADS_MIN_VIDEOS = 3  # Em vez de 5
```

### Dica 3: Economize Quota

Para economizar quota, use modo "quick" e desabilite ações:
```python
REPORT_EXECUTION_MODE = "quick"
REPORT_CLEANUP_ACTIONS = {
    "clean_failed": False,
    "clean_success": False,
    "move_confirmed": False,
    "sync_db": False
}
```

### Dica 4: Foco em Sincronização

Para focar em sincronização, execute apenas após sync:
```python
REPORT_AFTER_UPLOADS = False
REPORT_AFTER_SYNC = True
REPORT_AT_END = False
```

---

**Última Atualização**: 2026-01-02  
**Versão**: 1.0  
**Para Blessed Quiz V26**

