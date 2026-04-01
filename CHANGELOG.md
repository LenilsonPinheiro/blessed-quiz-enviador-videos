# Changelog - Blessed Quiz Enviador de Vídeos

Todas as mudanças notáveis neste projeto serão documentadas neste arquivo.

## [Segurança Git / PAT] - 2026-04-01

### Corrigido
- PATs reais removidos da documentação (`REGRAS_TOKEN_GITHUB_GLOBAL`, `ORDEM_GLOBAL`, `GUIA_TESTES`) e de `load_env_helper.py` (valor apenas via `.env` / `GITHUB_TOKEN`).
- Histórico local condensado num único commit sobre `origin/main` para o push não transportar blobs antigos com segredos (alternativa ao `git filter-repo`, que falhou por corrupção de pack no ambiente Windows).

### Importante
- **Revogue no GitHub** qualquer PAT que tenha aparecido em commits antigos ou em chat (Settings → Developer settings → PAT).
- Execute `git push -u origin main` na sua máquina se o push automático ficar à espera de credenciais.

---

## [Automação Windows MultiSource] - 2026-04-01

### Adicionado
- Documentação **`AGENDAMENTO_WINDOWS_MULTISOURCE.md`** (tarefa agendada, wrapper por dia da semana, parâmetros, limitações).
- Scripts PowerShell: `BlessedQuiz_wrapper_menu_por_dia.ps1`, `criar_tarefas_logon_shutdown_semana.ps1`, `instalar_agendamentos_com_boot_e_shutdown.ps1`, `remover_tarefas_logon_shutdown_semana.ps1`, `validar_agendamentos_semana.ps1`, atalhos silenciosos `atalho_silencioso_menu_7_1.ps1` e `atalho_silencioso_menu_1_1.ps1`.
- Fluxo resiliente: `Register-ScheduledTask` → `schtasks /XML` → atalho na pasta Iniciar; tentativa de elevação UAC no instalador; modo `-NonInteractive` / `BLESSEDQUIZ_NONINTERACTIVE`.

### Modificado
- **`README.md`**: secção “Automação Windows (MultiSource)”.
- **`INSTRUCOES_TAREFAS_AGENDADAS.md`**: nota no topo apontando para o fluxo MultiSource vs legado V26 (7+5).
- **`DOCUMENTACAO_MULTISOURCE.md`**: secção de automação Windows e revisão da data de atualização.

---

## [Preparação para Testes] - 2026-02-27

### Adicionado
- ✅ **GUIA_TESTES_PROJETO.md** - Guia completo de testes do projeto
  - Instruções detalhadas para execução de testes
  - Checklist de validação
  - Troubleshooting comum
  - Configuração de ambiente para testes

### Modificado
- ✅ Projeto atualizado e validado para testes
- ✅ Estrutura completa verificada
- ✅ Todos os arquivos principais presentes e válidos
- ✅ Sistema de testes configurado (12 arquivos de teste)

### Status
- ✅ Projeto pronto para execução de testes
- ✅ Documentação completa disponível
- ✅ Token GitHub configurado e funcionando
- ✅ Commits locais salvos (10 commits à frente do origin)

---

## [Regras] - 2026-02-27

### Adicionado
- ✅ **REGRAS_OURO_COPIAS_E_VERSOES.md** - Regra de ouro global e permanente para preservação obrigatória de documentação, comentários, logs e prints em cópias e novas versões de programas
  - Regra fundamental: NUNCA dispense, apague, esconda ou esqueça documentação, comentários, logs, prints, testes e configurações ao criar clones, novas versões ou programas derivados
  - Processo obrigatório completo com checklist de validação
  - Exemplos práticos de código correto e incorreto
  - Aplicável a todas as IAs que trabalham no projeto

### Modificado
- ✅ **REGRAS_ATUALIZACAO_OBRIGATORIA.md** - Adicionada referência à regra de ouro para cópias e versões
- ✅ **AVISOS_OBRIGATORIOS_IA.md** - Adicionada seção sobre regra de ouro para cópias e versões
- ✅ **DOCUMENTACAO_IA_COMPLETA.md** - Adicionada seção sobre regra de ouro para cópias e versões

