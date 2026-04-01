# Blessed Quiz - Enviador de Vídeos

---

## 🚨 ORDEM GLOBAL - TOKEN GITHUB (LEIA PRIMEIRO!)

**⚠️ ORDEM CRÍTICA PARA TODAS AS IAs:**

**CONSULTE OBRIGATORIAMENTE:** `README_TOKEN_GITHUB_PRIMEIRO.md` ou `ORDEM_GLOBAL_TOKEN_GITHUB_TODAS_IAS.md` para informações completas sobre o token GitHub, incluindo valor e localização.

**O token está disponível em:**
1. Arquivo `.env` (variável `GITHUB_TOKEN`)
2. Variável de ambiente `GITHUB_TOKEN`
3. Memória permanente da IA
4. Helper Python `load_env_helper.py`

---

⚠️ **AVISO OBRIGATÓRIO PARA IAs E DESENVOLVEDORES**: Antes de qualquer modificação, leia o arquivo **AVISOS_OBRIGATORIOS_IA.md**. Este documento contém todas as regras, personas e processos obrigatórios para trabalhar neste projeto.

📚 **DOCUMENTAÇÃO COMPLETA**: Para documentação detalhada de funcionalidades, arquitetura, requisitos funcionais e não funcionais, consulte **DOCUMENTACAO_COMPLETA.md** (consolidada e atualizada).

📄 **MVP E REQUISITOS RESUMIDOS**: Versão resumida (só RF/RNF, MVP, o que faz/não faz): **MVP_REQUISITOS_RESUMIDO.md**, página **docs/mvp-requisitos.html** e **MVP_REQUISITOS_RESUMIDO.docx** (gerar com `python scripts/generate_mvp_docx.py`).

🤖 **DOCUMENTAÇÃO PARA IA**: Para IAs que trabalham neste projeto, consulte **DOCUMENTACAO_IA_COMPLETA.md** - documentação completa e detalhada de todos os programas, histórico de evolução e regras de atualização obrigatória.

📋 **REGRAS DE ATUALIZAÇÃO**: Todas as modificações devem seguir as **REGRAS_ATUALIZACAO_OBRIGATORIA.md** - regras permanentes e obrigatórias para atualização de documentação, comentários, logs e prints.

📜 **HISTÓRICO DE EVOLUÇÃO**: Consulte **HISTORICO_EVOLUCAO_DETALHADO.md** para entender a evolução completa do projeto desde a versão inicial até a atual.

🚀 **GIT**: Para usar o Git, consulte **README_GIT.md** e execute **INICIALIZAR_GIT.bat** para inicializar o repositório.

---

## 🚀 Início Rápido

---

Este diretório contém os scripts responsáveis por fazer o upload automático de vídeos para o canal do YouTube "Blessed Quiz", além de sincronizar o estado dos envios com um banco de dados local.

## Setup do Ambiente (Obrigatório)

Para garantir que o script funcione corretamente e evitar erros de dependências, é crucial configurar um ambiente virtual Python isolado para este projeto.

**Este projeto usa Poetry para gerenciamento de dependências (recomendado e obrigatório).**

### 🎯 Opção 1: Usando Poetry (Recomendado)

Poetry é uma ferramenta moderna que gerencia dependências e ambientes virtuais automaticamente.

#### 1. Instale o Poetry

```bash
pip install poetry
```

#### 2. Instale as Dependências

Navegue até a pasta `ENVIADOR DE VIDEOS` e execute:

```bash
poetry install
```

Isso criará automaticamente um ambiente virtual e instalará todas as dependências.

#### 3. Execute os Scripts

```bash
# Usando Poetry (recomendado)
poetry run python report_generator.py
poetry run python BlessedQuizz_Short_youtube_sender_Choicer_V26.py

# Ou usando scripts personalizados (após instalação)
poetry run report-generator --sync-db
poetry run youtube-sender
```

**Vantagens do Poetry:**
- ✅ Gerenciamento automático de dependências
- ✅ Resolução inteligente de conflitos de versões
- ✅ Lock file para builds reproduzíveis
- ✅ Ambiente virtual gerenciado automaticamente
- ✅ Scripts personalizados configurados

Veja `MIGRACAO_POETRY.md` para mais detalhes.

---

---

### 5. Configure seu Editor (Exemplo: VSCode)

Para que o seu editor de código (como o VSCode) utilize o ambiente virtual que acabamos de criar, siga estes passos:

1.  Abra a Paleta de Comandos (`Ctrl+Shift+P` ou `Cmd+Shift+P`).
2.  Digite e selecione **`Python: Select Interpreter`**.
3.  Escolha o interpretador que está dentro da pasta `venv`. Ele geralmente é listado com um nome como `Python ('venv': venv)` e aponta para o executável `python` dentro da pasta do ambiente (`venv/Scripts/python.exe` no Windows ou `venv/bin/python` no macOS/Linux).

Com isso, sempre que você executar um script Python (`.py`) dentro do VSCode (por exemplo, usando o botão "Play"), ele usará o ambiente virtual correto com todas as dependências instaladas.

## Scripts Principais

