# 📚 Documentação Completa para IA - Blessed Quiz Enviador de Vídeos

**Versão:** 1.0  
**Data de Criação:** 2026-02-27  
**Última Atualização:** 2026-02-27  
**Status:** ✅ Completo e Atualizado

---

## 🎯 Propósito deste Documento

Este documento serve como **referência completa e obrigatória** para todas as IAs que trabalham neste projeto. Ele contém:

- ✅ Análise completa de cada programa
- ✅ Histórico detalhado de evolução
- ✅ Funcionalidades e regras de cada componente
- ✅ Estrutura de arquivos e dependências
- ✅ Regras de atualização obrigatória
- ✅ Guia de consulta rápida

**⚠️ IMPORTANTE:** Antes de qualquer modificação, leia este documento completamente.

---

## 🚨 ORDEM GLOBAL - TOKEN GITHUB (LEIA PRIMEIRO!)

**⚠️ ORDEM CRÍTICA:** Antes de QUALQUER operação Git no GitHub:

📄 **LEIA OBRIGATORIAMENTE:** `ORDEM_GLOBAL_TOKEN_GITHUB_TODAS_IAS.md`

**TOKEN GITHUB:**
- **Valor:** Consulte `ORDEM_GLOBAL_TOKEN_GITHUB_TODAS_IAS.md` ou arquivo `.env`
- **Onde está:** Arquivo `.env`, variável de ambiente `GITHUB_TOKEN`, memória permanente da IA
- **Como usar:** Carregar do `.env` ou usar variável de ambiente
- **NUNCA:** Commitar o token em arquivos

**CONSULTE:** `ORDEM_GLOBAL_TOKEN_GITHUB_TODAS_IAS.md` para informações completas.

---

## 🏆 REGRA DE OURO - CÓPIAS E VERSÕES

**⚠️ ATENÇÃO CRÍTICA:** Antes de criar clone, nova versão ou programa derivado:

📄 **LEIA OBRIGATORIAMENTE:** `REGRAS_OURO_COPIAS_E_VERSOES.md`

**REGRA FUNDAMENTAL:** Quando copiar programa:
- ✅ **PRESERVE** toda documentação
- ✅ **PRESERVE** todos os comentários
- ✅ **PRESERVE** todos os logs
- ✅ **PRESERVE** todos os prints
- ✅ **PRESERVE** todos os testes
- ✅ **NUNCA** dispense, apague, esconda ou esqueça nada

---

---

## 📋 Índice