---

## [V26.6-MultiSource] - 2026-02-27

### Adicionado
- ✅ **NOVO**: Clone do programa com busca multi-unidade e Google Drive
  - Arquivo: `BlessedQuizz_Short_youtube_sender_Choicer_V26_MultiSource.py`
  - Busca automática em múltiplas unidades (D:, E:)
  - Suporte para Google Drive via link compartilhado
  - Fallback automático quando diretório principal falha
  - Logs e prints detalhados de cada tentativa
  - Funções novas:
    - `find_path_in_alternative_drives()` - Busca em unidades alternativas
    - `extract_folder_id_from_google_drive_link()` - Extrai ID do Google Drive
    - `access_google_drive_folder()` - Acessa pasta do Google Drive
    - `find_source_path_with_fallback()` - Busca com fallback automático
  - Configurações novas:
    - `ALTERNATIVE_DRIVES` - Lista de unidades alternativas
    - `GOOGLE_DRIVE_SHARED_LINKS` - Links compartilhados do Google Drive
    - `ENABLE_MULTI_DRIVE_SEARCH` - Habilitar/desabilitar busca multi-unidade
    - `ENABLE_GOOGLE_DRIVE_SEARCH` - Habilitar/desabilitar busca no Google Drive
- ✅ **NOVO**: `test_multisource_search.py` - Testes para funcionalidades multi-unidade
- ✅ **NOVO**: Documentação atualizada com instruções de uso

### Modificado
- ✅ Funções que usam `source_path` agora usam `find_source_path_with_fallback()`
  - `check_category_has_videos()` - Verifica disponibilidade com fallback
  - `process_single_upload_for_type_lang()` - Processa upload com fallback
  - `count_available_videos_for_sequence()` - Conta vídeos com fallback
  - Funções de busca de vídeos longos - Usam fallback

### Impacto
- ✅ Sistema mais resiliente a falhas de diretório
- ✅ Suporte para múltiplas unidades de armazenamento
- ✅ Integração com Google Drive para backup/fallback
- ✅ Logs mais informativos sobre localização de arquivos

## [V26.6] - 2026-02-27

### Adicionado
- ✅ **NOVO**: Opção 7 - Agendamento Triplo Balanceado (9 vídeos/dia - distribuídos igualmente por idioma)
  - Distribui 9 vídeos por dia: 3 PT-BR + 3 EN-US + 3 ES-ES
  - Cada horário (05:30, 11:30, 17:55) tem 1 vídeo de cada idioma
  - Usa sequência `INTERLEAVED_UPLOAD_SEQUENCE_BALANCED_BY_LANG`
  - Ideal para distribuição equilibrada entre idiomas
  - Localização: `show_scheduling_mode_menu()` linha ~6162

### Modificado
- ✅ Versão do script atualizada de V26.4 para V26.6
- ✅ `GUIA_MENUS_SIMPLES.md` atualizado com Opção 7
- ✅ Comentários no código atualizados com referência à Opção 7
- ✅ Menu de agendamento expandido para 7 opções (antes: 6)

### Impacto
- ✅ Usuários podem escolher distribuição balanceada por idioma
- ✅ Melhor controle sobre quantidade de vídeos por idioma
- ✅ Opção adicional para estratégias de publicação

## [V26.5] - 2026-02-27

### Adicionado
- ✅ **NOVO**: `DOCUMENTACAO_IA_COMPLETA.md` - Documentação completa e detalhada para IAs
  - Análise detalhada de cada programa
  - Funcionalidades e regras de cada componente
  - Estrutura de arquivos e dependências
  - Guia de consulta rápida
  - Checklist para IAs