-   `BlessedQuizz_Short_youtube_sender_Choicer_V26.py`: ⭐ **ATUAL** - O script principal que gerencia a lógica de seleção, formatação de metadados e upload dos vídeos para o YouTube. Inclui saneamento automático, correção de uploads parciais, validação de vídeos defeituosos, sistema de checkpoint e **integração completa do Report Generator**.
-   `BlessedQuizz_Short_youtube_sender_Choicer_V26_MultiSource.py`: ⭐ **CLONE COM MULTI-UNIDADE** - Clone do programa principal com funcionalidades adicionais de busca em múltiplas unidades (D:, E:) e suporte para Google Drive via link compartilhado. Inclui fallback automático quando o diretório principal falha. Veja `DOCUMENTACAO_MULTISOURCE.md` para detalhes.
-   `DEPRECATED/code/BlessedQuizz_Short_youtube_sender_Choicer_V25.py`: Versão anterior (movida para DEPRECATED).
-   `report_generator.py` ⭐ **RECOMENDADO (v7.4)**: Script completo de Business Intelligence, sincronização e limpeza automática. Combina análise de dados, geração de relatórios visuais profissionais, resumos executivos (qualitativo, quantitativo, técnico e executivo) e ações de manutenção do sistema. **NOVO**: Tratamento robusto de quota excedida, matching melhorado (+58% de correspondência), validação contínua e correção automática de schema. Veja `README_REPORT_GENERATOR.md` para detalhes completos.
-   `ENVIADOR DE VIDEOS X/BlessedQuizz_X_V3_qtde_videos.py`: Script para upload de vídeos para a plataforma X (Twitter).
-   `ENVIADOR DE VIDEOS TIKTOK/BlessedQuizz_TIKTOK_sender_V6.py`: Script para upload de vídeos para TikTok.
-   `Relatórios de Envio/published-content-report/src/main.py`: Sistema de relatórios de conteúdo publicado.
-   `pyproject.toml`: Configuração do Poetry com todas as dependências do projeto.
-   `run.bat`: (Não recomendado para uso manual) Script de lote para automatizar tarefas de setup. Prefira seguir o guia de setup manual acima.

### Automação Windows (MultiSource — agendador e atalhos)

- **`AGENDAMENTO_WINDOWS_MULTISOURCE.md`** — Guia completo: tarefa `BlessedQuiz_MultiSource_LogOnShutdown` (logon, boot opcional, evento de desligamento), wrapper por dia da semana (seg–sex **7+1**, fim de semana **1+1**), fallbacks e testes.
- **`instalar_agendamentos_com_boot_e_shutdown.ps1`** — Instalação principal (tenta elevação UAC).
- **`BlessedQuiz_wrapper_menu_por_dia.ps1`** — Wrapper chamado pelo Agendador.
- **`atalho_silencioso_menu_7_1.ps1`** / **`atalho_silencioso_menu_1_1.ps1`** — Execução manual silenciosa com menus fixos.
- **`validar_agendamentos_semana.ps1`** — Validação local sem registar tarefas.

O fluxo antigo com `executar_opcao_7_e_5.bat` e horários 12:00/15:55 continua descrito em **`INSTRUCOES_TAREFAS_AGENDADAS.md`** (script V26 clássico, não MultiSource).

## 🧪 Testes

O projeto possui um sistema completo de testes que cobre TODOS os programas:

```bash
# Executar todos os testes (recomendado)
python tests/run_all_tests.py

# Com cobertura
python tests/run_all_tests.py --coverage

# Testes específicos
pytest tests/test_all_programs.py -v  # Testa todos os programas
pytest tests/test_tests.py -v  # Meta-testes
pytest tests/test_documentation.py -v  # Validação de documentação
```

Veja `tests/README_TESTS.md` para detalhes completos sobre os testes.

### ⚠️ Scripts Obsoletos

-   `Sincronizador de Banco e arquivos enviados e locais.py`: **OBSOLETO** - A funcionalidade foi integrada e aprimorada no `report_generator.py`. Use `report_generator.py` a partir de agora.

## Execução

### Script Principal de Upload

Após configurar o ambiente como descrito acima, você pode executar o script principal diretamente pelo seu editor (clicando no botão "Play" no VSCode) ou pelo terminal, garantindo que o ambiente virtual esteja ativo:

```bash
# Usando Poetry (recomendado) - V26
poetry run python BlessedQuizz_Short_youtube_sender_Choicer_V26.py

# Ou diretamente
python BlessedQuizz_Short_youtube_sender_Choicer_V26.py

# V25 (versão anterior - em DEPRECATED/code/)
# poetry run python DEPRECATED/code/BlessedQuizz_Short_youtube_sender_Choicer_V25.py
```

O script oferece um menu interativo para escolha de estratégia de sincronização:
- Modo Normal (sem sincronização)
- Sincronização Completa (apenas sincronização, sem uploads)
- Híbrido 10 vídeos (10 uploads + 10 sincronizações)
- Híbrido 20 vídeos (20 uploads + sincronização se houver espaço)

📖 **Para entender cada opção do menu**, consulte o `GUIA_MENUS_SIMPLES.md` - um guia visual e explicativo de todas as opções.

### Script de BI e Sincronização (Recomendado)

O `report_generator.py` oferece funcionalidades completas de análise, sincronização e limpeza:

**Gerar apenas relatório:**
```bash
python report_generator.py
```

**Sincronização completa (limpar falhos, limpar sucessos, sincronizar DB):**
```bash
python report_generator.py --clean-failed --clean-success --sync-db
```

**Simular ações antes de executar:**
```bash
python report_generator.py --dry-run --clean-failed --clean-success --sync-db
```

Para mais detalhes, consulte `README_REPORT_GENERATOR.md`.