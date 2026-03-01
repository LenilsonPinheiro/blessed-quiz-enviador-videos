# Report Generator - Blessed Quiz v7.4

## Visão Geral

O `report_generator.py` é um script completo de Business Intelligence, sincronização e limpeza automática para o projeto Blessed Quiz. Ele combina análise de dados, geração de relatórios visuais profissionais, resumos executivos e ações de manutenção do sistema.

**Versão Atual:** 7.4 - Tratamento Robusto de Quota Excedida da API do YouTube

## Funcionalidades Principais

### 📊 Business Intelligence e Análise

- **Dashboard Completo em PDF:** Gera relatório visual profissional com múltiplas páginas contendo:
  - KPIs principais (total de vídeos, visualizações, taxa de engajamento)
  - Gráficos de alta qualidade (300 DPI) de distribuição de status
  - Análise de performance por tipo de conteúdo e idioma
  - Análise temporal (melhores dias/horários para publicação)
  - Análise de conteúdo "evergreen"
  - Top 10 vídeos mais performáticos
  - Tendência de crescimento
  - Distribuição de engajamento
  - **Resumos Executivos:** Qualitativo, Quantitativo, Técnico e Executivo
  - Recomendações acionáveis organizadas por prazo
  - Tabela detalhada de todos os vídeos

- **Análise de Performance:** 
  - Busca dados de engajamento da API do YouTube (views, likes, comments)
  - Calcula KPIs: Taxa de Engajamento, Views por Dia
  - Identifica melhores dias da semana e horários para publicação

- **Visualização de Dados (Alta Qualidade - 300 DPI):**
  - Gráficos de pizza (status do conteúdo)
  - Gráficos de barras (performance por tipo, dia, hora, idioma)
  - Gráficos de dispersão (idade vs. visualizações)
  - Gráficos de tendência de crescimento
  - Distribuição de engajamento
  - Top 10 vídeos mais performáticos

### 🔄 Sincronização e Limpeza

- **Limpeza de Envios Falhos:**
  - Detecta vídeos que existem localmente mas não no YouTube
  - Remove completamente as pastas e arquivos dos envios falhos
  - Reverte registros no banco de dados (limpa campos de envio)

- **Limpeza de Envios Bem-Sucedidos:**
  - Remove arquivos desnecessários (`.mp4`, `.srt`, etc.) de pastas de envios confirmados
  - **Preserva arquivos `.mp3`** para uso em outros projetos
  - Remove pastas vazias automaticamente

- **Sincronização do Banco de Dados:**
  - Atualiza o banco de dados com informações do YouTube
  - Sincroniza `video_id_youtube`, `dt_envio_youtube`, `hr_envio_youtube`
  - Identifica e corrige inconsistências
  - Merge inteligente: por video_id + fallback por título normalizado

- **Movimentação de Vídeos:**
  - Move vídeos confirmados no YouTube da pasta de geração para "Sended"
  - Integração completa com o gerador de vídeos

### 📤 Exportação de Dados

- **Exportação CSV:** Exporta todos os dados para análise externa em planilhas

## Como Executar

### Pré-requisitos

1. Python 3.10+ instalado
2. Poetry instalado (`pip install poetry`)
3. Dependências instaladas (`poetry install` - veja `README.md`)
4. Arquivo `client_secret_Enviador_BlessedQUIZ.json` presente no diretório

### Execução Básica

**Apenas gerar relatório (modo padrão):**
```bash
# Usando Poetry (recomendado)
poetry run python report_generator.py

# Ou diretamente (se Poetry shell ativo)
python report_generator.py
```

### Opções de Linha de Comando

**Modo Dry-Run (simulação sem executar ações):**
```bash
python report_generator.py --dry-run
```

**Limpar envios falhos e reverter registros no banco:**
```bash
python report_generator.py --clean-failed
```

**Limpar envios bem-sucedidos (preservando .mp3):**
```bash
python report_generator.py --clean-success
```

**Sincronizar banco de dados com YouTube:**
```bash
python report_generator.py --sync-db
```

**Mover vídeos confirmados no YouTube para "Sended":**
```bash
python report_generator.py --move-confirmed
```

**Forçar atualização do cache do YouTube:**
```bash
python report_generator.py --force-refresh
```

**Exportar dados para CSV:**
```bash
python report_generator.py --export-csv
```

**Executar sem gerar relatório PDF:**
```bash
python report_generator.py --no-report --clean-failed --sync-db
```

### Exemplos de Uso Combinado

**Executar todas as ações de limpeza e sincronização:**
```bash
python report_generator.py --clean-failed --clean-success --sync-db --move-confirmed
```

**Simular todas as ações antes de executar:**
```bash
python report_generator.py --dry-run --clean-failed --clean-success --sync-db --move-confirmed
```

**Sincronização completa com relatório (recomendado):**
```bash
python report_generator.py --sync-db --move-confirmed --clean-failed --export-csv
```

## Estrutura do Processo

O script executa as seguintes etapas (quando habilitadas):

1. **Autenticação:** Conecta-se à API do YouTube
2. **Coleta de Dados:** 
   - Busca vídeos do canal (com cache inteligente)
   - Escaneia pastas locais "Sended"
   - Lê dados do banco de dados
3. **Análise de Discrepâncias:** Identifica envios falhos (fantasmas)
4. **Ações de Limpeza e Sincronização** (se habilitadas):
   - Limpeza de envios falhos
   - Limpeza de envios bem-sucedidos
   - Sincronização do banco de dados