- ✅ **NOVO**: `REGRAS_ATUALIZACAO_OBRIGATORIA.md` - Regras permanentes e obrigatórias
  - Regras gerais de sincronização código ↔ documentação
  - Regras por tipo de arquivo (Python, Markdown, Scripts, Config)
  - Processo de atualização completo
  - Templates de atualização
  - Checklist obrigatório
- ✅ **NOVO**: `HISTORICO_EVOLUCAO_DETALHADO.md` - Histórico completo de evolução
  - Linha do tempo de evolução
  - Mudanças detalhadas por versão
  - Análise de padrões e tendências
  - Lições aprendidas
  - Métricas de evolução
- ✅ **NOVO**: `README_GIT.md` - Guia completo de uso do Git
  - Inicialização do repositório
  - Comandos Git essenciais
  - Fluxo de trabalho
  - Regras de commit
  - Troubleshooting
- ✅ **NOVO**: `INICIALIZAR_GIT.bat` - Script automatizado para inicializar Git
  - Verifica instalação do Git
  - Inicializa repositório
  - Configura .gitignore
  - Opção de commit inicial
- ✅ **NOVO**: `RESUMO_DOCUMENTACAO_COMPLETA.md` - Índice e resumo da documentação
  - Lista de todos os documentos
  - Como usar cada documento
  - Checklist de documentação
- ✅ **NOVO**: `.gitignore` atualizado e completo
  - Ignora arquivos temporários
  - Ignora arquivos sensíveis (tokens, secrets)
  - Ignora logs e cache
  - Ignora arquivos gerados

### Modificado
- ✅ `README.md` atualizado com referências aos novos documentos
- ✅ `.gitignore` expandido e melhorado

### Impacto
- ✅ Documentação completa para IAs
- ✅ Regras claras de atualização obrigatória
- ✅ Histórico completo de evolução
- ✅ Sistema pronto para versionamento Git
- ✅ Projeto totalmente documentado

## [V26.4] - 2026-01-19

### Adicionado
- ✅ **NOVO**: `GUIA_MENUS_SIMPLES.md` - Guia visual e explicativo dos menus interativos
- ✅ **NOVO**: Seção de documentação detalhada no cabeçalho do script principal
  - Descrição geral completa
  - Explicação detalhada de 30+ variáveis principais
  - Documentação de funções core
  - Fluxo de execução completo
  - Histórico de versões integrado
  - Estilo similar ao código legado dos Salmos
  - Explicação simples de cada opção dos menus
  - Exemplos práticos de uso
  - Combinações recomendadas
  - Impacto de um menu no outro
  - Perguntas frequentes
  - Tabelas comparativas
- ✅ Integração do guia nos documentos oficiais:
  - Adicionado ao `INDICE_DOCUMENTACAO_V26.4.md`
  - Referenciado no `README.md`
  - Incluído na trilha de aprendizado para testes
- ✅ **NOVO**: Comentários obrigatórios para IAs futuras
  - Avisos em funções de menu (show_scheduling_mode_menu, show_sync_strategy_menu)
  - Avisos em configurações de sincronização
  - Regra de ouro: Código + Comentários + Documentação sempre sincronizados

### Melhorado
- ✅ Documentação mais acessível para usuários finais
- ✅ Índice de documentação atualizado (16+ documentos)
- ✅ Estatísticas de documentação atualizadas

### Modificado
- ✅ **CRÍTICO**: `INTERLEAVED_UPLOAD_SEQUENCE` reorganizada
  - **ANTES**: Sequência intercalada entre idiomas (PT → EN → EN → PT → ES → ES)
  - **AGORA**: Sequência agrupada por idioma (PT+PT → EN+EN → ES+ES)
  - **MOTIVO**: Cada horário agora tem 1 Salmo + 1 Quiz de cada idioma
  - **IMPACTO**: Melhor organização por idioma em cada slot de publicação

## [V26.3] - 2026-01-07