1. [Visão Geral do Projeto](#visão-geral-do-projeto)
2. [Análise Detalhada de Programas](#análise-detalhada-de-programas)
3. [Histórico de Evolução](#histórico-de-evolução)
4. [Regras de Atualização Obrigatória](#regras-de-atualização-obrigatória)
5. [Estrutura de Arquivos](#estrutura-de-arquivos)
6. [Dependências e Tecnologias](#dependências-e-tecnologias)
7. [Guia de Consulta Rápida](#guia-de-consulta-rápida)

---

## 🏗️ Visão Geral do Projeto

### Objetivo Principal

Sistema automatizado completo para gerenciamento de upload de vídeos para múltiplas plataformas (YouTube, X/Twitter, TikTok) com:

- Upload automático com agendamento inteligente
- Sincronização de playlists e banco de dados
- Business Intelligence e relatórios avançados
- Validação e limpeza automática
- Sistema de checkpoint para continuidade

### Arquitetura Geral

```
┌─────────────────────────────────────────────────────────┐
│           Blessed Quiz Enviador de Vídeos               │
├─────────────────────────────────────────────────────────┤
│                                                          │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐ │
│  │   YouTube    │  │   X/Twitter  │  │    TikTok    │ │
│  │   Uploader   │  │   Uploader   │  │   Uploader   │ │
│  └──────┬───────┘  └──────┬───────┘  └──────┬───────┘ │
│         │                 │                 │         │
│         └─────────────────┼─────────────────┘         │
│                           │                            │
│                  ┌────────▼────────┐                   │
│                  │  Report         │                   │
│                  │  Generator      │                   │
│                  │  (BI System)    │                   │
│                  └────────┬────────┘                   │
│                           │                            │
│                  ┌────────▼────────┐                   │
│                  │  SQLite DB      │                   │
│                  │  (Local)        │                   │
│                  └─────────────────┘                   │
└─────────────────────────────────────────────────────────┘
```

### Tecnologias Principais

- **Python 3.13+**
- **SQLite3** (Banco de dados local)
- **Google YouTube API v3**
- **Twitter API v1.1 e v2**
- **TikTok API**
- **Poetry** (Gerenciamento de dependências)
- **Rich** (Interface de terminal)
- **Matplotlib/Seaborn** (Visualizações)
- **ReportLab** (Geração de PDFs)

---

## 📦 Análise Detalhada de Programas

### 1. BlessedQuizz_Short_youtube_sender_Choicer_V26.py

**Status:** ✅ Ativo (Versão Principal)  
**Linhas de Código:** ~8.040  
**Complexidade:** ⭐⭐⭐⭐⭐ (Muito Alta)

### 1.1. BlessedQuizz_Short_youtube_sender_Choicer_V26_MultiSource.py

**Status:** ✅ Ativo (Clone com Multi-Unidade)  
**Linhas de Código:** ~8.500+  
**Complexidade:** ⭐⭐⭐⭐⭐ (Muito Alta)

#### Funcionalidades Adicionais

1. **Busca em Múltiplas Unidades**
   - Tenta diretório principal (D:)
   - Tenta unidades alternativas (E:, F:, etc.)
   - Logs detalhados de cada tentativa

2. **Suporte para Google Drive**
   - Acessa via link compartilhado
   - Fallback quando unidades locais falham
   - Requer Google Drive File Stream/Backup and Sync

3. **Fallback Automático**
   - Sistema tenta todas as opções automaticamente
   - Usa primeira opção disponível
   - Logs informativos de qual opção foi usada

#### Funções Principais Adicionais

- `find_path_in_alternative_drives()` - Busca em unidades alternativas
- `extract_folder_id_from_google_drive_link()` - Extrai ID do Google Drive
- `access_google_drive_folder()` - Acessa pasta do Google Drive
- `find_source_path_with_fallback()` - Busca com fallback automático

#### Configurações Adicionais

- `ALTERNATIVE_DRIVES` - Lista de unidades alternativas
- `GOOGLE_DRIVE_SHARED_LINKS` - Links compartilhados do Google Drive
- `ENABLE_MULTI_DRIVE_SEARCH` - Habilitar/desabilitar busca multi-unidade
- `ENABLE_GOOGLE_DRIVE_SEARCH` - Habilitar/desabilitar busca no Google Drive

**Consulte:** `DOCUMENTACAO_MULTISOURCE.md` para detalhes completos.

**Agendador Windows (logon / boot / desligamento, menus por dia da semana):** `AGENDAMENTO_WINDOWS_MULTISOURCE.md` — instalador `instalar_agendamentos_com_boot_e_shutdown.ps1`, wrapper `BlessedQuiz_wrapper_menu_por_dia.ps1`.

#### Funcionalidades Principais

1. **Upload Automático de Vídeos**
   - Suporte a múltiplos tipos: Quizzes, Shorts Salmos, Long Psalms
   - Múltiplos idiomas: PT-BR, EN-US, ES-ES
   - Upload com retomada automática
   - Barras de progresso em tempo real

2. **Sistema de Agendamento**
   - Upload imediato
   - Agendamento simples (1 horário/dia)
   - Agendamento triplo (3 horários/dia)
   - Agendamento até limite de quota
   - Opção 6: Agendamento triplo light (9 vídeos/dia)
   - Opção 7: Agendamento triplo balanceado (9 vídeos/dia, distribuído igualmente por idioma - 3 PT-BR + 3 EN-US + 3 ES-ES)

3. **Sincronização de Playlists**
   - 4 estratégias: none, full_sync_day, hybrid_10_videos, hybrid_20_videos
   - Correção automática de inconsistências
   - Sistema de checkpoint para continuidade

4. **Validação e Limpeza**
   - Validação completa de vídeos publicados
   - Correção automática de uploads parciais
   - Limpeza de vídeos defeituosos
   - Detecção inteligente de categorias disponíveis

5. **Gerenciamento de Quota**
   - Monitoramento em tempo real
   - Ajuste automático de limites
   - Proteção contra excedência
   - Cálculos precisos baseados em testes reais

6. **Integração com Report Generator**
   - Execução automática após uploads
   - Execução após sincronização
   - Execução quando quota está baixa
   - Execução no final da execução diária

#### Variáveis de Configuração Críticas

```python
MAX_VIDEOS_PER_DAY = 25  # Limite máximo de vídeos por dia
DAILY_QUOTA_LIMIT = 40000  # Limite de quota da API (unidades)
ENABLE_SCHEDULING = False  # Ativa agendamento
ENABLE_TRIPLE_SCHEDULING = True  # Ativa agendamento triplo
NUM_DAYS_TO_SCHEDULE = 6  # Dias para agendar
INTERLEAVED_UPLOAD_SEQUENCE = [...]  # Sequência de upload
ENABLE_AUTO_PLAYLIST_FIX_IN_SANITIZATION = False  # Auto-fix playlists
ENABLE_COMPLETE_VALIDATION = False  # Validação completa (custosa)
ENABLE_SMART_CATEGORY_DETECTION = True  # Detecção inteligente
ENABLE_OPTIMIZED_LOGS = True  # Logs otimizados
ENABLE_VIDEO_COUNT_CACHE = True  # Cache de contagem
```

#### Fluxo de Execução

```
1. Inicialização
   ├─ Conecta ao banco de dados
   ├─ Autentica com YouTube API
   └─ Inicializa ProgressManager

2. Menu Interativo de Agendamento
   ├─ Opção 1: Upload Imediato
   ├─ Opção 2: Agendamento Simples
   ├─ Opção 3: Agendamento Triplo
   ├─ Opção 4: Agendamento até Limite
   ├─ Opção 5: Configuração do arquivo
   ├─ Opção 6: Agendamento Triplo Light
   └─ Opção 7: Agendamento Triplo Balanceado

3. Menu Interativo de Sincronização
   ├─ Opção 1: Modo Normal (sem sincronização)
   ├─ Opção 2: Sincronização Completa
   ├─ Opção 3: Híbrido 10 vídeos
   ├─ Opção 4: Híbrido 20 vídeos
   └─ Opção 5: Configuração do arquivo

4. Saneamento Pré-Processamento
   ├─ Verifica consistência DB ↔ Arquivos
   ├─ Verifica consistência DB ↔ YouTube
   └─ Corrige inconsistências (se habilitado)

5. Processamento de Uploads
   ├─ Para cada slot/horário:
   │  ├─ Para cada item na sequência:
   │  │  ├─ Busca vídeo disponível
   │  │  ├─ Faz upload
   │  │  ├─ Adiciona à playlist
   │  │  ├─ Define thumbnail
   │  │  ├─ Faz upload de legendas
   │  │  └─ Marca como enviado no DB
   │  └─ Atualiza barras de progresso
   └─ Verifica limites de quota

6. Saneamento Pós-Processamento
   ├─ Verifica consistência final
   └─ Corrige inconsistências restantes

7. Report Generator (se habilitado)
   ├─ Executa análise de dados
   ├─ Gera relatórios visuais
   └─ Atualiza métricas

8. Validação Completa (se habilitada)
   ├─ Valida todos os vídeos publicados
   └─ Remove vídeos defeituosos

9. Finalização
   ├─ Gera resumo executivo
   ├─ Fecha conexões
   └─ Salva checkpoints
```

#### Dependências Críticas

- `report_generator.py` - Para BI e sincronização
- `validate_all_published_videos.py` - Para validação completa
- `ENVIADOR DE VIDEOS X/BlessedQuizz_X_V3_qtde_videos.py` - Para upload no X
- Banco de dados SQLite em `G:\Outros computadores\DELL ALIENWARE\python\Blessed_Quiz\GERA SALMOS\Blessed_Quiz.db`

#### Regras Importantes

1. **NUNCA** modifique `INTERLEAVED_UPLOAD_SEQUENCE` sem atualizar documentação
2. **SEMPRE** atualize `GUIA_MENUS_SIMPLES.md` ao modificar menus
3. **SEMPRE** atualize `CHANGELOG.md` ao fazer mudanças
4. **SEMPRE** teste todas as opções de menu após modificações
5. **NUNCA** remova funcionalidades existentes sem deprecação adequada

---

### 2. report_generator.py

**Status:** ✅ Ativo (Versão 7.7)  
**Linhas de Código:** ~3.750  
**Complexidade:** ⭐⭐⭐⭐ (Alta)

#### Funcionalidades Principais

1. **Business Intelligence Completo**
   - Dashboard em PDF com múltiplas páginas
   - Análise de performance (views, likes, comments)
   - Análise temporal (melhores dias/horários)
   - Gráficos profissionais (300 DPI)
   - Métricas avançadas (CTR, retenção, crescimento)

2. **Sincronização de Três Vias**
   - Arquivos locais ↔ Banco de dados ↔ YouTube
   - Detecção de inconsistências
   - Correção automática (opcional)

3. **Limpeza Automática**
   - Limpeza de envios falhos
   - Limpeza inteligente de envios bem-sucedidos
   - Movimentação de vídeos confirmados

4. **Sistema de Checkpoint**
   - Continua de onde parou quando quota é excedida
   - Salva progresso em banco de dados
   - Recuperação automática

5. **Exportação de Dados**
   - Exportação para CSV
   - Dados formatados para análise externa

#### Modos de Execução

- `quick` - Apenas relatório (sem ações)
- `health` - Verificação de saúde (sem ações)
- `full` - Relatório completo com todas as ações
- `sync_only` - Apenas sincronização (sem relatório)
- `auto` - Decisão automática baseada em contexto

#### Argumentos de Linha de Comando

```bash
--clean-failed      # Limpa envios falhos
--clean-success     # Limpa envios bem-sucedidos
--move-confirmed    # Move vídeos confirmados
--sync-db           # Sincroniza banco de dados
--no-report         # Não gera relatório
--dry-run           # Simula ações sem executar
--force-refresh     # Força atualização de cache
--export-csv        # Exporta dados para CSV
```

#### Dependências Críticas

- `BlessedQuizz_Short_youtube_sender_Choicer_V26.py` - Para estrutura de pastas
- Banco de dados SQLite
- Google YouTube API v3

#### Regras Importantes

1. **SEMPRE** mantenha sincronia com estrutura de pastas do script principal
2. **SEMPRE** atualize `VIDEO_TYPES` se estrutura mudar
3. **NUNCA** remova resumos executivos obrigatórios
4. **SEMPRE** trate quota excedida graciosamente

---

### 3. validate_all_published_videos.py

**Status:** ✅ Ativo  
**Linhas de Código:** ~500  
**Complexidade:** ⭐⭐⭐ (Média)

#### Funcionalidades Principais

1. **Validação Completa de Vídeos**
   - Valida todos os vídeos publicados no canal
   - Verifica integridade (disponibilidade, metadados)
   - Identifica vídeos defeituosos

2. **Modo Dry-Run**
   - Simula validação sem deletar
   - Gera relatório de vídeos defeituosos

3. **Remoção de Vídeos Defeituosos**
   - Remove vídeos que não podem ser reproduzidos
   - Atualiza banco de dados
   - Gera relatório de remoções

#### Uso

```bash
python validate_all_published_videos.py
python validate_all_published_videos.py --dry-run
```

---

### 4. ENVIADOR DE VIDEOS X/BlessedQuizz_X_V3_qtde_videos.py

**Status:** ✅ Ativo  
**Linhas de Código:** ~1.200  
**Complexidade:** ⭐⭐⭐ (Média)

#### Funcionalidades Principais

1. **Upload para X/Twitter**
   - Upload de vídeos curtos
   - Suporte a múltiplos idiomas
   - Agendamento de posts

2. **Integração com Sistema Principal**
   - Executado automaticamente após uploads do YouTube
   - Recebe número de uploads como parâmetro
   - Sistema de espera para evitar conflitos

#### Dependências

- Twitter API v1.1 e v2
- `tweepy` library
- Banco de dados SQLite

---

### 5. ENVIADOR DE VIDEOS TIKTOK/BlessedQuizz_TIKTOK_sender_V6.py

**Status:** ✅ Ativo  
**Linhas de Código:** ~800  
**Complexidade:** ⭐⭐⭐ (Média)

#### Funcionalidades Principais

1. **Upload para TikTok**
   - Upload de vídeos curtos
   - Suporte a múltiplos idiomas
   - Gerenciamento de hashtags

#### Dependências

- TikTok API
- Banco de dados SQLite

---

## 📜 Histórico de Evolução

### Versão 26.4 (2026-01-19)

**Principais Mudanças:**
- ✅ Reorganização de `INTERLEAVED_UPLOAD_SEQUENCE` (agrupada por idioma)
- ✅ Criação de `GUIA_MENUS_SIMPLES.md`
- ✅ Documentação detalhada no cabeçalho do script
- ✅ Comentários obrigatórios para IAs futuras
- ✅ Opção 6: Agendamento Triplo Light (9 vídeos/dia)
- ✅ Opção 7: Agendamento Triplo Balanceado (9 vídeos/dia, distribuído)

**Impacto:**
- Melhor organização por idioma em cada slot
- Documentação mais acessível
- Melhor experiência do usuário

---

### Versão 26.3 (2026-01-07)

**Principais Mudanças:**
- ✅ Ajuste de `MAX_VIDEOS_PER_DAY` de 20 para 21
- ✅ Ajuste de `DAILY_QUOTA_LIMIT` para 35.700
- ✅ Menu interativo de modo de agendamento
- ✅ Detecção melhorada de quota excedida

**Impacto:**
- Quota não estoura mais com 21 vídeos
- Melhor controle de agendamento
- Cálculos mais precisos

---

### Versão 26.2 (2026-01-06)

**Principais Mudanças:**
- ✅ Correção de AttributeError 'closed'
- ✅ Correção de ZeroDivisionError
- ✅ Mensagens de limite corrigidas
- ✅ Lógica de reserva de espaço corrigida

**Impacto:**
- Sistema mais estável
- Mensagens mais claras

---

### Versão 26.1 (2026-01-02)

**Principais Mudanças:**
- ✅ Organização de arquivos DEPRECATED
- ✅ Correção de todos os 119 testes
- ✅ Projeto higienizado

**Impacto:**
- Estrutura mais organizada
- Testes 100% passando

---

### Versão 26.0 (2026-01-02)

**Principais Mudanças:**
- ✅ Integração completa do Report Generator
- ✅ 4 pontos de integração no fluxo principal
- ✅ Documentação expandida

**Impacto:**
- BI integrado ao fluxo principal
- Melhor visibilidade de dados

---

### Versão 25.0 (2026-01-01)

**Principais Mudanças:**
- ✅ Sistema de sanitização com checkpoint
- ✅ Correção automática de uploads parciais
- ✅ Validação de vídeos defeituosos
- ✅ Gerenciamento de quota aprimorado

**Impacto:**
- Sistema mais robusto
- Melhor recuperação de erros

---

### Report Generator v7.7 (2025-12-27)

**Principais Mudanças:**
- ✅ Tratamento robusto de quota excedida
- ✅ Algoritmo de matching melhorado (+58%)
- ✅ Validação contínua do sistema
- ✅ Resumos executivos obrigatórios

**Impacto:**
- Sistema não trava mais com quota excedida
- Melhor correspondência de dados
- Relatórios mais completos

---

## 📋 Regras de Atualização Obrigatória

### ⚠️ REGRA FUNDAMENTAL

**TODA modificação de código DEVE ser acompanhada de atualização de documentação.**

### Checklist Obrigatório

Ao modificar qualquer arquivo, você DEVE:

#### 1. Código Python (.py)

- [ ] Atualizar comentários inline explicando mudanças
- [ ] Atualizar docstrings de funções modificadas
- [ ] Atualizar `CHANGELOG.md` com descrição detalhada
- [ ] Atualizar este documento (`DOCUMENTACAO_IA_COMPLETA.md`) se funcionalidades mudarem
- [ ] Atualizar `README.md` se estrutura ou uso mudar
- [ ] Atualizar `GUIA_MENUS_SIMPLES.md` se menus mudarem
- [ ] Atualizar `AVISOS_OBRIGATORIOS_IA.md` se regras mudarem

#### 2. Documentação Markdown (.md)

- [ ] Atualizar data de "Última Atualização"
- [ ] Adicionar entrada no `CHANGELOG.md`
- [ ] Verificar links e referências
- [ ] Validar formatação Markdown

#### 3. Scripts de Automação (.bat, .ps1)

- [ ] Adicionar comentários explicativos
- [ ] Documentar parâmetros e uso
- [ ] Atualizar `README.md` se necessário

#### 4. Configuração (pyproject.toml, .json)

- [ ] Documentar novas dependências
- [ ] Explicar mudanças de versão
- [ ] Atualizar `README.md` se necessário

### Template de Atualização do CHANGELOG

```markdown
## [Versão] - YYYY-MM-DD

### Adicionado
- ✅ Descrição detalhada do que foi adicionado

### Modificado
- ✅ Descrição detalhada do que foi modificado

### Corrigido
- ✅ Descrição detalhada do que foi corrigido

### Removido
- ✅ Descrição detalhada do que foi removido (se aplicável)

### Impacto
- Explicação do impacto das mudanças
```

### Template de Atualização de Documentação

```markdown
**Última Atualização:** YYYY-MM-DD

### Mudanças nesta Versão

- Descrição das mudanças
- Impacto nas funcionalidades
- Notas importantes
```

---

## 📁 Estrutura de Arquivos

```
ENVIADOR DE VIDEOS/
├── BlessedQuizz_Short_youtube_sender_Choicer_V26.py  # ⭐ Script principal
├── report_generator.py                                # ⭐ Report Generator
├── validate_all_published_videos.py                   # Validação completa
├── check_youtube_quota.py                            # Verificação de quota
├── clean_failed_folders.py                            # Limpeza de falhos
├── test_*.py                                          # Scripts de teste
├── README.md                                          # Documentação principal
├── CHANGELOG.md                                       # Histórico de mudanças
├── DOCUMENTACAO_IA_COMPLETA.md                        # ⭐ Este documento
├── AVISOS_OBRIGATORIOS_IA.md                         # Avisos obrigatórios
├── GUIA_MENUS_SIMPLES.md                             # Guia de menus
├── DOCUMENTACAO_COMPLETA.md                          # Documentação completa
├── executar_*.bat                                     # Scripts batch
├── criar_tarefas_*.ps1                                # Scripts PowerShell
├── ENVIADOR DE VIDEOS X/
│   └── BlessedQuizz_X_V3_qtde_videos.py
├── ENVIADOR DE VIDEOS TIKTOK/
│   └── BlessedQuizz_TIKTOK_sender_V6.py
├── Relatórios de Envio/
│   └── published-content-report/
├── tests/
│   └── [testes completos]
└── DEPRECATED/
    ├── code/          # Versões antigas
    ├── docs/          # Documentação antiga
    └── logs/          # Logs antigos
```

---

## 🔧 Dependências e Tecnologias

### Dependências Principais (pyproject.toml)

```toml
[tool.poetry.dependencies]
python = "^3.13"
google-api-python-client = "^2.0.0"
google-auth-oauthlib = "^1.0.0"
google-auth-httplib2 = "^0.1.0"
pandas = "^2.0.0"
numpy = "^1.24.0"
matplotlib = "^3.7.0"
seaborn = "^0.12.0"
reportlab = "^4.0.0"
rich = "^13.0.0"
tweepy = "^4.14.0"
```

### APIs Utilizadas

- **Google YouTube API v3**
  - Escopos: `youtube.upload`, `youtube.force-ssl`
  - Quota: 40.000 unidades/dia
  - Operações principais: upload, playlists, thumbnails, legendas

- **Twitter API v1.1 e v2**
  - Upload de vídeos
  - Agendamento de posts
  - Gerenciamento de mídia

- **TikTok API**
  - Upload de vídeos
  - Gerenciamento de hashtags

---

## 🚀 Guia de Consulta Rápida

### Para Modificar Menus

1. Localizar função `show_*_menu()` no script principal
2. Modificar opções e lógica
3. Atualizar `GUIA_MENUS_SIMPLES.md`
4. Atualizar `CHANGELOG.md`
5. Testar todas as opções

### Para Adicionar Novo Tipo de Vídeo

1. Adicionar entrada em `VIDEO_TYPES`
2. Atualizar `report_generator.py` (VIDEO_TYPES)
3. Atualizar documentação
4. Testar upload completo

### Para Modificar Estratégia de Sincronização

1. Modificar `SANITIZATION_SYNC_STRATEGY` ou menu
2. Atualizar `adjust_sync_limit_based_on_daily_limit()`
3. Atualizar `GUIA_MENUS_SIMPLES.md`
4. Testar todas as estratégias

### Para Corrigir Bug

1. Identificar causa raiz
2. Corrigir código
3. Adicionar testes (se aplicável)
4. Atualizar `CHANGELOG.md`
5. Atualizar este documento se funcionalidade mudar

### Para Adicionar Nova Funcionalidade

1. Implementar código
2. Adicionar documentação inline
3. Atualizar `CHANGELOG.md`
4. Atualizar `README.md` se necessário
5. Atualizar este documento
6. Testar completamente

---

## ✅ Checklist Final para IAs

Antes de finalizar qualquer modificação:

- [ ] Código testado e funcionando
- [ ] Comentários atualizados
- [ ] Docstrings atualizadas
- [ ] `CHANGELOG.md` atualizado
- [ ] `DOCUMENTACAO_IA_COMPLETA.md` atualizado (se necessário)
- [ ] `README.md` atualizado (se necessário)
- [ ] `GUIA_MENUS_SIMPLES.md` atualizado (se menus mudaram)
- [ ] `AVISOS_OBRIGATORIOS_IA.md` atualizado (se regras mudaram)
- [ ] Testes passando (se aplicável)
- [ ] Logs verificados
- [ ] Prints/testes manuais realizados

---

**Última Atualização:** 2026-02-27  
**Próxima Revisão:** Sempre que houver mudanças significativas