5. **Geração de Relatório** (se não desabilitado):
   - Criação de gráficos
   - Geração de PDF
   - Exportação CSV (se solicitado)

## Arquivos Gerados

- `Relatorio_BI_Blessed_Quiz.pdf`: Relatório completo em PDF
- `dados_blessed_quiz.csv`: Dados exportados (se `--export-csv` usado)
- `youtube_videos_cache.json`: Cache de vídeos do YouTube
- `graphs/`: Pasta com gráficos gerados (PNG)

## Segurança e Modo Dry-Run

⚠️ **IMPORTANTE:** O script pode modificar arquivos e o banco de dados. Sempre use `--dry-run` primeiro para ver o que será feito sem executar as ações.

## Troubleshooting

**Erro de autenticação:**
- Verifique se `client_secret_Enviador_BlessedQUIZ.json` existe
- Na primeira execução, autorize o acesso no navegador
- O arquivo `token.json` será criado automaticamente

**Erro ao acessar banco de dados:**
- Verifique se o caminho do banco está correto em `DB_PATH`
- Certifique-se de que o banco não está aberto em outro programa

**Cache desatualizado:**
- Use `--force-refresh` para forçar atualização
- O cache expira automaticamente após 1 hora

## Versão

**v7.4** - Tratamento Robusto de Quota Excedida da API do YouTube
- ✅ Detecção automática de quota excedida
- ✅ Uso inteligente de cache quando quota é excedida
- ✅ Salvamento de dados parciais durante busca
- ✅ Delays entre requisições para evitar exceder quota
- ✅ Mensagens claras e acionáveis para o usuário
- ✅ Sistema continua funcionando mesmo com quota excedida
- ✅ Veja `CORRECAO_QUOTA_EXCEDIDA.md` para detalhes completos

**v7.3** - Correção da Lógica de Envios Fantasmas (considera pasta Sended apagada)
- ✅ Lógica refinada de detecção de "envios fantasmas"
- ✅ Separa vídeos por status (sended vs generated)
- ✅ Considera apenas vídeos em "Sended" que não estão no YouTube como fantasmas
- ✅ Informa vídeos no YouTube sem cópia local como normal (pasta Sended pode ter sido apagada)
- ✅ Informa vídeos gerados mas não enviados separadamente (não são fantasmas)
- ✅ Melhor precisão na identificação de problemas reais
- ✅ Veja `NOTA_IMPORTANTE_ENVIOS_FANTASMAS.md` para detalhes completos

**v7.2** - Matching Melhorado, Validação Contínua e Correção de Schema
- ✅ Algoritmo de matching melhorado (13.5% → 21.4% de correspondência, +58%)
- ✅ Validação contínua do sistema implementada
- ✅ Schema do banco corrigido (coluna dt_geracao adicionada)
- ✅ Múltiplos métodos de matching (exato, metadados, similaridade, substring)
- ✅ Prevenção de duplicatas no matching
- ✅ Relatórios de saúde do sistema em tempo real

**v7.1** - Resumos Executivos Completos e Integração com Gerador de Vídeos
- ✅ Resumos Executivos: Qualitativo, Quantitativo, Técnico e Executivo
- ✅ Recomendações acionáveis organizadas por prazo (imediato, curto, médio, longo)
- ✅ Integração completa com gerador de vídeos
- ✅ Movimentação automática de vídeos confirmados para "Sended"
- ✅ Validação de dados aprimorada com score de qualidade
- ✅ Gráficos de alta qualidade (300 DPI) com cores profissionais
- ✅ Novas métricas avançadas (CTR estimado, retenção, score de performance)
- ✅ Inteligência de negócio completa (insights, estratégias, crescimento)
- ✅ Dicas de SEO e algoritmo do YouTube (12+ dicas)
- ✅ Saída do programa melhorada e profissional
- ✅ Sistema de testes completo para todos os programas
- ✅ Testes de documentação e meta-testes implementados
- ✅ Correção de erro crítico (fillna em numpy.ndarray)

**v7.0** - Business Intelligence Avançado com Análises Profissionais
- Gráficos de alta qualidade (300 DPI, cores profissionais)
- Novas métricas avançadas (CTR, retenção, crescimento, tendências)
- Inteligência de negócio (crescimento, estratégias)
- Dicas de SEO e algoritmo do YouTube
- Validação de dados e testes
- Melhorias na saída do programa

**v6.2** - Sincronização Completa com Script de Geração de Vídeos
- Identificação de vídeos nas pastas de geração
- Movimentação automática de vídeos confirmados
- Melhor integração com processo de geração

**v6.1** - Comparação Robusta de Títulos e Merge Aprimorado
- Comparação robusta de títulos com normalização
- Correspondência por similaridade além de exata
- Merge aprimorado: por video_id + fallback por título
- Diagnósticos detalhados de correspondência
- Parse de títulos melhorado para lidar com variações
- Warnings do seaborn e pandas corrigidos
- Logs mais informativos para debug

**v6.0** - Sincronização Completa e Limpeza Automática
- Adicionada limpeza automática de envios falhos
- Adicionada limpeza inteligente de envios bem-sucedidos
- Adicionada sincronização do banco de dados
- Adicionada exportação CSV
- Corrigido bug de cálculo de idade do conteúdo
- Adicionados argumentos de linha de comando