### Corrigido
- ✅ **CRÍTICO**: Quota estoura com 21 vídeos - Ajustado `MAX_VIDEOS_PER_DAY` de 20 para 21
- ✅ **CRÍTICO**: Ajustado `DAILY_QUOTA_LIMIT` de 35.000 para 35.700 (baseado em testes reais)
- ✅ Detecção de quota excedida melhorada no Report Generator (padrões parciais e mensagens truncadas)
- ✅ Tratamento de `HttpError` no nível principal do `report_generator.py`

### Adicionado
- ✅ **NOVO**: Menu interativo de modo de agendamento (`show_scheduling_mode_menu()`)
  - Opção 1: Upload Imediato (sem agendamento)
  - Opção 2: Agendamento Simples (1 horário por dia)
  - Opção 3: Agendamento Triplo (3 horários por dia)
  - Opção 4: Agendamento até Limite de Quota (calcula automaticamente)
  - Opção 5: Usar configuração do arquivo (padrão)
- ✅ Integração do menu de agendamento no fluxo principal (antes do menu de sincronização)
- ✅ Documentação de auditoria completa (`AUDITORIA_COMPLETA_V26.3.md`)

### Melhorado
- ✅ Cálculo de quota baseado em testes reais (21 vídeos = 35.506 unidades)
- ✅ Captura de saída do Report Generator melhorada (até 500 caracteres, indica truncamento)
- ✅ Detecção de quota excedida mais robusta (verifica stderr, stdout e padrões parciais)
- ✅ Comentários atualizados com base em testes reais

### Auditoria
- ✅ Auditoria completa nível atômico realizada
- ✅ Análise de todos os arquivos, dependências e tecnologias
- ✅ Verificação de banco de dados, cache e dependências circulares
- ✅ Análise de documentação oficial de todas as bibliotecas
- ✅ Relatório completo de auditoria gerado

## [V26.2] - 2026-01-06

### Corrigido
- ✅ AttributeError 'closed' corrigido (sqlite3.Connection não tem atributo 'closed')
- ✅ ZeroDivisionError no report_generator.py corrigido (proteção para divisão por zero)
- ✅ Mensagem "360 sincronizações" corrigida para cálculo dinâmico
- ✅ Lógica de reserva de espaço para vídeos planejados corrigida
- ✅ Duplicação do Report Generator corrigida (print duplicado removido)
- ✅ Cache do Python limpo para garantir atualização

### Melhorado
- ✅ Verificação de conexão SQLite melhorada (usa execute() em vez de atributo 'closed')
- ✅ Tratamento de divisão por zero em cálculos de progresso e métricas
- ✅ Mensagens de limite de sincronização mais claras e informativas

## [V26.1] - 2026-01-02

### Organização
- ✅ V25 movido para `DEPRECATED/code/`
- ✅ `htmlcov` movido para `DEPRECATED/reports/`
- ✅ Estrutura do DEPRECATED organizada:
  - `DEPRECATED/code/` - Códigos Python antigos
  - `DEPRECATED/reports/` - Relatórios e cobertura antigos
  - `DEPRECATED/docs/` - Documentação antiga
  - `DEPRECATED/logs/` - Logs antigos
- ✅ README.md criado em DEPRECATED com explicação
- ✅ Referências atualizadas na documentação

### Corrigido
- ✅ Todos os 119 testes agora passam (100% de sucesso)
- ✅ Corrigido `test_blessed_quiz_sender_has_main` para usar V26/V25
- ✅ Adicionado mock para `tweepy` em testes do X/Twitter sender
- ✅ Adicionado mock para módulos do published-content-report
- ✅ Removidos prints de DEBUG desnecessários
- ✅ Corrigidos erros de lint nos testes
- ✅ Removidos diretórios temporários (__pycache__, .pytest_cache, htmlcov)

### Melhorado
- ✅ Testes mais robustos com tratamento de dependências opcionais
- ✅ Código mais limpo sem prints de debug
- ✅ Projeto higienizado e organizado

## [V26.0] - 2026-01-02

### Adicionado
- Integração completa do Report Generator na aplicação principal
- Função `should_run_report()` para decisão automática inteligente
- Função `run_report_generator()` para execução programática
- 4 pontos de integração no fluxo principal:
  - Após uploads bem-sucedidos (≥5 vídeos)
  - Após sincronização de playlists (pré e pós-processamento)
  - No final da execução diária
  - Quando quota está baixa (< 5000 unidades)
- Configurações flexíveis para controle de execução automática
- Suporte a múltiplos modos: "quick", "health", "full", "sync_only", "auto"
- Documentação expandida: EXEMPLOS_E_CASOS_DE_USO.md e TUTORIAL_PASSO_A_PASSO.md
- .gitignore configurado para ignorar arquivos temporários

### Melhorado
- Documentação consolidada e atualizada para V26
- DOCUMENTACAO_COMPLETA.md atualizada para versão 3.0
- Referências atualizadas para refletir V26 como versão atual
- Estrutura de documentação organizada

### Limpeza
- Logs antigos movidos para DEPRECATED\logs\
- Projeto higienizado e organizado
- Arquivos temporários identificados e ignorados

### Testes
- 119 testes coletados e executados
- 114 testes passaram
- 5 testes falharam (dependências faltantes: tweepy, config module)
- Cobertura de código analisada

## [V25.1] - 2026-01-02

### Adicionado
- Menu interativo para escolha de estratégia de sincronização
- Barras de progresso (Rich library) - global fixa e por vídeo
- Barra de progresso para processo de sanitização
- Sistema de checkpoint inteligente para sanitização (continua de onde parou)
- Função `count_videos_sent_today()` para contar vídeos enviados no dia
- Função `adjust_sync_limit_based_on_daily_limit()` para ajustar limites
- Lógica de limite diário (< 20, não <= 20) para permitir sincronização
- Modo sincronização completa que pula uploads quando habilitado

### Corrigido
- Lógica de limite diário: agora usa "< 20" em vez de "<= 20" para permitir sincronização
- Modo sincronização completa agora pula uploads corretamente
- Barras de progresso agora aparecem corretamente no PowerShell
- Checkpoint de sanitização agora funciona corretamente

### Melhorado
- Sanitização agora continua de onde parou usando checkpoint
- Progresso de sanitização agora é visível com barra de progresso
- Atualização de progresso mais frequente (a cada 5 vídeos)
- Console Rich configurado para funcionar melhor no PowerShell

### Documentação
- Consolidação completa de toda documentação em `DOCUMENTACAO_COMPLETA.md`
- Atualização de `README.md` como guia rápido
- Criação de `ANALISE_INTEGRACAO_REPORT_GENERATOR.md` para V26
- Movimentação de documentações antigas para `DEPRECATED/docs/`
- Atualização de `CHANGELOG.md` com todas as mudanças

### Limpeza
- Documentações antigas movidas para `DEPRECATED/docs/`
- Arquivos temporários removidos (`__pycache__`, `htmlcov`)
- Organização de estrutura de pastas

## [V25.0] - 2026-01-01

### Adicionado
- Sistema de sanitização com checkpoint
- Correção automática de uploads parciais
- Validação de vídeos defeituosos
- Gerenciamento de quota aprimorado
- Limite diário de 20 vídeos

## [7.4] - 2025-12-27

### Adicionado
- Tratamento robusto de quota excedida da API do YouTube
- Função `_is_quota_exceeded_error()` para detectar erros de quota
- Uso inteligente de cache quando quota é excedida
- Salvamento de dados parciais durante busca de vídeos
- Delays entre requisições para evitar exceder quota
- Mensagens claras e acionáveis quando quota é excedida

### Corrigido
- Sistema não "trava" mais quando quota é excedida
- Requisições param imediatamente quando quota é detectada
- Cache é usado automaticamente mesmo quando expirado se quota for excedida

### Documentação
- Criado `CORRECAO_QUOTA_EXCEDIDA.md` com detalhes da correção
- Atualizado `README_REPORT_GENERATOR.md` para v7.4
- Atualizado `README.md` para refletir uso exclusivo de Poetry

### Limpeza
- Removido `requirements.txt` (Poetry gerencia dependências)
- Removido `venv/` (Poetry cria seu próprio ambiente)
- Removido `run.bat` (script obsoleto)
- Removido `fix_database_schema.py` (já executado)
- Removidos 13 relatórios duplicados/antigos
- Removidas pastas `flask_session/` e `htmlcov/`

## [7.3] - 2025-12-27

### Corrigido
- Lógica de detecção de "envios fantasmas" refinada
- Separa vídeos por status (sended vs generated)
- Considera apenas vídeos em "Sended" que não estão no YouTube como fantasmas
- Informa vídeos no YouTube sem cópia local como normal (pasta Sended pode ter sido apagada)
- Informa vídeos gerados mas não enviados separadamente (não são fantasmas)

### Documentação
- Criado `NOTA_IMPORTANTE_ENVIOS_FANTASMAS.md` explicando a lógica

## [7.2] - 2025-12-27

### Adicionado
- Algoritmo de matching melhorado (13.5% → 21.4% de correspondência, +58%)
- Validação contínua do sistema implementada
- Schema do banco corrigido (coluna dt_geracao adicionada)
- Múltiplos métodos de matching (exato, metadados, similaridade, substring)
- Prevenção de duplicatas no matching
- Relatórios de saúde do sistema em tempo real

### Corrigido
- Erro `AttributeError: 'numpy.ndarray' object has no attribute 'fillna'`
- Warnings do pandas e seaborn
- Schema do banco de dados (adicionada coluna dt_geracao)

## [7.1] - 2025-12-27

### Adicionado
- Resumos Executivos: Qualitativo, Quantitativo, Técnico e Executivo
- Recomendações acionáveis organizadas por prazo (imediato, curto, médio, longo)
- Integração completa com gerador de vídeos
- Movimentação automática de vídeos confirmados para "Sended"
- Validação de dados aprimorada com score de qualidade
- Gráficos de alta qualidade (300 DPI) com cores profissionais
- Novas métricas avançadas (CTR estimado, retenção, score de performance)
- Inteligência de negócio completa (insights, estratégias, crescimento)
- Dicas de SEO e algoritmo do YouTube (12+ dicas)
- Sistema de testes completo para todos os programas
- Testes de documentação e meta-testes implementados

### Corrigido
- Erro crítico (fillna em numpy.ndarray)
- Encoding UTF-8 no arquivo principal
- Mock de autenticação nos testes

## [7.0] - 2025-12-27

### Adicionado
- Business Intelligence Avançado com Análises Profissionais
- Gráficos de alta qualidade (300 DPI, cores profissionais)
- Novas métricas avançadas (CTR, retenção, crescimento, tendências)
- Inteligência de negócio (crescimento, estratégias)
- Dicas de SEO e algoritmo do YouTube
- Validação de dados e testes
- Melhorias na saída do programa

## [6.2] - 2025-12-27

### Adicionado
- Sincronização Completa com Script de Geração de Vídeos
- Identificação de vídeos nas pastas de geração
- Movimentação automática de vídeos confirmados
- Melhor integração com processo de geração

## [6.1] - 2025-12-27

### Adicionado
- Comparação Robusta de Títulos e Merge Aprimorado
- Comparação robusta de títulos com normalização
- Correspondência por similaridade além de exata
- Merge aprimorado: por video_id + fallback por título
- Diagnósticos detalhados de correspondência
- Parse de títulos melhorado para lidar com variações

### Corrigido
- Warnings do seaborn e pandas
- Logs mais informativos para debug

## [6.0] - 2025-12-27

### Adicionado
- Sincronização Completa e Limpeza Automática
- Limpeza automática de envios falhos
- Limpeza inteligente de envios bem-sucedidos
- Sincronização do banco de dados
- Exportação CSV
- Argumentos de linha de comando

### Corrigido
- Bug de cálculo de idade do conteúdo

---

**Formato baseado em [Keep a Changelog](https://keepachangelog.com/pt-BR/1.0.0/)**

