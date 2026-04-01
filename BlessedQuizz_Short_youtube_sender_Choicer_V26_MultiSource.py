# -*- coding: utf-8 -*-
# ===================================================================================
# ⚠️ AVISO OBRIGATÓRIO PARA IAs E DESENVOLVEDORES ⚠️
# ===================================================================================
#
# ANTES DE QUALQUER MODIFICAÇÃO NESTE ARQUIVO, VOCÊ DEVE:
#
# 1. LER COMPLETAMENTE o arquivo AVISOS_OBRIGATORIOS_IA.md
# 2. ENTENDER que este é o GERADOR PRINCIPAL DE CONTEÚDO
# 3. MANTER sincronia com report_generator.py (que depende desta estrutura)
# 4. ATUAR como as personas definidas (YouTuber experiente, Analista, etc.)
# 5. ATUALIZAR TODA documentação relacionada:
#    - README.md
#    - manual.html
#    - report_generator.py (se estrutura de pastas/nomes mudar)
#    - README_REPORT_GENERATOR.md (se estrutura mudar)
#    - GUIA_MENUS_SIMPLES.md ⭐ (se opções de menu mudarem) ⭐
#    - INDICE_DOCUMENTACAO_V26.4.md (se novos documentos forem criados)
#    - CHANGELOG.md (SEMPRE que houver mudanças)
#

# Fix Windows console encoding issues with emojis
import sys
import io
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')
# ⚠️ ATENÇÃO CRÍTICA:
# - Este script define a estrutura de pastas e nomes de arquivos
# - report_generator.py DEPENDE desta estrutura
# - Qualquer mudança em pastas/nomes DEVE ser refletida em report_generator.py
# - VIDEO_TYPES e GENERATION_BASE_PATHS em report_generator.py DEVEM estar sincronizados
#
# MODIFICAÇÕES QUE REQUEREM ATUALIZAÇÃO EM report_generator.py:
# - Mudança em estrutura de pastas (_PASTA_SAIDA_RAIZ, formato, idioma)
# - Mudança em formato de nomes de arquivos
# - Mudança em nomes de tabelas do banco de dados
# - Mudança em campos atualizados no banco de dados
#
# ⚠️ MODIFICAÇÕES NOS MENUS INTERATIVOS REQUEREM ATUALIZAÇÃO EM:
# - GUIA_MENUS_SIMPLES.md (explicação para usuários)
# - README.md (se novas opções mudarem o fluxo)
# - Comentários inline nas funções show_scheduling_mode_menu() e show_sync_strategy_menu()
#
# REGRA DE OURO: CÓDIGO + COMENTÁRIOS + DOCUMENTAÇÃO = SEMPRE SINCRONIZADOS
#
# IGNORAR ESTES AVISOS RESULTARÁ EM SISTEMA QUEBRADO E DADOS INCONSISTENTES.
#
# Para detalhes completos, consulte: AVISOS_OBRIGATORIOS_IA.md
#
# ===================================================================================

# ===================================================================================
# --- DOCUMENTAÇÃO E RESUMO GERAL DO SCRIPT ---
# ===================================================================================
#
# Versão do Script: 26.6-MultiSource (Clone com Busca Multi-Unidade e Google Drive)
# Última Atualização: 27 de Fevereiro de 2026
#
# ═══════════════════════════════════════════════════════════════════════════
# NOVAS FUNCIONALIDADES DESTA VERSÃO:
# ═══════════════════════════════════════════════════════════════════════════
# 1. BUSCA EM MÚLTIPLAS UNIDADES:
#    - Tenta primeiro o diretório principal (D:)
#    - Se falhar, tenta unidade alternativa (E:)
#    - Logs detalhados de cada tentativa
#
# 2. SUPORTE PARA GOOGLE DRIVE:
#    - Acessa diretório via link compartilhado do Google Drive
#    - Usado como fallback quando unidades locais falham
#    - Requer link compartilhado configurado em GOOGLE_DRIVE_SHARED_LINKS
#
# 3. FALLBACK AUTOMÁTICO:
#    - Sistema tenta automaticamente todas as opções
#    - Usa a primeira opção disponível
#    - Logs informativos de qual opção foi usada
# ═══════════════════════════════════════════════════════════════════════════
#
# ------------------------------------------------------------------------------
# DESCRIÇÃO GERAL
# ------------------------------------------------------------------------------
# Este script é o SISTEMA PRINCIPAL de upload automático de vídeos para o
# canal do YouTube "Blessed Quiz". Gerencia todo o fluxo de envio de vídeos
# (Shorts de Quizzes e Salmos) em múltiplos idiomas, com agendamento inteligente,
# sincronização de playlists, validação de integridade e integração completa
# com o Report Generator para Business Intelligence.
#
# RECURSOS PRINCIPAIS:
#   - Upload automático com agendamento (imediato, simples, triplo ou até limite)
#   - Sincronização inteligente de playlists (4 estratégias: none, full, híbrido)
#   - Validação e limpeza automática de vídeos defeituosos
#   - Sistema de checkpoint para continuar de onde parou (quota exceeded)
#   - Detecção inteligente de categorias com vídeos disponíveis
#   - Cache de contagem de vídeos para melhor performance
#   - Logs otimizados e informativos
#   - Integração com X (Twitter) uploader
#   - Report Generator automático em múltiplos modos
#
# ------------------------------------------------------------------------------
# PRINCIPAIS VARIÁVEIS DE CONFIGURAÇÃO
# ------------------------------------------------------------------------------
#
# --- LIMITES E QUOTA ---
#
# MAX_VIDEOS_PER_DAY:
#   - O que faz: Define o limite máximo de vídeos que podem ser enviados por dia.
#   - Valores: Inteiro (ex: 25, 21, 20)
#   - Impacto: Variável mestra de quota. Controla todos os menus de agendamento
#     e sincronização. Se mudar aqui, DEVE atualizar GUIA_MENUS_SIMPLES.md.
#   - Localização: Linha ~901
#
# DAILY_QUOTA_LIMIT:
#   - O que faz: Define o limite diário de quota da API do YouTube em unidades.
#   - Valores: Inteiro (ex: 50000, 40000, 35700)
#   - Impacto: Usado para cálculos de quota e avisos. Baseado em testes reais.
#   - Localização: Linha ~824
#
# --- MODOS DE OPERAÇÃO ---
#
# MODO_ENVIO_CONTINUO:
#   - O que faz: Se True, envia vídeos continuamente até esgotar quota ou vídeos.
#   - Valores: True / False
#   - Impacto: IGNORA todos os outros modos. Envia até estourar a quota.
#   - ⚠️ ATENÇÃO: Use com cuidado! Pode consumir toda a quota rapidamente.
#   - Localização: Linha ~719
#
# ENABLE_SCHEDULING:
#   - O que faz: Ativa o sistema de agendamento de vídeos para datas futuras.
#   - Valores: True / False
#   - Impacto: Se True, vídeos são agendados usando SCHEDULE_BASE_DATETIME_ISO.
#     Se False, vídeos são enviados imediatamente.
#   - Localização: Linha ~722
#
# ENABLE_TRIPLE_SCHEDULING:
#   - O que faz: Ativa agendamento em 3 horários por dia (manhã, almoço, tarde).
#   - Valores: True / False
#   - Impacto: Só funciona se ENABLE_SCHEDULING for True. Usa TRIPLE_SCHEDULE_TIMES_HHMMSS.
#   - Localização: Linha ~748
#
# NUM_DAYS_TO_SCHEDULE:
#   - O que faz: Define quantos dias consecutivos agendar vídeos.
#   - Valores: Inteiro (ex: 6, 3, 1)
#   - Impacto: Usado nos menus de agendamento. Se ENABLE_SCHEDULING for False, é ignorado.
#   - Localização: Linha ~730
#
# NUM_IMMEDIATE_UPLOAD_CYCLES:
#   - O que faz: Define quantas vezes repetir a sequência de upload quando SEM agendamento.
#   - Valores: Inteiro (ex: 8, 5, 3)
#   - Impacto: Usado apenas quando ENABLE_SCHEDULING é False. Multiplica a sequência.
#   - Localização: Linha ~736
#
# --- SEQUÊNCIA DE UPLOAD ---
#
# INTERLEAVED_UPLOAD_SEQUENCE:
#   - O que faz: Define a ORDEM e TIPOS de vídeos enviados em cada ciclo.
#   - Formato: Lista de tuplas [(tipo, idioma), ...]
#   - Exemplo: [("Shorts_Salmos", "PT-BR"), ("Quizzes", "PT-BR"), ...]
#   - Impacto: CRÍTICO! Define quantos vídeos por ciclo (tamanho da lista) e
#     a distribuição por idioma/tipo. Mudanças aqui afetam TUDO.
#   - ⚠️ MUDANÇA RECENTE (19/01/2026): Reorganizada para agrupar por idioma.
#     Cada horário agora tem 1 Salmo + 1 Quiz de cada idioma (PT, EN, ES).
#   - Localização: Linha ~792
#
# --- SINCRONIZAÇÃO E SANEAMENTO ---
#
# ENABLE_AUTO_PLAYLIST_FIX_IN_SANITIZATION:
#   - O que faz: Ativa correção automática de playlists durante o saneamento.
#   - Valores: True / False
#   - Impacto: Se True, adiciona automaticamente vídeos às playlists (50 unidades/vídeo).
#     Se False, apenas verifica e reporta problemas (economiza quota).
#   - Recomendação: False para operação normal, True para sincronização em massa.
#   - Localização: Linha ~838
#
# SANITIZATION_SYNC_STRATEGY:
#   - O que faz: Define a estratégia de sincronização quando auto-fix está ativo.
#   - Valores: "none", "full_sync_day", "hybrid_10_videos", "hybrid_20_videos"
#   - Impacto: Controla quantos vídeos serão sincronizados vs enviados novos.
#   - ⚠️ Estas estratégias estão LIGADAS aos menus interativos!
#   - Localização: Linha ~877
#
# SANITIZATION_MAX_VIDEOS_PER_DAY:
#   - O que faz: Dicionário com limites de sincronização por estratégia.
#   - Formato: {"none": X, "full_sync_day": Y, "hybrid_10_videos": Z, ...}
#   - Impacto: Ajustado dinamicamente pela função adjust_sync_limit_based_on_daily_limit.
#   - Localização: Linha ~890
#
# --- OTIMIZAÇÕES V26.4 ---
#
# ENABLE_COMPLETE_VALIDATION:
#   - O que faz: Ativa validação completa de TODOS os vídeos no canal (custosa em quota).
#   - Valores: True / False
#   - Impacto: Se True, valida 3000+ vídeos (~8.000 unidades de quota). Se False, economiza.
#   - Recomendação: Manter False para uso diário. Ativar apenas para manutenção.
#   - Localização: Linha ~867
#
# ENABLE_SMART_CATEGORY_DETECTION:
#   - O que faz: Verifica se há vídeos disponíveis ANTES de tentar processar categoria.
#   - Valores: True / False
#   - Impacto: Melhora taxa de sucesso de 17% para 80%+ evitando tentativas vazias.
#   - Recomendação: Manter True sempre.
#   - Localização: Linha ~873
#
# ENABLE_OPTIMIZED_LOGS:
#   - O que faz: Reduz verbosidade dos logs, focando em informações críticas.
#   - Valores: True / False
#   - Impacto: Logs 60% menores e mais limpos. Resumos ao invés de detalhes.
#   - Recomendação: True para produção, False para debug.
#   - Localização: Linha ~877
#
# ENABLE_VIDEO_COUNT_CACHE:
#   - O que faz: Armazena em cache a contagem de vídeos disponíveis por 5 minutos.
#   - Valores: True / False
#   - Impacto: Reduz I/O de disco em 90%, acelera execução em 70%.
#   - Recomendação: Manter True sempre.
#   - Localização: Linha ~882
#
# MIN_QUOTA_FOR_COMPLETE_VALIDATION:
#   - O que faz: Limite mínimo de quota para permitir validação completa.
#   - Valores: Inteiro (ex: 10000)
#   - Impacto: Se quota disponível < este valor, validação completa é pulada.
#   - Localização: Linha ~887
#
# --- AGENDAMENTO ---
#
# SCHEDULE_BASE_DATETIME_ISO:
#   - O que faz: Define o horário base e timezone para agendamentos.
#   - Formato: ISO 8601 (ex: "2024-04-27T20:00:00-03:00")
#   - Impacto: O horário e timezone serão extraídos e usados para todos os agendamentos.
#   - Localização: Linha ~742
#
# TRIPLE_SCHEDULE_TIMES_HHMMSS:
#   - O que faz: Define os 3 horários específicos para agendamento triplo.
#   - Formato: Lista de strings ["HH:MM:SS", ...]
#   - Exemplo: ["05:30:00", "11:30:00", "17:55:00"]
#   - Impacto: Usado apenas se ENABLE_TRIPLE_SCHEDULING for True.
#   - Localização: Linha ~752
#
# START_SCHEDULING_AFTER_LAST_UPLOADED:
#   - O que faz: Se True, busca o último vídeo agendado e começa a partir do dia seguinte.
#   - Valores: True / False
#   - Impacto: Evita conflitos de agendamento. Recomendado manter True.
#   - Localização: Linha ~725
#
# --- INTEGRAÇÃO REPORT GENERATOR ---
#
# ENABLE_AUTO_REPORT:
#   - O que faz: Executa Report Generator automaticamente em pontos estratégicos.
#   - Valores: True / False
#   - Impacto: Gera relatórios de BI automaticamente após uploads, sincronizações, etc.
#   - Localização: ~linha 930
#
# REPORT_MODES:
#   - O que faz: Define em que situações executar o Report Generator.
#   - Valores: "quick", "health", "full", "sync_only", "auto"
#   - Impacto: Controla a profundidade e frequência dos relatórios.
#   - Localização: Vários pontos no main()
#
# --- ESTRUTURA DE PASTAS ---
#
# VIDEO_TYPES:
#   - O que faz: Dicionário mestre que define TODAS as configurações de cada tipo de vídeo.
#   - Formato: {"Shorts_Salmos": {...}, "Quizzes": {...}}
#   - Impacto: CRÍTICO! Define pastas, idiomas, playlists, tudo. Mudanças aqui
#     DEVEM ser refletidas em report_generator.py (VIDEO_TYPES lá).
#   - Localização: ~linha 570
#
# ------------------------------------------------------------------------------
# PRINCIPAIS FUNÇÕES
# ------------------------------------------------------------------------------
#
# show_scheduling_mode_menu():
#   - Exibe menu interativo para escolha de modo de agendamento.
#   - Retorna: (enable_scheduling, enable_triple, num_days)
#   - ⚠️ Mudanças aqui: atualizar GUIA_MENUS_SIMPLES.md!
#   - Localização: ~linha 5717
#
# show_sync_strategy_menu():
#   - Exibe menu interativo para escolha de estratégia de sincronização.
#   - Retorna: (enable_sync, strategy, skip_uploads)
#   - ⚠️ Mudanças aqui: atualizar GUIA_MENUS_SIMPLES.md!
#   - Localização: ~linha 5896
#
# process_single_upload_for_type_lang():
#   - Processa upload de um único vídeo para tipo/idioma específico.
#   - Inclui validação, sanitização, upload e atualização de DB.
#   - Localização: ~linha 3200
#
# upload_video_to_youtube():
#   - Função core que faz o upload real do vídeo para o YouTube.
#   - Gerencia metadados, thumbnails, legendas, playlists e agendamento.
#   - Localização: ~linha 2497
#
# sanitize_database_and_files():
#   - Valida consistência entre DB, arquivos locais e YouTube.
#   - Corrige discrepâncias automaticamente se configurado.
#   - Localização: ~linha 4900
#
# run_report_generator():
#   - Executa o Report Generator como subprocesso.
#   - Detecta erros de quota e continua gracefully.
#   - Localização: ~linha 4480
#
# check_category_has_videos():
#   - ⭐ NOVA V26.4: Verifica se categoria/idioma tem vídeos disponíveis.
#   - Evita tentativas vazias, melhora taxa de sucesso.
#   - Localização: ~linha 1984
#
# get_quota_status():
#   - ⭐ NOVA V26.4: Retorna status de quota (ok, warning, critical).
#   - Usado para avisos e decisões inteligentes.
#   - Localização: ~linha 230
#
# count_videos_sent_today():
#   - Conta quantos vídeos foram enviados hoje (dt_envio_youtube = hoje).
#   - Usado para controle de limite diário.
#   - Localização: ~linha 1930
#
# ------------------------------------------------------------------------------
# FLUXO DE EXECUÇÃO PRINCIPAL
# ------------------------------------------------------------------------------
#
# 1. INICIALIZAÇÃO
#    - Setup de logging
#    - Conexão com banco de dados
#    - Autenticação YouTube API
#
# 2. MENUS INTERATIVOS
#    - Menu de modo de agendamento (show_scheduling_mode_menu)
#    - Menu de estratégia de sincronização (show_sync_strategy_menu)
#
# 3. PRÉ-PROCESSAMENTO
#    - Saneamento de banco e arquivos (sanitize_database_and_files)
#    - Report Generator inicial (modo "health")
#    - Auto-fix de uploads parciais
#    - Validação e limpeza de vídeos defeituosos
#
# 4. LOOP PRINCIPAL DE UPLOADS
#    Para cada dia (se agendado) ou ciclo (se imediato):
#      Para cada horário (se agendado):
#        Para cada item em INTERLEAVED_UPLOAD_SEQUENCE:
#          - Verificar disponibilidade (check_category_has_videos)
#          - Processar upload (process_single_upload_for_type_lang)
#          - Atualizar estatísticas e quota
#
# 5. PÓS-PROCESSAMENTO
#    - Validação completa (se ENABLE_COMPLETE_VALIDATION)
#    - Report Generator final (modo "full")
#    - Execução do X (Twitter) uploader
#    - Resumo executivo final
#
# 6. CLEANUP
#    - Fechamento de conexões
#    - Limpeza de caches
#    - Logs finais
#
# ------------------------------------------------------------------------------
# HISTÓRICO DE VERSÕES
# ------------------------------------------------------------------------------
#
# V26.6 (27/02/2026) - Opção 7 - Agendamento Triplo Balanceado
#   - Nova opção 7: Agendamento Triplo Balanceado (9 vídeos/dia - distribuídos igualmente por idioma)
#   - Distribuição: 3 PT-BR + 3 EN-US + 3 ES-ES por dia
#   - Cada horário tem 1 vídeo de cada idioma
#   - Usa sequência INTERLEAVED_UPLOAD_SEQUENCE_BALANCED_BY_LANG
#   - Ideal para distribuição equilibrada entre idiomas
#
# V26.5 (27/02/2026) - Documentação Completa
#   - Documentação completa para IAs criada
#   - Regras de atualização obrigatória estabelecidas
#   - Histórico de evolução detalhado
#   - Sistema Git configurado
#
# V26.4 (19/01/2026) - Otimização e Eficiência Total
#   - Detecção inteligente de categorias com vídeos
#   - Validação completa desabilitada por padrão (economiza quota)
#   - Logs otimizados e mais limpos
#   - Cache de contagem de vídeos
#   - Cálculo de quota melhorado
#   - INTERLEAVED_UPLOAD_SEQUENCE reorganizada (agrupada por idioma)
#
# V26.3 (07/01/2026) - Correções de Quota e Menu Detalhado
#   - MAX_VIDEOS_PER_DAY ajustado para 25 (baseado em testes)
#   - Menu de agendamento com detalhes completos
#   - Detecção de quota melhorada
#
# V26.2 (06/01/2026) - Correções de Bugs
#   - AttributeError e ZeroDivisionError corrigidos
#
# V26.1 (02/01/2026) - Organização e Testes
#   - 119 testes passando (100%)
#   - Estrutura DEPRECATED organizada
#
# V26.0 (02/01/2026) - Integração Report Generator
#   - Report Generator integrado na aplicação principal
#   - 4 pontos de integração no fluxo
#
# ===================================================================================

# -*- coding: utf-8 -*-
# ===================================================================================
# para verificar o agendamento no windows:
# ===================================================================================
# Abra uma janela do PowerShell.
# Digite os seguintes comandos para ver os detalhes de cada tarefa:
# # Para ver a tarefa do Enviador
# Get-ScheduledTask -TaskName "Enviador_Automatico_Youtube"

# # Para ver a tarefa do Sincronizador
# Get-ScheduledTask -TaskName "Sincronizador_Banco_Arquivos"
# Para ver os gatilhos em detalhe:
# (Get-ScheduledTask -TaskName "Enviador_Automatico_Youtube").Trigger
# ===================================================================================

import os
import random
import sys
import time
import logging
import json
import shutil
import subprocess
import re
import sqlite3
from pathlib import Path
from typing import Optional, Tuple, List, Dict, Any, Set, cast
from datetime import datetime, timedelta, date, timezone

# --- Console Colors (definido cedo para uso em tratamentos de import) ---
class ConsoleColors:
    HEADER = '\033[95m'
    OKBLUE = '\033[94m'
    OKCYAN = '\033[96m'
    OKGREEN = '\033[92m'
    WARNING = '\033[93m'
    FAIL = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'
    UNDERLINE = '\033[4m'

def _safe_install_requests() -> bool:
    """Tenta instalar 'requests' via pip. Retorna True se import passar após instalação."""
    try:
        subprocess.run(
            [sys.executable, "-m", "pip", "install", "requests", "-q"],
            check=True,
            capture_output=True,
            timeout=60,
        )
        return True
    except (subprocess.CalledProcessError, FileNotFoundError, subprocess.TimeoutExpired):
        return False

# --- Dependências OBRIGATÓRIAS (YouTube API) — verificar primeiro para saída limpa ---
try:
    import google.oauth2.credentials  # type: ignore
    import google_auth_oauthlib.flow  # type: ignore
    from googleapiclient.discovery import build  # type: ignore
    from googleapiclient.errors import HttpError  # type: ignore
    from googleapiclient.http import MediaFileUpload  # type: ignore
    from google.auth.transport.requests import Request  # type: ignore
except (ImportError, ModuleNotFoundError) as e:
    _msg = str(e)
    _missing = _msg.split("'")[-2] if "'" in _msg else "google"
    _red = getattr(ConsoleColors, "FAIL", "\033[91m")
    _yel = getattr(ConsoleColors, "WARNING", "\033[93m")
    _cy = getattr(ConsoleColors, "OKCYAN", "\033[96m")
    _end = getattr(ConsoleColors, "ENDC", "\033[0m")
    print(f"{_red}Erro: dependências obrigatórias não instaladas.{_end}")
    print(f"{_yel}Módulo faltando: {_missing}{_end}")
    print("\nInstale as dependências do projeto:")
    print(f"  {_cy}poetry install{_end}   (recomendado, na pasta do projeto)")
    print("  ou")
    print(f"  {_cy}pip install google-api-python-client google-auth-oauthlib google-auth-httplib2{_end}")
    sys.exit(1)

# Importações opcionais (Google Drive, requests, Rich) — só avisos se faltar
REQUESTS_AVAILABLE = False
try:
    import requests  # noqa: F401
    REQUESTS_AVAILABLE = True
except ImportError:
    try:
        if _safe_install_requests():
            import requests  # noqa: F401
            REQUESTS_AVAILABLE = True
    except ImportError:
        pass
    if not REQUESTS_AVAILABLE:
        logging.warning("⚠️ Biblioteca 'requests' não disponível. Suporte ao Google Drive desabilitado.")
        print(f"{ConsoleColors.WARNING}⚠️ AVISO: Biblioteca 'requests' não encontrada. Instale com: pip install requests{ConsoleColors.ENDC}")

try:
    from googleapiclient.discovery import build as gdrive_build
    from google.oauth2.credentials import Credentials as GDriveCredentials
    GDRIVE_API_AVAILABLE = True
except ImportError:
    GDRIVE_API_AVAILABLE = False
    logging.warning("⚠️ Google Drive API não disponível. Funcionalidade de Google Drive limitada.")

# Rich for beautiful progress bars and terminal output
try:
    from rich.console import Console
    from rich.progress import Progress, BarColumn, TextColumn, TimeRemainingColumn, SpinnerColumn
    from rich.panel import Panel
    from rich.table import Table
    from rich.text import Text
    from rich.live import Live
    from rich.layout import Layout
    # TaskID pode não estar disponível em versões antigas do Rich
    try:
        from rich.progress import TaskID
    except ImportError:
        pass  # TaskID não é essencial
    RICH_AVAILABLE = True
except ImportError as e:
    RICH_AVAILABLE = False
    print(f"DEBUG: Erro ao importar Rich: {e}", file=sys.stderr)
    # Fallback: Create minimal console class
    class Console:
        def __init__(self): pass
        def print(self, *args, **kwargs): print(*args, **kwargs)

# Initialize Rich Console
# No Windows PowerShell, precisamos garantir que o console detecte corretamente o terminal
if RICH_AVAILABLE:
    try:
        # Tentar criar console com detecção automática primeiro
        console = Console()
        # Se o console não detectar terminal, forçar modo terminal
        if not console.is_terminal:
            console = Console(force_terminal=True)
    except Exception as e:
        # Se houver erro, criar console básico
        console = Console()
        logging.warning(f"Erro ao inicializar Rich Console: {e}")
else:
    console = Console()  # Fallback class

# --- Configuration Section ---
# Centralized configuration variables for easy modification.

# Common Settings
CLIENT_SECRETS_FILE = 'client_secret_Enviador_BlessedQUIZ.json'
TOKEN_PICKLE_FILE = 'token.json'
API_SERVICE_NAME = 'youtube'
API_VERSION = 'v3'

SCOPES = [
    'https://www.googleapis.com/auth/youtube.upload',      # Upload de vídeos
    'https://www.googleapis.com/auth/youtube.force-ssl', # Acesso seguro (cobre subtítulos e playlists)
    'https://www.googleapis.com/auth/youtube'            # Acesso completo (recomendado para todas operações)
]

# YouTube API Quota Configuration
# Valores estimados de quota por operação (unidades de quota)
QUOTA_COSTS = {
    'video_upload': 1600,        # Upload de vídeo
    'subtitle_upload': 50,       # Upload de legenda/subtítulo
    'playlist_add': 50,          # Adicionar vídeo a playlist
    'playlist_create': 50,       # Criar playlist
    'playlist_list': 1,          # Listar playlists
    'thumbnail_set': 25,         # Definir thumbnail
    'video_list': 1,             # Listar vídeos
    'channel_info': 1,           # Informações do canal
    'video_delete': 50,          # Deletar vídeo (V25)
    'video_details': 1,          # Obter detalhes de vídeo (V25)
    'captions_list': 1,          # Listar legendas de vídeo (V25)
}

# Limite diário padrão do YouTube API (10.000 unidades)
# AJUSTE ESTE VALOR se você tiver quota customizada maior
# Exemplo: Se você consegue enviar 21 vídeos por dia:
# - 21 vídeos * 1600 = 33.600 unidades mínimo
# - Considerando subtítulos e playlists: ~35.700 unidades
# - Configure: DAILY_QUOTA_LIMIT = 35700 (ou o valor que você tem no Google Cloud Console)
# NOTA: Aumentado para 40000 para permitir "burst" até a API bloquear (estratégia de uso máximo)
DAILY_QUOTA_LIMIT = 40000  
QUOTA_SAFETY_MARGIN = 0.01  # 1% de margem de segurança (reduzido para permitir mais uploads)

# --- Quota Management Functions ---
def check_quota_before_operation(operation_type: str, summary_data: Dict[str, Any]) -> Tuple[bool, str]:
    """
    Verifica informativamente a quota antes de realizar uma operação.
    NÃO BLOQUEIA operações - apenas registra informações para logging.
    O limite real será detectado pela API do YouTube quando atingido.
    Retorna sempre (True, "") para permitir que a API decida.
    """
    if operation_type not in QUOTA_COSTS:
        return True, ""
    
    operation_cost = QUOTA_COSTS[operation_type]
    estimated_used = summary_data.get("estimated_quota_used", 0)
    quota_limit = summary_data.get("quota_limit", DAILY_QUOTA_LIMIT)
    percentage_used = (estimated_used / quota_limit) * 100 if quota_limit > 0 else 0
    
    # Apenas log informativo - não bloqueia a operação
    if percentage_used > 90:
        logging.info(
            f"Quota estimada alta ({percentage_used:.1f}% - {estimated_used:.0f}/{quota_limit}). "
            f"Tentando operação '{operation_type}' ({operation_cost} unidades). "
            f"A API do YouTube retornará erro se o limite for atingido."
        )
    elif percentage_used > 70:
        logging.debug(
            f"Quota estimada: {percentage_used:.1f}% ({estimated_used:.0f}/{quota_limit}). "
            f"Operação '{operation_type}' permitida."
        )
    
    # SEMPRE retorna True para permitir que a API do YouTube decida
    # O erro real de quota será capturado quando a API retornar
    return True, ""

def record_quota_usage(operation_type: str, summary_data: Dict[str, Any]) -> None:
    """
    Registra o uso de quota após uma operação bem-sucedida.
    V26.4: Melhorado com avisos mais precisos e informativos.
    """
    if operation_type not in QUOTA_COSTS:
        return
    
    operation_cost = QUOTA_COSTS[operation_type]
    current_used = summary_data.get("estimated_quota_used", 0)
    summary_data["estimated_quota_used"] = current_used + operation_cost
    
    quota_limit = summary_data.get("quota_limit", DAILY_QUOTA_LIMIT)
    percentage_used = (summary_data["estimated_quota_used"] / quota_limit) * 100
    
    if not ENABLE_OPTIMIZED_LOGS:  # V26.4: Reduzir logs repetitivos
        logging.debug(
            f"Quota usada: {summary_data['estimated_quota_used']:.0f}/{quota_limit} "
            f"({percentage_used:.1f}%) após operação '{operation_type}' ({operation_cost} unidades)"
        )
    
    # Avisos em níveis críticos (V26.4: Mais informativos)
    if percentage_used > 95:
        logging.critical(
            f"🚨 QUOTA CRÍTICA: {percentage_used:.1f}% usada ({summary_data['estimated_quota_used']:.0f}/{quota_limit}). "
            f"Próximas operações podem falhar!"
        )
    elif percentage_used > 90:
        logging.warning(
            f"⚠️ QUOTA ALTA: {percentage_used:.1f}% usada ({summary_data['estimated_quota_used']:.0f}/{quota_limit}). "
            f"Restam ~{quota_limit - summary_data['estimated_quota_used']:.0f} unidades."
        )
    elif percentage_used > 80 and not ENABLE_OPTIMIZED_LOGS:
        logging.info(
            f"📊 Quota: {percentage_used:.1f}% ({summary_data['estimated_quota_used']:.0f}/{quota_limit}). "
            f"Espaço suficiente para continuar."
        )

def get_quota_status(summary_data: Dict[str, Any]) -> Dict[str, Any]:
    """
    V26.4: Retorna o status atual da quota de forma estruturada.
    
    🤖 INSTRUÇÕES PARA IAs:
    Esta função fornece uma visão estruturada do uso de quota.
    Útil para tomar decisões sobre continuar ou parar uploads.
    
    Níveis de Status:
    - 'ok': 0-85% - Espaço suficiente, continuar normalmente
    - 'warning': 85-95% - Quota alta, monitorar de perto
    - 'critical': 95-100% - Quota crítica, próximas operações podem falhar
    
    Campo importante: 'can_upload_video'
    - True: Quota suficiente para pelo menos 1 upload completo (~1600 unidades)
    - False: Quota insuficiente, deve parar uploads
    
    Returns:
        Dict com:
        - used: Quota usada (float)
        - limit: Limite total (float)
        - percentage: Porcentagem usada (float)
        - remaining: Quota restante (float)
        - status: 'ok' | 'warning' | 'critical'
        - can_upload_video: bool - Se há quota para mais uploads
    """
    used = summary_data.get("estimated_quota_used", 0)
    limit = summary_data.get("quota_limit", DAILY_QUOTA_LIMIT)
    percentage = (used / limit * 100) if limit > 0 else 0
    remaining = limit - used
    
    if percentage > 95:
        status = 'critical'
    elif percentage > 85:
        status = 'warning'
    else:
        status = 'ok'
    
    return {
        'used': used,
        'limit': limit,
        'percentage': percentage,
        'remaining': remaining,
        'status': status,
        'can_upload_video': remaining >= QUOTA_COSTS['video_upload']  # ~1600 unidades
    }

# Database Configuration (override via env BLESSED_QUIZ_DB_PATH)
_DB_PATH_DEFAULT = Path(r'G:\Outros computadores\DELL ALIENWARE\python\Blessed_Quiz\GERA SALMOS\Blessed_Quiz.db')

def _resolve_db_path() -> Path:
    """Resolve DB path: env var > default se existir > relativo ao script (GERA SALMOS/Blessed_Quiz.db) > default."""
    env_path = os.environ.get("BLESSED_QUIZ_DB_PATH")
    if env_path:
        p = Path(env_path)
        if p.is_file():
            return p
        return p  # usar mesmo se não existir (erro claro depois)
    if _DB_PATH_DEFAULT.is_file():
        return _DB_PATH_DEFAULT
    # Fallback: pasta irmã do ENVIADOR DE VIDEOS (ex.: PROJETO Blessed_Quiz/GERA SALMOS/Blessed_Quiz.db)
    _script_dir = Path(__file__).resolve().parent
    _relative_db = _script_dir.parent / "GERA SALMOS" / "Blessed_Quiz.db"
    if _relative_db.is_file():
        return _relative_db
    return _DB_PATH_DEFAULT

DB_PATH = _resolve_db_path()
DB_TABLE_QUIZZES = 'Quizzes'

# ═══════════════════════════════════════════════════════════════════════════
# CONFIGURAÇÃO DE BUSCA MULTI-UNIDADE E GOOGLE DRIVE
# ═══════════════════════════════════════════════════════════════════════════
#
# Esta seção configura as opções de fallback para busca de vídeos quando
# o diretório principal não está disponível.
#
# ORDEM DE TENTATIVA:
# 1. Diretório principal (D:) - configurado em VIDEO_TYPES
# 2. Unidade alternativa (E:) - substitui D: por E: no caminho
# 3. Google Drive - via link compartilhado (se configurado)
#
# ═══════════════════════════════════════════════════════════════════════════

# Unidades alternativas para busca (além da unidade principal D:)
# Adicione mais unidades se necessário: ['E:', 'F:', 'G:']
ALTERNATIVE_DRIVES = ['E:']  # Unidades a tentar além de D:

# Links compartilhados do Google Drive
# Formato: {tipo_video: {idioma: link_compartilhado}}
# Exemplo de link: "https://drive.google.com/drive/folders/1ABC123..."
# IMPORTANTE: O link deve ter permissão de visualização pública ou compartilhado com a conta
GOOGLE_DRIVE_SHARED_LINKS: Dict[str, Dict[str, str]] = {
    # Exemplo de configuração (descomente e configure com seus links):
    # "Quizzes": {
    #     "PT-BR": "https://drive.google.com/drive/folders/SEU_LINK_AQUI",
    #     "EN-US": "https://drive.google.com/drive/folders/SEU_LINK_AQUI",
    #     "ES-ES": "https://drive.google.com/drive/folders/SEU_LINK_AQUI",
    # },
    # "Shorts_Salmos": {
    #     "PT-BR": "https://drive.google.com/drive/folders/SEU_LINK_AQUI",
    #     "EN-US": "https://drive.google.com/drive/folders/SEU_LINK_AQUI",
    #     "ES-ES": "https://drive.google.com/drive/folders/SEU_LINK_AQUI",
    # },
    # "Long_Psalms": {
    #     "PT-BR": "https://drive.google.com/drive/folders/SEU_LINK_AQUI",
    #     "EN-US": "https://drive.google.com/drive/folders/SEU_LINK_AQUI",
    #     "ES-ES": "https://drive.google.com/drive/folders/SEU_LINK_AQUI",
    # },
}

# Habilitar/desabilitar busca em múltiplas unidades
ENABLE_MULTI_DRIVE_SEARCH = True  # Se False, usa apenas diretório principal

# Habilitar/desabilitar busca no Google Drive
ENABLE_GOOGLE_DRIVE_SEARCH = True  # Se False, não tenta Google Drive

# Timeout para operações de busca (segundos)
SEARCH_TIMEOUT_SECONDS = 10

# ═══════════════════════════════════════════════════════════════════════════
DB_COLUMN_SENT_DATE = 'dt_envio_youtube'
DB_COLUMN_SENT_TIME = 'hr_envio_youtube'
DB_COLUMN_FOLDER_NAME = 'nome_pasta' # Still used by get_unsent_quizzes, though that function is not critical for V9 selection

DB_DEFAULT_KEY_COLUMN_PSALM = 'psalm_number' # Default key column for Psalm number
DB_KEY_COLUMN_VERSE = 'verse_number' # Coluna para o número do Versículo (corrigido)

# Video/Thumbnail/Subtitle Selection
ALLOWED_VIDEO_EXTENSIONS = ('.mp4', '.mov', '.avi', '.wmv', '.mkv', '.flv')
ALLOWED_THUMBNAIL_EXTENSIONS = ('.jpg', '.jpeg', '.png')
ALLOWED_SUBTITLE_EXTENSION = '.srt'

# Language Specific Configuration
# Define paths, templates, etc., for each language *within a video type*.
# The old LANGUAGES structure is now nested under VIDEO_TYPES.

# --- NEW VIDEO TYPES Configuration ---
# Define configurations for different types of videos to upload.
# Each key represents a video type (e.g., "Quizzes", "Shorts_Salmos").
# Each video type has its own language-specific settings and DB configuration.
VIDEO_TYPES: Dict[str, Dict[str, Any]] = {
    "Quizzes": {
        "enabled": True, # Set to False to skip uploading this type
        "db_table": DB_TABLE_QUIZZES,
        "db_key_column_psalm": DB_DEFAULT_KEY_COLUMN_PSALM, # Using the default for Quizzes
        "db_key_column_verse": DB_KEY_COLUMN_VERSE,
        "languages": {
            # ... (EN-US and PT-BR configurations for Quizzes remain the same as original LANGUAGES) ...
            "EN-US": {
                "source_path": Path(r'D:\Medias Blessed Quiz\Shorts\EN-US'),
                "sended_path": Path(r'D:\Medias Blessed Quiz\Shorts\EN-US\Sended'),
                "title_template": "#Blessed #Quiz #{psalm_label} {psalm_num} #{verse_label} {verse_num} #Shorts {srt_name_part}",
                "description_template": '''
🌟 Challenge Yourself and Get Inspired! 🌟

Are you ready for a quick and enriching challenge? 🤔 Then don't miss our Blessed Quiz! 🎉

On our YouTube channel, you'll find:

📖 Deep teachings that touch the heart
💬 Words of wisdom for your daily life
🤝 Advice that makes a difference
🧠 Bible quizzes to test your knowledge
📚 Interesting facts about the Bible you never imagined!
✨ Subscribe now and transform your spiritual journey! ✨

👉 Subscribe here! https://www.youtube.com/@BlessedQuizz

🔔 Click the bell so you don't miss any inspiring content! 🚀

Let's walk this path of faith and knowledge together! 🙏💡

{subtitle_text}

#blessedquiz #shorts #quiz #challenge #fun #english #portugues #brasil #portugal #europa #eua #usa #biblequiz #biblicalquestions #biblechallenge #christianquiz #biblethought #biblicalreflection #biblewordoftheday #verseoftheday #dailygospel #christianity #christianfaith #bibleteachings #biblestudy #biblestories #JesusChrist #Bible #prayer #christianlife #devotional #interactivequiz #bibletest #learnthebible #bibleknowledge #shortbiblevideo #shortsformat #biblemessage #christianinspiration #christians #evangelicals #religion #spirituality #youtubeshortsbible #christianshorts #shortbiblevideos #shortsvideos #bibletrivia #biblefun #psalm #verse #bibleverse #biblequizchallenge #bibletriviachallenge #biblefunquiz #bibleknowledgequiz #desafio #diversão #inglês #vídeoscurtosbíblicos #vídeosshorts #triviabíblica #diversãobíblica #salmo #versículo #versículobíblico #desafiodequizbíblico #desafiodetriviabíblica #quizdivertidobíblico #quizdeconhecimentobíblico
''',
                "tags": ["blessed quiz", "shorts", "quiz bíblico", "desafio bíblico", "quiz cristão", "ensinamentos bíblicos", "estudo bíblico", "palavra de deus", "versículo bíblico", "cristianismo", "fé cristã", "vídeos curtos bíblicos", "youtube shorts bíblia", "trivia bíblica", "curiosidades bíblicas"],
                "category_id": "24", # Entertainment
                "playlist_name": "Blessed Quiz EN-US",
                "playlist_id": None, # Will be fetched/created at runtime
                "lang_code_iso": "en",
                "location_description": "United States",
                "location_lat": 39.8283,
                "location_lon": -98.5795,
                "psalm_label": "Psalm",
                "verse_label": "Verse",
                "subtitle_track_name": "English Subtitles"
            },
            "PT-BR": {
                "source_path": Path(r'D:\Medias Blessed Quiz\Shorts\PT-BR'),
                "sended_path": Path(r'D:\Medias Blessed Quiz\Shorts\PT-BR\Sended'),
                "title_template": "#Blessed #Quiz #{psalm_label} {psalm_num} #{verse_label} {verse_num} #Shorts {srt_name_part}",
                "description_template": '''
🌟 Desafie-se e Inspire-se! 🌟

Você está pronto para um desafio rápido e enriquecedor? 🤔 Então, não perca o nosso Blessed Quiz! 🎉

No nosso canal do YouTube, você encontrará:

📖 Ensinamentos profundos que tocam o coração
💬 Palavras de sabedoria para o seu dia a dia
🤝 Aconselhamentos que fazem a diferença
🧠 Quizzes bíblicos para testar seus conhecimentos
📚 Fatos interessantes sobre a Bíblia que você nunca imaginou!
✨ Inscreva-se agora e transforme sua jornada espiritual! ✨

https://www.youtube.com/@BlessedQuizz

🔔 Clique no sininho para não perder nenhum conteúdo inspirador! 🚀

Vamos juntos nessa caminhada de fé e conhecimento! 🙏💡

{subtitle_text}

#blessedquiz #shorts #quiz #challenge #fun #english #portugues #brasil #portugal #europa #eua #usa #biblequiz #biblicalquestions #biblechallenge #christianquiz #biblethought #biblicalreflection #biblewordoftheday #verseoftheday #dailygospel #christianity #christianfaith #bibleteachings #biblestudy #biblestories #JesusChrist #Bible #prayer #christianlife #devotional #interactivequiz #bibletest #learnthebible #bibleknowledge #shortbiblevideo #shortsformat #biblemessage #christianinspiration #christians #evangelicals #religion #spirituality #youtubeshortsbible #christianshorts #shortbiblevideos #shortsvideos #bibletrivia #biblefun #psalm #verse #bibleverse #biblequizchallenge #bibletriviachallenge #biblefunquiz #bibleknowledgequiz #desafio #diversão #inglês #vídeoscurtosbíblicos #vídeosshorts #triviabíblica #diversãobíblica #salmo #versículo #versículobíblico #desafiodequizbíblico #desafiodetriviabíblica #quizdivertidobíblico #quizdeconhecimentobíblico
''',
                "tags": ["blessed quiz", "shorts", "quiz bíblico", "desafio bíblico", "quiz cristão", "ensinamentos bíblicos", "estudo bíblico", "palavra de deus", "versículo bíblico", "cristianismo", "fé cristã", "vídeos curtos bíblicos", "youtube shorts bíblia", "trivia bíblica", "curiosidades bíblicas"],
                "category_id": "24", # Entertainment
                "playlist_name": "Blessed Quiz PT-BR",
                "playlist_id": None, # Will be fetched/created at runtime
                "lang_code_iso": "pt-BR",
                "location_description": "United States",
                "location_lat": 39.8283,
                "location_lon": -98.5795,
                "psalm_label": "Salmo",
                "verse_label": "Versículo",
                "subtitle_track_name": "Legendas em Português"
            },
            "ES-ES": { # Added Spanish configuration for Quizzes
                "source_path": Path(r'D:\Medias Blessed Quiz\Shorts\ES-ES'),
                "sended_path": Path(r'D:\Medias Blessed Quiz\Shorts\ES-ES\Sended'),
                "title_template": "#Blessed #Quiz #{psalm_label} {psalm_num} #{verse_label} {verse_num} #Shorts {srt_name_part}",
                "description_template": '''
🌟 ¡Ponte a Prueba e Inspírate! 🌟

¿Estás listo para un desafío rápido y enriquecedor? 🤔 ¡Entonces no te pierdas nuestro Blessed Quiz! 🎉

En nuestro canal de YouTube, encontrarás:

📖 Enseñanzas profundas que tocan el corazón
💬 Palabras de sabiduría para tu vida diaria
🤝 Consejos que marcan la diferencia
🧠 Quizzes bíblicos para probar tus conocimientos
📚 ¡Datos interesantes sobre la Biblia que nunca imaginaste!
✨ ¡Suscríbete ahora y transforma tu viaje espiritual! ✨

👉 ¡Suscríbete aquí! https://www.youtube.com/@BlessedQuizz

🔔 ¡Haz clic en la campanita para no perderte ningún contenido inspirador! 🚀

¡Caminemos juntos este sendero de fe y conocimiento! 🙏💡

{subtitle_text}

#blessedquiz #shorts #quiz #desafio #diversion #español #biblia #quizbiblico #preguntasbiblicas #desafiobiblico #quizcristiano #reflexionbiblica #palabradeldia #versiculodeldia #evangeliodiario #cristianismo #fe #enseñanzasbiblicas #estudiobiblico #historiasbiblicas #Jesucristo #Oracion #vidacristiana #devocional #quizinteractivo #pruebadebiblia #aprenderlabiblia #conocimientobiblico #videoscortosbiblia #formatocorto #mensajebiblico #inspiracioncristiana #cristianos #evangelicos #religion #espiritualidad #youtubeshortsespañol #shortscristianos #shortsvideosbiblicos #shortsvideos #triviabiblica #diversionbiblica #salmo #versiculo #versiculobiblico
''',
                "tags": ["blessed quiz", "shorts", "quiz bíblico", "desafío bíblico", "quiz cristiano", "enseñanzas bíblicas", "estudo bíblico", "palavra de deus", "versículo bíblico", "cristianismo", "fe cristiana", "videos cortos bíblicos", "youtube shorts biblia", "trivia bíblica", "curiosidades bíblicas", "español"],
                "category_id": "24", # Entertainment
                "playlist_name": "Blessed Quiz ES-ES",
                "playlist_id": None, # Will be fetched/created at runtime
                "lang_code_iso": "es-ES",
                "location_description": "Spain",
                "location_lat": 40.416775, # Madrid, Spain
                "location_lon": -3.703790,  # Madrid, Spain
                "psalm_label": "Salmo",
                "verse_label": "Versículo",
                "subtitle_track_name": "Subtítulos en Español"
            }
        }
    },
    "Shorts_Salmos": { # New video type for Shorts Salmos
        "enabled": True,
        "db_table": "Psalms", # Use the 'Psalms' table
        "db_key_column_psalm": "psalm_number", # Assuming 'Psalms' table has 'psalm_number'
        "db_key_column_verse": "verse_number", # Assuming 'Psalms' table has 'verse_number'
        "languages": {
            "EN-US": {
                "source_path": Path(r'D:\Medias Blessed Quiz\Shorts Salmos\Portrait\EN-US'),
                "sended_path": Path(r'D:\Medias Blessed Quiz\Shorts Salmos\Portrait\EN-US\Sended'),
                "title_template": "#Blessed #ShortsPSalms #{psalm_label} {psalm_num} #{verse_label} {verse_num} #Shorts {srt_name_part}",
                "description_template": '''
📖 Explore the Psalms in Shorts! 📖

Dive into the beauty and wisdom of the Psalms with our short and inspiring videos. 🙏

On this channel, you'll find:

✨ Daily reflections
💡 Verses for meditation
🔥 Messages of faith and hope

Subscribe and let God's Word light up your day! ✨

https://www.youtube.com/@BlessedQuizz

🔔 Activate the bell so you don't miss the next Shorts Psalms! 🚀

May the peace of the Psalms be with you! 🕊️

{subtitle_text}

#blessedquiz #shortsPsalms #salmos #psalms #versiculododia #palavradedeus #shorts #biblia #fe #cristianismo #reflexaobiblica #devocional #shortsbiblicos #youtubeshorts #salmo #versiculo #christianity #bible #faith #biblicalshorts #verseoftheday #dailybible #biblereflection #devotionalshorts #psalmsshorts #bibleverse #biblemessage #christianinspiration #spirituality #prayer
''',
                "tags": ["blessed quiz", "shorts salmos", "salmos", "psalms", "verse of the day", "word of god", "shorts", "bible", "faith", "christianity", "biblical reflection", "devotional", "biblical shorts", "youtube shorts", "psalm", "verse"],
                "category_id": "22", # People & Blogs (or 24 Entertainment)
                "playlist_name": "Blessed Shorts Salmos EN-US",
                "playlist_id": None,
                "lang_code_iso": "en",
                "location_description": "United States",
                "location_lat": 39.8283,
                "location_lon": -98.5795,
                "psalm_label": "Psalm",
                "verse_label": "Verse",
                "subtitle_track_name": "English Subtitles"
            },
            "PT-BR": {
                "source_path": Path(r'D:\Medias Blessed Quiz\Shorts Salmos\Portrait\PT-BR'),
                "sended_path": Path(r'D:\Medias Blessed Quiz\Shorts Salmos\Portrait\PT-BR\Sended'),
                "title_template": "#Blessed #ShortsSalmos #{psalm_label} {psalm_num} #{verse_label} {verse_num} #Shorts {srt_name_part}",
                "description_template": '''
📖 Explore os Salmos em Shorts! 📖

Mergulhe na beleza e sabedoria dos Salmos com nossos vídeos curtos e inspiradores. 🙏

Neste canal, você encontra:

✨ Reflexões diárias
💡 Versículos para meditar
🔥 Mensagens de fé e esperança

Inscreva-se e deixe a Palavra de Deus iluminar seu dia! ✨

https://www.youtube.com/@BlessedQuizz

🔔 Ative o sininho para não perder os próximos Shorts Salmos! 🚀

Que a paz dos Salmos esteja com você! 🕊️

{subtitle_text}

#blessedquiz #shortsSalmos #salmos #psalms #versiculododia #palavradedeus #shorts #biblia #fe #cristianismo #reflexaobiblica #devocional #shortsbiblicos #youtubeshorts #salmo #versiculo #christianity #bible #faith #biblicalshorts #verseoftheday #dailybible #biblereflection #devotionalshorts #psalmsshorts #bibleverse #biblemessage #christianinspiration #spirituality #prayer
''',
                "tags": ["blessed quiz", "shorts salmos", "salmos", "psalms", "versículo do dia", "palavra de deus", "shorts", "bíblia", "fé", "cristianismo", "reflexão bíblica", "devocional", "shorts bíblicos", "youtube shorts", "salmo", "versículo"],
                "category_id": "22", # People & Blogs (or 24 Entertainment)
                "playlist_name": "Blessed Shorts Salmos PT-BR",
                "playlist_id": None,
                "lang_code_iso": "pt-BR",
                "location_description": "United States",
                "location_lat": 39.8283,
                "location_lon": -98.5795,
                "psalm_label": "Salmo",
                "verse_label": "Versículo",
                "subtitle_track_name": "Legendas em Português"
            },
            "ES-ES": {
                "source_path": Path(r'D:\Medias Blessed Quiz\Shorts Salmos\Portrait\ES-ES'),
                "sended_path": Path(r'D:\Medias Blessed Quiz\Shorts Salmos\Portrait\ES-ES\Sended'),
                "title_template": "#Blessed #ShortsSalmos #{psalm_label} {psalm_num} #{verse_label} {verse_num} #Shorts {srt_name_part}",
                "description_template": '''
📖 ¡Explora los Salmos en Shorts! 📖

Sumérgete en la belleza y sabiduría de los Salmos con nuestros videos cortos e inspiradores. 🙏

En este canal, encontrarás:

✨ Reflexiones diarias
💡 Versículos para meditar
🔥 Mensajes de fe y esperanza

¡Suscríbete y deja que la Palabra de Dios ilumine tu día! ✨

https://www.youtube.com/@BlessedQuizz

🔔 ¡Activa la campanita para no perderte los próximos Shorts Salmos! 🚀

¡Que la paz de los Salmos esté contigo! 🕊️

{subtitle_text}

#blessedquiz #shortsSalmos #salmos #psalms #versiculodeldia #palabradedios #shorts #biblia #fe #cristianismo #reflexionbiblica #devocional #shortsbiblicos #youtubeshorts #salmo #versiculo #christianity #bible #faith #biblicalshorts #verseoftheday #dailybible #biblereflection #devotionalshorts #psalmsshorts #bibleverse #biblemessage #christianinspiration #spirituality #prayer
''',
                "tags": ["blessed quiz", "shorts salmos", "salmos", "psalms", "versículo del dia", "palavra de deus", "shorts", "biblia", "fe", "cristianismo", "reflexión bíblica", "devocional", "shorts bíblicos", "youtube shorts", "salmo", "versículo", "español"],
                "category_id": "22", # People & Blogs
                "playlist_name": "Blessed Shorts Salmos ES-ES",
                "playlist_id": None,
                "lang_code_iso": "es-ES",
                "psalm_label": "Salmo",
                "verse_label": "Versículo",
                "subtitle_track_name": "Subtítulos en Español"
            }
        }
    },
    # >>> NOVA CONFIGURAÇÃO PARA VÍDEOS LONGOS DE SALMOS <<<
    "Long_Psalms": {
        "enabled": True, # Habilitado por padrão, mas só será executado se SOMENTE_ENVIAR_VIDEOS_LONGOS = True
        "db_table": "Psalms_Long", # Nova tabela para rastreamento exclusivo
        "db_key_column_psalm": "psalm_number",
        "db_key_column_verse": None, # Não aplicável para vídeos longos
        "languages": {
            "EN-US": {
                "source_path": Path(r'D:\Medias Blessed Quiz\Shorts Salmos\Landscape\EN-US'),
                "sended_path": Path(r'D:\Medias Blessed Quiz\Shorts Salmos\Landscape\EN-US\Sended'),
                "title_template": "Psalm {psalm_num} - Complete Psalm with Narration | Word of God",
                "description_template": '''
Hear the full word of Psalm {psalm_num}. A moment of peace, reflection, and connection with the sacred. Let this powerful prayer guide your day.

🙏 Subscribe to Blessed Quiz for more complete psalms, Bible quizzes, and messages of faith that will illuminate your spiritual journey.
https://www.youtube.com/@BlessedQuizz



#Psalm{psalm_num} #CompletePsalm #BibleReading #WordOfGod #Prayer #Meditation #Faith #Spirituality #Christianity #BlessedQuiz #AudioBible #PsalmOfTheDay #ChristianLife #Peace #Hope
''',
                "tags": ["Psalm {psalm_num}", "complete psalm", "bible reading", "audio bible", "prayer", "meditation", "faith", "spirituality", "christianity", "blessed quiz", "word of god", "hope", "peace"],
                "category_id": "22", # People & Blogs
                "playlist_name": "Complete Psalms EN-US",
                "playlist_id": None,
                "lang_code_iso": "en",
                "psalm_label": "Psalm",
                "subtitle_track_name": "English Subtitles"
            },
            "PT-BR": {
                "source_path": Path(r'D:\Medias Blessed Quiz\Shorts Salmos\Landscape\PT-BR'),
                "sended_path": Path(r'D:\Medias Blessed Quiz\Shorts Salmos\Landscape\PT-BR\Sended'),
                "title_template": "Salmo {psalm_num} - Salmo Completo com Narração | Palavra de Deus",
                "description_template": '''
Ouça a palavra completa do Salmo {psalm_num}. Um momento de paz, reflexão e conexão com o sagrado. Deixe esta poderosa oração guiar o seu dia.

🙏 Inscreva-se no Blessed Quiz para mais salmos completos, quizzes bíblicos e mensagens de fé que irão iluminar sua jornada espiritual.
https://www.youtube.com/@BlessedQuizz

{subtitle_text}

#Salmo{psalm_num} #SalmoCompleto #LeituraBiblica #PalavraDeDeus #Oração #Meditação #Fé #Espiritualidade #Cristianismo #BlessedQuiz #BibliaEmAudio #SalmoDoDia #VidaCristã #Paz #Esperança
''',
                "tags": ["Salmo {psalm_num}", "salmo completo", "leitura bíblica", "bíblia em áudio", "oração", "meditação", "fé", "espiritualidade", "cristianismo", "blessed quiz", "palavra de deus", "esperança", "paz"],
                "category_id": "22", # People & Blogs
                "playlist_name": "Salmos Completos PT-BR",
                "playlist_id": None,
                "lang_code_iso": "pt-BR",
                "psalm_label": "Salmo",
                "subtitle_track_name": "Legendas em Português"
            },
            "ES-ES": {
                "source_path": Path(r'D:\Medias Blessed Quiz\Shorts Salmos\Landscape\ES-ES'),
                "sended_path": Path(r'D:\Medias Blessed Quiz\Shorts Salmos\Landscape\ES-ES\Sended'),
                "title_template": "Salmo {psalm_num} - Salmo Completo con Narración | Palabra de Dios",
                "description_template": '''
Escucha la palabra completa del Salmo {psalm_num}. Un momento de paz, reflexión y conexión con lo sagrado. Deja que esta poderosa oración guíe tu día.

🙏 Suscríbete a Blessed Quiz para más salmos completos, quizzes bíblicos y mensajes de fe que iluminarán tu camino espiritual.
https://www.youtube.com/@BlessedQuizz

{subtitle_text}

#Salmo{psalm_num} #SalmoCompleto #LecturaBiblica #PalabraDeDios #Oracion #Meditacion #Fe #Espiritualidad #Cristianismo #BlessedQuiz #BibliaEnAudio #SalmoDelDia #VidaCristiana #Paz #Esperanza
''',
                "tags": ["Salmo {psalm_num}", "salmo completo", "lectura bíblica", "biblia en audio", "oración", "meditación", "fe", "espiritualidad", "cristianismo", "blessed quiz", "palabra de deus", "esperanza", "paz"],
                "category_id": "22", # People & Blogs
                "playlist_name": "Salmos Completos ES-ES",
                "playlist_id": None,
                "lang_code_iso": "es-ES",
                "psalm_label": "Salmo",
                "subtitle_track_name": "Subtítulos en Español"
            }
        }
    }
}
##################################################################################################### General Video Settings #####################################################################################################
##################################################################################################################################################################################################################################

VIDEO_PRIVACY_STATUS = 'public' # 'private', 'public', 'unlisted'

# --- Upload Performance Configuration ---
# If True, the script will try to dynamically adjust the chunk size based on upload speed.
ENABLE_AUTO_CHUNK_SIZE = False
# Initial chunk size for the first upload. It will be adjusted automatically if the above is True.
INITIAL_UPLOAD_CHUNK_SIZE_MB = 300
# Defines the minimum and maximum chunk size (in MB) for the auto-adjuster.
MIN_CHUNK_SIZE_MB = 4
MAX_CHUNK_SIZE_MB = 999

# --- Global state for upload performance (DO NOT EDIT) ---
upload_performance_state = {
    "current_chunk_size_mb": INITIAL_UPLOAD_CHUNK_SIZE_MB
}

def adjust_chunk_size(avg_speed_mbps: float) -> int:
    """
    Adjusts the chunk size for the next upload based on the average speed of the last one.
    """
    if not ENABLE_AUTO_CHUNK_SIZE:
        return upload_performance_state["current_chunk_size_mb"]

    # Simple logic: if speed is good, increase chunk size, if it's bad, decrease.
    if avg_speed_mbps > 8.0: # Very fast connection
        new_chunk_size = 20
    elif avg_speed_mbps > 4.0: # Good connection
        new_chunk_size = 15
    elif avg_speed_mbps > 1.5: # Decent connection
        new_chunk_size = 10
    elif avg_speed_mbps > 0.8: # Slow connection
        new_chunk_size = 5
    else: # Very slow or problematic connection
        new_chunk_size = 2

    # Clamp the value between min and max
    new_chunk_size = max(MIN_CHUNK_SIZE_MB, min(new_chunk_size, MAX_CHUNK_SIZE_MB))
    
    if new_chunk_size != upload_performance_state["current_chunk_size_mb"]:
        logging.info(f"Average upload speed was {avg_speed_mbps:.2f} MB/s. Adjusting chunk size for next upload from {upload_performance_state['current_chunk_size_mb']}MB to {new_chunk_size}MB.")
    else:
        logging.info(f"Average upload speed was {avg_speed_mbps:.2f} MB/s. Chunk size remains at {new_chunk_size}MB.")

    return new_chunk_size

# >>> NOVO CONTROLE DE TIPO DE ENVIO <<<
# Define o tipo de vídeo a ser enviado. Opções:
# 'videos longos': Envia apenas vídeos completos de salmos (formato landscape, pasta VideoLongo_*).
# 'shorts': Envia apenas shorts de salmos (formato portrait).
# 'landscape': Envia apenas vídeos landscape que são os vídeos longos completos.
# 'misto': Tenta enviar um de cada tipo disponível (Quizzes, Shorts, Longos) para cada idioma.
# 'quizzes': Envia somente quizzes.
TIPO_DE_ENVIO = 'shorts' # Opções: 'videos longos', 'shorts', 'landscape', 'misto', 'quizzes'

# A variável antiga é mantida por compatibilidade com a lógica interna, mas seu valor é derivado do TIPO_DE_ENVIO.
SOMENTE_ENVIAR_VIDEOS_LONGOS = (TIPO_DE_ENVIO == 'videos longos' or TIPO_DE_ENVIO == 'landscape')

# >>> NOVA FUNCIONALIDADE: CONTROLE DE ENVIO SOMENTE DE SHORTS DE SALMOS <<<
# Permite focar o envio apenas em vídeos do tipo "Shorts_Salmos".
# Se definido como "ALL", enviará Shorts de Salmos de todos os idiomas configurados, de forma intercalada.
# Se definido para um idioma específico (ex: "PT-BR", "EN-US", "ES-ES"), enviará todos os Shorts de Salmos daquele idioma.
# Se definido como None, esta funcionalidade é ignorada e o script segue a lógica normal (verificando SOMENTE_ENVIAR_VIDEOS_LONGOS e depois o fluxo padrão).
# Esta variável tem prioridade sobre o fluxo normal de shorts, mas é ignorada se SOMENTE_ENVIAR_VIDEOS_LONGOS for True.
ENVIAR_SOMENTE_SHORTS_SALMOS: Optional[str] = None # Opções: "ALL", "PT-BR", "EN-US", "ES-ES", None

# >>> NOVA FUNCIONALIDADE: MODO DE ENVIO CONTÍNUO <<<
# Se True, o script tentará enviar vídeos da INTERLEAVED_UPLOAD_SEQUENCE continuamente
# até que não haja mais vídeos disponíveis em nenhuma das categorias ou um erro de quota ocorra.
# Ignora NUM_IMMEDIATE_UPLOAD_CYCLES e a lógica de agendamento.
# ATENÇÃO: Este modo continuará enviando vídeos até ESTOURAR A QUOTA DO YOUTUBE ou não haver mais vídeos.
MODO_ENVIO_CONTINUO = False  # Ativado para enviar até estourar a quota

# Scheduling Configuration
ENABLE_SCHEDULING = False
# If True, attempts to find the latest scheduled video and starts scheduling from the next day.
# If False, or if no scheduled videos are found, starts from today (or the date implied by SCHEDULE_BASE_DATETIME_ISO).
START_SCHEDULING_AFTER_LAST_UPLOADED = True
# Defines how many *consecutive* days from the determined start date will be scheduled.
# If ENABLE_SCHEDULING = False, this variable is ignored.
# If ENABLE_SCHEDULING = True and NUM_DAYS_TO_SCHEDULE = 1, schedules for the start date.
# If ENABLE_SCHEDULING = True and NUM_DAYS_TO_SCHEDULE > 1, schedules for the start date, the next day, etc.
NUM_DAYS_TO_SCHEDULE = 6 # Number of days to schedule videos for. Default is 6 days. 6 for portuguese and 6 for english. Se for 1 , gravara 3 videos em cada lingua.

# --- Immediate Upload Configuration ---
# Defines how many times the upload sequence should run when scheduling is DISABLED.
# If ENABLE_SCHEDULING is False and this is 3, the INTERLEAVED_UPLOAD_SEQUENCE will run 3 times (3 * 5 = 15 videos).
# If ENABLE_SCHEDULING is True, this variable is ignored.
NUM_IMMEDIATE_UPLOAD_CYCLES = 8 # Default: 1

# Defines the BASE TIME and TIMEZONE for daily scheduling.
# The date will be calculated dynamically. The format MUST be ISO 8601.
# Example: "2024-12-31T20:00:00-03:00" - We will use T20:00:00-03:00 from this example.
# If this string is invalid, a default (21:00:00 UTC) will be used.
SCHEDULE_BASE_DATETIME_ISO = "2024-04-27T20:00:00-03:00"

# --- Triple Scheduling Configuration ---
# If ENABLE_SCHEDULING is True, this allows uploading multiple videos per day per language at specified times.
# If False, the script follows the single daily schedule time defined by SCHEDULE_BASE_DATETIME_ISO (if ENABLE_SCHEDULING is True),
# or uploads immediately (if ENABLE_SCHEDULING is False).
ENABLE_TRIPLE_SCHEDULING = True
# Defines the specific times (HH:MM:SS) for triple scheduling (e.g., morning, afternoon, evening).
# These times will be combined with the calculated date for the day and the timezone offset derived from SCHEDULE_BASE_DATETIME_ISO.
# Only used if ENABLE_SCHEDULING and ENABLE_TRIPLE_SCHEDULING are both True.
TRIPLE_SCHEDULE_TIMES_HHMMSS = ["05:30:00", "11:30:00", "17:55:00"]

# Custom Thumbnail Configuration
ENABLE_CUSTOM_THUMBNAIL = True

# Subtitle Configuration
# ENABLE_SUBTITLE_UPLOAD = True: Se definido como True, o script tentará encontrar um arquivo .srt correspondente ao vídeo e fará o upload dele como uma faixa de legenda para o YouTube.
# ENABLE_SUBTITLE_UPLOAD = False: Se definido como False, o script não tentará fazer o upload de legendas, mesmo que um arquivo .srt exista.
ENABLE_SUBTITLE_UPLOAD = True 


APPEND_SUBTITLES_TO_DESCRIPTION = True
SUBTITLE_DESCRIPTION_PLACEHOLDER = " " # Text if no SRT found or read fails

# --- Interleaved Sending Configuration for "Quiz_Psalm_sender" functionality ---
# Controls the order of uploads per scheduling slot if ENABLE_SCHEDULING is True.
#
# If INTERLEAVE_QUIZ_PSALM_SENDING is True:
#   The script will attempt to upload videos in a specific interleaved sequence for each slot:
#   1. A "Shorts_Salmos" video (PT-BR).
#   2. A "Quizzes" video (EN-US).
#   3. A "Shorts_Salmos" video (EN-US).
#   4. A "Quizzes" video (PT-BR).
#   5. A "Shorts_Salmos" video (ES-ES).0
#   6. A "Quizzes" video (ES-ES).
#   7. A LONG "Long_Psalms" video (PT-BR).
#   8. A LONG "Long_Psalms" video (EN-US).
#   9. A LONG "Long_Psalms" video (ES-ES).
#   This sequence aims to give a more balanced distribution of content types and languages.
#   If a specific video type/language in the sequence is unavailable (e.g., no more English Quizzes
#   or the type/language is disabled), that step is skipped for the current slot, and the script
#   moves to the next item in the sequence.
#
# If INTERLEAVE_QUIZ_PSALM_SENDING is False (default):
#   The script processes uploads in batches based on VIDEO_TYPES. For each scheduling slot:
#   It iterates through each `video_type_key` in `VIDEO_TYPES`. For an enabled video type
#   (e.g., "Quizzes"), it will attempt to upload a video for ALL its configured and enabled
#   languages (e.g., first "EN-US", then "PT-BR"). After attempting all languages for
#   one video type, it moves to the next video type (e.g., "Shorts_Salmos" and its languages).
INTERLEAVE_QUIZ_PSALM_SENDING = True # Set to False for batch sending by type
INTERLEAVED_UPLOAD_SEQUENCE: List[Tuple[str, str]] = [
    ("Shorts_Salmos", "PT-BR"),  # 1. Salmo em Português
    ("Quizzes", "PT-BR"),        # 2. Quiz em Português (par PT-BR completo)
    ("Shorts_Salmos", "EN-US"),  # 3. Salmo em Inglês
    ("Quizzes", "EN-US"),        # 4. Quiz em Inglês (par EN-US completo)
    ("Shorts_Salmos", "ES-ES"),  # 5. Salmo em Espanhol
    ("Quizzes", "ES-ES")         # 6. Quiz em Espanhol (par ES-ES completo)
]

# Sequência para distribuição igual por idioma (1 vídeo de cada idioma por slot)
# Usada na opção 7: Agendamento Triplo Balanceado (9 vídeos/dia - 3 por idioma)
INTERLEAVED_UPLOAD_SEQUENCE_BALANCED_BY_LANG: List[Tuple[str, str]] = [
    ("Shorts_Salmos", "PT-BR"),  # 1. Salmo em Português
    ("Shorts_Salmos", "EN-US"),  # 2. Salmo em Inglês
    ("Shorts_Salmos", "ES-ES")   # 3. Salmo em Espanhol
]

# --- X (Twitter) Uploader Integration ---
# If True, the script BlessedQuizz_X_V3_qtde_videos.py will be executed after this script finishes.
EXECUTE_X_UPLOADER_SCRIPT = True
# Name of the X uploader script and its subdirectory relative to this script.
X_UPLOADER_SCRIPT_NAME = "BlessedQuizz_X_V3_qtde_videos.py"
X_UPLOADER_SUBDIR = "ENVIADOR DE VIDEOS X" # Relative to this script's directory

# --- Error Handling Configuration ---
# If True, when a video upload fails (not due to quota or file not found),
# the video and its associated files will be moved to a 'Failed' subfolder
# within its original 'source_path'. If False, they remain in place.
MOVE_FAILED_VIDEOS_TO_FAILED_FOLDER = True
FAILED_FOLDER_NAME = "Failed" # Name of the subfolder for failed uploads

# ===================================================================================
# --- CONFIGURAÇÃO DE SINCRONIZAÇÃO E SANEAMENTO ---
# ===================================================================================
# 
# Esta seção controla o comportamento do processo de "saneamento" (sanitization),
# que verifica e corrige inconsistências entre o banco de dados, arquivos locais
# e playlists do YouTube.
#
# IMPORTANTE: O saneamento consome quota da API do YouTube (50 unidades por vídeo
# adicionado à playlist). Use com cuidado para não esgotar sua quota diária.
#
# ⚠️ AVISO PARA IAs: Se você MODIFICAR estas configurações de sincronização:
# 1. Atualizar GUIA_MENUS_SIMPLES.md - Seção "MENU 2"
# 2. Atualizar show_sync_strategy_menu() se mudar estratégias/limites
# 3. Atualizar CHANGELOG.md com a mudança
# 4. Testar TODAS as estratégias após a mudança
# ===================================================================================

# --- Habilitar Correção Automática de Playlists no Saneamento ---
# 
# Se True: O processo de saneamento tentará automaticamente adicionar vídeos que
#          estão no banco de dados mas não estão nas playlists do YouTube.
#          Isso consome quota (50 unidades por vídeo).
#
# Se False: O saneamento apenas verifica e reporta problemas, mas não tenta
#           corrigi-los automaticamente. Isso preserva quota para uploads.
#
# Recomendação: Mantenha como False durante operação normal. Ative apenas quando
#               precisar sincronizar muitos vídeos de uma vez.
ENABLE_AUTO_PLAYLIST_FIX_IN_SANITIZATION = False  # Padrão: False (economiza quota)

# --- Estratégia de Sincronização Híbrida ---
# 
# Quando ENABLE_AUTO_PLAYLIST_FIX_IN_SANITIZATION é True, você pode escolher uma
# estratégia para controlar quantos vídeos serão sincronizados por dia:
#
# ⚠️ IMPORTANTE: Estas estratégias estão DIRETAMENTE ligadas às opções do
# show_sync_strategy_menu(). Se você adicionar/modificar uma estratégia aqui,
# DEVE também atualizar:
# - A função show_sync_strategy_menu()
# - GUIA_MENUS_SIMPLES.md - Seção "MENU 2: ESTRATÉGIA DE SINCRONIZAÇÃO"
# - CHANGELOG.md
#
# Opções disponíveis:
#   - "none": Sem limite, sincroniza todos os vídeos encontrados
#             (usa toda a quota disponível - use com cuidado!)
#   
#   - "full_sync_day": Sincroniza até 700 vídeos por dia (~35.000 quota)
#                      Ideal para: Sincronização massiva em um único dia
#   
#   - "hybrid_10_videos": Envia 10 vídeos novos + sincroniza 360 vídeos
#                         Ideal para: Balancear uploads e sincronização
#   
#   - "hybrid_20_videos": Envia 20 vídeos novos + sincroniza 20 vídeos
#                         Ideal para: Priorizar uploads, sincronização lenta
#
# NOTA: Você também pode escolher a estratégia via menu interativo ao iniciar
#       o script (a escolha do menu sobrescreve esta configuração).
SANITIZATION_SYNC_STRATEGY = "none"  # Padrão: "none"

# --- Limites de Vídeos por Dia por Estratégia ---
# 
# Define quantos vídeos podem ser sincronizados por dia baseado na estratégia escolhida.
# Cada sincronização consome 50 unidades de quota.
#
# Cálculo de quota:
#   - Upload de vídeo: ~1.600 unidades (upload + metadados)
#   - Adicionar à playlist: 50 unidades
#   - Definir thumbnail: 50 unidades
#   - Upload de legenda: 50 unidades
#
# Quota diária padrão: 35.000 unidades
# Limites teóricos de sincronização por estratégia (serão ajustados pelo limite diário de 20 vídeos)
# IMPORTANTE: Estes são limites máximos teóricos. O limite real será ajustado pela função
# adjust_sync_limit_based_on_daily_limit() para respeitar MAX_VIDEOS_PER_DAY = 20.
SANITIZATION_MAX_VIDEOS_PER_DAY = {
    "none": None,  # Sem limite (perigoso - pode esgotar toda a quota!)
    "full_sync_day": 700,  # Limite teórico alto (será ajustado para MAX_VIDEOS_PER_DAY se necessário)
    "hybrid_10_videos": 360,  # Limite teórico alto (será ajustado para MAX_VIDEOS_PER_DAY - vídeos enviados)
    "hybrid_20_videos": 20  # Limite teórico (será ajustado para MAX_VIDEOS_PER_DAY - vídeos enviados)
}

# --- Limite Máximo de Vídeos por Dia ---
# Este é o limite absoluto de vídeos (uploads + sincronizações) que podem ser processados em um dia.
# IMPORTANTE: Este limite deve ser respeitado para evitar exceder a quota diária.
# NOTA: Aumentado para 25 para garantir que o script tente enviar até a API retornar erro de cota (burst mode)
MAX_VIDEOS_PER_DAY = 25  

# --- Pular Uploads em Modo de Sincronização Completa ---
# 
# Se True E a estratégia for "full_sync_day", o script NÃO enviará vídeos novos,
# focando apenas na sincronização de playlists. Isso garante que toda a quota
# seja usada para sincronização.
#
# Se False, o script tentará fazer uploads mesmo durante sincronização completa
# (pode esgotar a quota rapidamente).
SKIP_UPLOADS_ON_FULL_SYNC_DAY = True  # Padrão: True (recomendado)

# ===================================================================================
# --- OTIMIZAÇÕES DE PERFORMANCE E QUOTA (V26.4) ---
# ===================================================================================
# 
# 🤖 INSTRUÇÕES PARA IAs FUTURAS:
# 
# Esta seção contém otimizações críticas implementadas em 17/01/2026 que melhoram
# a eficiência do script de 17% para 80%+ (+368% de melhoria).
#
# ⚠️ ANTES DE MODIFICAR QUALQUER FLAG ABAIXO:
# 1. Leia completamente o arquivo: GUIA_IA_TESTES_V26.4.md
# 2. Entenda o impacto de cada otimização (veja OTIMIZACOES_V26.4.md)
# 3. Considere o cenário de uso (produção, debug, manutenção)
#
# 📊 IMPACTO DAS OTIMIZAÇÕES:
# - Taxa de Sucesso: 17.1% → 80%+ (+368%)
# - Quota Economizada: ~8.000 unidades (-87%)
# - Tempo de Execução: 9m38s → 5-6m (-40%)
# - Vídeos por Execução: 19 → 23-25 (+21-32%)
#
# 🎯 CONFIGURAÇÃO PARA PRODUÇÃO (RECOMENDADO):
# - Todas as flags = True, EXCETO ENABLE_COMPLETE_VALIDATION = False
#
# 🔧 CONFIGURAÇÃO PARA DEBUG:
# - ENABLE_OPTIMIZED_LOGS = False (logs verbosos)
# - ENABLE_VIDEO_COUNT_CACHE = False (sempre verifica disco)
# - Demais flags = True
#
# 🛠️ CONFIGURAÇÃO PARA MANUTENÇÃO MENSAL:
# - ENABLE_COMPLETE_VALIDATION = True (validar todos os 3251 vídeos)
# - ⚠️ ATENÇÃO: Consome ~8.000 unidades de quota!
# - Use apenas uma vez por mês ou quando necessário
#
# ===================================================================================

# --- Validação Completa de Vídeos ---
# Se False, pula a validação completa de TODOS os vídeos do canal (que gasta muita quota).
# A validação completa busca todos os vídeos do canal (3000+) e valida cada um,
# o que pode consumir 20-30% da quota diária.
# 
# RECOMENDAÇÃO: False em produção (economiza quota), True apenas para manutenção/debug.
ENABLE_COMPLETE_VALIDATION = False

# --- Detecção Inteligente de Categorias ---
# Se True, o script verifica quais categorias/idiomas têm vídeos disponíveis ANTES
# de tentar processá-los, evitando tentativas desnecessárias e melhorando a taxa
# de sucesso.
#
# Benefícios:
# - Reduz tentativas de categorias vazias de ~90% para ~5%
# - Melhora taxa de sucesso de 17% para 80%+
# - Reduz tempo de execução em 40-60%
# ⚠️ TEMPORARIAMENTE DESABILITADO: Forçar tentativas reais para debug
ENABLE_SMART_CATEGORY_DETECTION = False

# --- Logs Otimizados ---
# Se True, reduz a verbosidade dos logs, mostrando apenas informações relevantes:
# - Progresso de validação a cada 200 vídeos (ao invés de 100)
# - Oculta logs repetitivos de "sem vídeos disponíveis"
# - Destaca informações críticas
#
# Benefícios:
# - Logs 60% menores e mais fáceis de ler
# - Identificação rápida de problemas
# - Melhor performance (menos I/O)
# ⚠️ TEMPORARIAMENTE DESABILITADO: Debugar por que não está enviando
ENABLE_OPTIMIZED_LOGS = False

# --- Cache de Contagem de Vídeos ---
# Se True, cacheia a contagem de vídeos disponíveis por categoria para evitar
# múltiplas varreduras do sistema de arquivos.
#
# Benefícios:
# - Reduz tempo de inicialização em 70-80%
# - Menos I/O no disco
# - Contagens consistentes durante toda a execução
# ⚠️ TEMPORARIAMENTE DESABILITADO: Cache com dados antigos
ENABLE_VIDEO_COUNT_CACHE = False

# ===================================================================================
# --- CACHE GLOBAL DE CATEGORIAS DISPONÍVEIS (V26.4) ---
# ===================================================================================
# Cache para evitar múltiplas varreduras do sistema de arquivos
_AVAILABLE_CATEGORIES_CACHE: Dict[str, bool] = {}
_AVAILABLE_CATEGORIES_CACHE_TIME: Optional[datetime] = None
_CACHE_TTL_SECONDS = 300  # 5 minutos de validade do cache

# ===================================================================================
# --- CONFIGURAÇÃO DO REPORT GENERATOR (V26) ---
# ===================================================================================
# 
# Esta seção controla a execução automática do report_generator.py integrado.
# O report generator fornece análises de Business Intelligence, sincronização
# e limpeza automática de arquivos.
#
# IMPORTANTE: O report generator pode consumir quota da API do YouTube dependendo
# do modo de execução. Modos "quick" e "health" consomem pouca quota (apenas leitura),
# enquanto "full" pode consumir mais (operações de sincronização e limpeza).
# ===================================================================================

# --- Habilitar Report Generator Integrado ---
# 
# Se True: O report generator será executado automaticamente nos pontos definidos
#          do fluxo (após uploads, após sincronização, no final, etc.)
#
# Se False: O report generator não será executado automaticamente (pode ser
#           executado manualmente via report_generator.py)
ENABLE_REPORT_GENERATOR = True  # Padrão: True (recomendado)

# --- Modo de Execução Padrão ---
# 
# Define o modo padrão de execução do report generator:
#   - "auto": Escolhe automaticamente o modo baseado no contexto
#   - "quick": Relatório rápido (apenas PDF, sem sincronização/limpeza)
#   - "health": Verificação de saúde (análise de discrepâncias)
#   - "full": Relatório completo (todas as análises + sincronização + limpeza)
#   - "sync_only": Apenas sincronização e manutenção (sem relatório)
REPORT_EXECUTION_MODE = "auto"  # Padrão: "auto" (recomendado)

# --- Executar Após Uploads Bem-Sucedidos ---
# 
# Se True: Executa report generator após uploads bem-sucedidos
#          (apenas se pelo menos REPORT_AFTER_UPLOADS_MIN_VIDEOS foram enviados)
REPORT_AFTER_UPLOADS = True  # Padrão: True
REPORT_AFTER_UPLOADS_MIN_VIDEOS = 5  # Mínimo de vídeos para executar

# --- Executar Após Sincronização de Playlists ---
# 
# Se True: Executa report generator após sincronização de playlists
#          (quando ENABLE_AUTO_PLAYLIST_FIX_IN_SANITIZATION = True)
REPORT_AFTER_SYNC = True  # Padrão: True

# --- Executar No Final da Execução Diária ---
# 
# Se True: Executa report generator no final da execução (antes de fechar o script)
#          Modo recomendado: "full" (relatório completo)
REPORT_AT_END = True  # Padrão: True

# --- Executar Quando Quota Está Baixa ---
# 
# Se True: Executa report generator quando quota restante < REPORT_QUOTA_THRESHOLD
#          Modo recomendado: "quick" (apenas análises, sem operações)
REPORT_WHEN_QUOTA_LOW = True  # Padrão: True
REPORT_QUOTA_THRESHOLD = 5000  # Executar se quota < 5000 unidades

# --- Ações de Limpeza Automática (apenas no modo "full") ---
# 
# Define quais ações de limpeza serão executadas quando modo = "full":
REPORT_CLEANUP_ACTIONS = {
    "clean_failed": True,      # Limpar envios falhos (remove pastas e reverte DB)
    "clean_success": False,   # Limpar envios bem-sucedidos (preserva .mp3)
    "move_confirmed": True,   # Mover vídeos confirmados para "Sended"
    "sync_db": True           # Sincronizar banco de dados com YouTube
}

# --- Execução Periódica ---
# 
# Executa report generator a cada N execuções do script principal
# (0 = desabilitado)
REPORT_PERIODIC_INTERVAL = 10  # A cada 10 execuções (0 = desabilitado)

# --- Configurações Avançadas ---
# 
# Forçar atualização do cache do YouTube (consome mais quota)
REPORT_FORCE_REFRESH = False  # Padrão: False

# Exportar dados para CSV
REPORT_EXPORT_CSV = False  # Padrão: False

# Configuração concluída
##################################################################################################################################################################################################################################
##################################################################################################### General Video Settings #####################################################################################################
##################################################################################################################################################################################################################################
# --- Logging Configuration ---
# Log only to file, not to console (console will use Rich for beautiful output)
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s [%(funcName)s:%(lineno)d] - %(message)s',
    handlers=[
        logging.FileHandler("youtube_uploader_v26.log", encoding='utf-8')
        # Removed StreamHandler - console output will be handled by Rich
    ]
)

# --- Custom Exceptions ---
class QuotaExceededError(Exception):
    """Custom exception for YouTube API quota exceeded errors."""
    pass

class InsufficientPermissionsError(Exception):
    """Custom exception for YouTube API insufficient permissions errors."""
    pass

# --- Progress Manager for Beautiful Terminal Output ---
class ProgressManager:
    """
    Gerenciador de barras de progresso para uploads de vídeos usando a biblioteca Rich.
    
    Esta classe fornece duas barras de progresso:
    1. Barra Geral (fixa): Mostra o progresso total de todos os vídeos (ex: 5/20 vídeos)
    2. Barra por Vídeo (dinâmica): Mostra o progresso do upload do vídeo atual (ex: 45%)
    
    A barra geral permanece fixa na tela e é atualizada conforme cada vídeo é processado.
    A barra por vídeo é criada/removida para cada vídeo individual.
    
    Attributes:
        total_videos (int): Número total de vídeos a serem processados
        current_video_index (int): Índice do vídeo atual (1-based)
        progress (Progress): Objeto Rich Progress para gerenciar as barras
        total_task (TaskID): ID da tarefa da barra geral
        current_upload_task (TaskID): ID da tarefa da barra do vídeo atual
        console (Console): Console Rich para output
    """
    
    def __init__(self, total_videos: int = 0):
        """
        Inicializa o gerenciador de progresso.
        
        Args:
            total_videos (int): Número total de vídeos esperados. Se 0, as barras não serão exibidas.
        """
        self.total_videos = total_videos
        self.current_video_index = 0
        self.progress = None
        self.total_task = None
        self.current_upload_task = None
        self.console = console if RICH_AVAILABLE else None
        
    def __enter__(self):
        """
        Context manager entry: Inicializa as barras de progresso.
        
        Returns:
            self: Retorna a instância para uso em 'with' statement
        """
        if RICH_AVAILABLE and self.total_videos > 0:
            # Criar objeto Progress com colunas customizadas
            # transient=False garante que a barra permaneça visível após conclusão
            # redirect_stderr=False evita redirecionar stderr que pode causar problemas
            try:
                self.progress = Progress(
                    SpinnerColumn(),  # Spinner animado
                    TextColumn("[bold blue]{task.description}"),  # Descrição da tarefa
                    BarColumn(bar_width=40),  # Barra de progresso visual
                    TextColumn("[progress.percentage]{task.percentage:>3.0f}%"),  # Porcentagem
                    TimeRemainingColumn(),  # Tempo restante estimado
                    console=self.console,
                    transient=False,  # Mantém a barra visível após conclusão
                    redirect_stderr=False  # Não redireciona stderr
                )
                self.progress.__enter__()
                
                # Criar barra geral fixa (sempre visível)
                self.total_task = self.progress.add_task(
                    f"[cyan]📊 Progresso Geral: 0/{self.total_videos} vídeos",
                    total=self.total_videos
                )
            except Exception as e:
                # Se houver erro ao criar o Progress, desabilitar Rich para esta sessão
                logging.warning(f"Erro ao inicializar Rich Progress: {e}. Desabilitando barras de progresso.")
                self.progress = None
                self.total_task = None
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """
        Context manager exit: Limpa as barras de progresso.
        
        Args:
            exc_type: Tipo de exceção (se houver)
            exc_val: Valor da exceção (se houver)
            exc_tb: Traceback da exceção (se houver)
        """
        if self.progress:
            self.progress.__exit__(exc_type, exc_val, exc_tb)
    
    def start_video_upload(self, video_name: str, video_index: int, total_size: int = 0):
        """
        Inicia a barra de progresso para o upload do vídeo atual.
        
        Atualiza a barra geral e cria uma nova barra para o vídeo específico.
        
        Args:
            video_name (str): Nome do arquivo de vídeo (será truncado se muito longo)
            video_index (int): Índice do vídeo (1-based)
            total_size (int): Tamanho total do arquivo em bytes (não usado atualmente)
        """
        self.current_video_index = video_index
        
        if RICH_AVAILABLE and self.progress:
            # Atualizar barra geral: mostra quantos vídeos já foram processados
            # completed=video_index - 1 porque estamos iniciando o vídeo atual
            if self.total_task is not None:
                self.progress.update(
                    self.total_task, 
                    completed=video_index - 1, 
                    description=f"[cyan]📊 Progresso Geral: {video_index - 1}/{self.total_videos} vídeos"
                )
            
            # Criar/atualizar barra do vídeo atual
            video_display_name = video_name[:50] + "..." if len(video_name) > 50 else video_name
            if self.current_upload_task is None:
                # Primeira vez: criar nova tarefa
                self.current_upload_task = self.progress.add_task(
                    f"[green]📤 Enviando: {video_display_name}",
                    total=100
                )
            else:
                # Reutilizar tarefa existente: resetar para 0%
                self.progress.update(
                    self.current_upload_task, 
                    description=f"[green]📤 Enviando: {video_display_name}",
                    completed=0
                )
    
    def update_upload_progress(self, percentage: int, speed: str = ""):
        """
        Atualiza o progresso do upload do vídeo atual.
        
        Args:
            percentage (int): Porcentagem de conclusão (0-100)
            speed (str): Velocidade de upload (ex: "2.5 MB/s") - opcional
        """
        if RICH_AVAILABLE and self.progress and self.current_upload_task is not None:
            # Montar descrição com velocidade se disponível
            desc = f"[green]📤 Enviando"
            if speed:
                desc += f" - {speed}"
            
            # Atualizar barra do vídeo atual
            self.progress.update(
                self.current_upload_task, 
                completed=percentage, 
                description=desc
            )
    
    def complete_video_upload(self, success: bool = True):
        """
        Marca o upload do vídeo atual como concluído.
        
        Remove a barra do vídeo e atualiza a barra geral.
        
        Args:
            success (bool): Se True, marca como sucesso; caso contrário, marca como falha
        """
        if RICH_AVAILABLE and self.progress:
            if self.current_upload_task is not None:
                # Marcar vídeo como concluído (sucesso ou falha)
                if success:
                    self.progress.update(
                        self.current_upload_task, 
                        completed=100, 
                        description="[bold green]✓ Upload Concluído"
                    )
                else:
                    self.progress.update(
                        self.current_upload_task, 
                        completed=100,
                        description="[bold red]✗ Upload Falhou"
                    )
                
                # Aguardar um momento para o usuário ver o status final
                time.sleep(0.5)
                
                # Remover barra do vídeo (a barra geral permanece)
                self.progress.remove_task(self.current_upload_task)
                self.current_upload_task = None
            
            # Atualizar barra geral: incrementar contador de vídeos processados
            if self.total_task is not None:
                self.progress.update(
                    self.total_task, 
                    completed=self.current_video_index,
                    description=f"[cyan]📊 Progresso Geral: {self.current_video_index}/{self.total_videos} vídeos"
                )
    
    def print_message(self, message: str, style: str = ""):
        """
        Imprime uma mensagem usando o console Rich (se disponível).
        
        Args:
            message (str): Mensagem a ser exibida
            style (str): Estilo Rich para aplicar (ex: "bold green")
        """
        if RICH_AVAILABLE and self.console:
            self.console.print(message, style=style)
        else:
            print(message)

# --- Summary Data Initialization ---
def initialize_summary_data() -> Dict[str, Any]:
    """Initializes the dictionary to store summary statistics for the script run."""
    return {
        "total_videos_processed_attempts": 0,
        "successful_uploads": 0,
        "failed_uploads": 0,
        "quota_exceeded_event": False,
        "estimated_quota_used": 0,  # Rastreamento de quota estimada usada
        "quota_limit": DAILY_QUOTA_LIMIT,  # Limite diário de quota
        "quota_safety_margin": QUOTA_SAFETY_MARGIN,  # Margem de segurança
        "errors_encountered": [],  # List of tuples (context, error_type, message)
        "successful_uploads_details": [],  # List of dicts { "title": str, "video_id": str, "language": str, "type": str, "folder": str, "schedule_time": str}
        "playlists_managed": {"created": 0, "found": 0, "failed": 0, "added_to": 0, "add_failed": 0},
        "thumbnails_set_success": 0,
        "thumbnails_set_failed": 0,
        "subtitles_uploaded_success": 0,
        "subtitles_uploaded_failed": 0,
        "files_moved_success": 0, # To Sended folder
        "files_moved_failed": 0,  # To Sended folder
        "files_moved_to_failed_folder_success": 0, # To Failed folder
        "files_moved_to_failed_folder_failed": 0, # To Failed folder
        "db_updates_success": 0,
        "db_updates_failed": 0,
        "script_start_time": None,
        "script_end_time": None,
        "final_status_message": "Script processing initiated.",
        "x_uploader_status": "Not executed or status unknown.",
        "synchronizer_status": "Not executed or status unknown.", # NOVO: Status do Sincronizador
        "partial_uploads": []  # Lista de uploads parciais (vídeos enviados mas com operações pós-upload pendentes)
    }

# --- Database Helper Functions ---

def connect_db(db_path: Path) -> Optional[sqlite3.Connection]:
    """Connects to the SQLite database."""
    logging.info(f"Attempting to connect to database: {db_path}")
    if not db_path.is_file():
        logging.error(f"Database file not found at: {db_path}")
        return None
    try:
        conn = sqlite3.connect(db_path)
        conn.row_factory = sqlite3.Row # Access columns by name
        logging.info("Database connection successful.")
        return conn
    except sqlite3.Error as e:
        logging.error(f"Database connection failed: {e}", exc_info=True)
        return None


def run_synchronizer(summary_data: Dict[str, Any]):
    """
    Executa o script de sincronização de banco de dados e arquivos.
    Esta função é chamada no início da execução principal para garantir que o
    ambiente esteja limpo e consistente antes de iniciar novos uploads.
    """
    logging.info("="*80)
    logging.info("--- INICIANDO FASE DE SINCRONIZAÇÃO PRÉ-EXECUÇÃO ---")
    print(f"\n{ConsoleColors.HEADER}{ConsoleColors.BOLD}--- INICIANDO FASE DE SINCRONIZAÇÃO PRÉ-EXECUÇÃO ---{ConsoleColors.ENDC}")
    
    synchronizer_script_name = "Sincronizador de Banco e arquivos enviados e locais.py"
    
    try:
        # Constrói o caminho para o script do sincronizador
        current_script_dir = Path(__file__).resolve().parent
        path_to_sync_script = current_script_dir / synchronizer_script_name
        
        if not path_to_sync_script.is_file():
            err_msg = f"Script de sincronização não encontrado em: {path_to_sync_script}"
            logging.error(err_msg)
            print(f"{ConsoleColors.FAIL}{err_msg}{ConsoleColors.ENDC}")
            summary_data["synchronizer_status"] = f"FALHA: {err_msg}"
            summary_data["errors_encountered"].append(("Sincronizador", "File Not Found", err_msg))
            return

        logging.info(f"Executando script de sincronização: {sys.executable} \"{path_to_sync_script}\"")
        print(f"{ConsoleColors.OKBLUE}Executando script de sincronização para limpar envios falhos e pastas de sucesso...{ConsoleColors.ENDC}")

        # Executa o script e captura a saída
        result = subprocess.run(
            [sys.executable, str(path_to_sync_script)],
            capture_output=True, text=True, check=False, encoding='utf-8', errors='ignore'
        )
        
        # Log da saída do script de sincronização
        logging.info("--- Saída do Script de Sincronização (stdout) ---")
        logging.info(result.stdout)
        if result.stderr:
            logging.error("--- Saída de Erro do Script de Sincronização (stderr) ---")
            logging.error(result.stderr)

        if result.returncode == 0:
            status_msg = "Executado com sucesso."
            logging.info(f"Script de sincronização concluído com sucesso (código de saída {result.returncode}).")
            print(f"{ConsoleColors.OKGREEN}Sincronização concluída com sucesso.{ConsoleColors.ENDC}")
            summary_data["synchronizer_status"] = status_msg
        else:
            err_msg = f"Executado com erro (código de saída {result.returncode}). Verifique o log 'reversao_inteligente_consolidado.log' para detalhes."
            logging.error(f"Script de sincronização terminou com erro: {err_msg}")
            print(f"{ConsoleColors.FAIL}AVISO: O script de sincronização terminou com erro. {err_msg}{ConsoleColors.ENDC}")
            summary_data["synchronizer_status"] = f"FALHA: {err_msg}"
            summary_data["errors_encountered"].append(("Sincronizador", "Execution Error", err_msg))

    except FileNotFoundError:
        err_msg = f"Erro de FileNotFoundError: O executável do Python '{sys.executable}' ou o script '{synchronizer_script_name}' não foi encontrado."
        logging.critical(err_msg, exc_info=True)
        print(f"{ConsoleColors.FAIL}{err_msg}{ConsoleColors.ENDC}")
        summary_data["synchronizer_status"] = f"FALHA: {err_msg}"
        summary_data["errors_encountered"].append(("Sincronizador", "Critical Error", err_msg))
    except Exception as e:
        err_msg = f"Uma exceção inesperada ocorreu ao tentar executar o script de sincronização: {e}"
        logging.critical(err_msg, exc_info=True)
        print(f"{ConsoleColors.FAIL}{err_msg}{ConsoleColors.ENDC}")
        summary_data["synchronizer_status"] = f"FALHA: {err_msg}"
        summary_data["errors_encountered"].append(("Sincronizador", "Critical Error", err_msg))
    finally:
        logging.info("--- FIM DA FASE DE SINCRONIZAÇÃO PRÉ-EXECUÇÃO ---")
        print(f"{ConsoleColors.HEADER}{ConsoleColors.BOLD}--- FIM DA FASE DE SINCRONIZAÇÃO PRÉ-EXECUÇÃO ---{ConsoleColors.ENDC}\n")


def initialize_db(conn: sqlite3.Connection, video_types_config: Dict[str, Dict[str, Any]], summary_data: Dict[str, Any]):
    """
    Checks if required columns (dt_envio_youtube, hr_envio_youtube, video_id_youtube) exist
    in the specified tables and creates them if they don't.
    Also creates the 'Psalms_Long' table if needed.
    """
    logging.info("Initializing database: Checking/creating required columns and tables for configured video types.")
    try:
        cursor = conn.cursor()
        processed_tables = set()
        columns_to_ensure = [DB_COLUMN_SENT_DATE, DB_COLUMN_SENT_TIME, "video_id_youtube"]

        # Ensure the dedicated long psalms table exists
        if "Long_Psalms" in video_types_config and video_types_config["Long_Psalms"].get("enabled"):
            long_psalm_table = video_types_config["Long_Psalms"].get("db_table", "Psalms_Long")
            logging.info(f"Checking for dedicated long psalms table: '{long_psalm_table}'")
            create_table_sql = f'''
            CREATE TABLE IF NOT EXISTS {long_psalm_table} (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                psalm_number INTEGER NOT NULL,
                language_code TEXT NOT NULL,
                dt_envio_youtube TEXT,
                hr_envio_youtube TEXT,
                video_id_youtube TEXT,
                UNIQUE(psalm_number, language_code)
            );
            '''
            cursor.execute(create_table_sql)
            conn.commit()
            logging.info(f"Table '{long_psalm_table}' is present and configured.")
            processed_tables.add(long_psalm_table)

        # Check all other configured tables
        for video_type_key, config in video_types_config.items():
            if not config.get("enabled", True):
                logging.debug(f"Skipping DB initialization check for disabled video type: {video_type_key}")
                continue

            table_name = config.get("db_table")
            if not table_name:
                logging.warning(f"Video type '{video_type_key}' has no 'db_table' configured. Skipping DB check.")
                continue
            if table_name in processed_tables:
                logging.debug(f"Table '{table_name}' already checked. Skipping.")
                continue

            logging.info(f"Checking table '{table_name}' for required columns (for video type '{video_type_key}').")
            
            cursor.execute(f"SELECT name FROM sqlite_master WHERE type='table' AND name='{table_name}';")
            if not cursor.fetchone():
                err_msg = f"Database table '{table_name}' configured for video type '{video_type_key}' not found."
                logging.error(err_msg)
                summary_data["errors_encountered"].append((f"DB Init ({video_type_key})", "Table Not Found", err_msg))
                continue

            cursor.execute(f"PRAGMA table_info({table_name});")
            current_columns = [info[1] for info in cursor.fetchall()]

            for col_name in columns_to_ensure:
                if col_name not in current_columns:
                    logging.warning(f"Column '{col_name}' not found in table '{table_name}'. Creating it.")
                    cursor.execute(f"ALTER TABLE {table_name} ADD COLUMN {col_name} TEXT;")
                    conn.commit()
                    logging.info(f"Column '{col_name}' created successfully in '{table_name}'.")
                else:
                    logging.info(f"Column '{col_name}' already exists in '{table_name}'.")
            
            processed_tables.add(table_name)
        
        # Criar tabela de checkpoint para sanitização (permite continuar de onde parou)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS sanitization_checkpoint (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                video_type_key TEXT NOT NULL,
                db_table TEXT NOT NULL,
                phase TEXT NOT NULL,
                last_psalm_num TEXT,
                last_verse_num TEXT,
                last_video_id TEXT,
                last_checked_date TEXT NOT NULL,
                videos_processed INTEGER DEFAULT 0,
                UNIQUE(video_type_key, db_table, phase)
            )
        """)
        conn.commit()
        logging.info("Sanitization checkpoint table initialized.")

    except sqlite3.Error as e:
        err_msg = f"Database initialization failed: {e}"
        logging.error(err_msg, exc_info=True)
        summary_data["errors_encountered"].append(("DB Initialization", "SQLite Error", err_msg))
    except Exception as e:
        err_msg = f"An unexpected error occurred during DB initialization: {e}"
        logging.error(err_msg, exc_info=True)
        summary_data["errors_encountered"].append(("DB Initialization", "Unexpected Error", err_msg))


def get_unsent_quizzes(conn: sqlite3.Connection) -> List[str]:
    """
    Fetches the list of folder names for quizzes that have not been sent yet.
    Assumes the folder name is stored in the DB_COLUMN_FOLDER_NAME column.    
    NOTE: This function is not used in the V9-style video selection logic.
    """
    logging.info(f"Attempting to fetch unsent quizzes using identifier column '{DB_COLUMN_FOLDER_NAME}'.")
    unsent_folders = []
    try:
        cursor = conn.cursor()

        cursor.execute(f"PRAGMA table_info({DB_TABLE_QUIZZES});")
        columns_in_db = [info[1] for info in cursor.fetchall()]
        if DB_COLUMN_FOLDER_NAME not in columns_in_db:
            logging.warning(f"Cannot fetch unsent quizzes: Column '{DB_COLUMN_FOLDER_NAME}' (defined by DB_COLUMN_FOLDER_NAME) does not exist in table '{DB_TABLE_QUIZZES}'. Returning empty list.")
            return []

        query = f"SELECT {DB_COLUMN_FOLDER_NAME} FROM {DB_TABLE_QUIZZES} WHERE {DB_COLUMN_SENT_DATE} IS NULL OR {DB_COLUMN_SENT_DATE} = '';"
        logging.debug(f"Executing SQL for get_unsent_quizzes: {query}")
        cursor.execute(query)
        rows = cursor.fetchall()

        unsent_folders = [row[DB_COLUMN_FOLDER_NAME] for row in rows if row[DB_COLUMN_FOLDER_NAME]] 
        logging.info(f"Found {len(unsent_folders)} unsent quizzes (folder names).")
        logging.debug(f"Unsent folders: {unsent_folders}")

    except sqlite3.Error as e:
        logging.error(f"Error fetching unsent quizzes from DB: {e}", exc_info=True)
    except Exception as e:
        logging.error(f"An unexpected error occurred fetching unsent quizzes: {e}", exc_info=True)

    return unsent_folders

def mark_video_as_sent(conn: sqlite3.Connection, folder_name: str, send_date: str, send_time: str,
                         video_id: str, db_table: str, db_key_column_psalm: str, db_key_column_verse: str,
                         summary_data: Dict[str, Any], lang_code: Optional[str] = None) -> bool:
    """
    Updates the 'dt_envio_youtube', 'hr_envio_youtube', and 'video_id_youtube' columns for a specific video.
    Returns True on success, False on failure.
    """
    logging.info(f"Attempting to mark video from folder '{folder_name}' as sent in table '{db_table}' with Video ID '{video_id}'.")
    context = f"DB Update ({db_table} for {folder_name})"
    try:
        parts = folder_name.split('_')
        if not (len(parts) == 2 and parts[0].isdigit() and parts[1].isdigit()):
            err_msg = f"Folder name '{folder_name}' is not in 'psalm_number_verse_number' format."
            logging.error(err_msg)
            summary_data["errors_encountered"].append((context, "Folder Name Format Error", err_msg))
            summary_data["db_updates_failed"] += 1
            return False

        psalm_num_from_folder = parts[0]
        verse_num_from_folder = parts[1]
        logging.info(f"Parsed folder '{folder_name}' to Psalm: {psalm_num_from_folder}, Verse: {verse_num_from_folder} for DB update.")

        cursor = conn.cursor()
        
        # Check for required columns for safety
        cursor.execute(f"PRAGMA table_info({db_table});")
        columns_in_db = [info[1] for info in cursor.fetchall()]
        required_cols = [db_key_column_psalm, db_key_column_verse, DB_COLUMN_SENT_DATE, DB_COLUMN_SENT_TIME, "video_id_youtube"]
        for col in required_cols:
            if col not in columns_in_db:
                err_msg = f"Required column '{col}' does not exist in table '{db_table}'. Check configuration/initialization."
                logging.error(err_msg)
                summary_data["errors_encountered"].append((context, "Config Error", err_msg))
                summary_data["db_updates_failed"] += 1
                return False
        
        query = f"UPDATE {db_table} SET {DB_COLUMN_SENT_DATE} = ?, {DB_COLUMN_SENT_TIME} = ?, video_id_youtube = ? WHERE {db_key_column_psalm} = ? AND {db_key_column_verse} = ?;"
        logging.debug(f"Executing SQL UPDATE on table '{db_table}': {query}")
        
        cursor.execute(query, (send_date, send_time, video_id, psalm_num_from_folder, verse_num_from_folder))
        conn.commit()

        if cursor.rowcount > 0:
            logging.info(f"Successfully marked video (Psalm: {psalm_num_from_folder}, Verse: {verse_num_from_folder}) as sent with Video ID {video_id}.")
            summary_data["db_updates_success"] += 1
            return True
        else:
            warn_msg = f"No matching row found in '{db_table}' for Psalm {psalm_num_from_folder}, Verse {verse_num_from_folder}. Attempting to create the record."
            logging.warning(warn_msg)
            try:
                # Verificar se a tabela tem coluna language_id e determinar o valor
                has_language_id = 'language_id' in columns_in_db
                language_id_value = None
                if has_language_id and lang_code:
                    # Tentar buscar o language_id da tabela Languages usando o código de idioma
                    try:
                        cursor.execute("SELECT id FROM Languages WHERE code = ? LIMIT 1", (lang_code,))
                        lang_result = cursor.fetchone()
                        if lang_result:
                            language_id_value = lang_result[0]
                            logging.info(f"Found language_id {language_id_value} for language code '{lang_code}'")
                        else:
                            # Fallback: tentar mapeamento direto comum (1=PT-BR, 2=EN-US, 3=ES-ES)
                            lang_map = {"PT-BR": 1, "EN-US": 2, "ES-ES": 3}
                            if lang_code in lang_map:
                                language_id_value = lang_map[lang_code]
                                logging.info(f"Using fallback language_id {language_id_value} for language code '{lang_code}'")
                            else:
                                logging.warning(f"Could not find language_id for language code '{lang_code}'. Will try INSERT without it.")
                    except sqlite3.Error as e:
                        logging.warning(f"Could not query Languages table: {e}. Will try INSERT without language_id.")
                
                if has_language_id and language_id_value is not None:
                    insert_query = f"INSERT INTO {db_table} ({db_key_column_psalm}, {db_key_column_verse}, {DB_COLUMN_SENT_DATE}, {DB_COLUMN_SENT_TIME}, video_id_youtube, language_id) VALUES (?, ?, ?, ?, ?, ?)"
                    logging.info(f"Executing INSERT for new record with language_id: {insert_query}")
                    cursor.execute(insert_query, (psalm_num_from_folder, verse_num_from_folder, send_date, send_time, video_id, language_id_value))
                else:
                    insert_query = f"INSERT INTO {db_table} ({db_key_column_psalm}, {db_key_column_verse}, {DB_COLUMN_SENT_DATE}, {DB_COLUMN_SENT_TIME}, video_id_youtube) VALUES (?, ?, ?, ?, ?)"
                    logging.info(f"Executing INSERT for new record: {insert_query}")
                    cursor.execute(insert_query, (psalm_num_from_folder, verse_num_from_folder, send_date, send_time, video_id))
                conn.commit()
                if cursor.rowcount > 0:
                    logging.info(f"Successfully CREATED and marked as sent the record for Psalm: {psalm_num_from_folder}, Verse: {verse_num_from_folder} with Video ID {video_id}.")
                    summary_data["db_updates_success"] += 1
                    return True
                else:
                    err_msg = f"INSERT command executed for folder '{folder_name}' but no rows were affected."
                    logging.error(err_msg)
                    summary_data["errors_encountered"].append((context, "DB Insert Failed", err_msg))
                    summary_data["db_updates_failed"] += 1
                    return False
            except sqlite3.Error as e:
                err_msg = f"SQLite error during INSERT for folder '{folder_name}': {e}"
                logging.error(err_msg, exc_info=True)
                summary_data["errors_encountered"].append((context, "SQLite Error on Insert", err_msg))
                summary_data["db_updates_failed"] += 1
                conn.rollback()
                return False
    except sqlite3.Error as e:
        err_msg = f"SQLite error marking video from folder '{folder_name}' as sent: {e}"
        logging.error(err_msg, exc_info=True)
        summary_data["errors_encountered"].append((context, "SQLite Error", err_msg))
        summary_data["db_updates_failed"] +=1
        conn.rollback()
        return False
    except Exception as e:
        err_msg = f"Unexpected error marking video from folder '{folder_name}' as sent: {e}"
        logging.error(err_msg, exc_info=True)
        summary_data["errors_encountered"].append((context, "Unexpected Error", err_msg))
        summary_data["db_updates_failed"] +=1
        return False

# --- YouTube API Error Helper ---
def _is_youtube_quota_exceeded_error(e: HttpError) -> Tuple[bool, str]:
    """
    Checks if an HttpError from YouTube API indicates a quota exceeded error.
    Returns a tuple: (is_quota_error: bool, detailed_message: str).
    """
    if not isinstance(e, HttpError):
        return False, ""

    error_message_decoded = ""
    try:
        error_message_decoded = e.content.decode('utf-8', errors='ignore')
    except Exception:
        pass 

    if e.resp.status == 403:
        try:
            error_content_json = json.loads(e.content.decode('utf-8')) 
            if isinstance(error_content_json, dict) and 'error' in error_content_json: # Check new structure
                error_obj = error_content_json['error']
                if isinstance(error_obj, dict) and 'errors' in error_obj:
                    for error_detail in error_obj['errors']:
                        if error_detail.get('reason') == 'quotaExceeded':
                            return True, f"Quota Exceeded (403 - reason: quotaExceeded from error.errors): {error_detail.get('message', '')}"
                # Check top-level message for quota string if specific reason not found
                if "quota" in error_obj.get("message", "").lower() or "exceeded" in error_obj.get("message", "").lower():
                     return True, f"Quota Exceeded (403 - message check in error.message): {error_obj.get('message', '')}"

            # Fallback to old structure or general string check
            if isinstance(error_content_json, dict) and 'errors' in error_content_json: # Original check
                for error_detail in error_content_json['errors']: # This is usually a list
                    if error_detail.get('reason') == 'quotaExceeded':
                        return True, f"Quota Exceeded (403 - reason: quotaExceeded): {error_detail.get('message', '')}"
            
            if "you have exceeded your quota" in error_message_decoded.lower() or \
               "quotaexceeded" in error_message_decoded.lower() or \
               "quota" in error_message_decoded.lower() and "exceeded" in error_message_decoded.lower(): # Broader check
                return True, "Quota Exceeded (403 - general message check)"
        except (json.JSONDecodeError, UnicodeDecodeError, AttributeError, KeyError):
            if "you have exceeded your quota" in error_message_decoded.lower() or \
               "quotaexceeded" in error_message_decoded.lower() or \
               "quota" in error_message_decoded.lower() and "exceeded" in error_message_decoded.lower():
                return True, "Quota Exceeded (403 - message check, JSON parse/structure error)"

    if e.resp.status == 400 and ('uploadLimitExceeded' in error_message_decoded or 'dailyLimitExceeded' in error_message_decoded) :
        return True, "Upload Limit Exceeded (400 - uploadLimitExceeded/dailyLimitExceeded)"
    return False, ""

def _is_insufficient_permissions_error(e: HttpError) -> Tuple[bool, str]:
    """
    Checks if an HttpError from YouTube API indicates insufficient authentication scopes.
    Returns a tuple: (is_insufficient_permissions: bool, detailed_message: str).
    """
    if not isinstance(e, HttpError):
        return False, ""

    error_message_decoded = ""
    try:
        error_message_decoded = e.content.decode('utf-8', errors='ignore')
    except Exception:
        pass 

    if e.resp.status == 403:
        try:
            error_content_json = json.loads(e.content.decode('utf-8')) 
            if isinstance(error_content_json, dict) and 'error' in error_content_json:
                error_obj = error_content_json['error']
                if isinstance(error_obj, dict) and 'errors' in error_obj:
                    for error_detail in error_obj['errors']:
                        if error_detail.get('reason') == 'insufficientPermissions':
                            return True, f"Insufficient Permissions (403 - reason: insufficientPermissions): {error_detail.get('message', '')}"
                # Check top-level message for insufficient permissions
                if "insufficient" in error_obj.get("message", "").lower() and "permission" in error_obj.get("message", "").lower():
                    return True, f"Insufficient Permissions (403 - message check): {error_obj.get('message', '')}"

            # Fallback to old structure or general string check
            if isinstance(error_content_json, dict) and 'errors' in error_content_json:
                for error_detail in error_content_json['errors']:
                    if error_detail.get('reason') == 'insufficientPermissions':
                        return True, f"Insufficient Permissions (403 - reason: insufficientPermissions): {error_detail.get('message', '')}"
            
            if "insufficient authentication scopes" in error_message_decoded.lower() or \
               "insufficientpermissions" in error_message_decoded.lower() or \
               ("insufficient" in error_message_decoded.lower() and "permission" in error_message_decoded.lower()):
                return True, "Insufficient Permissions (403 - general message check)"
        except (json.JSONDecodeError, UnicodeDecodeError, AttributeError, KeyError):
            if "insufficient authentication scopes" in error_message_decoded.lower() or \
               "insufficientpermissions" in error_message_decoded.lower() or \
               ("insufficient" in error_message_decoded.lower() and "permission" in error_message_decoded.lower()):
                return True, "Insufficient Permissions (403 - message check, JSON parse/structure error)"

    return False, ""

# --- YouTube API Helper Functions ---

def _has_required_scopes(credentials: google.oauth2.credentials.Credentials) -> bool:
    """
    Verifica se as credenciais têm todos os escopos necessários.
    Retorna True se todos os SCOPES estão presentes, False caso contrário.
    """
    if not credentials or not hasattr(credentials, 'scopes'):
        return False
    
    token_scopes = set(credentials.scopes if credentials.scopes else [])
    required_scopes = set(SCOPES)
    
    # Verifica se todos os escopos necessários estão presentes
    missing_scopes = required_scopes - token_scopes
    
    if missing_scopes:
        logging.warning(f"Token está faltando os seguintes escopos: {missing_scopes}")
        logging.warning(f"Escopos atuais do token: {token_scopes}")
        logging.warning(f"Escopos necessários: {required_scopes}")
        return False
    
    return True

def get_authenticated_service(summary_data: Dict[str, Any]) -> Optional[build]:
    """Authenticates the user and returns an authorized YouTube service object."""
    credentials: Optional[google.oauth2.credentials.Credentials] = None
    token_path = Path(TOKEN_PICKLE_FILE)
    secrets_path = Path(CLIENT_SECRETS_FILE)
    context = "Authentication"

    logging.info("Attempting to authenticate with YouTube API.")

    if not secrets_path.is_file():
        err_msg = f"OAuth client secrets file not found at: {CLIENT_SECRETS_FILE}. Download it from Google Cloud Console > APIs & Services > Credentials"
        logging.critical(err_msg)
        print(f"{ConsoleColors.FAIL}{ConsoleColors.BOLD}{err_msg}{ConsoleColors.ENDC}")
        summary_data["errors_encountered"].append((context, "File Not Found", err_msg))
        return None

    try:
        if token_path.exists():
            logging.info(f"Loading credentials from file: {token_path}")
            credentials = google.oauth2.credentials.Credentials.from_authorized_user_file(str(token_path), SCOPES)
            
            # Verificar se o token tem todos os escopos necessários
            if credentials and credentials.valid and not _has_required_scopes(credentials):
                warn_msg = "Token existe mas não possui todos os escopos necessários. Forçando re-autenticação."
                logging.warning(warn_msg)
                print(f"{ConsoleColors.WARNING}{warn_msg}{ConsoleColors.ENDC}")
                summary_data["errors_encountered"].append((context, "Insufficient Scopes", warn_msg))
                try:
                    token_path.unlink(missing_ok=True)
                    logging.info(f"Removed token file with insufficient scopes: {token_path}")
                except OSError as unlink_err:
                    logging.error(f"Error removing token file {token_path}: {unlink_err}")
                credentials = None  # Force re-auth

        if not credentials or not credentials.valid:
            if credentials and credentials.expired and credentials.refresh_token:
                logging.info("Credentials expired, attempting to refresh...")
                try:
                    credentials.refresh(Request())
                    logging.info("Credentials refreshed successfully.")
                    # Verificar escopos após refresh
                    if not _has_required_scopes(credentials):
                        warn_msg = "Token refresh bem-sucedido, mas escopos ainda insuficientes. Forçando re-autenticação."
                        logging.warning(warn_msg)
                        summary_data["errors_encountered"].append((context, "Insufficient Scopes After Refresh", warn_msg))
                        try:
                            token_path.unlink(missing_ok=True)
                            logging.info(f"Removed token file with insufficient scopes: {token_path}")
                        except OSError as unlink_err:
                            logging.error(f"Error removing token file {token_path}: {unlink_err}")
                        credentials = None  # Force re-auth
                except Exception as e:
                    warn_msg = f"Could not refresh token: {e}. Need re-authentication."
                    logging.warning(warn_msg)
                    summary_data["errors_encountered"].append((context, "Token Refresh Failed", warn_msg))
                    try:
                        token_path.unlink(missing_ok=True) 
                        logging.info(f"Removed invalid token file: {token_path}")
                    except OSError as unlink_err:
                        logging.error(f"Error removing token file {token_path}: {unlink_err}")
                    credentials = None # Force re-auth
            
            if not credentials: # Either refresh failed or no token existed
                 logging.info("No valid credentials found or refresh failed, starting authentication flow...")
                 print(f"{ConsoleColors.WARNING}Iniciando fluxo de autenticação com os seguintes escopos:{ConsoleColors.ENDC}")
                 for scope in SCOPES:
                     print(f"{ConsoleColors.WARNING}  - {scope}{ConsoleColors.ENDC}")
                 flow = google_auth_oauthlib.flow.InstalledAppFlow.from_client_secrets_file(
                     str(secrets_path), SCOPES)
                 # Ensure console is interactive or handle headless if needed
                 print(f"{ConsoleColors.WARNING}Attempting to open a browser for authentication. If running headless, this might fail.{ConsoleColors.ENDC}")
                 print(f"{ConsoleColors.WARNING}Please follow the authentication steps in your browser.{ConsoleColors.ENDC}")
                 credentials = flow.run_local_server(port=0)
                 
                 # Verificar escopos após autenticação
                 if credentials and not _has_required_scopes(credentials):
                     err_msg = "Autenticação concluída, mas escopos obtidos são insuficientes. Isso não deveria acontecer."
                     logging.error(err_msg)
                     summary_data["errors_encountered"].append((context, "Insufficient Scopes After Auth", err_msg))

            if credentials:
                logging.info(f"Saving new credentials to: {token_path}")
                with token_path.open('w') as token_file:
                    token_file.write(credentials.to_json())
            else:
                err_msg = "Failed to obtain credentials after authentication flow."
                logging.error(err_msg)
                summary_data["errors_encountered"].append((context, "Auth Failed", err_msg))
                return None

        logging.info("Building YouTube service...")
        youtube = build(API_SERVICE_NAME, API_VERSION, credentials=credentials)
        logging.info("YouTube service built successfully.")
        return youtube

    except FileNotFoundError: # Should be caught by secrets_path.is_file() earlier
        err_msg = f"Client secrets file not found at {CLIENT_SECRETS_FILE}"
        logging.critical(err_msg)
        summary_data["errors_encountered"].append((context, "File Not Found", err_msg))
        return None
    except Exception as e:
        err_msg = f"An unexpected error occurred during authentication: {e}"
        logging.critical(err_msg, exc_info=True)
        summary_data["errors_encountered"].append((context, "Unexpected Auth Error", err_msg))
        if token_path.exists():
             try:
                 token_path.unlink(missing_ok=True)
                 logging.info(f"Removed potentially corrupt token file: {token_path}")
             except OSError as unlink_err:
                 logging.error(f"Error removing token file {token_path} after error: {unlink_err}")
        return None

def get_or_create_playlist(youtube: build, playlist_name: str, summary_data: Dict[str, Any]) -> Optional[str]:
    """
    Finds a playlist by name or creates it if not found. Updates summary_data.
    """
    logging.info(f"Attempting to find or create playlist: '{playlist_name}'")
    context = f"Playlist Management ({playlist_name})"
    try:
        # Verificação informativa de quota (não bloqueia)
        check_quota_before_operation('playlist_list', summary_data)
        
        logging.debug(f"Calling playlists.list (mine=True) to find '{playlist_name}'")
        request = youtube.playlists().list(
            part="snippet",
            mine=True,
            maxResults=50 # Max allowed by API per page
        )
        found_id = None
        while request:
            response = request.execute()
            # Registrar quota usada para listar (custo baixo)
            record_quota_usage('playlist_list', summary_data)
            logging.debug(f"Playlists page received: {len(response.get('items', []))} items.")
            for item in response.get("items", []):
                if item["snippet"]["title"] == playlist_name:
                    found_id = item["id"]
                    logging.info(f"FOUND existing playlist '{playlist_name}' with ID: {found_id}")
                    summary_data["playlists_managed"]["found"] += 1
                    return found_id
            request = youtube.playlists().list_next(request, response)
            if request:
                logging.debug("Fetching next page of playlists...")
                # Registrar quota para cada página adicional
                record_quota_usage('playlist_list', summary_data)

        if found_id is None:
            logging.info(f"Playlist '{playlist_name}' not found. Attempting to create...")
            
            # Verificação informativa de quota (não bloqueia - deixa a API decidir)
            check_quota_before_operation('playlist_create', summary_data)
            
            playlist_body = {
                "snippet": {"title": playlist_name, "description": f"Collection of {playlist_name} videos."},
                "status": {"privacyStatus": "public"}
            }
            logging.debug(f"Calling playlists.insert for '{playlist_name}'")
            insert_request = youtube.playlists().insert(
                part="snippet,status",
                body=playlist_body
            )
            playlist_response = insert_request.execute()
            new_playlist_id = playlist_response["id"]
            logging.info(f"Successfully CREATED playlist '{playlist_name}' with ID: {new_playlist_id}")
            summary_data["playlists_managed"]["created"] += 1
            # Registrar uso de quota após criação bem-sucedida
            record_quota_usage('playlist_create', summary_data)
            return new_playlist_id
        
        return found_id # Should be None if not found and creation failed, or the ID if found

    except HttpError as e:
        is_quota, quota_detail_msg = _is_youtube_quota_exceeded_error(e)
        if is_quota:
            err_msg = f"API call failed for playlist '{playlist_name}': {quota_detail_msg}. Full error: {e.content.decode('utf-8', errors='ignore')}"
            logging.error(err_msg)
            # summary_data["errors_encountered"].append((context, "QuotaExceededError", quota_detail_msg)) # Main will catch
            summary_data["playlists_managed"]["failed"] += 1
            raise QuotaExceededError(f"YouTube API Error during playlist operations for '{playlist_name}': {quota_detail_msg}")
        else:
            err_msg = f"HTTP error during find/create playlist '{playlist_name}': {e.content.decode('utf-8', errors='ignore')}"
            logging.error(err_msg, exc_info=True)
            summary_data["errors_encountered"].append((context, "HttpError", err_msg))
            summary_data["playlists_managed"]["failed"] += 1
            return None
    except QuotaExceededError:
        raise # Re-raise to be caught by main loop
    except Exception as e:
        err_msg = f"Unexpected error during find/create playlist '{playlist_name}': {e}"
        logging.error(err_msg, exc_info=True)
        summary_data["errors_encountered"].append((context, "Unexpected Error", err_msg))
        summary_data["playlists_managed"]["failed"] += 1
        return None

def get_latest_scheduled_upload_time(youtube: build, summary_data: Dict[str, Any]) -> Optional[datetime]:
    """
    Fetches the latest 'publishAt' time of videos scheduled for future publication.
    """
    logging.info("Attempting to find the latest scheduled upload time from YouTube...")
    context = "Get Latest Scheduled Time"
    try:
        channel_request = youtube.channels().list(
            part="contentDetails",
            mine=True
        )
        channel_response = channel_request.execute()

        if not channel_response.get("items"):
            warn_msg = "Could not retrieve channel information to find uploads playlist."
            logging.warning(warn_msg)
            summary_data["errors_encountered"].append((context, "API Warning", warn_msg))
            return None

        uploads_playlist_id = channel_response["items"][0]["contentDetails"]["relatedPlaylists"]["uploads"]
        logging.debug(f"Found 'uploads' playlist ID: {uploads_playlist_id}")

        video_ids_to_check = []
        next_page_token = None
        max_videos_to_scan = 100 # Reduced scan for efficiency, increase if necessary
        fetched_videos_count = 0

        logging.info(f"Scanning up to {max_videos_to_scan} most recent videos in 'uploads' playlist for scheduling info...")
        while fetched_videos_count < max_videos_to_scan:
            playlist_items_request = youtube.playlistItems().list(
                part="contentDetails", 
                playlistId=uploads_playlist_id,
                maxResults=min(50, max_videos_to_scan - fetched_videos_count),
                pageToken=next_page_token
            )
            playlist_items_response = playlist_items_request.execute()

            for item in playlist_items_response.get("items", []):
                video_ids_to_check.append(item["contentDetails"]["videoId"])
                fetched_videos_count += 1

            next_page_token = playlist_items_response.get("nextPageToken")
            if not next_page_token or fetched_videos_count >= max_videos_to_scan:
                break

        if not video_ids_to_check:
            logging.info("No videos found in the 'uploads' playlist to check for scheduling.")
            return None

        logging.debug(f"Collected {len(video_ids_to_check)} video IDs to check status.")

        latest_publish_at_utc = None
        batch_size = 50 

        for i in range(0, len(video_ids_to_check), batch_size):
            batch_ids = video_ids_to_check[i:i + batch_size]
            videos_request = youtube.videos().list(
                part="status,id", 
                id=",".join(batch_ids)
            )
            videos_response = videos_request.execute()

            for video in videos_response.get("items", []):
                video_status = video.get("status", {})
                publish_at_str = video_status.get("publishAt")
                privacy_status = video_status.get("privacyStatus")

                if privacy_status == 'private' and publish_at_str:
                    try:
                        publish_at_dt = datetime.fromisoformat(publish_at_str).astimezone(timezone.utc)
                        if publish_at_dt > datetime.now(timezone.utc): 
                            logging.debug(f"Found future-scheduled video {video['id']} at {publish_at_dt.isoformat()}")
                            if latest_publish_at_utc is None or publish_at_dt > latest_publish_at_utc:
                                latest_publish_at_utc = publish_at_dt
                    except ValueError as ve:
                        logging.warning(f"Could not parse publishAt date '{publish_at_str}' for video {video.get('id', 'UNKNOWN')}: {ve}")

        if latest_publish_at_utc:
            logging.info(f"Latest future-scheduled upload time found: {latest_publish_at_utc.isoformat()}")
        else:
            logging.info("No future-scheduled videos found among the scanned recent uploads.")
        return latest_publish_at_utc
    except HttpError as e:
        is_quota, quota_detail_msg = _is_youtube_quota_exceeded_error(e)
        if is_quota:
            err_msg = f"API call failed while fetching latest scheduled time: {quota_detail_msg}. Full error: {e.content.decode('utf-8', errors='ignore')}"
            logging.error(err_msg)
            # summary_data["errors_encountered"].append((context, "QuotaExceededError", quota_detail_msg)) # Main will catch
            raise QuotaExceededError(f"YouTube API Error fetching scheduled time: {quota_detail_msg}")
        else:
            err_msg = f"YouTube API HttpError while fetching latest scheduled time: {e.resp.status} - {e.content.decode('utf-8', errors='ignore')}"
            logging.error(err_msg, exc_info=False)
            summary_data["errors_encountered"].append((context, "HttpError", err_msg))
            return None
    except QuotaExceededError:
        raise # Re-raise to be caught by main loop
    except Exception as e:
        err_msg = f"Unexpected error fetching latest scheduled time: {e}"
        logging.error(err_msg, exc_info=True)
        summary_data["errors_encountered"].append((context, "Unexpected Error", err_msg))
        return None

def estimate_total_videos_to_upload(video_types_config: Dict[str, Any], summary_data: Dict[str, Any]) -> int:
    """
    Estimates total number of videos that can be uploaded based on:
    - Eligible folders available
    - Quota remaining
    - Historical average (from logs analysis)
    """
    total_eligible = 0
    
    # Count eligible folders across all video types and languages
    for video_type_key, video_type_config in video_types_config.items():
        if not video_type_config.get("enabled", True):
            continue
        
        for lang_code, lang_config in video_type_config.get("languages", {}).items():
            original_source_dir = lang_config.get("source_path")
            sended_dir = lang_config.get("sended_path")
            
            if original_source_dir and sended_dir:
                # NOVA FUNCIONALIDADE: Busca com fallback
                source_dir, _ = find_source_path_with_fallback(
                    original_source_dir,
                    video_type_key,
                    lang_code
                )
                
                if source_dir:
                    try:
                        eligible = find_eligible_folders(source_dir, sended_dir.name if isinstance(sended_dir, Path) else sended_dir)
                        total_eligible += len(eligible)
                    except Exception as e:
                        logging.debug(f"Error counting eligible folders for {video_type_key}/{lang_code}: {e}")
    
    # Estimate based on quota (conservative estimate)
    quota_remaining = summary_data.get("quota_limit", DAILY_QUOTA_LIMIT) - summary_data.get("estimated_quota_used", 0)
    quota_based_estimate = max(0, int(quota_remaining / QUOTA_COSTS['video_upload']))
    
    # Historical average: Based on log analysis, average is ~6-8 videos per run
    # But we'll use the minimum of eligible and quota-based
    estimated = min(total_eligible, quota_based_estimate, 20)  # Cap at 20 for safety
    
    # If we have eligible videos but quota is low, use eligible count (will stop when quota hits)
    if total_eligible > 0 and quota_based_estimate < total_eligible:
        estimated = total_eligible  # Will process until quota runs out
    
    return max(1, estimated)  # At least 1

def check_category_has_videos(video_type_key: str, lang_code: str, video_type_config: Dict[str, Any]) -> bool:
    """
    V26.4: Verifica rapidamente se uma categoria/idioma tem vídeos disponíveis.
    Usa cache para evitar múltiplas varreduras do sistema de arquivos.
    
    🤖 INSTRUÇÕES PARA IAs:
    Esta função é CRÍTICA para a eficiência do script (+368% de melhoria).
    
    O que faz:
    - Verifica cache primeiro (5 minutos de validade)
    - Se não tem cache, faz verificação rápida no disco
    - Para na primeira pasta com vídeo encontrada
    - Cacheia o resultado para próximas verificações
    
    ⚠️ NÃO MODIFIQUE esta função sem entender completamente o impacto!
    Se esta função retornar False incorretamente, categorias válidas serão puladas.
    Se retornar True incorretamente, tentativas desnecessárias serão feitas (mas não quebra).
    
    Impacto se desabilitada/removida:
    - Taxa de sucesso cai de 80% para 17% (-80%)
    - Tentativas vazias sobem de 17% para 83% (+400%)
    - Tempo de execução aumenta em ~40%
    
    Args:
        video_type_key: Tipo de vídeo (ex: "Quizzes", "Shorts_Salmos")
        lang_code: Código do idioma (ex: "PT-BR", "EN-US")
        video_type_config: Configuração do tipo de vídeo
    
    Returns:
        True se há vídeos disponíveis, False caso contrário
    """
    global _AVAILABLE_CATEGORIES_CACHE, _AVAILABLE_CATEGORIES_CACHE_TIME
    
    # Se cache desabilitado, sempre verificar
    if not ENABLE_VIDEO_COUNT_CACHE:
        lang_config = video_type_config.get("languages", {}).get(lang_code)
        if not lang_config:
            return False
        
        # NOVA FUNCIONALIDADE: Busca com fallback
        original_source_dir = lang_config.get("source_path")
        if not original_source_dir:
            return False
        
        source_dir, _ = find_source_path_with_fallback(
            original_source_dir,
            video_type_key,
            lang_code
        )
        
        if not source_dir or not source_dir.is_dir():
            return False
        
        sended_dir = lang_config.get("sended_path")
        if not sended_dir:
            return False
        
        eligible = find_eligible_folders(source_dir, sended_dir.name)
        return len(eligible) > 0
    
    # Verificar validade do cache
    cache_key = f"{video_type_key}_{lang_code}"
    now = datetime.now()
    
    if _AVAILABLE_CATEGORIES_CACHE_TIME is None or (now - _AVAILABLE_CATEGORIES_CACHE_TIME).total_seconds() > _CACHE_TTL_SECONDS:
        # Cache expirado, limpar
        _AVAILABLE_CATEGORIES_CACHE.clear()
        _AVAILABLE_CATEGORIES_CACHE_TIME = now
        if ENABLE_OPTIMIZED_LOGS:
            logging.debug("Video availability cache expired, rebuilding...")
    
    # Verificar cache
    if cache_key in _AVAILABLE_CATEGORIES_CACHE:
        return _AVAILABLE_CATEGORIES_CACHE[cache_key]
    
    # Cache miss, verificar disponibilidade
    lang_config = video_type_config.get("languages", {}).get(lang_code)
    if not lang_config:
        _AVAILABLE_CATEGORIES_CACHE[cache_key] = False
        return False
    
    # NOVA FUNCIONALIDADE: Busca com fallback em múltiplas unidades e Google Drive
    original_source_dir = lang_config.get("source_path")
    if not original_source_dir:
        _AVAILABLE_CATEGORIES_CACHE[cache_key] = False
        return False
    
    # Tentar encontrar diretório com fallback
    source_dir, found_location = find_source_path_with_fallback(
        original_source_dir,
        video_type_key,
        lang_code
    )
    
    if not source_dir or not source_dir.is_dir():
        logging.warning(f"Diretório não encontrado após fallback para {cache_key}")
        _AVAILABLE_CATEGORIES_CACHE[cache_key] = False
        return False
    
    # Log informativo sobre qual localização foi usada
    if found_location != "original":
        logging.info(f"Usando diretório de {found_location} para {cache_key}")
    
    sended_dir = lang_config.get("sended_path")
    if not sended_dir:
        _AVAILABLE_CATEGORIES_CACHE[cache_key] = False
        return False
    
    # Verificação rápida: contar pastas elegíveis (limite de 5 para performance)
    eligible_count = 0
    try:
        for item in source_dir.iterdir():
            if item.is_dir() and item.name.lower() != sended_dir.name.lower() and item.name.lower() != FAILED_FOLDER_NAME.lower():
                parts = item.name.split('_')
                if len(parts) == 2 and parts[0].isdigit() and parts[1].isdigit():
                    # Verificação rápida: pelo menos um arquivo de vídeo
                    for ext in ALLOWED_VIDEO_EXTENSIONS:
                        if any(item.glob(f'*{ext}')):
                            eligible_count += 1
                            break
                    if eligible_count >= 1:  # Encontrou pelo menos 1, suficiente
                        break
    except Exception as e:
        logging.warning(f"Error checking category availability for {cache_key}: {e}")
        _AVAILABLE_CATEGORIES_CACHE[cache_key] = False
        return False
    
    has_videos = eligible_count > 0
    _AVAILABLE_CATEGORIES_CACHE[cache_key] = has_videos
    
    if ENABLE_OPTIMIZED_LOGS and not has_videos:
        logging.debug(f"Category {cache_key}: No videos available (cached)")
    
    return has_videos

# ═══════════════════════════════════════════════════════════════════════════
# FUNÇÕES DE BUSCA MULTI-UNIDADE E GOOGLE DRIVE
# ═══════════════════════════════════════════════════════════════════════════

def find_path_in_alternative_drives(original_path: Path) -> Optional[Path]:
    """
    Busca o diretório em unidades alternativas (E:, F:, etc.).
    
    Esta função tenta encontrar o mesmo caminho em outras unidades quando
    o diretório principal não está disponível.
    
    Args:
        original_path: Caminho original (ex: D:\\Medias Blessed Quiz\\Shorts\\PT-BR)
    
    Returns:
        Path válido se encontrado em unidade alternativa, None caso contrário
    
    Logs:
        - INFO: Quando encontra em unidade alternativa
        - WARNING: Quando não encontra em nenhuma unidade
    """
    if not ENABLE_MULTI_DRIVE_SEARCH:
        logging.debug("Busca em múltiplas unidades desabilitada. Usando apenas diretório principal.")
        return None
    
    original_str = str(original_path)
    original_drive = original_str[:2] if len(original_str) >= 2 and original_str[1] == ':' else None
    
    if not original_drive:
        logging.debug(f"Caminho não possui unidade identificável: {original_path}")
        return None
    
    # Usar ConsoleColors se disponível, senão usar códigos ANSI diretamente
    try:
        cyan = ConsoleColors.OKCYAN
        blue = ConsoleColors.OKBLUE
        green = ConsoleColors.OKGREEN
        warning = ConsoleColors.WARNING
        endc = ConsoleColors.ENDC
    except (NameError, AttributeError):
        cyan = '\033[96m'
        blue = '\033[94m'
        green = '\033[92m'
        warning = '\033[93m'
        endc = '\033[0m'
    
    print(f"{cyan}🔍 Buscando diretório em unidades alternativas...{endc}")
    logging.info(f"Buscando '{original_path}' em unidades alternativas (original: {original_drive})")
    
    for alt_drive in ALTERNATIVE_DRIVES:
        if alt_drive.upper() == original_drive.upper():
            continue  # Pular se for a mesma unidade
        
        # Substituir unidade no caminho
        alt_path_str = original_str.replace(original_drive, alt_drive, 1)
        alt_path = Path(alt_path_str)
        
        logging.info(f"  Tentando unidade {alt_drive}: {alt_path}")
        print(f"{blue}  → Tentando {alt_drive}: {alt_path}{endc}")
        
        try:
            if alt_path.exists() and alt_path.is_dir():
                logging.info(f"✅ Diretório encontrado em {alt_drive}: {alt_path}")
                print(f"{green}  ✅ Encontrado em {alt_drive}!: {alt_path}{endc}")
                return alt_path
            else:
                logging.debug(f"  Diretório não encontrado em {alt_drive}: {alt_path}")
        except Exception as e:
            logging.warning(f"  Erro ao verificar {alt_drive}: {e}")
            continue
    
    logging.warning(f"Diretório não encontrado em nenhuma unidade alternativa: {original_path}")
    print(f"{warning}  ⚠ Diretório não encontrado em unidades alternativas{endc}")
    return None

def extract_folder_id_from_google_drive_link(shared_link: str) -> Optional[str]:
    """
    Extrai o ID da pasta do link compartilhado do Google Drive.
    
    Suporta formatos:
    - https://drive.google.com/drive/folders/1ABC123...
    - https://drive.google.com/open?id=1ABC123...
    
    Args:
        shared_link: Link compartilhado do Google Drive
    
    Returns:
        ID da pasta ou None se não conseguir extrair
    """
    if not shared_link:
        return None
    
    # Formato: https://drive.google.com/drive/folders/1ABC123...
    match = re.search(r'/folders/([a-zA-Z0-9_-]+)', shared_link)
    if match:
        return match.group(1)
    
    # Formato: https://drive.google.com/open?id=1ABC123...
    match = re.search(r'[?&]id=([a-zA-Z0-9_-]+)', shared_link)
    if match:
        return match.group(1)
    
    logging.warning(f"Não foi possível extrair ID do link do Google Drive: {shared_link}")
    return None

def access_google_drive_folder(shared_link: str, folder_name: str = "") -> Optional[Path]:
    """
    Acessa uma pasta do Google Drive via link compartilhado.
    
    NOTA: Esta função requer que o Google Drive esteja sincronizado localmente
    ou que você tenha configurado o Google Drive File Stream/Backup and Sync.
    
    Para usar esta funcionalidade:
    1. Configure o Google Drive File Stream ou Backup and Sync
    2. O caminho local geralmente é: C:\\Users\\[USER]\\Google Drive\\...
    3. Configure o link compartilhado em GOOGLE_DRIVE_SHARED_LINKS
    
    Args:
        shared_link: Link compartilhado do Google Drive
        folder_name: Nome da pasta para busca local (opcional)
    
    Returns:
        Path local se encontrado, None caso contrário
    
    Logs:
        - INFO: Quando encontra a pasta
        - WARNING: Quando não encontra ou há erro
    """
    if not ENABLE_GOOGLE_DRIVE_SEARCH:
        logging.debug("Busca no Google Drive desabilitada.")
        return None
    
    if not REQUESTS_AVAILABLE:
        logging.warning("Biblioteca 'requests' não disponível. Google Drive desabilitado.")
        return None
    
    if not shared_link:
        logging.debug("Link do Google Drive não fornecido.")
        return None
    
    print(f"{ConsoleColors.OKCYAN}☁️ Tentando acessar Google Drive...{ConsoleColors.ENDC}")
    logging.info(f"Tentando acessar Google Drive via link: {shared_link}")
    
    folder_id = extract_folder_id_from_google_drive_link(shared_link)
    if not folder_id:
        logging.warning(f"Não foi possível extrair ID do link do Google Drive: {shared_link}")
        # Usar ConsoleColors se disponível
        try:
            warning = ConsoleColors.WARNING
            endc = ConsoleColors.ENDC
        except (NameError, AttributeError):
            warning = '\033[93m'
            endc = '\033[0m'
        print(f"{warning}  ⚠ Link do Google Drive inválido{endc}")
        return None
    
    logging.info(f"ID da pasta extraído: {folder_id}")
    
    # Usar ConsoleColors se disponível
    try:
        blue = ConsoleColors.OKBLUE
        green = ConsoleColors.OKGREEN
        warning = ConsoleColors.WARNING
        cyan = ConsoleColors.OKCYAN
        endc = ConsoleColors.ENDC
    except (NameError, AttributeError):
        blue = '\033[94m'
        green = '\033[92m'
        warning = '\033[93m'
        cyan = '\033[96m'
        endc = '\033[0m'
    
    # Tentar encontrar Google Drive local (comum no Windows)
    possible_gdrive_paths = [
        Path(os.path.expanduser("~/Google Drive")),
        Path("C:/Users") / os.getenv("USERNAME", "User") / "Google Drive",
        Path("G:/My Drive"),  # Google Drive File Stream
        Path("G:/Google Drive"),
    ]
    
    for gdrive_base in possible_gdrive_paths:
        if gdrive_base.exists() and gdrive_base.is_dir():
            logging.info(f"Google Drive encontrado em: {gdrive_base}")
            print(f"{blue}  → Google Drive encontrado em: {gdrive_base}{endc}")
            
            # Buscar pasta pelo ID ou nome
            if folder_name:
                # Buscar por nome
                search_path = gdrive_base / folder_name
                if search_path.exists() and search_path.is_dir():
                    logging.info(f"✅ Pasta encontrada por nome: {search_path}")
                    print(f"{green}  ✅ Pasta encontrada: {search_path}{endc}")
                    return search_path
            
            # Buscar pasta pelo ID (se o Google Drive mantém estrutura com IDs)
            # Nota: Isso pode não funcionar dependendo da configuração do Google Drive
            # É uma tentativa, mas pode não ser confiável
            logging.debug(f"Buscando pasta com ID {folder_id} em {gdrive_base}")
            
            # Se não encontrou, retornar None (será tentado download direto se necessário)
            break
    
    logging.warning(f"Google Drive não encontrado localmente ou pasta não acessível via link: {shared_link}")
    print(f"{warning}  ⚠ Google Drive não encontrado localmente{endc}")
    print(f"{cyan}  💡 Dica: Configure Google Drive File Stream ou Backup and Sync{endc}")
    
    return None

def find_source_path_with_fallback(
    original_path: Path,
    video_type: str,
    lang_code: str
) -> Tuple[Optional[Path], str]:
    """
    Busca o diretório de origem com fallback automático.
    
    Tenta na seguinte ordem:
    1. Diretório original (D:)
    2. Unidades alternativas (E:, F:, etc.)
    3. Google Drive (se configurado)
    
    Args:
        original_path: Caminho original configurado
        video_type: Tipo de vídeo (ex: "Quizzes", "Shorts_Salmos")
        lang_code: Código do idioma (ex: "PT-BR", "EN-US")
    
    Returns:
        Tupla (Path encontrado ou None, mensagem de status)
    
    Logs:
        - INFO: Para cada tentativa
        - SUCCESS: Quando encontra
        - WARNING: Quando não encontra
    """
    # Usar ConsoleColors se disponível
    try:
        header = ConsoleColors.HEADER
        bold = ConsoleColors.BOLD
        cyan = ConsoleColors.OKCYAN
        blue = ConsoleColors.OKBLUE
        green = ConsoleColors.OKGREEN
        warning = ConsoleColors.WARNING
        fail = ConsoleColors.FAIL
        endc = ConsoleColors.ENDC
    except (NameError, AttributeError):
        header = '\033[95m'
        bold = '\033[1m'
        cyan = '\033[96m'
        blue = '\033[94m'
        green = '\033[92m'
        warning = '\033[93m'
        fail = '\033[91m'
        endc = '\033[0m'
    
    print(f"{header}{bold}═══════════════════════════════════════════════════════════════{endc}")
    print(f"{header}🔍 BUSCA DE DIRETÓRIO COM FALLBACK AUTOMÁTICO{endc}")
    print(f"{header}═══════════════════════════════════════════════════════════════{endc}")
    print(f"{cyan}Tipo: {video_type} | Idioma: {lang_code}{endc}")
    print(f"{cyan}Caminho original: {original_path}{endc}\n")
    
    logging.info(f"═══════════════════════════════════════════════════════════════")
    logging.info(f"BUSCA DE DIRETÓRIO COM FALLBACK AUTOMÁTICO")
    logging.info(f"Tipo: {video_type} | Idioma: {lang_code}")
    logging.info(f"Caminho original: {original_path}")
    logging.info(f"═══════════════════════════════════════════════════════════════")
    
    # Tentativa 1: Diretório original
    print(f"{blue}[1/3] Tentando diretório original...{endc}")
    logging.info(f"[1/3] Tentando diretório original: {original_path}")
    
    if original_path.exists() and original_path.is_dir():
        logging.info(f"✅ Diretório original encontrado e válido: {original_path}")
        print(f"{green}  ✅ SUCESSO! Usando diretório original{endc}\n")
        return original_path, "original"
    
    logging.warning(f"⚠️ Diretório original não encontrado: {original_path}")
    print(f"{warning}  ⚠ Diretório original não encontrado{endc}")
    
    # Tentativa 2: Unidades alternativas
    if ENABLE_MULTI_DRIVE_SEARCH:
        print(f"{blue}[2/3] Tentando unidades alternativas...{endc}")
        alt_path = find_path_in_alternative_drives(original_path)
        if alt_path:
            logging.info(f"✅ Diretório encontrado em unidade alternativa: {alt_path}")
            print(f"{green}  ✅ SUCESSO! Usando unidade alternativa{endc}\n")
            return alt_path, "alternative_drive"
        print(f"{warning}  ⚠ Não encontrado em unidades alternativas{endc}\n")
    else:
        logging.debug("Busca em unidades alternativas desabilitada.")
        print(f"{blue}[2/3] Busca em unidades alternativas desabilitada{endc}\n")
    
    # Tentativa 3: Google Drive
    if ENABLE_GOOGLE_DRIVE_SEARCH:
        print(f"{blue}[3/3] Tentando Google Drive...{endc}")
        gdrive_link = GOOGLE_DRIVE_SHARED_LINKS.get(video_type, {}).get(lang_code)
        if gdrive_link:
            gdrive_path = access_google_drive_folder(gdrive_link, folder_name="")
            if gdrive_path:
                logging.info(f"✅ Diretório encontrado no Google Drive: {gdrive_path}")
                print(f"{green}  ✅ SUCESSO! Usando Google Drive{endc}\n")
                return gdrive_path, "google_drive"
            print(f"{warning}  ⚠ Não encontrado no Google Drive{endc}\n")
        else:
            logging.debug(f"Link do Google Drive não configurado para {video_type}/{lang_code}")
            print(f"{warning}  ⚠ Link do Google Drive não configurado{endc}\n")
    else:
        logging.debug("Busca no Google Drive desabilitada.")
        print(f"{blue}[3/3] Busca no Google Drive desabilitada{endc}\n")
    
    # Nenhuma opção funcionou
    error_msg = f"Nenhum diretório encontrado para {video_type}/{lang_code} após tentar todas as opções"
    logging.error(error_msg)
    print(f"{fail}  ❌ FALHA: {error_msg}{endc}\n")
    print(f"{header}═══════════════════════════════════════════════════════════════{endc}\n")
    
    return None, "not_found"

def find_eligible_folders(source_dir: Path, sended_folder_name: str) -> List[Path]:
    """
    Scans the specific language source directory for eligible subfolders
    that are not the 'Sended' folder, not the 'Failed' folder,
    and contain video files and follow the 'psalm_number_verse_number' format.
    """
    eligible_folders = []
    if not source_dir.is_dir():
        if not ENABLE_OPTIMIZED_LOGS:  # V26.4: Reduzir logs repetitivos
            logging.error(f"Source directory not found or is not a directory: {source_dir}")
        return []

    if not ENABLE_OPTIMIZED_LOGS:  # V26.4: Reduzir logs repetitivos
        logging.info(f"Scanning for non-empty, correctly formatted video folders in '{source_dir}'.")

    for item in source_dir.iterdir():
        if item.is_dir() and item.name.lower() != sended_folder_name.lower() and item.name.lower() != FAILED_FOLDER_NAME.lower():
            # Check for folder name format: "NUM_NUM"
            parts = item.name.split('_')
            if not (len(parts) == 2 and parts[0].isdigit() and parts[1].isdigit()):
                logging.debug(f"Skipping folder '{item.name}': Does not follow 'psalm_number_verse_number' format.")
                continue

            has_videos = False
            try:
                for extension in ALLOWED_VIDEO_EXTENSIONS:
                    if any(item.glob(f'*{extension}')):
                        has_videos = True
                        break
            except PermissionError:
                 logging.warning(f"Permission denied while scanning folder: {item}")
                 continue
            except Exception as e:
                 logging.error(f"Error scanning folder {item}: {e}", exc_info=True)
                 continue

            if has_videos:
                logging.debug(f"Found eligible folder: {item.name}")
                eligible_folders.append(item)
            else:
                logging.debug(f"Skipping empty or non-video folder: {item.name}")

    if not eligible_folders:
        logging.warning(f"No folders containing videos and following 'NUM_NUM' format found in {source_dir}")

    return eligible_folders

def select_random_video_from_folders(eligible_folders: List[Path]) -> Optional[Tuple[Path, str]]:
    """Selects a random folder and then a random video from it."""
    if not eligible_folders:
        logging.error("Cannot select video: No eligible folders provided.")
        return None

    try:
        chosen_folder = random.choice(eligible_folders)
        logging.info(f"Randomly selected folder: {chosen_folder.name}")

        video_files = []
        for extension in ALLOWED_VIDEO_EXTENSIONS:
            video_files.extend(list(chosen_folder.glob(f'*{extension}')))

        if not video_files:
            logging.error(f"No video files found in the selected folder: {chosen_folder}, "
                          f"though it was marked as eligible. Check folder contents/permissions.")
            try:
                eligible_folders.remove(chosen_folder)
                logging.info(f"Removed folder '{chosen_folder.name}' from eligible list for this run.")
            except ValueError:
                pass 
            return None 

        chosen_video = random.choice(video_files)
        logging.info(f"Randomly selected video file: {chosen_video.name}")

        return chosen_video, chosen_folder.name

    except IndexError:
         logging.error("IndexError during random selection (possibly folder became empty just now?).")
         if 'chosen_folder' in locals() and chosen_folder in eligible_folders:
             try:
                 eligible_folders.remove(chosen_folder)
                 logging.info(f"Removed folder '{chosen_folder.name}' from eligible list for this run due to IndexError.")
             except ValueError:
                 pass
         return None
    except Exception as e:
        logging.error(f"An error occurred during video selection: {e}", exc_info=True)
        return None


def find_subtitle_for_video(video_path: Path) -> Optional[Path]:
    """
    Looks for a subtitle file (.srt) in the same directory that CONTAINS
    the video's base name. Returns the first match found.
    """
    video_base_name = video_path.stem
    folder = video_path.parent
    logging.debug(f"Searching for subtitle in '{folder}' containing base name '{video_base_name}'")

    try:
        for srt_file in folder.glob(f'*{ALLOWED_SUBTITLE_EXTENSION}'):
            if video_base_name in srt_file.stem:
                logging.info(f"Found matching subtitle file (contains base name): {srt_file.name}")
                return srt_file 
    except Exception as e:
        logging.error(f"Error while searching for subtitle files in {folder}: {e}", exc_info=True)
        return None

    logging.debug(f"No subtitle file found containing base name '{video_base_name}' for video: {video_path.name}")
    return None

def read_srt_content(srt_path: Path) -> Optional[str]:
    """
    Reads the content of an SRT file.
    """
    logging.info(f"Attempting to read subtitle content from: {srt_path.name}")
    try:
        with srt_path.open('r', encoding='utf-8') as f:
            content = f.read()
        logging.debug(f"Successfully read SRT content (UTF-8). Length: {len(content)}")
        return content
    except UnicodeDecodeError:
        logging.warning(f"UTF-8 decoding failed for {srt_path.name}. Trying 'utf-8-sig'.")
        try:
            with srt_path.open('r', encoding='utf-8-sig') as f:
                content = f.read()
            logging.debug(f"Successfully read SRT content (UTF-8-SIG). Length: {len(content)}")
            return content
        except Exception as e_sig:
            logging.error(f"Failed to read SRT file {srt_path.name} with UTF-8-SIG: {e_sig}", exc_info=True)
            return None
    except FileNotFoundError:
        logging.error(f"SRT file not found at {srt_path} during read attempt.")
        return None
    except IOError as e_io:
        logging.error(f"IOError reading SRT file {srt_path.name}: {e_io}", exc_info=True)
        return None
    except Exception as e:
        logging.error(f"Unexpected error reading SRT file {srt_path.name}: {e}", exc_info=True)
        return None

def parse_srt_to_text(srt_content: str) -> str:
    """
    Parses raw SRT content and extracts only the subtitle text lines.
    """
    logging.debug("Parsing SRT content to extract text for description.")
    lines = srt_content.strip().splitlines()
    text_lines = []
    timestamp_pattern = re.compile(r"^\d{2}:\d{2}:\d{2},\d{3}\s*-->\s*\d{2}:\d{2}:\d{2},\d{3}")
    sequence_pattern = re.compile(r"^\d+$")

    for line in lines:
        line = line.strip()
        if not line: continue
        if sequence_pattern.match(line): continue
        if timestamp_pattern.match(line): continue        
        # Remove tags HTML (como <i>, <b>, etc.) que podem estar no SRT
        line = re.sub(r'<[^>]+>', '', line)
        text_lines.append(line)

    parsed_text = "\n\n".join(text_lines)
    logging.debug(f"Parsed SRT text (first 150 chars): {parsed_text[:150]}...")
    return parsed_text

def format_metadata(video_path: Path, folder_name: str, lang_config: Dict[str, Any], subtitle_content: Optional[str] = None, srt_path: Optional[Path] = None) -> Tuple[str, str, List[str]]:
    """
    Formats title, description, and tags using language-specific templates.
    Extracts Psalm/Verse numbers from folder name if possible.
    """
    logging.info(f"Formatting metadata for video '{video_path.name}' from folder '{folder_name}'.")
    filename = video_path.name
    filename_no_ext = video_path.stem
    foldername_tag = re.sub(r'\W+', '_', folder_name).lower()

    psalm_num = None
    verse_num = None
    psalm_verse_text = ""
    psalm_label = lang_config.get("psalm_label", "Psalm")
    verse_label = lang_config.get("verse_label", "Verse")
    
    # Ensure folder name follows psalm_number_verse_number for extraction
    parts = folder_name.split('_')
    if len(parts) == 2 and parts[0].isdigit() and parts[1].isdigit():
        psalm_num = parts[0]
        verse_num = parts[1]
        psalm_verse_text = f"{psalm_label} {psalm_num}, {verse_label} {verse_num}"
        logging.info(f"Extracted reference from folder '{folder_name}': {psalm_verse_text}")
    else:
        logging.warning(f"Folder name '{folder_name}' does not match 'psalm_number_verse_number' format. Cannot extract Psalm/Verse for metadata. Using empty strings.")


    srt_name_part = ""
    if srt_path and srt_path.is_file():
        try:
            stem = srt_path.stem
            # Updated regex to find _HHMMSS or -HHMMSS at the end of the filename stem.
            match = re.search(r'-_(\d{2})(\d{2})$', stem)
            if match:
                srt_name_part = "".join(match.groups())
                logging.debug(f"Calculated srt_name_part (HHMMSS): '{srt_name_part}' from '{srt_path.name}'")
            else:
                logging.warning(f"Could not find HH_MM_SS pattern at the end of SRT file name: '{srt_path.name}'. Using empty string for srt_name_part.")
        except Exception as e:
            logging.warning(f"Error processing SRT file name '{srt_path.name}' for HHMMSS extraction: {e}")
    else:
        logging.debug("No valid srt_path provided for title formatting.")

    subtitle_text_for_desc = SUBTITLE_DESCRIPTION_PLACEHOLDER
    if APPEND_SUBTITLES_TO_DESCRIPTION and subtitle_content:
        parsed_subtitle_text = parse_srt_to_text(subtitle_content)
        if parsed_subtitle_text:
            subtitle_text_for_desc = parsed_subtitle_text
            logging.debug("Using parsed subtitle text for description.")
        else:
            logging.warning("Parsing SRT content yielded empty result. Using placeholder for description.")
    elif APPEND_SUBTITLES_TO_DESCRIPTION:
        logging.debug("Subtitle appending enabled, but no content provided/read. Using placeholder for description.")
    else:
         logging.debug("Subtitle appending disabled. Using placeholder for description.")

    replacements = {
        "filename": filename, "filename_no_ext": filename_no_ext,
        "foldername": folder_name, "foldername_tag": foldername_tag,
        "psalm_verse_info": psalm_verse_text, "subtitle_text": subtitle_text_for_desc,
        "psalm_label": psalm_label, "psalm_num": psalm_num if psalm_num is not None else "",
        "verse_label": verse_label, "verse_num": verse_num if verse_num is not None else "",
        "srt_name_part": srt_name_part
    }

    title_template = lang_config.get("title_template", "{filename_no_ext}")
    description_template = lang_config.get("description_template", "{subtitle_text}")
    base_tags = lang_config.get("tags", [])

    try:
        title = title_template.format(**replacements)
        if len(title) > 100:
            logging.warning(f"Formatted title exceeds 100 characters, truncating: {title}")
            title = title[:100]
            logging.warning(f"Truncated title: {title}")
    except KeyError as e:
        logging.warning(f"Placeholder {e} in title_template not found. Using default filename_no_ext.")
        title = filename_no_ext
    except Exception as e:
         logging.error(f"Unexpected error formatting title: {e}", exc_info=True)
         title = filename_no_ext 

    try:
        description = description_template.format(**replacements)
        
        # >>> ADICIONADO: Limpa a descrição de caracteres inválidos. <<<
        description = re.sub(r'[<>]', '', description)

        max_desc_bytes = 5000
        description_bytes = description.encode('utf-8')
        if len(description_bytes) > max_desc_bytes:
             logging.warning(f"Formatted description exceeds {max_desc_bytes} bytes, truncating.")
             description = description_bytes[:max_desc_bytes].decode('utf-8', 'ignore')
             description += "\n[... Description truncated ...]"
             logging.warning(f"Truncated description (start): {description[:150]}...")
    except KeyError as e:
        logging.warning(f"Placeholder {e} in description_template not found. Using default subtitle text.")
        description = subtitle_text_for_desc
    except Exception as e:
         logging.error(f"Unexpected error formatting description: {e}", exc_info=True)
         description = SUBTITLE_DESCRIPTION_PLACEHOLDER 

    tags_list = list(base_tags)
    # Only add folder name as tag if it's not a simple number_number (which are already psalm/verse tags)
    if not (len(parts) == 2 and parts[0].isdigit() and parts[1].isdigit()):
         tags_list.append(foldername_tag)
    if psalm_num: tags_list.append(f"{psalm_label.lower().replace(' ','')}{psalm_num}")
    if verse_num: tags_list.append(f"{verse_label.lower().replace(' ','')}{verse_num}")

    tags_list = list(set(filter(None, tags_list)))
    total_tags_length = sum(len(tag) for tag in tags_list) + len(tags_list) - 1 
    if len(tags_list) > 30 or total_tags_length > 500:
        logging.warning(f"Tags exceed YouTube limits (count: {len(tags_list)}, total length: {total_tags_length}). Truncating/filtering.")
        tags_list = tags_list[:30]
        current_length = sum(len(tag) for tag in tags_list) + len(tags_list) - 1
        while current_length > 500 and tags_list:
            tags_list.pop() 
            current_length = sum(len(tag) for tag in tags_list) + len(tags_list) - 1
        logging.warning(f"Adjusted Tags (count: {len(tags_list)}, total length: {current_length}): {tags_list}")

    logging.debug(f"Formatted Title: {title}")
    logging.debug(f"Formatted Description (start): {description[:150]}...")
    logging.debug(f"Formatted Tags: {tags_list}")

    return title, description, tags_list

def upload_video(
    youtube: build, 
    video_path: Path, 
    title: str, 
    description: str, 
    tags: List[str], 
    category_id: str, 
    privacy_status: str, 
    lang_config: Dict[str, Any], 
    summary_data: Dict[str, Any], 
    schedule_iso: Optional[str] = None,
    progress_manager: Optional[ProgressManager] = None
) -> Optional[Tuple[str, float]]:
    """
    Faz o upload de um arquivo de vídeo para o YouTube.
    
    Esta função é responsável por:
    1. Preparar os metadados do vídeo (título, descrição, tags, categoria, etc.)
    2. Configurar agendamento (se ENABLE_SCHEDULING estiver ativo)
    3. Fazer upload do arquivo usando MediaFileUpload (com suporte a retomada)
    4. Atualizar barras de progresso em tempo real (se progress_manager fornecido)
    5. Retornar o ID do vídeo e velocidade média de upload
    
    O upload é feito em chunks (pedaços) para permitir retomada em caso de falha.
    A função também gerencia automaticamente o tamanho dos chunks baseado no desempenho.
    
    Consumo de Quota:
    - Upload de vídeo: ~1.600 unidades
    - Metadados: incluídos no upload
    
    Args:
        youtube: Serviço autenticado do YouTube (objeto build)
        video_path: Caminho para o arquivo de vídeo a ser enviado
        title: Título do vídeo no YouTube
        description: Descrição do vídeo
        tags: Lista de tags para o vídeo
        category_id: ID da categoria do YouTube (ex: "24" para Entertainment)
        privacy_status: Status de privacidade ("public", "private", "unlisted")
        lang_config: Configurações de idioma e localização (dict)
        summary_data: Dicionário de dados de resumo (atualizado com estatísticas)
        schedule_iso: Data/hora ISO para agendamento (opcional, ex: "2025-01-01T21:00:00+00:00")
        progress_manager: Gerenciador de barras de progresso (opcional)
    
    Returns:
        Tuple[str, float] se sucesso: (video_id, velocidade_média_mbps)
        None se falha
    
    Raises:
        QuotaExceededError: Se a quota da API foi excedida durante o upload
        HttpError: Se houver erro na API do YouTube
    """
    context = f"Video Upload ({video_path.name})"
    try:
        logging.info(f"Starting video upload process for: {video_path.name}")
        
        # Verificação informativa de quota (não bloqueia - deixa a API decidir)
        check_quota_before_operation('video_upload', summary_data)
        
        if not video_path.is_file():
             err_msg = f"Video file not found: {video_path}"
             logging.error(err_msg)
             summary_data["errors_encountered"].append((context, "File Not Found", err_msg))
             return None, 0.0

        lang_code_iso = lang_config.get('lang_code_iso', 'en')
        location_desc = lang_config.get('location_description')
        location_lat = lang_config.get('location_lat')
        location_lon = lang_config.get('location_lon')
        today_date_iso = date.today().strftime('%Y-%m-%d')

        logging.info(f"Setting video language: {lang_code_iso}")

        recording_details = {'recordingDate': today_date_iso}
        if location_desc: recording_details['locationDescription'] = location_desc
        if location_lat is not None and location_lon is not None:
             recording_details['location'] = {'latitude': location_lat, 'longitude': location_lon}

        body = {
            'snippet': {
                'title': title, 'description': description, 'tags': tags,
                'categoryId': category_id, 'defaultLanguage': lang_code_iso,
                'defaultAudioLanguage': lang_code_iso, 
                'contentAlteringInfo': {'hasContentBeenAltered': False}
            },
            'status': {
                'selfDeclaredMadeForKids': False, 'captionCertification': 'none',
                'allowShortsRemixing': False
            },
            'recordingDetails': recording_details
        }

        is_scheduled = False
        if ENABLE_SCHEDULING and schedule_iso:
            iso_pattern = r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(\.\d+)?(Z|[+-]\d{2}:\d{2})$"
            if re.match(iso_pattern, schedule_iso):
                logging.info(f"Scheduling video to be published at: {schedule_iso}")
                body['status']['privacyStatus'] = 'private' 
                body['status']['publishAt'] = schedule_iso
                is_scheduled = True
            else:
                logging.warning(f"Invalid schedule_iso format: '{schedule_iso}'. Uploading with base privacy: {privacy_status}")
                body['status']['privacyStatus'] = privacy_status
        else:
            body['status']['privacyStatus'] = privacy_status
        
        current_chunk_mb = upload_performance_state["current_chunk_size_mb"]
        logging.info(f"Using chunk size: {current_chunk_mb}MB")
        media = MediaFileUpload(str(video_path), chunksize=current_chunk_mb * 1024 * 1024, resumable=True)
        parts_to_include = list(body.keys())
        logging.info(f"Calling YouTube API videos.insert with parts: {parts_to_include}")

        request = youtube.videos().insert(part=",".join(parts_to_include), body=body, media_body=media)
        response = None
        retry_count = 0
        max_retries = 5
        
        start_time = time.monotonic()

        while response is None:
            try:
                status, response = request.next_chunk()
                if status:
                    progress_percentage = int(status.progress() * 100)
                    elapsed_time = time.monotonic() - start_time
                    if elapsed_time > 0:
                        bytes_uploaded = status.resumable_progress
                        speed_bps = bytes_uploaded / elapsed_time
                        speed_kbps = speed_bps / 1024
                        speed_mbps = speed_kbps / 1024
                        
                        if speed_mbps >= 1:
                            speed_str = f"{speed_mbps:.2f} MB/s"
                        else:
                            speed_str = f"{speed_kbps:.2f} KB/s"
                        
                        # Update progress bar if available
                        if progress_manager:
                            progress_manager.update_upload_progress(progress_percentage, speed_str)
                            # Forçar atualização imediata da barra
                            if RICH_AVAILABLE and progress_manager.progress:
                                progress_manager.progress.refresh()
                        else:
                            logging.info(f"Upload progress: {progress_percentage}% ({speed_str})")
                    else:
                        if progress_manager:
                            progress_manager.update_upload_progress(progress_percentage)
                            # Forçar atualização imediata da barra
                            if RICH_AVAILABLE and progress_manager.progress:
                                progress_manager.progress.refresh()
                        else:
                            logging.info(f"Upload progress: {progress_percentage}%")
                if response:
                    final_elapsed_time = time.monotonic() - start_time
                    # When the upload is complete, status can be None. Use media.size() for a reliable total.
                    total_bytes_uploaded = status.total_size if status else media.size()
                    final_avg_speed_bps = total_bytes_uploaded / final_elapsed_time if final_elapsed_time > 0 else 0
                    final_avg_speed_mbps = (final_avg_speed_bps / 1024) / 1024

                    upload_message = f"Video upload successful! Video ID: {response['id']}"
                    if is_scheduled: upload_message += f" - Scheduled for {schedule_iso}"
                    logging.info(upload_message)
                    
                    # Update progress bar
                    if progress_manager:
                        progress_manager.complete_video_upload(success=True)
                        progress_manager.print_message(f"✓ {upload_message}", "bold green")
                    else:
                        print(f"{ConsoleColors.OKGREEN}{upload_message}{ConsoleColors.ENDC}")
                    
                    # Registrar uso de quota após upload bem-sucedido
                    record_quota_usage('video_upload', summary_data)
                    
                    return response['id'], final_avg_speed_mbps
            except HttpError as e:
                is_quota, quota_detail_msg = _is_youtube_quota_exceeded_error(e)
                if is_quota:
                    err_msg = f"Upload failed: {quota_detail_msg}. Details: {e.content.decode('utf-8', errors='ignore')}"
                    logging.error(err_msg)
                    raise QuotaExceededError(f"YouTube API Quota Exceeded during video upload: {quota_detail_msg}")

                is_perm, perm_detail_msg = _is_insufficient_permissions_error(e)
                if is_perm:
                    err_msg = f"Upload failed: {perm_detail_msg}. Details: {e.content.decode('utf-8', errors='ignore')}"
                    logging.error(err_msg)
                    logging.critical("Permissões insuficientes detectadas. O token precisa ser re-autenticado com escopos atualizados.")
                    raise InsufficientPermissionsError(f"YouTube API Insufficient Permissions during video upload: {perm_detail_msg}")

                if e.resp.status in [500, 502, 503, 504] and retry_count < max_retries:
                    logging.warning(f"HTTP Error {e.resp.status}, retrying ({retry_count+1}/{max_retries})...")
                    retry_count += 1
                    time.sleep((2 ** retry_count) + random.random())
                else:
                    err_msg = f"Non-retryable HTTP error during upload: {e.content.decode('utf-8', errors='ignore')}"
                    logging.error(err_msg, exc_info=False)
                    summary_data["errors_encountered"].append((context, "HttpError", err_msg))
                    return None, 0.0
            except (QuotaExceededError, InsufficientPermissionsError):
                raise
            except Exception as e:
                 err_msg = f"Unexpected error during upload chunk: {e}"
                 logging.error(err_msg, exc_info=True)
                 summary_data["errors_encountered"].append((context, "Unexpected Error", err_msg))
                 return None, 0.0

    except HttpError as e:
        is_quota, quota_detail_msg = _is_youtube_quota_exceeded_error(e)
        if is_quota:
            err_msg = f"Upload initiation failed: {quota_detail_msg}. Details: {e.content.decode('utf-8', errors='ignore')}"
            logging.error(err_msg)
            raise QuotaExceededError(f"YouTube API Quota Exceeded during upload initiation: {quota_detail_msg}")
        
        is_perm, perm_detail_msg = _is_insufficient_permissions_error(e)
        if is_perm:
            err_msg = f"Upload initiation failed: {perm_detail_msg}. Details: {e.content.decode('utf-8', errors='ignore')}"
            logging.error(err_msg)
            logging.critical("Permissões insuficientes detectadas. O token precisa ser re-autenticado com escopos atualizados.")
            raise InsufficientPermissionsError(f"YouTube API Insufficient Permissions during upload initiation: {perm_detail_msg}")
        else: 
            err_msg = f"HTTP error during upload initiation: {e.content.decode('utf-8', errors='ignore')}"
            logging.error(err_msg, exc_info=False)
            summary_data["errors_encountered"].append((context, "HttpError", err_msg))
        return None, 0.0
    except (QuotaExceededError, InsufficientPermissionsError):
        raise
    except Exception as e:
        err_msg = f"Unexpected error during upload setup: {e}"
        logging.error(err_msg, exc_info=True)
        summary_data["errors_encountered"].append((context, "Unexpected Error", err_msg))
        return None, 0.0

    logging.error("Upload function finished unexpectedly without returning a video ID.")
    summary_data["errors_encountered"].append((context, "Logic Error", "Upload function finished unexpectedly"))
    return None, 0.0

def find_thumbnail_for_video(video_path: Path) -> Optional[Path]:
    """Looks for a thumbnail file matching the video's base name."""
    base_name = video_path.stem
    folder = video_path.parent
    logging.debug(f"Searching for thumbnail in '{folder}' matching base name '{base_name}'")
    for ext in ALLOWED_THUMBNAIL_EXTENSIONS:
        thumb_path = folder / f"{base_name}{ext}"
        if thumb_path.is_file():
            logging.info(f"Found matching thumbnail: {thumb_path.name}")
            return thumb_path
    logging.debug(f"No custom thumbnail found matching video: {video_path.name}")
    return None

def set_thumbnail(youtube: build, video_id: str, thumbnail_path: Path, summary_data: Dict[str, Any]) -> bool:
    """Uploads and sets a custom thumbnail. Updates summary_data."""
    logging.info(f"Attempting to set custom thumbnail '{thumbnail_path.name}' for video ID: {video_id}")
    context = f"Thumbnail Set (Video ID: {video_id}, Thumb: {thumbnail_path.name})"
    try:
        if not thumbnail_path.is_file():
            err_msg = f"Thumbnail file not found at: {thumbnail_path}"
            logging.error(err_msg)
            summary_data["errors_encountered"].append((context, "File Not Found", err_msg))
            summary_data["thumbnails_set_failed"] += 1
            return False

        mimetype = f'image/{thumbnail_path.suffix.lower().strip(".")}'
        if mimetype == 'image/jpg': mimetype = 'image/jpeg' 

        media = MediaFileUpload(str(thumbnail_path), mimetype=mimetype, resumable=False)
        request = youtube.thumbnails().set(videoId=video_id, media_body=media)
        request.execute()
        logging.info(f"Successfully set custom thumbnail for video ID {video_id}.")
        summary_data["thumbnails_set_success"] += 1
        return True

    except HttpError as e:
        is_quota, quota_detail_msg = _is_youtube_quota_exceeded_error(e)
        if is_quota:
            err_msg = f"Thumbnail setting failed: {quota_detail_msg}. Details: {e.content.decode('utf-8', errors='ignore')}"
            logging.error(err_msg)
            summary_data["thumbnails_set_failed"] += 1
            # summary_data["errors_encountered"].append((context, "QuotaExceededError", quota_detail_msg)) # Main will catch
            raise QuotaExceededError(f"YouTube API Quota Exceeded while setting thumbnail for {video_id}: {quota_detail_msg}")
        else:
            err_msg = f"HTTP error setting thumbnail: {e.content.decode('utf-8', errors='ignore')}"
            logging.error(err_msg, exc_info=True)
            if "tooLarge" in err_msg: logging.error("Thumbnail failed: File size might be over the 2MB limit.")
            summary_data["errors_encountered"].append((context, "HttpError", err_msg))
            summary_data["thumbnails_set_failed"] += 1
            return False
    except QuotaExceededError:
        raise # Re-raise to be caught by main loop
    except Exception as e:
        err_msg = f"Unexpected error setting thumbnail: {e}"
        logging.error(err_msg, exc_info=True)
        summary_data["errors_encountered"].append((context, "Unexpected Error", err_msg))
        summary_data["thumbnails_set_failed"] += 1
        return False

def upload_subtitle(youtube: build, video_id: str, srt_path: Path, language_code: str, track_name: str, summary_data: Dict[str, Any]) -> bool:
    """
    Uploads an SRT subtitle file. Updates summary_data.
    """
    logging.info(f"Attempting to upload subtitle '{srt_path.name}' for video ID: {video_id}")
    context = f"Subtitle Upload (Video ID: {video_id}, SRT: {srt_path.name})"
    try:
        # Verificação informativa de quota (não bloqueia - deixa a API decidir)
        check_quota_before_operation('subtitle_upload', summary_data)
        
        if not srt_path.is_file():
            err_msg = f"Subtitle file not found at: {srt_path}"
            logging.error(err_msg)
            summary_data["errors_encountered"].append((context, "File Not Found", err_msg))
            summary_data["subtitles_uploaded_failed"] += 1
            return False

        body = {
            'snippet': {'videoId': video_id, 'language': language_code, 'name': track_name, 'isDraft': False}
        }
        media = MediaFileUpload(str(srt_path), mimetype='application/octet-stream', resumable=True)

        logging.debug(f"Calling captions.insert for video {video_id}, lang {language_code}, name '{track_name}'")
        request = youtube.captions().insert(part='snippet', body=body, media_body=media, sync=False)

        response = None
        retry_count = 0
        max_retries = 3
        while response is None:
            try:
                status, response = request.next_chunk()
                if status: logging.info(f"Subtitle upload progress: {int(status.progress() * 100)}%")
                if response:
                    logging.info(f"Successfully uploaded subtitle. Caption ID: {response.get('id', 'UNKNOWN')}")
                    summary_data["subtitles_uploaded_success"] += 1
                    # Registrar uso de quota após upload bem-sucedido
                    record_quota_usage('subtitle_upload', summary_data)
                    return True
            except HttpError as e:
                is_quota, quota_detail_msg = _is_youtube_quota_exceeded_error(e)
                if is_quota:
                    err_msg = f"Subtitle upload failed: {quota_detail_msg}. Details: {e.content.decode('utf-8', errors='ignore')}"
                    logging.error(err_msg)
                    summary_data["subtitles_uploaded_failed"] += 1
                    # summary_data["errors_encountered"].append((context, "QuotaExceededError", quota_detail_msg)) # Main will catch
                    raise QuotaExceededError(f"YouTube API Quota Exceeded during subtitle upload for {video_id}: {quota_detail_msg}")

                is_perm, perm_detail_msg = _is_insufficient_permissions_error(e)
                if is_perm:
                    err_msg = f"Subtitle upload failed: {perm_detail_msg}. Details: {e.content.decode('utf-8', errors='ignore')}"
                    logging.error(err_msg)
                    logging.critical("Permissões insuficientes detectadas. O token precisa ser re-autenticado com escopos atualizados.")
                    summary_data["subtitles_uploaded_failed"] += 1
                    raise InsufficientPermissionsError(f"YouTube API Insufficient Permissions during subtitle upload for {video_id}: {perm_detail_msg}")

                if e.resp.status in [500, 502, 503, 504] and retry_count < max_retries:
                    logging.warning(f"HTTP Error {e.resp.status} during subtitle upload, retrying ({retry_count+1}/{max_retries})...")
                    retry_count += 1
                    time.sleep((2 ** retry_count) + random.random())
                else:
                    err_msg = f"HTTP error during subtitle upload: {e.content.decode('utf-8', errors='ignore')}"
                    logging.error(err_msg, exc_info=True)
                    summary_data["errors_encountered"].append((context, "HttpError", err_msg))
                    summary_data["subtitles_uploaded_failed"] += 1
                    return False
            except (QuotaExceededError, InsufficientPermissionsError): # Re-raise if caught during chunk upload
                raise
            except Exception as e:
                 err_msg = f"Unexpected error during subtitle upload chunk: {e}"
                 logging.error(err_msg, exc_info=True)
                 summary_data["errors_encountered"].append((context, "Unexpected Error", err_msg))
                 summary_data["subtitles_uploaded_failed"] += 1
                 return False
    except HttpError as e: # For initial insert call
        is_quota, quota_detail_msg = _is_youtube_quota_exceeded_error(e)
        if is_quota:
            err_msg = f"Subtitle upload initiation failed: {quota_detail_msg}. Details: {e.content.decode('utf-8', errors='ignore')}"
            logging.error(err_msg)
            summary_data["subtitles_uploaded_failed"] += 1
            raise QuotaExceededError(f"YouTube API Quota Exceeded during subtitle initiation for {video_id}: {quota_detail_msg}")
        
        is_perm, perm_detail_msg = _is_insufficient_permissions_error(e)
        if is_perm:
            err_msg = f"Subtitle upload initiation failed: {perm_detail_msg}. Details: {e.content.decode('utf-8', errors='ignore')}"
            logging.error(err_msg)
            logging.critical("Permissões insuficientes detectadas. O token precisa ser re-autenticado com escopos atualizados.")
            summary_data["subtitles_uploaded_failed"] += 1
            raise InsufficientPermissionsError(f"YouTube API Insufficient Permissions during subtitle initiation for {video_id}: {perm_detail_msg}")
        else:
            err_msg = f"HTTP error initiating subtitle upload: {e.content.decode('utf-8', errors='ignore')}"
            logging.error(err_msg, exc_info=True)
            summary_data["errors_encountered"].append((context, "HttpError", err_msg))
            summary_data["subtitles_uploaded_failed"] += 1
            return False
    except (QuotaExceededError, InsufficientPermissionsError):
        raise # Re-raise to be caught by main loop
    except Exception as e:
        err_msg = f"Unexpected error during subtitle upload setup: {e}"
        logging.error(err_msg, exc_info=True)
        summary_data["errors_encountered"].append((context, "Unexpected Error", err_msg))
        summary_data["subtitles_uploaded_failed"] += 1
        return False
    
    # Should not be reached if successful
    summary_data["subtitles_uploaded_failed"] += 1
    return False 

def add_video_to_playlist(youtube: build, video_id: str, playlist_id: str, summary_data: Dict[str, Any]) -> bool:
    """Adds a video to a specified playlist. Updates summary_data."""
    logging.info(f"Attempting to add video ID '{video_id}' to playlist ID '{playlist_id}'")
    context = f"Add to Playlist (Video ID: {video_id}, Playlist ID: {playlist_id})"
    if not video_id:
        err_msg = "Cannot add to playlist: video_id is missing."
        logging.error(err_msg)
        summary_data["errors_encountered"].append((context, "Missing Argument", err_msg))
        summary_data["playlists_managed"]["add_failed"] += 1
        return False
    if not playlist_id:
        err_msg = f"Cannot add video '{video_id}' to playlist: playlist_id is missing."
        logging.error(err_msg)
        summary_data["errors_encountered"].append((context, "Missing Argument", err_msg))
        summary_data["playlists_managed"]["add_failed"] += 1
        return False

    # Verificação informativa de quota (não bloqueia - deixa a API decidir)
    check_quota_before_operation('playlist_add', summary_data)

    try:
        body = {
            "snippet": {"playlistId": playlist_id, "resourceId": {"kind": "youtube#video", "videoId": video_id}}
        }
        logging.debug(f"Calling playlistItems.insert with videoId={video_id}, playlistId={playlist_id}")
        request = youtube.playlistItems().insert(part="snippet", body=body)
        response = request.execute()
        logging.info(f"Successfully added video '{video_id}' to playlist '{playlist_id}'. Item ID: {response.get('id', 'UNKNOWN')}")
        summary_data["playlists_managed"]["added_to"] += 1
        # Registrar uso de quota após adição bem-sucedida
        record_quota_usage('playlist_add', summary_data)
        return True
    except HttpError as e:
        is_quota, quota_detail_msg = _is_youtube_quota_exceeded_error(e)
        if is_quota:
            err_msg = f"Adding video to playlist failed: {quota_detail_msg}. VideoID: {video_id}, PlaylistID: {playlist_id}. Details: {e.content.decode('utf-8', errors='ignore')}"
            logging.error(err_msg)
            summary_data["playlists_managed"]["add_failed"] += 1
            # summary_data["errors_encountered"].append((context, "QuotaExceededError", quota_detail_msg)) # Main will catch
            raise QuotaExceededError(f"YouTube API Quota Exceeded while adding video {video_id} to playlist {playlist_id}: {quota_detail_msg}")
        
        is_perm, perm_detail_msg = _is_insufficient_permissions_error(e)
        if is_perm:
            err_msg = f"Adding video to playlist failed: {perm_detail_msg}. VideoID: {video_id}, PlaylistID: {playlist_id}. Details: {e.content.decode('utf-8', errors='ignore')}"
            logging.error(err_msg)
            logging.critical("Permissões insuficientes detectadas. O token precisa ser re-autenticado com escopos atualizados.")
            summary_data["playlists_managed"]["add_failed"] += 1
            raise InsufficientPermissionsError(f"YouTube API Insufficient Permissions while adding video {video_id} to playlist {playlist_id}: {perm_detail_msg}")
        else:
            err_msg = f"FAILED to add video '{video_id}' to playlist '{playlist_id}': {e.content.decode('utf-8', errors='ignore')}"
            logging.error(err_msg, exc_info=True)
            # ... (more detailed error reason logging) ...
            summary_data["errors_encountered"].append((context, "HttpError", err_msg))
            summary_data["playlists_managed"]["add_failed"] += 1
            return False
    except (QuotaExceededError, InsufficientPermissionsError):
        raise # Re-raise to be caught by main loop
    except Exception as e:
        err_msg = f"Unexpected error adding video to playlist: {e}"
        logging.error(err_msg, exc_info=True)
        summary_data["playlists_managed"]["add_failed"] += 1
        return False

def move_video_and_associated_files(video_path: Path, thumbnail_path: Optional[Path], 
                                    subtitle_path: Optional[Path], target_base_dir: Path, 
                                    origin_folder_name: str, summary_data: Dict[str, Any],
                                    is_failure_move: bool = False) -> bool:
    """
    Moves video and associated files to a 'Sended' or 'Failed' subfolder,
    then deletes the original source folder if it's empty.
    Updates summary_data. Returns True if the video file was successfully moved.
    """
    move_successful = False
    move_type = "Sended" if not is_failure_move else "Failed"
    context_base = f"File Move ({move_type} - Origin: {origin_folder_name}, Video: {video_path.name})"
    
    try:
        origin_folder_path = video_path.parent # Capture the source folder path

        target_folder = target_base_dir / origin_folder_name
        target_video_path = target_folder / video_path.name

        logging.info(f"Attempting to move video '{video_path.name}' to '{target_video_path}' for {move_type} status.")
        target_folder.mkdir(parents=True, exist_ok=True)

        if video_path.is_file():
            shutil.move(str(video_path), str(target_video_path))
            logging.info(f"Successfully moved video '{video_path.name}' to {target_folder}.")
            move_successful = True
        else:
            err_msg = f"Video file not found at source '{video_path}' during {move_type} move attempt."
            logging.error(err_msg)
            summary_data["errors_encountered"].append((f"{context_base} - Video", "File Not Found", err_msg))
            if is_failure_move:
                summary_data["files_moved_to_failed_folder_failed"] += 1
            else:
                summary_data["files_moved_failed"] += 1
            return False 

        # Move Thumbnail
        if thumbnail_path and thumbnail_path.is_file():
            target_thumb_path = target_folder / thumbnail_path.name
            logging.info(f"Attempting to move thumbnail '{thumbnail_path.name}' to '{target_thumb_path}'")
            try:
                shutil.move(str(thumbnail_path), str(target_thumb_path))
                logging.info(f"Successfully moved thumbnail '{thumbnail_path.name}'")
            except Exception as thumb_e:
                err_msg = f"FAILED to move thumbnail '{thumbnail_path.name}': {thumb_e}"
                logging.error(err_msg, exc_info=True)
                summary_data["errors_encountered"].append((f"{context_base} - Thumbnail", "Move Error", err_msg))
        
        # Move Subtitle
        if subtitle_path and subtitle_path.is_file():
            target_subtitle_path = target_folder / subtitle_path.name
            logging.info(f"Attempting to move subtitle '{subtitle_path.name}' to '{target_subtitle_path}'")
            try:
                shutil.move(str(subtitle_path), str(target_subtitle_path))
                logging.info(f"Successfully moved subtitle '{subtitle_path.name}'")
            except Exception as sub_e:
                err_msg = f"FAILED to move subtitle '{subtitle_path.name}': {sub_e}"
                logging.error(err_msg, exc_info=True)
                summary_data["errors_encountered"].append((f"{context_base} - Subtitle", "Move Error", err_msg))

        if move_successful:
            if is_failure_move:
                summary_data["files_moved_to_failed_folder_success"] += 1
            else:
                summary_data["files_moved_success"] += 1

            # After successfully moving files, attempt to delete the now-empty source folder.
            try:
                if origin_folder_path.is_dir() and not any(origin_folder_path.iterdir()):
                    logging.info(f"Original folder '{origin_folder_path.name}' is empty after move. Deleting it.")
                    shutil.rmtree(str(origin_folder_path))
                    logging.info(f"Successfully deleted empty source folder: {origin_folder_path.name}")
                elif origin_folder_path.is_dir():
                    remaining_files = [f.name for f in origin_folder_path.iterdir()]
                    logging.warning(f"Did not delete source folder '{origin_folder_path.name}' because it is not empty. Remaining files: {remaining_files}")
            except Exception as e:
                # This is not a critical failure of the main move operation, so just log it.
                err_msg = f"An error occurred while trying to delete the source folder '{origin_folder_path.name}': {e}"
                logging.error(err_msg, exc_info=True)
                summary_data["errors_encountered"].append((f"{context_base} - Cleanup", "Folder Deletion Error", err_msg))

        else:
            # Should have returned False earlier if video itself failed to move
            if is_failure_move:
                summary_data["files_moved_to_failed_folder_failed"] += 1
            else:
                summary_data["files_moved_failed"] += 1
        return move_successful

    except FileNotFoundError:
        err_msg = f"Error moving video: Source file not found at {video_path}. It might have been moved already."
        logging.error(err_msg)
        summary_data["errors_encountered"].append((f"{context_base} - Video", "File Not Found on Move", err_msg))
        if is_failure_move:
            summary_data["files_moved_to_failed_folder_failed"] += 1
        else:
            summary_data["files_moved_failed"] += 1
        return False
    except PermissionError:
        err_msg = f"Error moving video: Permission denied for source '{video_path}' or target '{target_folder}'."
        logging.error(err_msg)
        summary_data["errors_encountered"].append((f"{context_base} - Video", "Permission Error", err_msg))
        if is_failure_move:
            summary_data["files_moved_to_failed_folder_failed"] += 1
        else:
            summary_data["files_moved_failed"] += 1
        return False
    except OSError as e:
        err_msg = f"OS error moving video file '{video_path.name}': {e}"
        logging.error(err_msg, exc_info=True)
        summary_data["errors_encountered"].append((f"{context_base} - Video", "OS Error", err_msg))
        if is_failure_move:
            summary_data["files_moved_to_failed_folder_failed"] += 1
        else:
            summary_data["files_moved_failed"] += 1
        return False
    except Exception as e:
        err_msg = f"Unexpected error during file move operation for video '{video_path.name}': {e}"
        logging.error(err_msg, exc_info=True)
        summary_data["errors_encountered"].append((f"{context_base} - Video", "Unexpected Move Error", err_msg))
        if is_failure_move:
            summary_data["files_moved_to_failed_folder_failed"] += 1
        else:
            summary_data["files_moved_failed"] += 1
        return False

# --- Core Upload Logic per Language/Day ---
# (Removed process_video_type_for_slot as it's not used when INTERLEAVE_QUIZ_PSALM_SENDING is True)

def process_single_upload_for_type_lang(
    youtube_service: build,
    db_conn: sqlite3.Connection,
    video_type_key: str,
    video_type_config: Dict[str, Any], 
    target_lang_code: str,
    schedule_iso: Optional[str],
    item_log_prefix: str,
    summary_data: Dict[str, Any],
    progress_manager: Optional[ProgressManager] = None,
    video_index: int = 0
) -> bool: # Returns True if upload was successful, False otherwise
    """
    Attempts to upload ONE video for a specific language/type. (Used with INTERLEAVE_QUIZ_PSALM_SENDING = True).
    Updates summary_data directly.
    """
    logging.info(f"{item_log_prefix}Attempting single upload for Video Type '{video_type_key}', Language '{target_lang_code}'.")
    summary_data["total_videos_processed_attempts"] += 1 # Count this attempt

    db_table = video_type_config.get("db_table")
    db_key_psalm = video_type_config.get("db_key_column_psalm")
    db_key_verse = video_type_config.get("db_key_column_verse")

    if not all([db_table, db_key_psalm, db_key_verse]):
        err_msg = f"Database configuration missing for video type '{video_type_key}'."
        logging.error(f"{item_log_prefix}{err_msg} Cannot proceed.")
        summary_data["errors_encountered"].append((f"Single Upload ({video_type_key}/{target_lang_code})", "Config Error", err_msg))
        summary_data["failed_uploads"] += 1
        return False

    lang_config = video_type_config.get("languages", {}).get(target_lang_code)
    if not lang_config:
        err_msg = f"Language '{target_lang_code}' not configured for video type '{video_type_key}'."
        logging.warning(f"{item_log_prefix}{err_msg} Cannot proceed.")
        summary_data["errors_encountered"].append((f"Single Upload ({video_type_key}/{target_lang_code})", "Config Error", err_msg))
        summary_data["failed_uploads"] += 1 # Or a "skipped_misconfigured" counter
        return False

    # NOVA FUNCIONALIDADE: Busca com fallback em múltiplas unidades e Google Drive
    original_source_dir = lang_config.get("source_path")
    sended_dir = lang_config.get("sended_path")
    
    if not original_source_dir or not sended_dir:
        err_msg = f"Source or Sended path missing for lang '{target_lang_code}', type '{video_type_key}'."
        logging.error(f"{item_log_prefix}{err_msg} Cannot proceed.")
        summary_data["errors_encountered"].append((f"Single Upload ({video_type_key}/{target_lang_code})", "Path Config Error", err_msg))
        summary_data["failed_uploads"] += 1
        return False
    
    # Buscar diretório com fallback automático
    source_dir, found_location = find_source_path_with_fallback(
        original_source_dir,
        video_type_key,
        target_lang_code
    )
    
    if not source_dir:
        err_msg = f"Nenhum diretório encontrado para '{target_lang_code}', tipo '{video_type_key}' após tentar todas as opções (D:, E:, Google Drive)."
        logging.error(f"{item_log_prefix}{err_msg}")
        print(f"{ConsoleColors.FAIL}{item_log_prefix}{err_msg}{ConsoleColors.ENDC}")
        summary_data["errors_encountered"].append((f"Single Upload ({video_type_key}/{target_lang_code})", "Directory Not Found", err_msg))
        summary_data["failed_uploads"] += 1
        return False
    
    # Log informativo sobre qual localização foi usada
    if found_location != "original":
        logging.info(f"{item_log_prefix}Usando diretório de {found_location} (original não disponível)")
        print(f"{ConsoleColors.OKCYAN}{item_log_prefix}ℹ️ Usando diretório de {found_location}{ConsoleColors.ENDC}")

    eligible_folders = find_eligible_folders(source_dir, sended_dir.name)
    if not eligible_folders:
        logging.warning(f"{item_log_prefix}No eligible video folders found in '{source_dir}' for '{target_lang_code}'. Upload attempt skipped.")
        return False # Indicate no upload happened

    selection = select_random_video_from_folders(list(eligible_folders))
    if not selection:
        err_msg = f"Failed to select a video from available folders for '{target_lang_code}'."
        logging.error(f"{item_log_prefix}{err_msg} Upload attempt skipped.")
        summary_data["errors_encountered"].append((f"Single Upload ({video_type_key}/{target_lang_code})", "Video Selection Error", err_msg))
        summary_data["failed_uploads"] += 1
        return False

    video_to_upload, origin_folder = selection
    logging.info(f"{item_log_prefix}Selected video '{video_to_upload.name}' from folder '{origin_folder}'")

    thumbnail_to_upload = find_thumbnail_for_video(video_to_upload) if ENABLE_CUSTOM_THUMBNAIL else None
    subtitle_to_upload, subtitle_content = None, None
    if ENABLE_SUBTITLE_UPLOAD or APPEND_SUBTITLES_TO_DESCRIPTION:
        subtitle_to_upload = find_subtitle_for_video(video_to_upload)
        if subtitle_to_upload:
            subtitle_content = read_srt_content(subtitle_to_upload)

    title, description, tags = format_metadata(video_to_upload, origin_folder, lang_config, subtitle_content, subtitle_to_upload)
    category_id = lang_config.get("category_id", "24")

    try:
        # Start video upload progress
        if progress_manager:
            video_size = video_to_upload.stat().st_size if video_to_upload.exists() else 0
            progress_manager.start_video_upload(video_to_upload.name, video_index, video_size)
            # Forçar atualização imediata da barra
            if RICH_AVAILABLE and progress_manager.progress:
                progress_manager.progress.refresh()
        
        uploaded_video_id, avg_speed = upload_video(youtube_service, video_to_upload, title, description, tags, 
                                         category_id, VIDEO_PRIVACY_STATUS, lang_config, summary_data, schedule_iso,
                                         progress_manager=progress_manager)
    except QuotaExceededError as qe:
        # Quando a quota é atingida durante o upload, o vídeo NÃO foi enviado
        # Não mover para Sended, não marcar no banco, apenas registrar o erro e re-lançar
        summary_data["failed_uploads"] += 1
        err_msg = f"Upload failed due to quota exceeded for video from folder: {origin_folder}. Video was NOT uploaded."
        logging.error(f"{item_log_prefix}{err_msg}")
        summary_data["errors_encountered"].append((f"Video Upload ({video_to_upload.name})", "QuotaExceededError", str(qe)))
        
        # NÃO mover para Failed também, pois o vídeo pode ser tentado novamente no próximo dia
        # O vídeo permanece na pasta original para tentativa futura
        logging.info(f"{item_log_prefix}Video remains in original folder for future retry. Quota limit reached.")
        logging.info(f"{item_log_prefix}--- Single Upload Failed (Quota Exceeded) ---")
        
        # Re-lançar a exceção para que o script pare no nível superior
        raise

    if uploaded_video_id:
        if ENABLE_AUTO_CHUNK_SIZE and avg_speed > 0:
            new_chunk_size = adjust_chunk_size(avg_speed)
            upload_performance_state["current_chunk_size_mb"] = new_chunk_size

        # Rastrear operações pós-upload para tratamento de falhas parciais
        post_upload_operations = {
            "thumbnail_set": False,
            "subtitle_uploaded": False,
            "playlist_added": False,
            "quota_exceeded": False,
            "pending_operations": []
        }
        
        summary_data["successful_uploads"] += 1
        summary_data["successful_uploads_details"].append({
            "title": title, "video_id": uploaded_video_id, 
            "language": target_lang_code, "type": video_type_key, "folder": origin_folder,
            "schedule_time": schedule_iso or "Immediate"
        })
        logging.info(f"{item_log_prefix}Successfully uploaded video. Video ID: {uploaded_video_id}")
        logging.info(f"{item_log_prefix}Watch URL: https://www.youtube.com/watch?v={uploaded_video_id}")
        
        # Update progress manager
        if progress_manager:
            progress_manager.complete_video_upload(success=True)
        
        time.sleep(1)  

        # Obter playlist_id antes do try para garantir que está disponível no except
        target_playlist_id = lang_config.get("playlist_id")
        
        # Tentar operações pós-upload com tratamento de falhas parciais
        try:
            if ENABLE_CUSTOM_THUMBNAIL and thumbnail_to_upload:
                try:
                    set_thumbnail(youtube_service, uploaded_video_id, thumbnail_to_upload, summary_data)
                    post_upload_operations["thumbnail_set"] = True
                except QuotaExceededError:
                    post_upload_operations["quota_exceeded"] = True
                    post_upload_operations["pending_operations"].append("thumbnail")
                    logging.warning(f"{item_log_prefix}Thumbnail setting failed due to quota. Will be retried later.")
                    raise  # Re-raise para tratamento no nível superior
                except Exception as e:
                    logging.warning(f"{item_log_prefix}Thumbnail setting failed (non-quota error): {e}. Continuing...")
            
            if ENABLE_SUBTITLE_UPLOAD and subtitle_to_upload and subtitle_content is not None:
                try:
                    set_subtitle_success = upload_subtitle(youtube_service, uploaded_video_id, subtitle_to_upload, lang_config.get('lang_code_iso', 'en'), lang_config.get('subtitle_track_name', 'Subtitles'), summary_data)
                    if set_subtitle_success:
                        post_upload_operations["subtitle_uploaded"] = True
                        time.sleep(1)
                except QuotaExceededError:
                    post_upload_operations["quota_exceeded"] = True
                    post_upload_operations["pending_operations"].append("subtitle")
                    logging.warning(f"{item_log_prefix}Subtitle upload failed due to quota. Will be retried later.")
                    raise  # Re-raise para tratamento no nível superior
                except Exception as e:
                    logging.warning(f"{item_log_prefix}Subtitle upload failed (non-quota error): {e}. Continuing...")

            if target_playlist_id:
                try:
                    add_playlist_success = add_video_to_playlist(youtube_service, uploaded_video_id, target_playlist_id, summary_data)
                    if add_playlist_success:
                        post_upload_operations["playlist_added"] = True
                        time.sleep(1)
                except QuotaExceededError:
                    post_upload_operations["quota_exceeded"] = True
                    post_upload_operations["pending_operations"].append("playlist")
                    logging.warning(f"{item_log_prefix}Playlist addition failed due to quota. Will be retried later.")
                    raise  # Re-raise para tratamento no nível superior
                except Exception as e:
                    logging.warning(f"{item_log_prefix}Playlist addition failed (non-quota error): {e}. Continuing...")
            else:
                logging.warning(f"{item_log_prefix}No Playlist ID for lang '{target_lang_code}', type '{video_type_key}'. Skipping add.")

        except QuotaExceededError as qe:
            # Falha parcial: vídeo foi enviado mas operações pós-upload falharam por quota
            logging.warning(f"{item_log_prefix}Partial upload success: Video uploaded but post-upload operations failed due to quota.")
            logging.warning(f"{item_log_prefix}Pending operations: {', '.join(post_upload_operations['pending_operations'])}")
            
            # Mesmo com falha parcial, mover arquivos e marcar no banco (vídeo está no YouTube)
            # Isso evita reenvio do mesmo vídeo
            move_success = move_video_and_associated_files(video_to_upload, thumbnail_to_upload, subtitle_to_upload, 
                                        sended_dir, origin_folder, summary_data, is_failure_move=False)
            
            if move_success:
                send_date_str = date.today().strftime('%d/%m/%Y')
                send_time_str = datetime.now().strftime('%H:%M:%S')
                mark_video_as_sent(db_conn, origin_folder, send_date_str, send_time_str, 
                                   uploaded_video_id, db_table, db_key_psalm, db_key_verse, summary_data, target_lang_code)
                
                # Registrar operações pendentes no summary para correção posterior
                summary_data.setdefault("partial_uploads", []).append({
                    "video_id": uploaded_video_id,
                    "folder": origin_folder,
                    "language": target_lang_code,
                    "type": video_type_key,
                    "pending_operations": post_upload_operations["pending_operations"],
                    "playlist_id": target_playlist_id if target_playlist_id else None
                })
                
                logging.info(f"{item_log_prefix}Video marked as sent in DB despite partial failure. Pending operations will be retried later.")
                logging.info(f"{item_log_prefix}--- Single Upload Partially Successful (Quota Exceeded) ---")
            
            # Re-raise para que o script pare (quota excedida)
            raise
        
        # Se chegou aqui, todas as operações foram bem-sucedidas
        move_video_and_associated_files(video_to_upload, thumbnail_to_upload, subtitle_to_upload, 
                                        sended_dir, origin_folder, summary_data, is_failure_move=False)
        
        send_date_str = date.today().strftime('%d/%m/%Y')
        send_time_str = datetime.now().strftime('%H:%M:%S')
        mark_video_as_sent(db_conn, origin_folder, send_date_str, send_time_str, 
                           uploaded_video_id, db_table, db_key_psalm, db_key_verse, summary_data, target_lang_code)
        
        logging.info(f"{item_log_prefix}--- Single Upload Successful ---")
        return True
    else: # uploaded_video_id is None (upload failed for this specific video)
        summary_data["failed_uploads"] += 1
        logging.error(f"{item_log_prefix}Upload failed for video from folder: {origin_folder}.")
        # Determine if we should move to 'Failed' folder
        # Check if the error was a 'File Not Found' or if we want to retain failed files for debug
        # For 'Unexpected Error' like connection reset, it's good to move to 'Failed'
        last_error = summary_data["errors_encountered"][-1] if summary_data["errors_encountered"] else None
        
        should_move_to_failed = False
        if MOVE_FAILED_VIDEOS_TO_FAILED_FOLDER:
            if last_error and last_error[0].startswith(f"Video Upload ({video_to_upload.name})") and \
               last_error[1] not in ["File Not Found", "QuotaExceededError"]:
                should_move_to_failed = True
            elif not last_error: # Unknown reason for failure, default to moving it
                should_move_to_failed = True

        if should_move_to_failed:
            failed_target_dir = source_dir.parent / FAILED_FOLDER_NAME # Example: D:\Medias Blessed Quiz\Shorts\EN-US\Failed
            logging.info(f"{item_log_prefix}Moving failed video and associated files to '{failed_target_dir}'...")
            move_video_and_associated_files(video_to_upload, thumbnail_to_upload, subtitle_to_upload,
                                            failed_target_dir, origin_folder, summary_data, is_failure_move=True)
        else:
            logging.info(f"{item_log_prefix}Files NOT moved/marked for failed upload (due to configuration or error type).")

        logging.info(f"{item_log_prefix}--- Single Upload Failed ---")
        
        # Update progress manager on failure
        if progress_manager:
            progress_manager.complete_video_upload(success=False)
        
        return False

# --- New Summary Function ---
def generate_per_type_summary(summary_data: Dict[str, Any], video_types_config: Dict[str, Any]) -> Tuple[List[str], List[str]]:
    """Generates a formatted summary per video type."""
    log_messages = ["\n--- Analytical Summary by Video Type ---"]
    print_messages = [f"\n{ConsoleColors.BOLD}{ConsoleColors.HEADER}--- Analytical Summary by Video Type ---{ConsoleColors.ENDC}"]

    # Initialize stats
    per_type_stats: Dict[str, Dict[str, int]] = {
        key: {"success": 0, "failed": 0} for key in video_types_config
    }

    # Tally successes
    for upload in summary_data.get("successful_uploads_details", []):
        upload_type = upload.get("type")
        if upload_type in per_type_stats:
            per_type_stats[upload_type]["success"] += 1

    # Tally failures
    # This part infers failure type from error messages, especially the critical quota error
    for context, err_type, message in summary_data.get("errors_encountered", []):
        if "QuotaExceededError" in err_type:
            # Extract type from context like "Global (Processing Type: Quizzes)"
            match = re.search(r"Processing Type: (\w+)", context)
            if match:
                failed_type = match.group(1)
                if failed_type in per_type_stats:
                    per_type_stats[failed_type]["failed"] += 1
                    # Also increment the main failed counter if it wasn't already
                    if summary_data["failed_uploads"] < sum(v['failed'] for v in per_type_stats.values()):
                         summary_data["failed_uploads"] = sum(v['failed'] for v in per_type_stats.values())

    # Format output
    header = f"| {'Video Type':<20} | {'Success':^10} | {'Failed':^10} |"
    separator = f"|{'-'*22}|{'-'*12}|{'-'*12}|"
    log_messages.append(separator)
    log_messages.append(header)
    log_messages.append(separator)
    print_messages.append(f"{ConsoleColors.OKCYAN}{separator}{ConsoleColors.ENDC}")
    print_messages.append(f"{ConsoleColors.OKCYAN}{header}{ConsoleColors.ENDC}")
    print_messages.append(f"{ConsoleColors.OKCYAN}{separator}{ConsoleColors.ENDC}")

    for v_type, stats in per_type_stats.items():
        row = f"| {v_type:<20} | {stats['success']:^10} | {stats['failed']:^10} |"
        log_messages.append(row)
        print_messages.append(row)
    log_messages.append(separator)
    print_messages.append(f"{ConsoleColors.OKCYAN}{separator}{ConsoleColors.ENDC}")

    return log_messages, print_messages

# --- Rich Summary Generation (Synthetic & Analytical) ---
def generate_rich_summary(summary_data: Dict[str, Any], video_types_config: Dict[str, Any]):
    """Generates beautiful Rich-based summary with synthetic and analytical insights."""
    if not RICH_AVAILABLE:
        return generate_and_log_summary(summary_data)
    
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    # Calculate key metrics
    successful = summary_data.get("successful_uploads", 0)
    failed = summary_data.get("failed_uploads", 0)
    total_attempts = summary_data.get("total_videos_processed_attempts", 0)
    success_rate = (successful / total_attempts * 100) if total_attempts > 0 else 0
    
    # Calculate quota usage
    quota_used = summary_data.get("estimated_quota_used", 0)
    quota_limit = summary_data.get("quota_limit", DAILY_QUOTA_LIMIT)
    quota_percentage = (quota_used / quota_limit * 100) if quota_limit > 0 else 0
    
    # Calculate execution time
    duration_str = ""
    if summary_data.get("script_start_time") and summary_data.get("script_end_time"):
        duration = summary_data["script_end_time"] - summary_data["script_start_time"]
        total_seconds = duration.total_seconds()
        hours = int(total_seconds // 3600)
        minutes = int((total_seconds % 3600) // 60)
        seconds = int(total_seconds % 60)
        if hours > 0:
            duration_str = f"{hours}h {minutes}m {seconds}s"
        elif minutes > 0:
            duration_str = f"{minutes}m {seconds}s"
        else:
            duration_str = f"{seconds}s"
    
    # Create main summary table
    summary_table = Table(title=f"📊 RESUMO EXECUTIVO - {now_str}", show_header=True, header_style="bold magenta")
    summary_table.add_column("Métrica", style="cyan", no_wrap=True)
    summary_table.add_column("Valor", style="bold", justify="right")
    summary_table.add_column("Status", justify="center")
    
    # Add rows
    summary_table.add_row("Vídeos Enviados", str(successful), "✅" if successful > 0 else "⚠️")
    summary_table.add_row("Vídeos Falhados", str(failed), "❌" if failed > 0 else "✅")
    summary_table.add_row("Taxa de Sucesso", f"{success_rate:.1f}%", "✅" if success_rate >= 80 else "⚠️" if success_rate >= 50 else "❌")
    summary_table.add_row("Quota Usada", f"{quota_used:,}/{quota_limit:,} ({quota_percentage:.1f}%)", 
                         "⚠️" if quota_percentage > 80 else "✅")
    if duration_str:
        summary_table.add_row("Tempo de Execução", duration_str, "")
    
    # Status message
    final_status = summary_data.get("final_status_message", "Unknown")
    status_style = "bold green"
    if "HALTED" in final_status or "FAILED" in final_status:
        status_style = "bold red"
    elif "errors" in final_status.lower() or failed > 0:
        status_style = "bold yellow"
    
    console.print("\n")
    console.print(Panel(summary_table, border_style="blue"))
    console.print(f"\n[bold]Status Final:[/bold] [{status_style}]{final_status}[/{status_style}]")
    
    # Analytical insights
    if successful > 0 or failed > 0:
        insights_table = Table(title="🔍 ANÁLISE ANALÍTICA", show_header=True, header_style="bold cyan")
        insights_table.add_column("Insight", style="white")
        insights_table.add_column("Valor", style="yellow", justify="right")
        
        # Average videos per run (based on historical data)
        avg_videos = 6  # From log analysis
        insights_table.add_row("Média Histórica (por execução)", f"~{avg_videos} vídeos")
        
        # Quota efficiency
        if successful > 0:
            quota_per_video = quota_used / successful if successful > 0 else 0
            insights_table.add_row("Quota por Vídeo", f"{quota_per_video:.0f} unidades")
            videos_possible = int(quota_limit / quota_per_video) if quota_per_video > 0 else 0
            insights_table.add_row("Vídeos Possíveis (quota total)", f"~{videos_possible} vídeos")
        
        # Success rate analysis
        if success_rate >= 90:
            insights_table.add_row("Qualidade do Processamento", "Excelente (≥90%)")
        elif success_rate >= 70:
            insights_table.add_row("Qualidade do Processamento", "Boa (70-89%)")
        elif success_rate >= 50:
            insights_table.add_row("Qualidade do Processamento", "Moderada (50-69%)")
        else:
            insights_table.add_row("Qualidade do Processamento", "Necessita Atenção (<50%)")
        
        console.print("\n")
        console.print(Panel(insights_table, border_style="cyan"))
    
    # Detailed statistics (if any)
    if summary_data.get("successful_uploads_details"):
        details_table = Table(title="✅ VÍDEOS ENVIADOS COM SUCESSO", show_header=True, header_style="bold green")
        details_table.add_column("#", style="dim", width=3)
        details_table.add_column("Título", style="white", max_width=40)
        details_table.add_column("ID", style="cyan", width=12)
        details_table.add_column("Tipo", style="yellow", width=12)
        details_table.add_column("Idioma", style="magenta", width=8)
        
        for idx, item in enumerate(summary_data["successful_uploads_details"][:10], 1):  # Show max 10
            title = item.get("title", "Unknown")[:37] + "..." if len(item.get("title", "")) > 40 else item.get("title", "Unknown")
            details_table.add_row(
                str(idx),
                title,
                item.get("video_id", "N/A")[:11],
                item.get("type", "N/A"),
                item.get("language", "N/A")
            )
        
        if len(summary_data["successful_uploads_details"]) > 10:
            details_table.add_row("...", f"E mais {len(summary_data['successful_uploads_details']) - 10} vídeos", "", "", "")
        
        console.print("\n")
        console.print(Panel(details_table, border_style="green"))
    
    # Log to file (keep original logging)
    generate_and_log_summary(summary_data)

# --- Summary Generation (Original - for logging) ---
def generate_and_log_summary(summary_data: Dict[str, Any]):
    """Generates a formatted summary and logs/prints it (original version for file logging)."""
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    log_messages = [f"--- SCRIPT EXECUTION SUMMARY ({now_str}) ---"]
    
    # Only print to console if Rich is not available
    if not RICH_AVAILABLE:
        print_messages = [f"\n{ConsoleColors.BOLD}{ConsoleColors.HEADER}--- SCRIPT EXECUTION SUMMARY ({now_str}) ---{ConsoleColors.ENDC}"]
    else:
        print_messages = []  # Rich will handle console output

    # Status
    status_color = ConsoleColors.OKGREEN
    final_msg = summary_data['final_status_message']
    if "HALTED" in final_msg or "FAILED" in final_msg or summary_data["quota_exceeded_event"]:
        status_color = ConsoleColors.FAIL
    elif "interrupted" in final_msg or "errors" in final_msg or summary_data["failed_uploads"] > 0 or \
         summary_data["playlists_managed"]["failed"] > 0 or summary_data["playlists_managed"]["add_failed"] > 0 or \
         summary_data["thumbnails_set_failed"] > 0 or summary_data["subtitles_uploaded_failed"] > 0 or \
         summary_data["files_moved_failed"] > 0 or summary_data["db_updates_failed"] > 0 or \
         summary_data["files_moved_to_failed_folder_failed"] > 0: # Added new failure counter
        status_color = ConsoleColors.WARNING
        if "completed all planned operations" in final_msg: # Adjust if errors occurred
            final_msg = "Script completed with some errors during operations."


    log_messages.append(f"Overall Status: {final_msg}")
    print_messages.append(f"{ConsoleColors.BOLD}Overall Status:{ConsoleColors.ENDC} {status_color}{final_msg}{ConsoleColors.ENDC}")

    if summary_data["quota_exceeded_event"]:
        quota_msg = "IMPORTANT: YouTube API Quota was exceeded. Script halted further YouTube operations."
        log_messages.append(quota_msg)
        print_messages.append(f"{ConsoleColors.FAIL}{ConsoleColors.BOLD}{quota_msg}{ConsoleColors.ENDC}")

    # Timings
    if summary_data["script_start_time"] and summary_data["script_end_time"]:
        duration = summary_data["script_end_time"] - summary_data["script_start_time"]
        total_seconds = duration.total_seconds()
        minutes = int(total_seconds // 60)
        seconds = total_seconds % 60
        exec_time_str = f"{minutes} minutes and {seconds:.2f} seconds"
        log_messages.append(f"Script Start Time: {summary_data['script_start_time'].strftime('%Y-%m-%d %H:%M:%S')}")
        log_messages.append(f"Script End Time: {summary_data['script_end_time'].strftime('%Y-%m-%d %H:%M:%S')}")
        log_messages.append(f"Total Execution Time: {exec_time_str}")
        print_messages.append(f"{ConsoleColors.BOLD}Execution Time:{ConsoleColors.ENDC} {exec_time_str}")

    # Synchronizer Status
    sync_status_msg = summary_data['synchronizer_status']
    sync_color = ConsoleColors.OKBLUE
    if "FALHA" in sync_status_msg:
        sync_color = ConsoleColors.FAIL
    elif "sucesso" in sync_status_msg:
        sync_color = ConsoleColors.OKGREEN
    log_messages.append(f"\nPre-run Synchronizer Status: {sync_status_msg}")
    print_messages.append(f"\n{ConsoleColors.BOLD}Pre-run Synchronizer Status:{ConsoleColors.ENDC} {sync_color}{sync_status_msg}{ConsoleColors.ENDC}")


    # Quantitative Summary
    log_messages.append("\n--- Quantitative Summary ---")
    print_messages.append(f"\n{ConsoleColors.BOLD}{ConsoleColors.OKCYAN}--- Quantitative Summary ---{ConsoleColors.ENDC}")

    q_data = [
        ("Video Processing Attempts", summary_data["total_videos_processed_attempts"], ConsoleColors.OKBLUE),
        ("Successful Video Uploads", summary_data["successful_uploads"], ConsoleColors.OKGREEN if summary_data["successful_uploads"] > 0 else ConsoleColors.WARNING),
        ("Failed Video Uploads", summary_data["failed_uploads"], ConsoleColors.FAIL if summary_data["failed_uploads"] > 0 else ConsoleColors.OKGREEN),
        ("Playlists Created", summary_data["playlists_managed"]["created"], ConsoleColors.OKBLUE),
        ("Playlists Found", summary_data["playlists_managed"]["found"], ConsoleColors.OKBLUE),
        ("Playlists Management API Failures", summary_data["playlists_managed"]["failed"], ConsoleColors.FAIL if summary_data["playlists_managed"]["failed"] > 0 else ConsoleColors.OKGREEN),
        ("Videos Added to Playlists", summary_data["playlists_managed"]["added_to"], ConsoleColors.OKGREEN),
        ("Videos Failed to Add to Playlists", summary_data["playlists_managed"]["add_failed"], ConsoleColors.FAIL if summary_data["playlists_managed"]["add_failed"] > 0 else ConsoleColors.OKGREEN),
        ("Thumbnails Set Successfully", summary_data["thumbnails_set_success"], ConsoleColors.OKGREEN),
        ("Thumbnails Set Failed", summary_data["thumbnails_set_failed"], ConsoleColors.FAIL if summary_data["thumbnails_set_failed"] > 0 else ConsoleColors.OKGREEN),
        ("Subtitles Uploaded Successfully", summary_data["subtitles_uploaded_success"], ConsoleColors.OKGREEN),
        ("Subtitles Upload Failed", summary_data["subtitles_uploaded_failed"], ConsoleColors.FAIL if summary_data["subtitles_uploaded_failed"] > 0 else ConsoleColors.OKGREEN),
        ("File Sets Moved to Sended Folder Successfully", summary_data["files_moved_success"], ConsoleColors.OKGREEN), # Video + associated
        ("File Set Move to Sended Folder Failures", summary_data["files_moved_failed"], ConsoleColors.FAIL if summary_data["files_moved_failed"] > 0 else ConsoleColors.OKGREEN),
        ("File Sets Moved to Failed Folder Successfully", summary_data["files_moved_to_failed_folder_success"], ConsoleColors.OKGREEN), # Added
        ("File Set Move to Failed Folder Failures", summary_data["files_moved_to_failed_folder_failed"], ConsoleColors.FAIL if summary_data["files_moved_to_failed_folder_failed"] > 0 else ConsoleColors.OKGREEN), # Added
        ("DB Records Marked as Sent", summary_data["db_updates_success"], ConsoleColors.OKGREEN),
        ("DB Record Update Failures", summary_data["db_updates_failed"], ConsoleColors.FAIL if summary_data["db_updates_failed"] > 0 else ConsoleColors.OKGREEN),
    ]
    for label, value, default_color in q_data:
        log_messages.append(f"{label}: {value}")
        color = default_color
        # Override color for zero values on failure items
        if ("Failed" in label or "Failures" in label) and value == 0:
            color = ConsoleColors.OKGREEN
        elif ("Successful" in label or "Added" in label or "Set" in label or "Marked" in label) and value == 0 and "Attempts" not in label:
             color = ConsoleColors.WARNING # If 0 successes, it's a warning
        
        print_messages.append(f"{ConsoleColors.BOLD}{label}:{ConsoleColors.ENDC} {color}{value}{ConsoleColors.ENDC}")

    # Qualitative Summary - Successful Uploads
    if summary_data["successful_uploads_details"]:
        log_messages.append("\n--- Successful Uploads Details ---")
        print_messages.append(f"\n{ConsoleColors.BOLD}{ConsoleColors.OKGREEN}--- Successful Uploads Details ---{ConsoleColors.ENDC}")
        for item in summary_data["successful_uploads_details"]:
            msg = (f"- Title: '{item['title']}', ID: {item['video_id']}, Folder: {item['folder']}, "
                   f"Type: {item['type']}, Lang: {item['language']}, Scheduled: {item['schedule_time']}")
            log_messages.append(msg)
            print_messages.append(f"{ConsoleColors.OKGREEN}{msg}{ConsoleColors.ENDC}")
    elif summary_data["total_videos_processed_attempts"] > 0 : # Only if attempts were made
        log_messages.append("\nNo videos were successfully uploaded in this run.")
        print_messages.append(f"\n{ConsoleColors.WARNING}No videos were successfully uploaded in this run.{ConsoleColors.ENDC}")

    # Qualitative Summary - Errors
    if summary_data["errors_encountered"]:
        log_messages.append("\n--- Errors Encountered During Run ---")
        print_messages.append(f"\n{ConsoleColors.BOLD}{ConsoleColors.FAIL}--- Errors Encountered During Run ---{ConsoleColors.ENDC}")
        for context, err_type, message in summary_data["errors_encountered"]:
            # Truncate long messages for console, full in log
            console_message = message[:250] + "..." if len(message) > 250 else message
            msg_log = f"- Context: {context}, Type: {err_type}, Message: {message}"
            msg_print = f"- Context: {context}, Type: {err_type}, Message: {console_message}"
            log_messages.append(msg_log)
            print_messages.append(f"{ConsoleColors.FAIL}{msg_print}{ConsoleColors.ENDC}")
    elif not summary_data["quota_exceeded_event"] and summary_data["total_videos_processed_attempts"] > 0:
        log_messages.append("\nNo specific operational errors recorded during the run.")
        print_messages.append(f"\n{ConsoleColors.OKGREEN}No specific operational errors recorded during the run.{ConsoleColors.ENDC}")

    # V25: Sanitization and Auto-Fix Statistics
    sanitize_stats = summary_data.get("sanitize_stats", {})
    auto_fix_stats = summary_data.get("auto_fix_stats", {})
    
    if sanitize_stats or auto_fix_stats:
        log_messages.append("\n--- V25: Sanitization and Auto-Fix Statistics ---")
        print_messages.append(f"\n{ConsoleColors.BOLD}{ConsoleColors.OKCYAN}--- V25: Sanitization and Auto-Fix Statistics ---{ConsoleColors.ENDC}")
        
        # Pre-processing stats
        if sanitize_stats.get("pre"):
            pre_stats = sanitize_stats["pre"]
            log_messages.append(f"\nPRE-PROCESSING Sanitization:")
            log_messages.append(f"  - Videos checked: {pre_stats.get('videos_checked', 0)}")
            log_messages.append(f"  - Videos fixed in playlist: {pre_stats.get('videos_fixed_in_playlist', 0)}")
            log_messages.append(f"  - Orphaned files found: {pre_stats.get('orphaned_files_found', 0)}")
            log_messages.append(f"  - Orphaned DB entries found: {pre_stats.get('orphaned_db_entries_found', 0)}")
            print_messages.append(f"{ConsoleColors.OKCYAN}PRE-PROCESSING: {pre_stats.get('videos_checked', 0)} checked, {pre_stats.get('videos_fixed_in_playlist', 0)} fixed in playlist{ConsoleColors.ENDC}")
        
        if auto_fix_stats.get("pre"):
            pre_fix = auto_fix_stats["pre"]
            log_messages.append(f"\nPRE-PROCESSING Auto-Fix:")
            log_messages.append(f"  - Partial uploads found: {pre_fix.get('partial_uploads_found', 0)}")
            log_messages.append(f"  - Partial uploads fixed: {pre_fix.get('partial_uploads_fixed', 0)}")
            log_messages.append(f"  - Partial uploads failed: {pre_fix.get('partial_uploads_failed', 0)}")
            print_messages.append(f"{ConsoleColors.OKCYAN}PRE-PROCESSING Auto-Fix: {pre_fix.get('partial_uploads_found', 0)} found, {pre_fix.get('partial_uploads_fixed', 0)} fixed{ConsoleColors.ENDC}")
        
        # Post-processing stats
        if sanitize_stats.get("post"):
            post_stats = sanitize_stats["post"]
            log_messages.append(f"\nPOST-PROCESSING Sanitization:")
            log_messages.append(f"  - Videos checked: {post_stats.get('videos_checked', 0)}")
            log_messages.append(f"  - Videos fixed in playlist: {post_stats.get('videos_fixed_in_playlist', 0)}")
            log_messages.append(f"  - Orphaned files found: {post_stats.get('orphaned_files_found', 0)}")
            log_messages.append(f"  - Orphaned DB entries found: {post_stats.get('orphaned_db_entries_found', 0)}")
            print_messages.append(f"{ConsoleColors.OKCYAN}POST-PROCESSING: {post_stats.get('videos_checked', 0)} checked, {post_stats.get('videos_fixed_in_playlist', 0)} fixed in playlist{ConsoleColors.ENDC}")
        
        if auto_fix_stats.get("post"):
            post_fix = auto_fix_stats["post"]
            log_messages.append(f"\nPOST-PROCESSING Auto-Fix:")
            log_messages.append(f"  - Partial uploads found: {post_fix.get('partial_uploads_found', 0)}")
            log_messages.append(f"  - Partial uploads fixed: {post_fix.get('partial_uploads_fixed', 0)}")
            log_messages.append(f"  - Partial uploads failed: {post_fix.get('partial_uploads_failed', 0)}")
            print_messages.append(f"{ConsoleColors.OKCYAN}POST-PROCESSING Auto-Fix: {post_fix.get('partial_uploads_found', 0)} found, {post_fix.get('partial_uploads_fixed', 0)} fixed{ConsoleColors.ENDC}")
    else:
        log_messages.append("\n--- V25: Sanitization and Auto-Fix ---")
        print_messages.append(f"\n{ConsoleColors.OKGREEN}--- V25: Sanitization and Auto-Fix ---{ConsoleColors.ENDC}")
        log_messages.append("No sanitization or auto-fix operations performed.")
        print_messages.append(f"{ConsoleColors.OKGREEN}No sanitization or auto-fix operations performed.{ConsoleColors.ENDC}")

    # V25: Video Validation and Cleaning Statistics
    validation_stats = summary_data.get("validation_stats", {})
    
    if validation_stats:
        log_messages.append("\n--- V25: Video Validation and Cleaning Statistics ---")
        print_messages.append(f"\n{ConsoleColors.BOLD}{ConsoleColors.OKCYAN}--- V25: Video Validation and Cleaning Statistics ---{ConsoleColors.ENDC}")
        
        # Pre-processing stats
        if validation_stats.get("pre"):
            pre_val = validation_stats["pre"]
            log_messages.append(f"\nPRE-PROCESSING Validation:")
            log_messages.append(f"  - Videos checked: {pre_val.get('videos_checked', 0)}")
            log_messages.append(f"  - Videos valid: {pre_val.get('videos_valid', 0)}")
            log_messages.append(f"  - Videos defective: {pre_val.get('videos_defective', 0)}")
            log_messages.append(f"  - Videos deleted: {pre_val.get('videos_deleted', 0)}")
            log_messages.append(f"  - Videos marked for regeneration: {pre_val.get('videos_marked_for_regen', 0)}")
            print_messages.append(f"{ConsoleColors.OKCYAN}PRE-PROCESSING: {pre_val.get('videos_checked', 0)} checked, {pre_val.get('videos_defective', 0)} defective, {pre_val.get('videos_deleted', 0)} deleted{ConsoleColors.ENDC}")
        
        # Post-processing stats
        if validation_stats.get("post"):
            post_val = validation_stats["post"]
            log_messages.append(f"\nPOST-PROCESSING Validation:")
            log_messages.append(f"  - Videos checked: {post_val.get('videos_checked', 0)}")
            log_messages.append(f"  - Videos valid: {post_val.get('videos_valid', 0)}")
            log_messages.append(f"  - Videos defective: {post_val.get('videos_defective', 0)}")
            log_messages.append(f"  - Videos deleted: {post_val.get('videos_deleted', 0)}")
            log_messages.append(f"  - Videos marked for regeneration: {post_val.get('videos_marked_for_regen', 0)}")
            print_messages.append(f"{ConsoleColors.OKCYAN}POST-PROCESSING: {post_val.get('videos_checked', 0)} checked, {post_val.get('videos_defective', 0)} defective, {post_val.get('videos_deleted', 0)} deleted{ConsoleColors.ENDC}")
        
        # Total summary
        total_deleted = summary_data.get("videos_deleted", 0)
        total_marked = summary_data.get("videos_marked_for_regeneration", 0)
        if total_deleted > 0 or total_marked > 0:
            log_messages.append(f"\nTOTAL: {total_deleted} videos deleted, {total_marked} marked for regeneration")
            print_messages.append(f"{ConsoleColors.WARNING}TOTAL: {total_deleted} videos deleted, {total_marked} marked for regeneration{ConsoleColors.ENDC}")
    else:
        log_messages.append("\n--- V25: Video Validation and Cleaning ---")
        print_messages.append(f"\n{ConsoleColors.OKGREEN}--- V25: Video Validation and Cleaning ---{ConsoleColors.ENDC}")
        log_messages.append("No video validation performed.")
        print_messages.append(f"{ConsoleColors.OKGREEN}No video validation performed.{ConsoleColors.ENDC}")

    # Partial Uploads Section
    if summary_data.get("partial_uploads"):
        log_messages.append("\n--- Partial Uploads (Require Manual Fix) ---")
        print_messages.append(f"\n{ConsoleColors.BOLD}{ConsoleColors.WARNING}--- Partial Uploads (Require Manual Fix) ---{ConsoleColors.ENDC}")
        for partial in summary_data["partial_uploads"]:
            video_id = partial.get("video_id", "UNKNOWN")
            folder = partial.get("folder", "UNKNOWN")
            pending_ops = ", ".join(partial.get("pending_operations", []))
            playlist_id = partial.get("playlist_id", "UNKNOWN")
            log_msg = f"- Video ID: {video_id}, Folder: {folder}, Pending Operations: {pending_ops}, Playlist ID: {playlist_id}"
            log_messages.append(log_msg)
            print_messages.append(f"{ConsoleColors.WARNING}{log_msg}{ConsoleColors.ENDC}")
            fix_cmd = f"python fix_partial_uploads.py --video-id {video_id} --playlist-id {playlist_id}"
            print_messages.append(f"{ConsoleColors.WARNING}  Fix command: {fix_cmd}{ConsoleColors.ENDC}")
        log_messages.append("\nNote: These videos were uploaded successfully but post-upload operations failed due to quota.")
        log_messages.append("Run the fix command above after quota resets to complete the operations.")
    else:
        log_messages.append("\n--- Partial Uploads ---")
        print_messages.append(f"\n{ConsoleColors.OKGREEN}--- Partial Uploads ---{ConsoleColors.ENDC}")
        log_messages.append("No partial uploads.")
        print_messages.append(f"{ConsoleColors.OKGREEN}No partial uploads.{ConsoleColors.ENDC}")

    # X Uploader Status
    x_status_msg = summary_data['x_uploader_status']
    x_color = ConsoleColors.OKBLUE
    if "Failed" in x_status_msg or "non-zero" in x_status_msg or "not found" in x_status_msg:
        x_color = ConsoleColors.FAIL
    elif "Successfully" in x_status_msg:
        x_color = ConsoleColors.OKGREEN
    
    log_messages.append(f"\nX (Twitter) Uploader Status: {x_status_msg}")
    print_messages.append(f"\n{ConsoleColors.BOLD}X (Twitter) Uploader Status:{ConsoleColors.ENDC} {x_color}{x_status_msg}{ConsoleColors.ENDC}")

    # V25: Complete Validation Statistics (all published videos)
    complete_validation = summary_data.get("complete_validation", {})
    
    if complete_validation:
        log_messages.append("\n--- V25: Complete Validation of All Published Videos ---")
        print_messages.append(f"\n{ConsoleColors.BOLD}{ConsoleColors.OKCYAN}--- V25: Complete Validation of All Published Videos ---{ConsoleColors.ENDC}")
        
        # Dry-run phase
        if complete_validation.get("dry_run"):
            dryrun = complete_validation["dry_run"]
            log_messages.append(f"\nPHASE 1 - DRY-RUN (No Deletion):")
            log_messages.append(f"  - Total videos found: {dryrun.get('total_videos_found', 0)}")
            log_messages.append(f"  - Videos validated: {dryrun.get('videos_validated', 0)}")
            log_messages.append(f"  - Videos valid: {dryrun.get('videos_valid', 0)}")
            log_messages.append(f"  - Videos defective: {dryrun.get('videos_defective', 0)}")
            print_messages.append(f"{ConsoleColors.OKCYAN}PHASE 1 (DRY-RUN): {dryrun.get('total_videos_found', 0)} encontrados, {dryrun.get('videos_defective', 0)} defeituosos (não deletados){ConsoleColors.ENDC}")
        
        # Complete phase
        if complete_validation.get("complete"):
            complete = complete_validation["complete"]
            log_messages.append(f"\nPHASE 2 - COMPLETE (With Deletion):")
            log_messages.append(f"  - Total videos found: {complete.get('total_videos_found', 0)}")
            log_messages.append(f"  - Videos validated: {complete.get('videos_validated', 0)}")
            log_messages.append(f"  - Videos valid: {complete.get('videos_valid', 0)}")
            log_messages.append(f"  - Videos defective: {complete.get('videos_defective', 0)}")
            log_messages.append(f"  - Videos deleted: {complete.get('videos_deleted', 0)}")
            log_messages.append(f"  - Videos marked for regeneration: {complete.get('videos_marked_for_regen', 0)}")
            log_messages.append(f"  - Videos not in database: {complete.get('videos_not_in_db', 0)}")
            print_messages.append(f"{ConsoleColors.OKCYAN}PHASE 2 (COMPLETE): {complete.get('total_videos_found', 0)} encontrados, {complete.get('videos_defective', 0)} defeituosos, {complete.get('videos_deleted', 0)} deletados{ConsoleColors.ENDC}")
            
            # List defective videos if any
            defective_list = complete.get('defective_videos_details', [])
            if defective_list:
                log_messages.append(f"\nDefective Videos Details ({len(defective_list)}):")
                for idx, video in enumerate(defective_list[:10], 1):  # Mostrar apenas os 10 primeiros
                    log_messages.append(f"  {idx}. {video.get('video_id')} - {video.get('title', 'Unknown')[:50]}: {', '.join(video.get('issues', []))}")
                if len(defective_list) > 10:
                    log_messages.append(f"  ... and {len(defective_list) - 10} more (see log for details)")
    else:
        log_messages.append("\n--- V25: Complete Validation ---")
        print_messages.append(f"\n{ConsoleColors.OKGREEN}--- V25: Complete Validation ---{ConsoleColors.ENDC}")
        log_messages.append("Complete validation not performed.")
        print_messages.append(f"{ConsoleColors.OKGREEN}Complete validation not performed.{ConsoleColors.ENDC}")

    # --- Add the new Analytical Summary ---
    if summary_data["total_videos_processed_attempts"] > 0:
        analytical_logs, analytical_prints = generate_per_type_summary(summary_data, VIDEO_TYPES)
        log_messages.extend(analytical_logs)
        print_messages.extend(analytical_prints)

    log_messages.append("--- END OF SUMMARY ---")
    print_messages.append(f"{ConsoleColors.BOLD}{ConsoleColors.HEADER}--- END OF SUMMARY ---{ConsoleColors.ENDC}")

    # Log to file
    for msg in log_messages:
        level = logging.INFO
        if "IMPORTANT:" in msg or "HALTED" in msg or "FAILED" in msg or "Errors Encountered" in msg or "CRITICAL" in msg:
            level = logging.CRITICAL
        elif "WARNING" in msg or "Warning" in msg:
            level = logging.WARNING
        logging.log(level, msg.replace(ConsoleColors.BOLD, "").replace(ConsoleColors.ENDC, "")) # Remove colors for log

    # Print to console
    for p_msg in print_messages:
        print(p_msg)

def process_quizzes_only_uploads(youtube_service: build, db_conn: sqlite3.Connection, summary_data: Dict[str, Any]) -> None:
    """
    Orchestration logic to find and upload only videos of the "Quizzes" type.
    Uploads them interleaved between languages.
    """
    logging.info(f"--- Executing 'Quizzes Only' Upload Process ---")
    print(f"'''{ConsoleColors.OKCYAN}--- Starting exclusive upload process for Quizzes ---{ConsoleColors.ENDC}'''")
 
    video_type_key = "Quizzes"
    config = VIDEO_TYPES.get(video_type_key)
 
    if not config or not config.get("enabled"):
        logging.warning(f"Video type '{video_type_key}' is not configured or is disabled. Aborting.")
        print(f"'''{ConsoleColors.FAIL}Configuration for '{video_type_key}' not found or disabled.{ConsoleColors.ENDC}'''")
        return
 
    # Prepare Playlists for all relevant languages
    logging.info("--- Preparing Playlists for Quizzes ---")
    for lang_code, lang_config in config.get("languages", {}).items():
        playlist_name = lang_config.get("playlist_name")
        if playlist_name:
            playlist_id = get_or_create_playlist(youtube_service, playlist_name, summary_data)
            if playlist_id: VIDEO_TYPES[video_type_key]["languages"].get(lang_code, {})["playlist_id"] = playlist_id
            else:
                logging.error(f"Could not get/create playlist for {lang_code}. Videos for this language won't be added to a playlist.")
 
    languages_to_process = list(config.get("languages", {}).keys())
    logging.info(f"Languages to process in round-robin: {languages_to_process}")
 
    # Map eligible videos once at the beginning
    eligible_by_lang: Dict[str, List[Path]] = {
        lang: find_eligible_folders(config["languages"].get(lang).get("source_path"), config["languages"].get(lang).get("sended_path").name)
        for lang in languages_to_process
    }

    for lang, videos in eligible_by_lang.items():
        if not videos:
            logging.warning(f"No eligible videos found for language '{lang}' at the start. This language will be skipped.")
            print(f"'''{ConsoleColors.WARNING}WARNING: No eligible videos found for '{lang}'. This language will be skipped.{ConsoleColors.ENDC}'''")
 
    while any(eligible_by_lang.values()):
        for lang_code in languages_to_process:
            if eligible_by_lang[lang_code]:
                item_log_prefix = f"[Quizzes Only - {lang_code}] "
                print(f"'''\n{ConsoleColors.OKCYAN}{item_log_prefix}Selecting next video for {lang_code}...{ConsoleColors.ENDC}'''")
 
                upload_succeeded = process_single_upload_for_type_lang(
                    youtube_service, db_conn, video_type_key, config,
                    lang_code, None, item_log_prefix, summary_data
                )
 
                if upload_succeeded:
                    eligible_by_lang[lang_code] = find_eligible_folders(config["languages"].get(lang_code).get("source_path"), config["languages"].get(lang_code).get("sended_path").name)
                    time.sleep(10)
                else:
                    logging.warning(f"Upload for {lang_code} failed. Removing it from the current cycle to avoid repetitions.")
                    eligible_by_lang[lang_code] = []
 
    logging.info("--- Exclusive quiz upload process completed. ---")
    print(f"'''{ConsoleColors.OKGREEN}--- Exclusive quiz upload process completed. ---{ConsoleColors.ENDC}'''")

# ===================================================================================
# --- V25: SANEAMENTO E CORREÇÃO AUTOMÁTICA ---
# ===================================================================================

# ===================================================================================
# --- V25: VALIDAÇÃO E LIMPEZA DE VÍDEOS DEFEITUOSOS ---
# ===================================================================================

def get_video_details(youtube_service: build, video_id: str) -> Optional[Dict[str, Any]]:
    """
    Obtém detalhes completos de um vídeo do YouTube.
    Retorna None se o vídeo não existir ou houver erro.
    """
    try:
        request = youtube_service.videos().list(
            part="snippet,contentDetails,status",
            id=video_id
        )
        response = request.execute()
        items = response.get("items", [])
        if items:
            return items[0]
        return None
    except HttpError as e:
        logging.warning(f"Error getting video details for {video_id}: {e}")
        return None
    except Exception as e:
        logging.warning(f"Unexpected error getting video details: {e}")
        return None

def get_video_captions(youtube_service: build, video_id: str, summary_data: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
    """
    Obtém lista de legendas/captions de um vídeo.
    Retorna lista vazia se não houver legendas ou houver erro.
    """
    try:
        if summary_data:
            check_quota_before_operation('captions_list', summary_data)
        
        request = youtube_service.captions().list(
            part="snippet",
            videoId=video_id
        )
        response = request.execute()
        
        if summary_data:
            record_quota_usage('captions_list', summary_data)
        
        return response.get("items", [])
    except HttpError as e:
        # Vídeo pode não ter legendas, não é necessariamente um erro
        if e.resp.status == 404:
            logging.debug(f"Video {video_id} has no captions (404)")
        else:
            logging.warning(f"Error getting captions for {video_id}: {e}")
        return []
    except Exception as e:
        logging.warning(f"Unexpected error getting captions: {e}")
        return []

def validate_video_quality(youtube_service: build, video_id: str, 
                           expected_title_pattern: Optional[str] = None,
                           require_captions: bool = True,
                           summary_data: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """
    Valida a qualidade e legibilidade de um vídeo no YouTube.
    
    Verifica:
    - Se o vídeo existe
    - Se tem título adequado
    - Se tem legendas (se requerido)
    - Se o vídeo está acessível (não removido/privado)
    
    Args:
        youtube_service: Serviço autenticado do YouTube
        video_id: ID do vídeo a validar
        expected_title_pattern: Padrão esperado no título (opcional)
        require_captions: Se True, exige que o vídeo tenha legendas
        summary_data: Dicionário de dados de resumo (opcional, para rastreamento de quota)
    
    Returns:
        Dict com:
        - is_valid: bool - Se o vídeo está válido
        - issues: List[str] - Lista de problemas encontrados
        - details: Dict - Detalhes do vídeo
    """
    validation_result = {
        "is_valid": True,
        "issues": [],
        "details": {}
    }
    
    log_prefix = f"[VALIDATE {video_id}]"
    
    # Criar um summary_data temporário se não fornecido (para rastreamento de quota)
    temp_summary = summary_data if summary_data else {}
    
    # 1. Verificar se o vídeo existe e obter detalhes
    video_details = get_video_details(youtube_service, video_id, temp_summary)
    if not video_details:
        validation_result["is_valid"] = False
        validation_result["issues"].append("Video não existe ou não foi encontrado")
        logging.warning(f"{log_prefix} Video not found")
        return validation_result
    
    snippet = video_details.get("snippet", {})
    status = video_details.get("status", {})
    content_details = video_details.get("contentDetails", {})
    
    validation_result["details"] = {
        "title": snippet.get("title", ""),
        "description": snippet.get("description", ""),
        "privacy_status": status.get("privacyStatus", ""),
        "upload_status": status.get("uploadStatus", ""),
        "duration": content_details.get("duration", ""),
        "definition": content_details.get("definition", ""),  # hd ou sd
    }
    
    # 2. Verificar se o vídeo está acessível (não removido/privado indevidamente)
    privacy_status = status.get("privacyStatus", "")
    upload_status = status.get("uploadStatus", "")
    
    if upload_status == "deleted":
        validation_result["is_valid"] = False
        validation_result["issues"].append("Video foi deletado do YouTube")
        logging.warning(f"{log_prefix} Video was deleted")
        return validation_result
    
    if upload_status == "failed":
        validation_result["is_valid"] = False
        validation_result["issues"].append("Upload do vídeo falhou")
        logging.warning(f"{log_prefix} Video upload failed")
        return validation_result
    
    if upload_status == "rejected":
        validation_result["is_valid"] = False
        validation_result["issues"].append("Vídeo foi rejeitado pelo YouTube")
        logging.warning(f"{log_prefix} Video was rejected")
        return validation_result
    
    # 3. Verificar título
    title = snippet.get("title", "")
    if not title or len(title.strip()) == 0:
        validation_result["is_valid"] = False
        validation_result["issues"].append("Vídeo não tem título")
        logging.warning(f"{log_prefix} Video has no title")
    elif expected_title_pattern and expected_title_pattern.lower() not in title.lower():
        validation_result["is_valid"] = False
        validation_result["issues"].append(f"Título não contém padrão esperado: {expected_title_pattern}")
        logging.warning(f"{log_prefix} Title doesn't match expected pattern")
    
    # 4. Verificar legendas (se requerido)
    if require_captions:
        captions = get_video_captions(youtube_service, video_id, temp_summary)
        if not captions:
            validation_result["is_valid"] = False
            validation_result["issues"].append("Vídeo não tem legendas")
            logging.warning(f"{log_prefix} Video has no captions")
        else:
            # Verificar se há legendas em português ou inglês (ou idioma esperado)
            has_valid_caption = False
            for caption in captions:
                caption_lang = caption.get("snippet", {}).get("language", "")
                if caption_lang in ["pt", "pt-BR", "en", "en-US", "es", "es-ES"]:
                    has_valid_caption = True
                    break
            if not has_valid_caption:
                validation_result["is_valid"] = False
                validation_result["issues"].append("Vídeo não tem legendas em idioma válido (pt/en/es)")
                logging.warning(f"{log_prefix} Video has no valid language captions")
    
    # 5. Verificar qualidade de vídeo (HD vs SD)
    definition = content_details.get("definition", "")
    if definition == "sd":
        validation_result["issues"].append("Vídeo está em qualidade SD (não crítico)")
        logging.info(f"{log_prefix} Video is SD quality (not critical)")
    
    # 6. Verificar duração (vídeos muito curtos ou muito longos podem ser problemáticos)
    duration = content_details.get("duration", "")
    # A duração está no formato ISO 8601 (ex: PT1M30S)
    # Por enquanto, apenas registramos, não invalidamos
    
    if validation_result["is_valid"]:
        logging.info(f"{log_prefix} Video validation passed")
    else:
        logging.warning(f"{log_prefix} Video validation failed. Issues: {', '.join(validation_result['issues'])}")
    
    return validation_result

def delete_video_from_youtube(youtube_service: build, video_id: str, summary_data: Dict[str, Any]) -> bool:
    """
    Deleta permanentemente um vídeo do YouTube.
    
    Args:
        youtube_service: Serviço autenticado do YouTube
        video_id: ID do vídeo a deletar
        summary_data: Dicionário de dados de resumo
    
    Returns:
        True se deletado com sucesso, False caso contrário
    """
    log_prefix = f"[DELETE {video_id}]"
    logging.warning(f"{log_prefix} Attempting to DELETE video from YouTube permanently")
    
    try:
        # Verificar quota antes de deletar
        check_quota_before_operation('video_delete', summary_data)
        
        request = youtube_service.videos().delete(id=video_id)
        request.execute()
        
        logging.warning(f"{log_prefix} Video DELETED successfully from YouTube")
        record_quota_usage('video_delete', summary_data)
        summary_data.setdefault("videos_deleted", 0)
        summary_data["videos_deleted"] += 1
        return True
        
    except HttpError as e:
        is_quota, quota_detail_msg = _is_youtube_quota_exceeded_error(e)
        if is_quota:
            logging.error(f"{log_prefix} Quota exceeded while deleting video: {quota_detail_msg}")
            raise QuotaExceededError(f"YouTube API Quota Exceeded while deleting video {video_id}")
        
        is_perm, perm_detail_msg = _is_insufficient_permissions_error(e)
        if is_perm:
            logging.error(f"{log_prefix} Insufficient permissions to delete video: {perm_detail_msg}")
            raise InsufficientPermissionsError(f"Insufficient permissions to delete video {video_id}")
        
        logging.error(f"{log_prefix} Error deleting video: {e}")
        summary_data.setdefault("videos_delete_failed", 0)
        summary_data["videos_delete_failed"] += 1
        return False
        
    except Exception as e:
        logging.error(f"{log_prefix} Unexpected error deleting video: {e}", exc_info=True)
        summary_data.setdefault("videos_delete_failed", 0)
        summary_data["videos_delete_failed"] += 1
        return False

def mark_video_for_regeneration(db_conn: sqlite3.Connection, video_id: str, 
                                db_table: str, db_key_column_psalm: str, 
                                db_key_column_verse: str, psalm_num: str, 
                                verse_num: str, summary_data: Dict[str, Any]) -> bool:
    """
    Marca um vídeo no banco de dados para ser regenerado no futuro.
    Remove a marcação de 'enviado' e limpa o video_id_youtube.
    
    Args:
        db_conn: Conexão com o banco de dados
        video_id: ID do vídeo (para referência no log)
        db_table: Nome da tabela
        db_key_column_psalm: Coluna de chave do salmo
        db_key_column_verse: Coluna de chave do versículo
        psalm_num: Número do salmo
        verse_num: Número do versículo
        summary_data: Dicionário de dados de resumo
    
    Returns:
        True se atualizado com sucesso, False caso contrário
    """
    log_prefix = f"[MARK FOR REGEN {video_id}]"
    logging.info(f"{log_prefix} Marking video for regeneration in DB: Psalm {psalm_num}, Verse {verse_num}")
    
    try:
        cursor = db_conn.cursor()
        
        # Limpar campos de envio para permitir regeneração
        query = f"""
            UPDATE {db_table} 
            SET {DB_COLUMN_SENT_DATE} = NULL,
                {DB_COLUMN_SENT_TIME} = NULL,
                video_id_youtube = NULL
            WHERE {db_key_column_psalm} = ? AND {db_key_column_verse} = ?
        """
        
        cursor.execute(query, (psalm_num, verse_num))
        db_conn.commit()
        
        if cursor.rowcount > 0:
            logging.info(f"{log_prefix} Successfully marked video for regeneration")
            summary_data.setdefault("videos_marked_for_regeneration", 0)
            summary_data["videos_marked_for_regeneration"] += 1
            return True
        else:
            logging.warning(f"{log_prefix} No row found to update in {db_table}")
            return False
            
    except sqlite3.Error as e:
        logging.error(f"{log_prefix} Database error: {e}", exc_info=True)
        summary_data.setdefault("videos_mark_regen_failed", 0)
        summary_data["videos_mark_regen_failed"] += 1
        return False
    except Exception as e:
        logging.error(f"{log_prefix} Unexpected error: {e}", exc_info=True)
        summary_data.setdefault("videos_mark_regen_failed", 0)
        summary_data["videos_mark_regen_failed"] += 1
        return False

def validate_and_clean_defective_videos(youtube_service: Optional[build], db_conn: sqlite3.Connection,
                                       summary_data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Valida todos os vídeos enviados e remove/limpa vídeos defeituosos.
    
    Processo:
    1. Busca todos os vídeos marcados como enviados no banco
    2. Valida cada vídeo no YouTube
    3. Se defeituoso: deleta do YouTube e marca para regeneração no banco
    
    Args:
        youtube_service: Serviço autenticado do YouTube
        db_conn: Conexão com o banco de dados
        summary_data: Dicionário de dados de resumo
    
    Returns:
        Dict com estatísticas da validação e limpeza
    """
    validation_stats = {
        "videos_checked": 0,
        "videos_valid": 0,
        "videos_defective": 0,
        "videos_deleted": 0,
        "videos_marked_for_regen": 0,
        "errors": []
    }
    
    log_prefix = "[VALIDATE & CLEAN]"
    logging.info(f"{log_prefix} Starting validation and cleaning of defective videos...")
    print(f"{ConsoleColors.OKCYAN}{ConsoleColors.BOLD}{log_prefix} Iniciando validação e limpeza de vídeos defeituosos...{ConsoleColors.ENDC}")
    
    if not youtube_service:
        logging.warning(f"{log_prefix} YouTube service not available. Skipping validation.")
        return validation_stats
    
    try:
        cursor = db_conn.cursor()
        
        # Para cada tipo de vídeo configurado
        for video_type_key, video_type_config in VIDEO_TYPES.items():
            if not video_type_config.get("enabled", False):
                continue
            
            db_table = video_type_config.get("db_table")
            if not db_table:
                continue
            
            db_key_psalm = video_type_config.get("db_key_column_psalm", DB_DEFAULT_KEY_COLUMN_PSALM)
            db_key_verse = video_type_config.get("db_key_column_verse", DB_KEY_COLUMN_VERSE)
            
            # Verificar se a tabela existe e tem as colunas necessárias
            try:
                cursor.execute(f"PRAGMA table_info({db_table});")
                columns_info = cursor.fetchall()
                columns = [col[1] for col in columns_info]
                
                required_cols = [DB_COLUMN_SENT_DATE, "video_id_youtube", db_key_psalm, db_key_verse]
                if not all(col in columns for col in required_cols):
                    logging.warning(f"{log_prefix} Table {db_table} missing required columns. Skipping.")
                    continue
            except sqlite3.Error as e:
                logging.warning(f"{log_prefix} Error checking table {db_table}: {e}. Skipping.")
                continue
            
            # Buscar todos os vídeos enviados
            query = f"""
                SELECT {db_key_psalm}, {db_key_verse}, video_id_youtube, {DB_COLUMN_SENT_DATE}
                FROM {db_table}
                WHERE video_id_youtube IS NOT NULL AND video_id_youtube != ''
                AND {DB_COLUMN_SENT_DATE} IS NOT NULL AND {DB_COLUMN_SENT_DATE} != ''
            """
            
            try:
                cursor.execute(query)
                sent_videos = cursor.fetchall()
                
                logging.info(f"{log_prefix} Found {len(sent_videos)} sent videos in {db_table} to validate")
                
                for row in sent_videos:
                    psalm_num = str(row[0])
                    verse_num = str(row[1])
                    video_id = row[2]
                    
                    validation_stats["videos_checked"] += 1
                    
                    logging.info(f"{log_prefix} Validating video {video_id} (Psalm {psalm_num}, Verse {verse_num})")
                    
                    # Validar vídeo
                    validation_result = validate_video_quality(
                        youtube_service, 
                        video_id,
                        require_captions=True,
                        summary_data=summary_data
                    )
                    
                    if validation_result["is_valid"]:
                        validation_stats["videos_valid"] += 1
                        logging.info(f"{log_prefix} Video {video_id} is VALID")
                    else:
                        validation_stats["videos_defective"] += 1
                        issues = ", ".join(validation_result["issues"])
                        logging.warning(f"{log_prefix} Video {video_id} is DEFECTIVE. Issues: {issues}")
                        
                        # Deletar vídeo do YouTube
                        if delete_video_from_youtube(youtube_service, video_id, summary_data):
                            validation_stats["videos_deleted"] += 1
                            
                            # Marcar para regeneração no banco
                            if mark_video_for_regeneration(
                                db_conn, video_id, db_table, 
                                db_key_psalm, db_key_verse,
                                psalm_num, verse_num, summary_data
                            ):
                                validation_stats["videos_marked_for_regen"] += 1
                                logging.info(f"{log_prefix} Video {video_id} marked for regeneration")
                            else:
                                validation_stats["errors"].append(f"Failed to mark {video_id} for regeneration")
                            
                            time.sleep(2)  # Rate limiting entre operações
                        else:
                            validation_stats["errors"].append(f"Failed to delete {video_id} from YouTube")
                            
            except sqlite3.Error as e:
                err_msg = f"Error querying {db_table}: {e}"
                logging.error(f"{log_prefix} {err_msg}")
                validation_stats["errors"].append(err_msg)
        
        logging.info(f"{log_prefix} Validation completed. Stats: {validation_stats}")
        print(f"{ConsoleColors.OKGREEN}{log_prefix} Validação concluída. Verificados: {validation_stats['videos_checked']}, Válidos: {validation_stats['videos_valid']}, Defeituosos: {validation_stats['videos_defective']}, Deletados: {validation_stats['videos_deleted']}{ConsoleColors.ENDC}")
        
    except Exception as e:
        err_msg = f"Unexpected error during validation: {e}"
        logging.error(f"{log_prefix} {err_msg}", exc_info=True)
        validation_stats["errors"].append(err_msg)
    
    return validation_stats

def get_all_channel_videos(youtube_service: build, summary_data: Dict[str, Any]) -> List[Dict[str, Any]]:
    """
    Obtém todos os vídeos publicados no canal do YouTube.
    
    Args:
        youtube_service: Serviço autenticado do YouTube
        summary_data: Dicionário de dados de resumo
    
    Returns:
        Lista de dicionários com informações dos vídeos (video_id, title, etc.)
    """
    log_prefix = "[GET ALL CHANNEL VIDEOS]"
    logging.info(f"{log_prefix} Fetching all videos from channel...")
    
    all_videos = []
    
    try:
        # Obter playlist de uploads do canal
        check_quota_before_operation('channel_info', summary_data)
        channel_request = youtube_service.channels().list(
            part="contentDetails",
            mine=True
        )
        channel_response = channel_request.execute()
        record_quota_usage('channel_info', summary_data)
        
        if not channel_response.get("items"):
            logging.warning(f"{log_prefix} Could not retrieve channel information")
            return all_videos
        
        uploads_playlist_id = channel_response["items"][0]["contentDetails"]["relatedPlaylists"]["uploads"]
        logging.info(f"{log_prefix} Found uploads playlist ID: {uploads_playlist_id}")
        
        # Buscar todos os vídeos da playlist de uploads (SEM LIMITAÇÃO)
        next_page_token = None
        page_count = 0
        max_retries = 3
        retry_count = 0
        
        print(f"{ConsoleColors.OKCYAN}{log_prefix} Buscando TODOS os vídeos do canal (sem limitação)...{ConsoleColors.ENDC}")
        
        while True:
            page_count += 1
            videos_in_page = 0
            
            if page_count % 10 == 0 or page_count == 1:
                logging.info(f"{log_prefix} Fetching page {page_count}... (Total até agora: {len(all_videos)} vídeos)")
                print(f"{ConsoleColors.OKCYAN}{log_prefix} Página {page_count}... Total encontrado: {len(all_videos)} vídeos{ConsoleColors.ENDC}")
            
            try:
                check_quota_before_operation('playlist_list', summary_data)
                playlist_items_request = youtube_service.playlistItems().list(
                    part="snippet,contentDetails",
                    playlistId=uploads_playlist_id,
                    maxResults=50,  # Máximo permitido pela API
                    pageToken=next_page_token
                )
                playlist_items_response = playlist_items_request.execute()
                record_quota_usage('playlist_list', summary_data)
                
                items = playlist_items_response.get("items", [])
                videos_in_page = len(items)
                
                for item in items:
                    video_id = item["contentDetails"].get("videoId")
                    if video_id:
                        video_info = {
                            "video_id": video_id,
                            "title": item["snippet"].get("title", ""),
                            "description": item["snippet"].get("description", ""),
                            "published_at": item["snippet"].get("publishedAt", ""),
                            "playlist_item_id": item.get("id", "")
                        }
                        all_videos.append(video_info)
                
                # Reset retry count on success
                retry_count = 0
                
                # Verificar se há mais páginas
                next_page_token = playlist_items_response.get("nextPageToken")
                if not next_page_token:
                    logging.info(f"{log_prefix} No more pages. Finished fetching all videos.")
                    print(f"{ConsoleColors.OKGREEN}{log_prefix} Busca concluída! Total: {len(all_videos)} vídeos{ConsoleColors.ENDC}")
                    break
                
                # Rate limiting entre páginas
                time.sleep(0.5)
                
            except QuotaExceededError as qe:
                logging.error(f"{log_prefix} Quota exceeded while fetching videos on page {page_count}. Stopping.")
                print(f"{ConsoleColors.FAIL}{log_prefix} Quota excedida na página {page_count}. Parando.{ConsoleColors.ENDC}")
                print(f"{ConsoleColors.WARNING}Vídeos encontrados até agora: {len(all_videos)}{ConsoleColors.ENDC}")
                break
                
            except HttpError as e:
                # Verificar se é erro de quota excedida - não tentar retry
                error_details = str(e)
                if "quotaExceeded" in error_details or "quota" in error_details.lower():
                    logging.warning(f"{log_prefix} Quota exceeded on page {page_count}. Stopping immediately.")
                    print(f"{ConsoleColors.WARNING}{log_prefix} Quota excedida na página {page_count}. Parando.{ConsoleColors.ENDC}")
                    print(f"{ConsoleColors.WARNING}Vídeos encontrados até agora: {len(all_videos)}{ConsoleColors.ENDC}")
                    break
                
                retry_count += 1
                if retry_count < max_retries:
                    wait_time = retry_count * 2
                    logging.warning(f"{log_prefix} HTTP error on page {page_count} (attempt {retry_count}/{max_retries}): {e}. Retrying in {wait_time}s...")
                    time.sleep(wait_time)
                    continue
                else:
                    logging.error(f"{log_prefix} HTTP error on page {page_count} after {max_retries} retries: {e}. Stopping.")
                    print(f"{ConsoleColors.FAIL}{log_prefix} Erro HTTP após {max_retries} tentativas. Parando.{ConsoleColors.ENDC}")
                    break
                    
            except QuotaExceededError:
                logging.warning(f"{log_prefix} Quota exceeded while fetching videos on page {page_count}. Stopping.")
                print(f"{ConsoleColors.WARNING}{log_prefix} Quota excedida na página {page_count}. Parando.{ConsoleColors.ENDC}")
                print(f"{ConsoleColors.WARNING}Vídeos encontrados até agora: {len(all_videos)}{ConsoleColors.ENDC}")
                break
            except Exception as e:
                # Verificar se é erro de quota excedida
                error_details = str(e)
                if "quotaExceeded" in error_details or "quota" in error_details.lower():
                    logging.warning(f"{log_prefix} Quota exceeded on page {page_count}. Stopping immediately.")
                    print(f"{ConsoleColors.WARNING}{log_prefix} Quota excedida na página {page_count}. Parando.{ConsoleColors.ENDC}")
                    print(f"{ConsoleColors.WARNING}Vídeos encontrados até agora: {len(all_videos)}{ConsoleColors.ENDC}")
                    break
                
                retry_count += 1
                if retry_count < max_retries:
                    wait_time = retry_count * 2
                    logging.warning(f"{log_prefix} Error on page {page_count} (attempt {retry_count}/{max_retries}): {e}. Retrying in {wait_time}s...")
                    time.sleep(wait_time)
                    continue
                else:
                    logging.error(f"{log_prefix} Unexpected error on page {page_count} after {max_retries} retries: {e}", exc_info=True)
                    print(f"{ConsoleColors.FAIL}{log_prefix} Erro inesperado após {max_retries} tentativas. Parando.{ConsoleColors.ENDC}")
                    break
        
        logging.info(f"{log_prefix} Total videos found: {len(all_videos)}")
        print(f"{ConsoleColors.OKGREEN}{log_prefix} Total de vídeos encontrados: {len(all_videos)}{ConsoleColors.ENDC}")
        
    except Exception as e:
        logging.error(f"{log_prefix} Unexpected error: {e}", exc_info=True)
    
    return all_videos

def find_video_in_database(db_conn: sqlite3.Connection, video_id: str) -> Optional[Dict[str, Any]]:
    """
    Tenta encontrar um vídeo no banco de dados pelo video_id_youtube.
    
    Returns:
        Dict com informações do vídeo encontrado ou None
    """
    try:
        cursor = db_conn.cursor()
        
        # Buscar em todas as tabelas configuradas
        for video_type_key, video_type_config in VIDEO_TYPES.items():
            if not video_type_config.get("enabled", False):
                continue
            
            db_table = video_type_config.get("db_table")
            if not db_table:
                continue
            
            db_key_psalm = video_type_config.get("db_key_column_psalm", DB_DEFAULT_KEY_COLUMN_PSALM)
            db_key_verse = video_type_config.get("db_key_column_verse", DB_KEY_COLUMN_VERSE)
            
            # Verificar se a tabela tem a coluna video_id_youtube
            try:
                cursor.execute(f"PRAGMA table_info({db_table});")
                columns_info = cursor.fetchall()
                columns = [col[1] for col in columns_info]
                
                if "video_id_youtube" not in columns:
                    continue
            except Exception:
                continue
            
            # Buscar o vídeo
            query = f"""
                SELECT {db_key_psalm}, {db_key_verse}, video_id_youtube, {DB_COLUMN_SENT_DATE}
                FROM {db_table}
                WHERE video_id_youtube = ?
            """
            
            cursor.execute(query, (video_id,))
            result = cursor.fetchone()
            
            if result:
                return {
                    "table": db_table,
                    "psalm_num": str(result[0]),
                    "verse_num": str(result[1]),
                    "video_id": result[2],
                    "sent_date": result[3],
                    "db_key_psalm": db_key_psalm,
                    "db_key_verse": db_key_verse,
                    "video_type": video_type_key
                }
        
        return None
        
    except Exception as e:
        logging.warning(f"Error finding video {video_id} in database: {e}")
        return None

def validate_all_published_videos(youtube_service: Optional[build], db_conn: sqlite3.Connection,
                                  summary_data: Dict[str, Any], delete_defective: bool = True) -> Dict[str, Any]:
    """
    Valida TODOS os vídeos publicados no canal do YouTube.
    
    Esta função:
    1. Busca todos os vídeos do canal
    2. Valida cada vídeo
    3. Se defeituoso e delete_defective=True: deleta e marca para regeneração (se encontrado no banco)
    4. Gera relatório completo
    
    Args:
        youtube_service: Serviço autenticado do YouTube
        db_conn: Conexão com o banco de dados
        summary_data: Dicionário de dados de resumo
        delete_defective: Se True, deleta vídeos defeituosos. Se False, apenas reporta.
    
    Returns:
        Dict com estatísticas completas da validação
    """
    validation_stats = {
        "total_videos_found": 0,
        "videos_validated": 0,
        "videos_valid": 0,
        "videos_defective": 0,
        "videos_deleted": 0,
        "videos_marked_for_regen": 0,
        "videos_not_in_db": 0,
        "errors": [],
        "defective_videos_details": []
    }
    
    log_prefix = "[VALIDATE ALL PUBLISHED]"
    logging.info(f"{log_prefix} Starting complete validation of all published videos...")
    print(f"{ConsoleColors.OKCYAN}{ConsoleColors.BOLD}{log_prefix} Iniciando validação completa de TODOS os vídeos publicados...{ConsoleColors.ENDC}")
    
    if not youtube_service:
        logging.warning(f"{log_prefix} YouTube service not available. Skipping validation.")
        return validation_stats
    
    try:
        # 1. Obter todos os vídeos do canal
        all_videos = get_all_channel_videos(youtube_service, summary_data)
        validation_stats["total_videos_found"] = len(all_videos)
        
        logging.info(f"{log_prefix} Found {len(all_videos)} videos in channel")
        print(f"{ConsoleColors.OKCYAN}{log_prefix} Encontrados {len(all_videos)} vídeos no canal{ConsoleColors.ENDC}")
        
        if not all_videos:
            logging.warning(f"{log_prefix} No videos found in channel")
            return validation_stats
        
        # 2. Validar cada vídeo
        total_videos = len(all_videos)
        print(f"{ConsoleColors.OKCYAN}{log_prefix} Iniciando validação de {total_videos} vídeos...{ConsoleColors.ENDC}")
        
        for idx, video_info in enumerate(all_videos, 1):
            video_id = video_info["video_id"]
            video_title = video_info.get("title", "Unknown")
            
            # Progresso a cada 10 vídeos ou a cada 100 para muitos vídeos
            progress_interval = 10 if total_videos < 500 else 50 if total_videos < 1000 else 100
            if idx % progress_interval == 0 or idx == 1:
                percentage = (idx / total_videos) * 100
                print(f"{ConsoleColors.OKCYAN}{log_prefix} Progresso: {idx}/{total_videos} ({percentage:.1f}%) - Válidos: {validation_stats['videos_valid']}, Defeituosos: {validation_stats['videos_defective']}{ConsoleColors.ENDC}")
            
            logging.info(f"{log_prefix} [{idx}/{total_videos}] Validating: {video_id} - {video_title[:50]}...")
            
            validation_stats["videos_validated"] += 1
            
            try:
                # Validar vídeo
                validation_result = validate_video_quality(
                    youtube_service,
                    video_id,
                    require_captions=True,
                    summary_data=summary_data
                )
                
                if validation_result["is_valid"]:
                    validation_stats["videos_valid"] += 1
                    if idx % 100 == 0:  # Log detalhado apenas a cada 100 vídeos válidos
                        logging.debug(f"{log_prefix} Video {video_id} is VALID")
                else:
                    validation_stats["videos_defective"] += 1
                    issues = ", ".join(validation_result["issues"])
                    logging.warning(f"{log_prefix} Video {video_id} ({video_title[:50]}) is DEFECTIVE. Issues: {issues}")
                    
                    defective_info = {
                        "video_id": video_id,
                        "title": video_title,
                        "issues": validation_result["issues"],
                        "details": validation_result.get("details", {})
                    }
                    validation_stats["defective_videos_details"].append(defective_info)
                    
                    # Se delete_defective=True, deletar e marcar para regeneração
                    if delete_defective:
                        try:
                            # Tentar encontrar no banco
                            db_info = find_video_in_database(db_conn, video_id)
                            
                            if db_info:
                                # Deletar do YouTube
                                if delete_video_from_youtube(youtube_service, video_id, summary_data):
                                    validation_stats["videos_deleted"] += 1
                                    
                                    # Marcar para regeneração
                                    if mark_video_for_regeneration(
                                        db_conn, video_id, db_info["table"],
                                        db_info["db_key_psalm"], db_info["db_key_verse"],
                                        db_info["psalm_num"], db_info["verse_num"], summary_data
                                    ):
                                        validation_stats["videos_marked_for_regen"] += 1
                                        logging.info(f"{log_prefix} Video {video_id} deleted and marked for regeneration")
                                    else:
                                        validation_stats["errors"].append(f"Failed to mark {video_id} for regeneration")
                                    
                                    time.sleep(2)  # Rate limiting
                                else:
                                    validation_stats["errors"].append(f"Failed to delete {video_id} from YouTube")
                            else:
                                validation_stats["videos_not_in_db"] += 1
                                logging.warning(f"{log_prefix} Video {video_id} not found in database. Cannot mark for regeneration.")
                                
                                # Ainda assim, deletar se delete_defective=True
                                if delete_video_from_youtube(youtube_service, video_id, summary_data):
                                    validation_stats["videos_deleted"] += 1
                                    logging.info(f"{log_prefix} Video {video_id} deleted (not in DB, cannot mark for regeneration)")
                                    time.sleep(2)
                        except QuotaExceededError:
                            logging.warning(f"{log_prefix} Quota exceeded while processing defective video {video_id}. Stopping deletion process.")
                            validation_stats["errors"].append(f"Quota exceeded while processing {video_id}")
                            break  # Para de deletar, mas continua validando
                        except Exception as e:
                            logging.error(f"{log_prefix} Error processing defective video {video_id}: {e}")
                            validation_stats["errors"].append(f"Error processing {video_id}: {str(e)}")
                            # Continua com próximo vídeo
                
            except QuotaExceededError:
                logging.warning(f"{log_prefix} Quota exceeded while validating video {video_id}. Stopping validation.")
                validation_stats["errors"].append(f"Quota exceeded at video {idx}/{total_videos}")
                print(f"{ConsoleColors.WARNING}{log_prefix} Quota excedida. Parando validação em {idx}/{total_videos}{ConsoleColors.ENDC}")
                break
            except Exception as e:
                logging.error(f"{log_prefix} Error validating video {video_id}: {e}", exc_info=True)
                validation_stats["errors"].append(f"Error validating {video_id}: {str(e)}")
                # Continua com próximo vídeo mesmo se houver erro
            
            # Rate limiting entre validações (reduzido para muitos vídeos)
            if idx % 10 == 0:
                time.sleep(0.3)  # Pausa menor a cada 10 vídeos
            else:
                time.sleep(0.1)  # Pausa mínima entre vídeos
        
        logging.info(f"{log_prefix} Complete validation finished. Stats: {validation_stats}")
        print(f"{ConsoleColors.OKGREEN}{log_prefix} Validação completa concluída!{ConsoleColors.ENDC}")
        print(f"{ConsoleColors.OKGREEN}  Total: {validation_stats['total_videos_found']}, Válidos: {validation_stats['videos_valid']}, Defeituosos: {validation_stats['videos_defective']}, Deletados: {validation_stats['videos_deleted']}{ConsoleColors.ENDC}")
        
    except QuotaExceededError as qe:
        logging.warning(f"{log_prefix} Quota exceeded during validation: {qe}")
        validation_stats["errors"].append(f"Quota exceeded: {str(qe)}")
    except Exception as e:
        err_msg = f"Unexpected error during complete validation: {e}"
        logging.error(f"{log_prefix} {err_msg}", exc_info=True)
        validation_stats["errors"].append(err_msg)
    
    return validation_stats

def check_video_in_playlist(youtube_service: build, video_id: str, playlist_id: str) -> bool:
    """
    Verifica se um vídeo está presente em uma playlist específica.
    Retorna True se o vídeo está na playlist, False caso contrário.
    """
    try:
        request = youtube_service.playlistItems().list(
            part="snippet",
            playlistId=playlist_id,
            videoId=video_id,
            maxResults=1
        )
        response = request.execute()
        items = response.get("items", [])
        return len(items) > 0
    except HttpError as e:
        logging.warning(f"Error checking if video {video_id} is in playlist {playlist_id}: {e}")
        return False
    except Exception as e:
        logging.warning(f"Unexpected error checking video in playlist: {e}")
        return False

# --- Funções de Checkpoint para Sanitização ---
def save_sanitization_checkpoint(
    db_conn: sqlite3.Connection,
    video_type_key: str,
    db_table: str,
    phase: str,
    last_psalm_num: str,
    last_verse_num: str,
    last_video_id: str,
    videos_processed: int
) -> None:
    """
    Salva o checkpoint da sanitização para permitir continuar de onde parou.
    
    Args:
        db_conn: Conexão com o banco de dados
        video_type_key: Chave do tipo de vídeo
        db_table: Nome da tabela do banco de dados
        phase: Fase da sanitização ("pre" ou "post")
        last_psalm_num: Último número de salmo processado
        last_verse_num: Último número de versículo processado
        last_video_id: Último video_id processado
        videos_processed: Número total de vídeos processados até agora
    """
    try:
        cursor = db_conn.cursor()
        now = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        cursor.execute("""
            INSERT OR REPLACE INTO sanitization_checkpoint 
            (video_type_key, db_table, phase, last_psalm_num, last_verse_num, 
             last_video_id, last_checked_date, videos_processed)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (video_type_key, db_table, phase, last_psalm_num, last_verse_num, 
              last_video_id, now, videos_processed))
        db_conn.commit()
        logging.debug(f"Checkpoint salvo: {video_type_key}/{db_table}/{phase} - {last_psalm_num}_{last_verse_num}")
    except Exception as e:
        logging.warning(f"Erro ao salvar checkpoint: {e}", exc_info=True)


def load_sanitization_checkpoint(
    db_conn: sqlite3.Connection,
    video_type_key: str,
    db_table: str,
    phase: str
) -> Optional[Dict[str, Any]]:
    """
    Carrega o checkpoint da sanitização para continuar de onde parou.
    
    Args:
        db_conn: Conexão com o banco de dados
        video_type_key: Chave do tipo de vídeo
        db_table: Nome da tabela do banco de dados
        phase: Fase da sanitização ("pre" ou "post")
    
    Returns:
        Dict com informações do checkpoint ou None se não houver checkpoint
    """
    try:
        cursor = db_conn.cursor()
        cursor.execute("""
            SELECT last_psalm_num, last_verse_num, last_video_id, last_checked_date, videos_processed
            FROM sanitization_checkpoint
            WHERE video_type_key = ? AND db_table = ? AND phase = ?
        """, (video_type_key, db_table, phase))
        result = cursor.fetchone()
        if result:
            return {
                "last_psalm_num": result[0],
                "last_verse_num": result[1],
                "last_video_id": result[2],
                "last_checked_date": result[3],
                "videos_processed": result[4] or 0
            }
    except Exception as e:
        logging.warning(f"Erro ao carregar checkpoint: {e}", exc_info=True)
    return None


def clear_sanitization_checkpoint(
    db_conn: sqlite3.Connection,
    video_type_key: str = None,
    db_table: str = None,
    phase: str = None
) -> None:
    """
    Limpa checkpoint(s) da sanitização.
    
    Args:
        db_conn: Conexão com o banco de dados
        video_type_key: Chave do tipo de vídeo (None para limpar todos)
        db_table: Nome da tabela (None para limpar todos)
        phase: Fase da sanitização (None para limpar todas)
    """
    try:
        cursor = db_conn.cursor()
        if video_type_key and db_table and phase:
            # Limpar checkpoint específico
            cursor.execute("""
                DELETE FROM sanitization_checkpoint
                WHERE video_type_key = ? AND db_table = ? AND phase = ?
            """, (video_type_key, db_table, phase))
        elif phase:
            # Limpar todos os checkpoints de uma fase
            cursor.execute("DELETE FROM sanitization_checkpoint WHERE phase = ?", (phase,))
        else:
            # Limpar todos os checkpoints
            cursor.execute("DELETE FROM sanitization_checkpoint")
        db_conn.commit()
        logging.info(f"Checkpoint(s) limpo(s): {video_type_key or 'todos'}/{db_table or 'todos'}/{phase or 'todos'}")
    except Exception as e:
        logging.warning(f"Erro ao limpar checkpoint: {e}", exc_info=True)


def sanitize_database_and_files(
    youtube_service: Optional[build], 
    db_conn: sqlite3.Connection,
    summary_data: Dict[str, Any], 
    phase: str = "pre",
    progress_manager: Optional[ProgressManager] = None,
    adjusted_sync_limit: Optional[int] = None
) -> Dict[str, Any]:
    """
    Executa o processo de saneamento (sanitization) para garantir consistência entre:
    - Banco de dados SQLite (vídeos marcados como enviados)
    - Arquivos no sistema de arquivos (pastas em source_path e sended_path)
    - Playlists do YouTube (vídeos realmente presentes nas playlists)
    
    Este processo é executado em duas fases:
    - "pre": Antes dos uploads (verifica estado atual)
    - "post": Após os uploads (verifica e corrige inconsistências)
    
    O que o saneamento verifica:
    1. Vídeos no banco de dados que não estão nas playlists do YouTube
    2. Pastas em "Sended" que não têm registro correspondente no banco
    3. Vídeos no banco que não têm pasta correspondente em "Sended"
    
    IMPORTANTE: A correção automática de playlists consome quota (50 unidades por vídeo).
                Use ENABLE_AUTO_PLAYLIST_FIX_IN_SANITIZATION com cuidado.
    
    Args:
        youtube_service: Serviço autenticado do YouTube (pode ser None se não houver autenticação)
        db_conn: Conexão com o banco de dados SQLite
        summary_data: Dicionário de dados de resumo (atualizado com estatísticas)
        phase: Fase do saneamento ("pre" ou "post")
    
    Returns:
        Dict com estatísticas do saneamento:
        - videos_checked: Número de vídeos verificados
        - videos_fixed_in_playlist: Número de vídeos adicionados às playlists
        - orphaned_files_found: Arquivos órfãos encontrados
        - errors: Lista de erros encontrados
    """
    """
    Função de saneamento que verifica e corrige inconsistências entre banco de dados, 
    arquivos no sistema de arquivos e playlists do YouTube.
    
    Args:
        youtube_service: Serviço autenticado do YouTube (pode ser None se não autenticado)
        db_conn: Conexão com o banco de dados
        summary_data: Dicionário de dados de resumo
        phase: "pre" (antes do processamento) ou "post" (após o processamento)
    
    Returns:
        Dict com estatísticas do saneamento realizado
    """
    sanitize_stats = {
        "phase": phase,
        "videos_checked": 0,
        "videos_fixed_in_db": 0,
        "videos_fixed_in_playlist": 0,
        "orphaned_files_found": 0,
        "orphaned_db_entries_found": 0,
        "errors": []
    }
    
    log_prefix = f"[SANITIZE {phase.upper()}]"
    logging.info(f"{log_prefix} Starting database and files sanitization...")
    print(f"{ConsoleColors.OKCYAN}{ConsoleColors.BOLD}{log_prefix} Iniciando saneamento de banco e arquivos...{ConsoleColors.ENDC}")
    
    # Criar barra de progresso para sanitização se Rich estiver disponível
    sanitize_task = None
    if RICH_AVAILABLE and progress_manager and progress_manager.progress:
        sanitize_task = progress_manager.progress.add_task(
            f"[yellow]🔍 Sanitizando: Preparando...",
            total=None  # Total desconhecido inicialmente
        )
        # Forçar exibição imediata
        progress_manager.progress.refresh()
    
    try:
        cursor = db_conn.cursor()
        
        # Primeiro, contar total de vídeos para a barra de progresso
        total_videos_to_check = 0
        video_types_to_process = []
        for video_type_key, video_type_config in VIDEO_TYPES.items():
            if not video_type_config.get("enabled", False):
                continue
            db_table = video_type_config.get("db_table")
            if not db_table:
                continue
            try:
                cursor.execute(f"""
                    SELECT COUNT(*) FROM {db_table}
                    WHERE video_id_youtube IS NOT NULL AND video_id_youtube != ''
                    AND {DB_COLUMN_SENT_DATE} IS NOT NULL AND {DB_COLUMN_SENT_DATE} != ''
                """)
                count = cursor.fetchone()[0]
                total_videos_to_check += count
                video_types_to_process.append((video_type_key, video_type_config, db_table))
            except Exception:
                pass  # Ignorar erros na contagem
        
        # Atualizar barra de progresso com total conhecido
        if sanitize_task is not None and total_videos_to_check > 0:
            progress_manager.progress.update(
                sanitize_task,
                total=total_videos_to_check,
                description=f"[yellow]🔍 Sanitizando: 0/{total_videos_to_check} vídeos verificados"
            )
            progress_manager.progress.refresh()  # Forçar atualização imediata
        elif sanitize_task is not None:
            progress_manager.progress.update(
                sanitize_task,
                total=100,
                description=f"[yellow]🔍 Sanitizando: Verificando tipos de vídeo..."
            )
            progress_manager.progress.refresh()  # Forçar atualização imediata
        
        videos_processed = 0
        
        # Para cada tipo de vídeo configurado
        for video_type_key, video_type_config, db_table in video_types_to_process:
            if not video_type_config.get("enabled", False):
                continue
            
            db_table = video_type_config.get("db_table")
            if not db_table:
                continue
            
            logging.info(f"{log_prefix} Checking video type: {video_type_key} (table: {db_table})")
            
            # Verificar se a tabela existe e tem as colunas necessárias
            try:
                cursor.execute(f"PRAGMA table_info({db_table});")
                columns_info = cursor.fetchall()
                columns = [col[1] for col in columns_info]
                
                required_cols = [DB_COLUMN_SENT_DATE, DB_COLUMN_SENT_TIME, "video_id_youtube"]
                db_key_psalm = video_type_config.get("db_key_column_psalm", DB_DEFAULT_KEY_COLUMN_PSALM)
                db_key_verse = video_type_config.get("db_key_column_verse", DB_KEY_COLUMN_VERSE)
                
                if not all(col in columns for col in required_cols + [db_key_psalm, db_key_verse]):
                    logging.warning(f"{log_prefix} Table {db_table} missing required columns. Skipping.")
                    continue
            except sqlite3.Error as e:
                logging.warning(f"{log_prefix} Error checking table {db_table}: {e}. Skipping.")
                continue
            
            # Carregar checkpoint para este tipo de vídeo e fase
            checkpoint = load_sanitization_checkpoint(db_conn, video_type_key, db_table, phase)
            skip_until_psalm = None
            skip_until_verse = None
            skip_until_video_id = None
            videos_already_processed = 0
            
            if checkpoint:
                skip_until_psalm = checkpoint.get("last_psalm_num")
                skip_until_verse = checkpoint.get("last_verse_num")
                skip_until_video_id = checkpoint.get("last_video_id")
                videos_already_processed = checkpoint.get("videos_processed", 0)
                logging.info(f"{log_prefix} Checkpoint encontrado: continuando de {skip_until_psalm}_{skip_until_verse} (vídeo {skip_until_video_id}), {videos_already_processed} vídeos já processados")
                print(f"{ConsoleColors.OKCYAN}{log_prefix} Continuando de onde parou: {skip_until_psalm}_{skip_until_verse} ({videos_already_processed} vídeos já verificados){ConsoleColors.ENDC}")
            
            # Buscar todos os vídeos marcados como enviados no banco
            query = f"""
                SELECT {db_key_psalm}, {db_key_verse}, video_id_youtube, {DB_COLUMN_SENT_DATE}
                FROM {db_table}
                WHERE video_id_youtube IS NOT NULL AND video_id_youtube != ''
                AND {DB_COLUMN_SENT_DATE} IS NOT NULL AND {DB_COLUMN_SENT_DATE} != ''
                ORDER BY {db_key_psalm}, {db_key_verse}
            """
            
            try:
                cursor.execute(query)
                sent_videos = cursor.fetchall()
                total_videos_for_type = len(sent_videos)
                sanitize_stats["videos_checked"] += total_videos_for_type
                
                logging.info(f"{log_prefix} Found {total_videos_for_type} sent videos in {db_table} to verify")
                
                # Flag para indicar se devemos pular vídeos (até encontrar o checkpoint)
                skip_videos = checkpoint is not None
                videos_processed_in_type = 0
                
                # Para cada vídeo enviado, verificar:
                for idx, row in enumerate(sent_videos):
                    psalm_num = str(row[0])
                    verse_num = str(row[1])
                    video_id = row[2]
                    
                    # Se temos checkpoint, pular vídeos até encontrar o ponto de retomada
                    if skip_videos:
                        # Verificar se chegamos ao ponto de retomada
                        if (skip_until_psalm and skip_until_verse and skip_until_video_id):
                            # Comparar por salmo, versículo e video_id
                            if (psalm_num == skip_until_psalm and 
                                verse_num == skip_until_verse and 
                                video_id == skip_until_video_id):
                                skip_videos = False  # Encontramos o ponto de retomada, processar a partir daqui
                                logging.info(f"{log_prefix} Retomando sanitização a partir de {psalm_num}_{verse_num} (vídeo {video_id})")
                                # Continuar processando este vídeo (não pular)
                            else:
                                # Ainda não chegamos ao ponto de retomada, pular este vídeo
                                continue
                        elif (skip_until_psalm and skip_until_verse):
                            # Comparar apenas por salmo e versículo
                            if (psalm_num == skip_until_psalm and verse_num == skip_until_verse):
                                skip_videos = False
                                logging.info(f"{log_prefix} Retomando sanitização a partir de {psalm_num}_{verse_num}")
                            else:
                                continue
                    
                    videos_processed += 1
                    videos_processed_in_type += 1
                    
                    # Atualizar barra de progresso a cada 5 vídeos ou no primeiro para não sobrecarregar
                    if sanitize_task is not None and total_videos_to_check > 0:
                        if videos_processed % 5 == 0 or videos_processed == 1 or videos_processed == total_videos_to_check:  # Atualizar a cada 5, no primeiro, ou no último
                            progress_manager.progress.update(
                                sanitize_task,
                                completed=videos_processed,
                                description=f"[yellow]🔍 Sanitizando: {videos_processed}/{total_videos_to_check} vídeos ({video_type_key})"
                            )
                            progress_manager.progress.refresh()  # Forçar atualização imediata
                    
                    # Salvar checkpoint a cada 10 vídeos processados
                    if videos_processed_in_type % 10 == 0:
                        save_sanitization_checkpoint(
                            db_conn, video_type_key, db_table, phase,
                            psalm_num, verse_num, video_id,
                            videos_already_processed + videos_processed_in_type
                        )
                    folder_name = f"{psalm_num}_{verse_num}"
                    
                    # 1. Verificar se o vídeo está na playlist correta (se youtube_service disponível)
                    if youtube_service and ENABLE_AUTO_PLAYLIST_FIX_IN_SANITIZATION:
                        # Usar limite ajustado se fornecido, senão usar limite original da estratégia
                        max_videos_per_day = adjusted_sync_limit if adjusted_sync_limit is not None else SANITIZATION_MAX_VIDEOS_PER_DAY.get(SANITIZATION_SYNC_STRATEGY)
                        
                        # Se o limite ajustado for 0, pular sincronização completamente
                        if max_videos_per_day == 0:
                            logging.info(f"{log_prefix} Limite diário já atingido. Pulando sincronização.")
                            break
                        
                        if max_videos_per_day is not None and sanitize_stats["videos_fixed_in_playlist"] >= max_videos_per_day:
                            logging.info(f"{log_prefix} Limite diário de sincronização atingido ({max_videos_per_day} vídeos). Parando sincronização para preservar quota.")
                            break  # Para de processar mais vídeos quando atingir o limite
                        
                        for lang_code, lang_config in video_type_config.get("languages", {}).items():
                            # Verificar limite novamente antes de processar cada idioma
                            if max_videos_per_day is not None and sanitize_stats["videos_fixed_in_playlist"] >= max_videos_per_day:
                                break
                                
                            playlist_id = lang_config.get("playlist_id")
                            if playlist_id:
                                try:
                                    is_in_playlist = check_video_in_playlist(youtube_service, video_id, playlist_id)
                                    if not is_in_playlist:
                                        logging.warning(f"{log_prefix} Video {video_id} (folder: {folder_name}) not in playlist {playlist_id}. Attempting to add...")
                                        try:
                                            if add_video_to_playlist(youtube_service, video_id, playlist_id, summary_data):
                                                sanitize_stats["videos_fixed_in_playlist"] += 1
                                                logging.info(f"{log_prefix} ✓ Successfully added video {video_id} to playlist {playlist_id} ({sanitize_stats['videos_fixed_in_playlist']}/{max_videos_per_day if max_videos_per_day else 'unlimited'})")
                                                time.sleep(1)  # Rate limiting
                                                
                                                # Verificar se atingiu o limite após adicionar
                                                if max_videos_per_day is not None and sanitize_stats["videos_fixed_in_playlist"] >= max_videos_per_day:
                                                    logging.info(f"{log_prefix} Limite diário de sincronização atingido ({max_videos_per_day} vídeos). Parando sincronização.")
                                                    break
                                            else:
                                                sanitize_stats["errors"].append(f"Failed to add {video_id} to playlist {playlist_id}")
                                        except QuotaExceededError:
                                            logging.warning(f"{log_prefix} Quota exceeded while fixing playlist for {video_id}. Will retry later.")
                                            sanitize_stats["errors"].append(f"Quota exceeded for {video_id}")
                                            break  # Stop trying more videos if quota exceeded
                                        except Exception as e:
                                            logging.error(f"{log_prefix} Error adding {video_id} to playlist: {e}")
                                            sanitize_stats["errors"].append(f"Error adding {video_id}: {str(e)}")
                                except Exception as e:
                                    logging.warning(f"{log_prefix} Error checking playlist for {video_id}: {e}")
                        
                        # Se atingiu o limite, parar de processar mais vídeos
                        if max_videos_per_day is not None and sanitize_stats["videos_fixed_in_playlist"] >= max_videos_per_day:
                            break
                    elif youtube_service and not ENABLE_AUTO_PLAYLIST_FIX_IN_SANITIZATION:
                        # Apenas verificar e reportar, sem tentar corrigir (para economizar quota)
                        for lang_code, lang_config in video_type_config.get("languages", {}).items():
                            playlist_id = lang_config.get("playlist_id")
                            if playlist_id:
                                try:
                                    is_in_playlist = check_video_in_playlist(youtube_service, video_id, playlist_id)
                                    if not is_in_playlist:
                                        logging.debug(f"{log_prefix} Video {video_id} (folder: {folder_name}) not in playlist {playlist_id}. (Auto-fix disabled to save quota)")
                                except Exception as e:
                                    logging.debug(f"{log_prefix} Error checking playlist for {video_id}: {e}")
                    
                    # 2. Verificar se os arquivos existem na pasta Sended
                    for lang_code, lang_config in video_type_config.get("languages", {}).items():
                        sended_path = lang_config.get("sended_path")
                        if sended_path and sended_path.exists():
                            folder_path = sended_path / folder_name
                            if not folder_path.exists():
                                logging.warning(f"{log_prefix} Folder {folder_name} marked as sent in DB but not found in Sended: {sended_path}")
                                sanitize_stats["orphaned_db_entries_found"] += 1
                                # Não removemos do DB automaticamente - pode ser que o arquivo foi movido manualmente
                
                # 3. Verificar arquivos na pasta Sended que não estão no banco
                for lang_code, lang_config in video_type_config.get("languages", {}).items():
                    sended_path = lang_config.get("sended_path")
                    if sended_path and sended_path.exists():
                        for folder in sended_path.iterdir():
                            if folder.is_dir() and folder.name.count('_') == 1:
                                parts = folder.name.split('_')
                                if len(parts) == 2 and parts[0].isdigit() and parts[1].isdigit():
                                    # Verificar se está no banco
                                    check_query = f"""
                                        SELECT video_id_youtube FROM {db_table}
                                        WHERE {db_key_psalm} = ? AND {db_key_verse} = ?
                                        AND (video_id_youtube IS NOT NULL AND video_id_youtube != '')
                                    """
                                    cursor.execute(check_query, (parts[0], parts[1]))
                                    result = cursor.fetchone()
                                    if not result:
                                        logging.warning(f"{log_prefix} Folder {folder.name} in Sended but not marked in DB. This is OK if video was moved manually.")
                                        sanitize_stats["orphaned_files_found"] += 1
                
                # Se processamos todos os vídeos deste tipo, limpar o checkpoint
                if not skip_videos and videos_processed_in_type == total_videos_for_type:
                    clear_sanitization_checkpoint(db_conn, video_type_key, db_table, phase)
                    logging.info(f"{log_prefix} Todos os vídeos de {video_type_key} ({db_table}) foram processados. Checkpoint limpo.")
                elif videos_processed_in_type > 0:
                    # Salvar checkpoint final para este tipo de vídeo
                    if sent_videos:
                        last_row = sent_videos[-1]
                        save_sanitization_checkpoint(
                            db_conn, video_type_key, db_table, phase,
                            str(last_row[0]), str(last_row[1]), str(last_row[2]),
                            videos_already_processed + videos_processed_in_type
                        )
                                        
            except sqlite3.Error as e:
                err_msg = f"Error querying {db_table}: {e}"
                logging.error(f"{log_prefix} {err_msg}")
                sanitize_stats["errors"].append(err_msg)
        
        # Mensagem final com informações sobre a estratégia
        max_videos = SANITIZATION_MAX_VIDEOS_PER_DAY.get(SANITIZATION_SYNC_STRATEGY)
        strategy_info = ""
        if ENABLE_AUTO_PLAYLIST_FIX_IN_SANITIZATION and max_videos is not None:
            if sanitize_stats["videos_fixed_in_playlist"] >= max_videos:
                strategy_info = f" (Limite diário atingido: {max_videos} vídeos)"
            else:
                strategy_info = f" (Limite diário: {max_videos}, sincronizados: {sanitize_stats['videos_fixed_in_playlist']})"
        
        # Atualizar barra de progresso ao concluir
        if sanitize_task is not None:
            final_count = total_videos_to_check if total_videos_to_check > 0 else videos_processed
            if final_count > 0:
                progress_manager.progress.update(
                    sanitize_task,
                    completed=final_count,
                    description=f"[green]✓ Sanitização concluída: {final_count} vídeos verificados!"
                )
            else:
                progress_manager.progress.update(
                    sanitize_task,
                    completed=100,
                    description=f"[green]✓ Sanitização concluída!"
                )
            progress_manager.progress.refresh()
            time.sleep(0.3)  # Mostrar status final por um momento
            progress_manager.progress.remove_task(sanitize_task)
        
        # Se a sanitização completou sem erros críticos, verificar se todos os tipos foram processados
        # Se sim, limpar todos os checkpoints desta fase
        all_types_completed = True
        for video_type_key, video_type_config, db_table in video_types_to_process:
            checkpoint = load_sanitization_checkpoint(db_conn, video_type_key, db_table, phase)
            if checkpoint:
                all_types_completed = False
                break
        
        if all_types_completed and not sanitize_stats.get("errors"):
            # Todos os tipos foram processados completamente, limpar todos os checkpoints desta fase
            clear_sanitization_checkpoint(db_conn, phase=phase)
            logging.info(f"{log_prefix} Todos os tipos de vídeo foram processados completamente. Checkpoints limpos.")
        
        logging.info(f"{log_prefix} Sanitization completed. Stats: {sanitize_stats}")
        print(f"{ConsoleColors.OKGREEN}{log_prefix} Saneamento concluído. Vídeos verificados: {sanitize_stats['videos_checked']}, Corrigidos na playlist: {sanitize_stats['videos_fixed_in_playlist']}{strategy_info}{ConsoleColors.ENDC}")
        
    except Exception as e:
        err_msg = f"Unexpected error during sanitization: {e}"
        logging.error(f"{log_prefix} {err_msg}", exc_info=True)
        sanitize_stats["errors"].append(err_msg)
    
    return sanitize_stats

def auto_fix_partial_uploads(youtube_service: Optional[build], db_conn: sqlite3.Connection,
                              summary_data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Identifica e corrige automaticamente uploads parciais (vídeos enviados mas com operações pendentes).
    
    Args:
        youtube_service: Serviço autenticado do YouTube
        db_conn: Conexão com o banco de dados
        summary_data: Dicionário de dados de resumo (pode conter "partial_uploads" da execução atual)
    
    Returns:
        Dict com estatísticas da correção realizada
    """
    fix_stats = {
        "partial_uploads_found": 0,
        "partial_uploads_fixed": 0,
        "partial_uploads_failed": 0,
        "errors": []
    }
    
    log_prefix = "[AUTO-FIX PARTIAL UPLOADS]"
    logging.info(f"{log_prefix} Starting automatic partial uploads fix...")
    print(f"{ConsoleColors.OKCYAN}{ConsoleColors.BOLD}{log_prefix} Iniciando correção automática de uploads parciais...{ConsoleColors.ENDC}")
    
    if not youtube_service:
        logging.warning(f"{log_prefix} YouTube service not available. Skipping auto-fix.")
        return fix_stats
    
    # Buscar uploads parciais do summary_data atual (se houver)
    partial_uploads = summary_data.get("partial_uploads", [])
    fix_stats["partial_uploads_found"] = len(partial_uploads)
    
    if partial_uploads:
        logging.info(f"{log_prefix} Found {len(partial_uploads)} partial uploads to fix")
        
        for partial in partial_uploads:
            video_id = partial.get("video_id")
            playlist_id = partial.get("playlist_id")
            pending_ops = partial.get("pending_operations", [])
            
            if not video_id:
                continue
            
            logging.info(f"{log_prefix} Processing partial upload: Video ID {video_id}, Pending: {', '.join(pending_ops)}")
            
            # Tentar corrigir cada operação pendente
            fixed = False
            for op in pending_ops:
                if op == "playlist" and playlist_id:
                    try:
                        # Verificar se já está na playlist
                        is_in_playlist = check_video_in_playlist(youtube_service, video_id, playlist_id)
                        if not is_in_playlist:
                            logging.info(f"{log_prefix} Adding video {video_id} to playlist {playlist_id}...")
                            if add_video_to_playlist(youtube_service, video_id, playlist_id, summary_data):
                                fixed = True
                                logging.info(f"{log_prefix} ✓ Successfully added video {video_id} to playlist")
                                time.sleep(1)
                            else:
                                fix_stats["errors"].append(f"Failed to add {video_id} to playlist {playlist_id}")
                        else:
                            logging.info(f"{log_prefix} Video {video_id} already in playlist {playlist_id}")
                            fixed = True  # Já está correto
                    except QuotaExceededError:
                        logging.warning(f"{log_prefix} Quota exceeded while fixing playlist for {video_id}")
                        fix_stats["errors"].append(f"Quota exceeded for {video_id}")
                        break
                    except Exception as e:
                        logging.error(f"{log_prefix} Error fixing playlist for {video_id}: {e}")
                        fix_stats["errors"].append(f"Error fixing {video_id}: {str(e)}")
                # Outras operações pendentes (thumbnail, subtitle) podem ser adicionadas aqui no futuro
            
            if fixed:
                fix_stats["partial_uploads_fixed"] += 1
            else:
                fix_stats["partial_uploads_failed"] += 1
    
    logging.info(f"{log_prefix} Auto-fix completed. Fixed: {fix_stats['partial_uploads_fixed']}, Failed: {fix_stats['partial_uploads_failed']}")
    print(f"{ConsoleColors.OKGREEN}{log_prefix} Correção concluída. Corrigidos: {fix_stats['partial_uploads_fixed']}, Falhas: {fix_stats['partial_uploads_failed']}{ConsoleColors.ENDC}")
    
    return fix_stats

# --- Função para Contar Vídeos Enviados Hoje ---
def count_videos_sent_today(db_conn: sqlite3.Connection) -> int:
    """
    Conta quantos vídeos foram enviados hoje (baseado na coluna dt_envio_youtube).
    
    Args:
        db_conn: Conexão com o banco de dados SQLite
    
    Returns:
        Número de vídeos enviados hoje (acumulado de todos os tipos de vídeo)
    """
    today_date_str = date.today().strftime('%d/%m/%Y')
    total_count = 0
    
    try:
        cursor = db_conn.cursor()
        
        # Para cada tipo de vídeo configurado
        for video_type_key, video_type_config in VIDEO_TYPES.items():
            if not video_type_config.get("enabled", False):
                continue
            
            db_table = video_type_config.get("db_table")
            if not db_table:
                continue
            
            try:
                # Verificar se a tabela existe
                cursor.execute(f"SELECT name FROM sqlite_master WHERE type='table' AND name='{db_table}'")
                if not cursor.fetchone():
                    continue
                
                # Contar vídeos enviados hoje
                query = f"""
                    SELECT COUNT(*) FROM {db_table}
                    WHERE {DB_COLUMN_SENT_DATE} = ?
                    AND video_id_youtube IS NOT NULL AND video_id_youtube != ''
                """
                cursor.execute(query, (today_date_str,))
                count = cursor.fetchone()[0]
                total_count += count
                
                if count > 0:
                    logging.info(f"Vídeos enviados hoje para {video_type_key}: {count}")
            
            except sqlite3.Error as e:
                logging.warning(f"Erro ao contar vídeos enviados hoje para {video_type_key}: {e}")
                continue
    
    except Exception as e:
        logging.error(f"Erro ao contar vídeos enviados hoje: {e}", exc_info=True)
    
    return total_count

# --- Função para Ajustar Limite de Sincronização Baseado no Limite Diário ---
def adjust_sync_limit_based_on_daily_limit(
    db_conn: sqlite3.Connection, 
    strategy: str
) -> Optional[int]:
    """
    Ajusta o limite de sincronização baseado no limite máximo de vídeos por dia.
    
    Esta função verifica quantos vídeos já foram enviados hoje e ajusta o limite
    de sincronização para garantir que o total (uploads + sincronizações) não
    exceda MAX_VIDEOS_PER_DAY.
    
    Args:
        db_conn: Conexão com o banco de dados SQLite
        strategy: Estratégia de sincronização escolhida
    
    Returns:
        Limite ajustado de sincronização (None se não houver limite ou se já excedeu)
    """
    # Obter limite original da estratégia
    original_limit = SANITIZATION_MAX_VIDEOS_PER_DAY.get(strategy)
    
    # Se não houver limite original, retornar None
    if original_limit is None:
        return None
    
    # Contar vídeos enviados hoje
    videos_sent_today = count_videos_sent_today(db_conn)
    
    # Para estratégias híbridas, reservar espaço para os vídeos que serão enviados
    videos_to_reserve = 0
    if strategy == "hybrid_10_videos":
        videos_to_reserve = 10  # Reservar espaço para 10 vídeos novos
    elif strategy == "hybrid_20_videos":
        videos_to_reserve = 20  # Reservar espaço para 20 vídeos novos
    
    # Calcular espaço disponível considerando vídeos já enviados + vídeos que serão enviados
    total_videos_planned = videos_sent_today + videos_to_reserve
    
    # Se já atingiu ou excedeu o limite diário (considerando vídeos planejados), não sobra espaço para sincronização
    if total_videos_planned >= MAX_VIDEOS_PER_DAY:
        if videos_to_reserve > 0:
            logging.warning(f"Limite diário de {MAX_VIDEOS_PER_DAY} vídeos já seria atingido com {videos_sent_today} vídeos enviados + {videos_to_reserve} vídeos planejados. Sincronização será pulada.")
            print(f"{ConsoleColors.WARNING}⚠ Limite diário de {MAX_VIDEOS_PER_DAY} vídeos já seria atingido. Vídeos enviados hoje: {videos_sent_today}, vídeos planejados: {videos_to_reserve}. Sincronização será pulada.{ConsoleColors.ENDC}")
        else:
            logging.warning(f"Limite diário de {MAX_VIDEOS_PER_DAY} vídeos já foi atingido ou excedido. Vídeos enviados hoje: {videos_sent_today}. Sincronização será pulada.")
            print(f"{ConsoleColors.WARNING}⚠ Limite diário de {MAX_VIDEOS_PER_DAY} vídeos já foi atingido. Vídeos enviados hoje: {videos_sent_today}. Sincronização será pulada.{ConsoleColors.ENDC}")
            return 0
    
    # Calcular espaço disponível para sincronização (reservando espaço para vídeos que serão enviados)
    available_slots = MAX_VIDEOS_PER_DAY - total_videos_planned
    
    # Ajustar limite para não exceder o espaço disponível
    # IMPORTANTE: O limite ajustado nunca pode exceder available_slots (que é < MAX_VIDEOS_PER_DAY)
    adjusted_limit = min(original_limit, available_slots)
    
    # Log detalhado baseado na estratégia
    strategy_names = {
        "full_sync_day": "Sincronização Completa",
        "hybrid_10_videos": "Híbrido (10 vídeos + sincronização)",
        "hybrid_20_videos": "Híbrido (20 vídeos + sincronização)"
    }
    strategy_name = strategy_names.get(strategy, strategy)
    
    if adjusted_limit < original_limit:
        logging.info(f"[{strategy_name}] Limite de sincronização ajustado: {original_limit} → {adjusted_limit} (vídeos enviados hoje: {videos_sent_today}, vídeos reservados: {videos_to_reserve}, limite diário: {MAX_VIDEOS_PER_DAY})")
        print(f"{ConsoleColors.WARNING}⚠ [{strategy_name}] Limite de sincronização ajustado: {original_limit} → {adjusted_limit} vídeos{ConsoleColors.ENDC}")
        if videos_to_reserve > 0:
            print(f"{ConsoleColors.OKCYAN}  (Vídeos enviados hoje: {videos_sent_today}, vídeos planejados: {videos_to_reserve}, espaço disponível: {available_slots}, limite diário: {MAX_VIDEOS_PER_DAY}){ConsoleColors.ENDC}")
        else:
            print(f"{ConsoleColors.OKCYAN}  (Vídeos enviados hoje: {videos_sent_today}, espaço disponível: {available_slots}, limite diário: {MAX_VIDEOS_PER_DAY}){ConsoleColors.ENDC}")
    else:
        logging.info(f"[{strategy_name}] Limite de sincronização mantido: {adjusted_limit} (vídeos enviados hoje: {videos_sent_today}, vídeos reservados: {videos_to_reserve}, limite diário: {MAX_VIDEOS_PER_DAY})")
        if videos_to_reserve > 0:
            print(f"{ConsoleColors.OKGREEN}✓ [{strategy_name}] Limite de sincronização: {adjusted_limit} vídeos (vídeos enviados hoje: {videos_sent_today}, vídeos planejados: {videos_to_reserve}, limite diário: {MAX_VIDEOS_PER_DAY}){ConsoleColors.ENDC}")
        else:
            print(f"{ConsoleColors.OKGREEN}✓ [{strategy_name}] Limite de sincronização: {adjusted_limit} vídeos (vídeos enviados hoje: {videos_sent_today}, limite diário: {MAX_VIDEOS_PER_DAY}){ConsoleColors.ENDC}")
    
    return adjusted_limit

# ===================================================================================
# --- INTEGRAÇÃO DO REPORT GENERATOR (V26) ---
# ===================================================================================

def should_run_report(
    context: str,
    videos_uploaded: int = 0,
    quota_remaining: int = 35000,
    sync_performed: bool = False
) -> Tuple[bool, str]:
    """
    Decide se e como executar o report generator baseado no contexto.
    
    Args:
        context: Contexto atual ("after_uploads", "after_sync", "at_end", "quota_low")
        videos_uploaded: Número de vídeos enviados nesta execução
        quota_remaining: Quota restante do YouTube
        sync_performed: Se sincronização foi realizada
    
    Returns:
        Tuple[bool, str]: (deve_executar, modo_recomendado)
    """
    if not ENABLE_REPORT_GENERATOR:
        return (False, "disabled")
    
    # Modo automático: escolhe baseado no contexto
    if REPORT_EXECUTION_MODE == "auto":
        if context == "after_uploads":
            if REPORT_AFTER_UPLOADS and videos_uploaded >= REPORT_AFTER_UPLOADS_MIN_VIDEOS:
                return (True, "quick")
        elif context == "after_sync":
            if REPORT_AFTER_SYNC and sync_performed:
                return (True, "health")
        elif context == "at_end":
            if REPORT_AT_END:
                return (True, "full")
        elif context == "quota_low":
            if REPORT_WHEN_QUOTA_LOW and quota_remaining < REPORT_QUOTA_THRESHOLD:
                return (True, "quick")
    
    # Modo manual: usa o modo especificado
    elif REPORT_EXECUTION_MODE in ["quick", "health", "full", "sync_only"]:
        if context == "after_uploads" and REPORT_AFTER_UPLOADS and videos_uploaded >= REPORT_AFTER_UPLOADS_MIN_VIDEOS:
            return (True, REPORT_EXECUTION_MODE)
        elif context == "after_sync" and REPORT_AFTER_SYNC and sync_performed:
            return (True, REPORT_EXECUTION_MODE)
        elif context == "at_end" and REPORT_AT_END:
            return (True, REPORT_EXECUTION_MODE)
        elif context == "quota_low" and REPORT_WHEN_QUOTA_LOW and quota_remaining < REPORT_QUOTA_THRESHOLD:
            return (True, REPORT_EXECUTION_MODE)
    
    return (False, "none")


def run_report_generator(
    mode: str = "auto",
    youtube_service: Optional[build] = None,
    db_conn: Optional[sqlite3.Connection] = None,
    summary_data: Optional[Dict[str, Any]] = None,
    dry_run: bool = False,
    progress_manager: Optional[Any] = None
) -> Dict[str, Any]:
    """
    Executa o report generator de forma integrada.
    
    Esta função executa o report_generator.py como um subprocesso, passando os
    argumentos apropriados baseado no modo de execução.
    
    Args:
        mode: Modo de execução ("quick", "health", "full", "sync_only", "auto")
        youtube_service: Serviço autenticado do YouTube (não usado diretamente, mas pode ser útil no futuro)
        db_conn: Conexão com banco de dados (não usado diretamente, mas pode ser útil no futuro)
        summary_data: Dados de resumo da execução principal
        dry_run: Se True, apenas simula ações
        progress_manager: Gerenciador de progresso (opcional)
    
    Returns:
        Dict com resultados da execução:
        {
            "success": bool,
            "mode": str,
            "output": str,
            "error": str (se houver),
            "quota_used": int (estimado)
        }
    """
    if not ENABLE_REPORT_GENERATOR:
        logging.info("Report Generator está desabilitado (ENABLE_REPORT_GENERATOR = False)")
        return {"success": False, "mode": "disabled", "reason": "disabled"}
    
    # Determinar modo se "auto"
    if mode == "auto":
        mode = REPORT_EXECUTION_MODE if REPORT_EXECUTION_MODE != "auto" else "quick"
    
    # Construir comando baseado no modo
    current_script_dir = Path(__file__).resolve().parent
    report_generator_path = current_script_dir / "report_generator.py"
    
    if not report_generator_path.is_file():
        error_msg = f"report_generator.py não encontrado em {report_generator_path}"
        logging.error(error_msg)
        print(f"{ConsoleColors.FAIL}✗ {error_msg}{ConsoleColors.ENDC}")
        return {"success": False, "mode": mode, "error": error_msg}
    
    # Construir argumentos baseado no modo
    cmd = [sys.executable, str(report_generator_path)]
    
    if dry_run:
        cmd.append("--dry-run")
    
    # Adicionar argumentos baseado no modo
    if mode == "quick":
        # Apenas gerar relatório (sem ações)
        pass  # Nenhum argumento adicional
    elif mode == "health":
        # Verificação de saúde (análise de discrepâncias, sem ações)
        pass  # Nenhum argumento adicional (apenas relatório)
    elif mode == "full":
        # Relatório completo com todas as ações
        if REPORT_CLEANUP_ACTIONS.get("clean_failed"):
            cmd.append("--clean-failed")
        if REPORT_CLEANUP_ACTIONS.get("clean_success"):
            cmd.append("--clean-success")
        if REPORT_CLEANUP_ACTIONS.get("move_confirmed"):
            cmd.append("--move-confirmed")
        if REPORT_CLEANUP_ACTIONS.get("sync_db"):
            cmd.append("--sync-db")
    elif mode == "sync_only":
        # Apenas sincronização (sem relatório)
        cmd.append("--no-report")
        if REPORT_CLEANUP_ACTIONS.get("clean_failed"):
            cmd.append("--clean-failed")
        if REPORT_CLEANUP_ACTIONS.get("move_confirmed"):
            cmd.append("--move-confirmed")
        if REPORT_CLEANUP_ACTIONS.get("sync_db"):
            cmd.append("--sync-db")
    
    # Adicionar opções adicionais
    if REPORT_FORCE_REFRESH:
        cmd.append("--force-refresh")
    
    if REPORT_EXPORT_CSV:
        cmd.append("--export-csv")
    
    # Executar report generator
    try:
        logging.info(f"Executando report generator em modo '{mode}': {' '.join(cmd)}")
        
        # Evitar duplicação: usar progress_manager se disponível, senão usar print
        if progress_manager:
            progress_manager.print_message(f"📊 Executando Report Generator (modo: {mode})...", "bold cyan")
        else:
            print(f"{ConsoleColors.OKBLUE}📊 Executando Report Generator (modo: {mode})...{ConsoleColors.ENDC}")
        
        # Capturar saída completa (sem limite de buffer)
        result = subprocess.run(
            cmd,
            cwd=str(current_script_dir),
            capture_output=True,
            text=True,
            timeout=600,  # Timeout de 10 minutos
            bufsize=1  # Buffer linha por linha para evitar truncamento
        )
        
        success = result.returncode == 0
        
        # Estimar quota usada baseado no modo (definir antes de usar)
        quota_estimates = {
            "quick": 100,
            "health": 500,
            "full": 2000,
            "sync_only": 1000
        }
        estimated_quota = quota_estimates.get(mode, 0)
        
        if success:
            logging.info(f"Report Generator executado com sucesso (modo: {mode})")
            print(f"{ConsoleColors.OKGREEN}✓ Report Generator executado com sucesso{ConsoleColors.ENDC}")
            
            # Exibir saída relevante (últimas linhas)
            if result.stdout:
                output_lines = result.stdout.strip().split('\n')
                # Mostrar últimas 5 linhas relevantes
                relevant_lines = [line for line in output_lines[-10:] if line.strip()]
                if relevant_lines:
                    print(f"{ConsoleColors.OKCYAN}Últimas mensagens:{ConsoleColors.ENDC}")
                    for line in relevant_lines[-5:]:
                        print(f"  {line}")
        else:
            error_msg = f"Report Generator falhou com código {result.returncode}"
            logging.error(f"{error_msg}\nStderr: {result.stderr}")
            
            # Verificar se o erro é devido a quota excedida (isso é esperado e não crítico)
            # Buscar em toda a saída (stderr e stdout) e também em padrões parciais
            stderr_lower = result.stderr.lower() if result.stderr else ""
            stdout_lower = result.stdout.lower() if result.stdout else ""
            combined_output = (stderr_lower + " " + stdout_lower).lower()
            
            # Padrões para detectar quota excedida (incluindo mensagens truncadas)
            quota_patterns = [
                "quota",
                "quotaexceeded",
                "quota exceeded",
                "quota excedida",
                "exceeded your quota",
                "excedeu sua quota",
                "403",
                "file_cache is only"  # Mensagem truncada comum quando quota está excedida
            ]
            
            is_quota_error = any(pattern in combined_output for pattern in quota_patterns)
            
            # Se o código de retorno for 0 mas houver mensagem de quota, também considerar
            if result.returncode == 0 and any(pattern in combined_output for pattern in ["quota", "quotaexceeded"]):
                is_quota_error = True
            
            if is_quota_error:
                logging.warning("Report Generator falhou devido a quota excedida (esperado). Checkpoint salvo para continuar na próxima execução.")
                print(f"{ConsoleColors.OKCYAN}ℹ Report Generator interrompido: quota do YouTube excedida (esperado){ConsoleColors.ENDC}")
                print(f"{ConsoleColors.OKCYAN}  ✓ Checkpoint salvo. A execução continuará de onde parou na próxima vez.{ConsoleColors.ENDC}")
                # Retornar sucesso parcial para não interromper o fluxo principal
                return {
                    "success": True,  # Considerar sucesso parcial para o fluxo principal
                    "mode": mode,
                    "output": result.stdout,
                    "error": result.stderr,
                    "quota_used": estimated_quota,
                    "reason": "Quota Exceeded (checkpoint saved)",
                    "checkpoint_saved": True
                }
            else:
                print(f"{ConsoleColors.WARNING}⚠ {error_msg}{ConsoleColors.ENDC}")
                if result.stderr:
                    # Mostrar mais contexto do erro (até 500 caracteres)
                    error_preview = result.stderr[:500] if len(result.stderr) > 500 else result.stderr
                    print(f"{ConsoleColors.FAIL}Erro: {error_preview}{ConsoleColors.ENDC}")
                    # Se a mensagem foi truncada, indicar
                    if len(result.stderr) > 500:
                        print(f"{ConsoleColors.FAIL}... (mensagem truncada, {len(result.stderr)} caracteres no total){ConsoleColors.ENDC}")
        
        return {
            "success": success,
            "mode": mode,
            "output": result.stdout,
            "error": result.stderr if not success else None,
            "quota_used": estimated_quota,
            "returncode": result.returncode
        }
        
    except subprocess.TimeoutExpired:
        error_msg = "Report Generator excedeu o tempo limite (10 minutos)"
        logging.error(error_msg)
        print(f"{ConsoleColors.FAIL}✗ {error_msg}{ConsoleColors.ENDC}")
        return {"success": False, "mode": mode, "error": error_msg}
    
    except Exception as e:
        error_msg = f"Erro ao executar Report Generator: {e}"
        logging.error(error_msg, exc_info=True)
        print(f"{ConsoleColors.FAIL}✗ {error_msg}{ConsoleColors.ENDC}")
        return {"success": False, "mode": mode, "error": str(e)}


# --- Helper Function to Count Available Videos ---
def count_available_videos_for_sequence(video_types_config: Dict[str, Dict[str, Any]], sequence: List[Tuple[str, str]]) -> Dict[Tuple[str, str], int]:
    """
    Conta quantos vídeos estão disponíveis para cada item na sequência de upload.
    
    Args:
        video_types_config: Configuração de tipos de vídeo (VIDEO_TYPES)
        sequence: Sequência de upload (INTERLEAVED_UPLOAD_SEQUENCE)
    
    Returns:
        Dict mapeando (video_type, lang) para quantidade de vídeos disponíveis
    """
    counts = {}
    
    for video_type_key, lang_code in sequence:
        video_type_config = video_types_config.get(video_type_key)
        if not video_type_config or not video_type_config.get("enabled", True):
            counts[(video_type_key, lang_code)] = 0
            continue
        
        lang_config = video_type_config.get("languages", {}).get(lang_code)
        if not lang_config:
            counts[(video_type_key, lang_code)] = 0
            continue
        
        original_source_dir = lang_config.get("source_path")
        sended_dir = lang_config.get("sended_path")
        
        if not original_source_dir or not sended_dir:
            counts[(video_type_key, lang_code)] = 0
            continue
        
        # NOVA FUNCIONALIDADE: Busca com fallback
        source_dir, _ = find_source_path_with_fallback(
            original_source_dir,
            video_type_key,
            lang_code
        )
        
        if not source_dir or not source_dir.exists():
            counts[(video_type_key, lang_code)] = 0
            continue
        
        # Contar pastas com vídeos (excluindo Sended)
        try:
            eligible_folders = find_eligible_folders(source_dir, sended_dir.name if sended_dir else "Sended")
            counts[(video_type_key, lang_code)] = len(eligible_folders)
        except Exception as e:
            logging.debug(f"Erro ao contar vídeos para {video_type_key}/{lang_code}: {e}")
            counts[(video_type_key, lang_code)] = 0
    
    return counts

# --- Interactive Menu for Scheduling Mode Selection ---
def show_scheduling_mode_menu() -> Tuple[bool, bool, int, int, bool]:
    """
    Exibe um menu interativo para o usuário escolher o modo de agendamento.
    Mostra horários, vídeos por horário, total de vídeos e quantidade disponível.
    
    ⚠️ AVISO PARA IAs: Se você MODIFICAR qualquer opção deste menu, é OBRIGATÓRIO:
    1. Atualizar GUIA_MENUS_SIMPLES.md - Seção "MENU 1: MODO DE AGENDAMENTO"
    2. Atualizar README.md se o fluxo principal mudar
    3. Atualizar CHANGELOG.md com a mudança
    4. Atualizar estes comentários para refletir as novas opções
    5. Testar TODAS as opções após a mudança
    
    MUDANÇAS QUE REQUEREM ATUALIZAÇÃO:
    - Adição/remoção de opções do menu
    - Mudança em cálculos de vídeos/dias
    - Mudança em horários de agendamento
    - Mudança em lógica de quota
    - Mudança em nomes/descrições das opções
    
    Returns:
        Tuple contendo:
        - enable_scheduling (bool): Se deve habilitar agendamento
        - enable_triple_scheduling (bool): Se deve usar agendamento triplo (3 horários por dia)
        - num_days_to_schedule (int): Número de dias para agendar
        - videos_per_slot_override (int): Número de vídeos por slot (0 = usar padrão, -1 = sequência balanceada)
        - use_balanced_sequence (bool): Se deve usar sequência balanceada por idioma (opção 7)
    """
    # Contar vídeos disponíveis
    video_counts = count_available_videos_for_sequence(VIDEO_TYPES, INTERLEAVED_UPLOAD_SEQUENCE)
    total_available = sum(video_counts.values())
    videos_per_cycle = len(INTERLEAVED_UPLOAD_SEQUENCE)
    
    # Calcular informações para cada opção
    schedule_time = SCHEDULE_BASE_DATETIME_ISO.split('T')[1].split('-')[0].split('+')[0] if 'T' in SCHEDULE_BASE_DATETIME_ISO else '21:00:00'
    
    # Opção 1: Upload Imediato
    immediate_total = NUM_IMMEDIATE_UPLOAD_CYCLES * videos_per_cycle
    immediate_limited = min(immediate_total, MAX_VIDEOS_PER_DAY, total_available) if total_available > 0 else min(immediate_total, MAX_VIDEOS_PER_DAY)
    
    # Opção 2: Agendamento Simples
    simple_videos_per_day = videos_per_cycle  # 1 horário = 1 ciclo completo
    simple_total = NUM_DAYS_TO_SCHEDULE * simple_videos_per_day
    simple_limited = min(simple_total, MAX_VIDEOS_PER_DAY, total_available) if total_available > 0 else min(simple_total, MAX_VIDEOS_PER_DAY)
    
    # Opção 3: Agendamento Triplo
    triple_videos_per_day = len(TRIPLE_SCHEDULE_TIMES_HHMMSS) * videos_per_cycle  # 3 horários = 3 ciclos
    # Calcular quantos vídeos podem ser enviados no primeiro dia (até o limite de 21)
    triple_first_day = min(triple_videos_per_day + (MAX_VIDEOS_PER_DAY - triple_videos_per_day), MAX_VIDEOS_PER_DAY) if triple_videos_per_day < MAX_VIDEOS_PER_DAY else MAX_VIDEOS_PER_DAY
    triple_remaining_videos = MAX_VIDEOS_PER_DAY - triple_first_day
    # Dias adicionais (após o primeiro dia) só se houver espaço restante
    triple_additional_days = max(0, (triple_remaining_videos // triple_videos_per_day)) if triple_remaining_videos > 0 else 0
    triple_total_optimized = triple_first_day + (triple_additional_days * triple_videos_per_day)
    triple_total = NUM_DAYS_TO_SCHEDULE * triple_videos_per_day
    triple_limited = min(triple_total_optimized, MAX_VIDEOS_PER_DAY, total_available) if total_available > 0 else min(triple_total_optimized, MAX_VIDEOS_PER_DAY)
    
    # Opção 4: Agendamento até Limite de Quota
    quota_videos_per_day = triple_videos_per_day
    # Calcular quantos vídeos podem ser enviados no primeiro dia (até o limite de 21)
    quota_first_day = min(quota_videos_per_day + (MAX_VIDEOS_PER_DAY - quota_videos_per_day), MAX_VIDEOS_PER_DAY) if quota_videos_per_day < MAX_VIDEOS_PER_DAY else MAX_VIDEOS_PER_DAY
    quota_remaining_videos = MAX_VIDEOS_PER_DAY - quota_first_day
    # Dias adicionais (após o primeiro dia) só se houver espaço restante
    quota_additional_days = max(0, (quota_remaining_videos // quota_videos_per_day)) if quota_remaining_videos > 0 else 0
    quota_total_optimized = quota_first_day + (quota_additional_days * quota_videos_per_day)
    quota_days = 1 + quota_additional_days if quota_total_optimized > 0 else 1
    quota_total = quota_days * quota_videos_per_day
    quota_limited = min(quota_total_optimized, MAX_VIDEOS_PER_DAY, total_available) if total_available > 0 else min(quota_total_optimized, MAX_VIDEOS_PER_DAY)
    
    # Opção 6: Agendamento Triplo Light (9 vídeos/dia)
    light_videos_per_slot = videos_per_cycle // 2  # 3 vídeos por horário
    light_videos_per_day = len(TRIPLE_SCHEDULE_TIMES_HHMMSS) * light_videos_per_slot  # 3 horários × 3 vídeos = 9
    light_total = NUM_DAYS_TO_SCHEDULE * light_videos_per_day
    light_limited = min(light_total, MAX_VIDEOS_PER_DAY, total_available) if total_available > 0 else min(light_total, MAX_VIDEOS_PER_DAY)
    
    # Opção 7: Agendamento Triplo Balanceado (9 vídeos/dia - distribuídos igualmente por idioma)
    balanced_videos_per_slot = len(INTERLEAVED_UPLOAD_SEQUENCE_BALANCED_BY_LANG)  # 3 vídeos por horário (1 de cada idioma)
    balanced_videos_per_day = len(TRIPLE_SCHEDULE_TIMES_HHMMSS) * balanced_videos_per_slot  # 3 horários × 3 vídeos = 9
    balanced_total = NUM_DAYS_TO_SCHEDULE * balanced_videos_per_day
    balanced_limited = min(balanced_total, MAX_VIDEOS_PER_DAY, total_available) if total_available > 0 else min(balanced_total, MAX_VIDEOS_PER_DAY)
    
    print("\n" + "="*80)
    print(f"{ConsoleColors.HEADER}{ConsoleColors.BOLD}=== MENU DE MODO DE AGENDAMENTO ==={ConsoleColors.ENDC}")
    print("="*80)
    print(f"\n{ConsoleColors.OKCYAN}Escolha o modo de envio de vídeos:{ConsoleColors.ENDC}\n")
    
    if total_available > 0:
        print(f"{ConsoleColors.OKBLUE}📊 Vídeos disponíveis para envio: {total_available}{ConsoleColors.ENDC}\n")
    else:
        print(f"{ConsoleColors.WARNING}⚠ Nenhum vídeo disponível encontrado nas pastas de origem{ConsoleColors.ENDC}\n")
    
    print(f"{ConsoleColors.OKGREEN}[1]{ConsoleColors.ENDC} Upload Imediato (sem agendamento)")
    print(f"    → Envia vídeos imediatamente quando disponíveis")
    print(f"    → Ciclos: {NUM_IMMEDIATE_UPLOAD_CYCLES} ciclos")
    print(f"    → Vídeos por ciclo: {videos_per_cycle} vídeos")
    print(f"    → Total estimado: {immediate_total} vídeos")
    if total_available > 0:
        print(f"    → Total limitado: {immediate_limited} vídeos (quota: {MAX_VIDEOS_PER_DAY}, disponíveis: {total_available})")
    print(f"    → Ideal para: Enviar vídeos rapidamente até o limite de quota\n")
    
    print(f"{ConsoleColors.OKGREEN}[2]{ConsoleColors.ENDC} Agendamento Simples (1 horário por dia)")
    print(f"    → Agenda vídeos para publicação em horário específico")
    print(f"    → Horário: {schedule_time}")
    print(f"    → Vídeos por horário: {simple_videos_per_day} vídeos")
    print(f"    → Dias: {NUM_DAYS_TO_SCHEDULE} dias")
    print(f"    → Total estimado: {simple_total} vídeos")
    if total_available > 0:
        print(f"    → Total limitado: {simple_limited} vídeos (quota: {MAX_VIDEOS_PER_DAY}, disponíveis: {total_available})")
    print(f"    → Ideal para: Publicação programada em horário fixo\n")
    
    print(f"{ConsoleColors.OKGREEN}[3]{ConsoleColors.ENDC} Agendamento Triplo (3 horários por dia)")
    print(f"    → Agenda vídeos em 3 horários diferentes por dia")
    print(f"    → Horários: {', '.join(TRIPLE_SCHEDULE_TIMES_HHMMSS)}")
    print(f"    → Vídeos por horário: {videos_per_cycle} vídeos")
    print(f"    → Vídeos por dia (base): {triple_videos_per_day} vídeos ({len(TRIPLE_SCHEDULE_TIMES_HHMMSS)} horários × {videos_per_cycle} vídeos)")
    if triple_first_day > triple_videos_per_day:
        extra_videos = triple_first_day - triple_videos_per_day
        print(f"    → Primeiro dia: {triple_first_day} vídeos ({triple_videos_per_day} base + {extra_videos} extras até limite)")
    else:
        print(f"    → Primeiro dia: {triple_first_day} vídeos")
    print(f"    → Dias configurados: {NUM_DAYS_TO_SCHEDULE} dias")
    print(f"    → Total estimado (config): {triple_total} vídeos")
    if total_available > 0:
        print(f"    → Total otimizado: {triple_limited} vídeos (maximiza quota de {MAX_VIDEOS_PER_DAY}, disponíveis: {total_available})")
    print(f"    → Ideal para: Múltiplas publicações diárias distribuídas\n")
    
    print(f"{ConsoleColors.OKGREEN}[4]{ConsoleColors.ENDC} Agendamento até Limite de Quota")
    print(f"    → Agenda vídeos até atingir o limite de quota ({MAX_VIDEOS_PER_DAY} vídeos)")
    print(f"    → Usa agendamento triplo: {', '.join(TRIPLE_SCHEDULE_TIMES_HHMMSS)}")
    print(f"    → Vídeos por horário: {videos_per_cycle} vídeos")
    print(f"    → Vídeos por dia (base): {quota_videos_per_day} vídeos")
    if quota_first_day > quota_videos_per_day:
        extra_videos = quota_first_day - quota_videos_per_day
        print(f"    → Primeiro dia: {quota_first_day} vídeos ({quota_videos_per_day} base + {extra_videos} extras até limite)")
    else:
        print(f"    → Primeiro dia: {quota_first_day} vídeos")
    print(f"    → Dias calculados: {quota_days} dias")
    print(f"    → Total otimizado: {quota_limited} vídeos (maximiza quota de {MAX_VIDEOS_PER_DAY})")
    if total_available > 0:
        print(f"    → Total limitado: {quota_limited} vídeos (quota: {MAX_VIDEOS_PER_DAY}, disponíveis: {total_available})")
    print(f"    → Ideal para: Maximizar uso da quota com agendamento\n")
    
    print(f"{ConsoleColors.OKGREEN}[5]{ConsoleColors.ENDC} Usar configuração do arquivo (padrão)")
    print(f"    → ENABLE_SCHEDULING = {ENABLE_SCHEDULING}")
    print(f"    → ENABLE_TRIPLE_SCHEDULING = {ENABLE_TRIPLE_SCHEDULING}")
    print(f"    → NUM_DAYS_TO_SCHEDULE = {NUM_DAYS_TO_SCHEDULE}")
    if ENABLE_SCHEDULING:
        if ENABLE_TRIPLE_SCHEDULING:
            config_videos_per_day = len(TRIPLE_SCHEDULE_TIMES_HHMMSS) * videos_per_cycle
            config_total = NUM_DAYS_TO_SCHEDULE * config_videos_per_day
        else:
            config_videos_per_day = videos_per_cycle
            config_total = NUM_DAYS_TO_SCHEDULE * config_videos_per_day
        print(f"    → Vídeos por dia: {config_videos_per_day} vídeos")
        print(f"    → Total estimado: {config_total} vídeos")
    print()
    
    print(f"{ConsoleColors.OKGREEN}[6]{ConsoleColors.ENDC} Agendamento Triplo Light (9 vídeos/dia)")
    print(f"    → Agenda vídeos em 3 horários diferentes por dia")
    print(f"    → Horários: {', '.join(TRIPLE_SCHEDULE_TIMES_HHMMSS)}")
    print(f"    → Vídeos por horário: {light_videos_per_slot} vídeos")
    print(f"    → Vídeos por dia: {light_videos_per_day} vídeos ({len(TRIPLE_SCHEDULE_TIMES_HHMMSS)} horários × {light_videos_per_slot} vídeos)")
    print(f"    → Dias configurados: {NUM_DAYS_TO_SCHEDULE} dias")
    print(f"    → Total estimado: {light_total} vídeos")
    if total_available > 0:
        print(f"    → Total limitado: {light_limited} vídeos (quota: {MAX_VIDEOS_PER_DAY}, disponíveis: {total_available})")
    print(f"    → Ideal para: Ritmo mais leve de publicações diárias\n")
    
    print(f"{ConsoleColors.OKGREEN}[7]{ConsoleColors.ENDC} Agendamento Triplo Balanceado (9 vídeos/dia - distribuídos igualmente por idioma)")
    print(f"    → Agenda vídeos em 3 horários diferentes por dia")
    print(f"    → Horários: {', '.join(TRIPLE_SCHEDULE_TIMES_HHMMSS)}")
    print(f"    → Vídeos por horário: {balanced_videos_per_slot} vídeos (1 PT-BR + 1 EN-US + 1 ES-ES)")
    print(f"    → Vídeos por dia: {balanced_videos_per_day} vídeos ({len(TRIPLE_SCHEDULE_TIMES_HHMMSS)} horários × {balanced_videos_per_slot} vídeos)")
    print(f"    → Distribuição: 3 vídeos PT-BR + 3 EN-US + 3 ES-ES por dia")
    print(f"    → Dias configurados: {NUM_DAYS_TO_SCHEDULE} dias")
    print(f"    → Total estimado: {balanced_total} vídeos")
    if total_available > 0:
        print(f"    → Total limitado: {balanced_limited} vídeos (quota: {MAX_VIDEOS_PER_DAY}, disponíveis: {total_available})")
    print(f"    → Ideal para: Distribuição equilibrada entre idiomas\n")
    
    while True:
        try:
            choice = input(f"{ConsoleColors.OKCYAN}Digite sua escolha (1-7): {ConsoleColors.ENDC}").strip()
            
            if choice == "1":
                print(f"\n{ConsoleColors.OKGREEN}✓ Upload Imediato selecionado{ConsoleColors.ENDC}")
                return (False, False, NUM_IMMEDIATE_UPLOAD_CYCLES, 0, False)
            
            elif choice == "2":
                print(f"\n{ConsoleColors.OKGREEN}✓ Agendamento Simples selecionado{ConsoleColors.ENDC}")
                return (True, False, NUM_DAYS_TO_SCHEDULE, 0, False)
            
            elif choice == "3":
                print(f"\n{ConsoleColors.OKGREEN}✓ Agendamento Triplo selecionado{ConsoleColors.ENDC}")
                return (True, True, NUM_DAYS_TO_SCHEDULE, 0, False)
            
            elif choice == "4":
                # Usar os cálculos já feitos acima (quota_days)
                print(f"\n{ConsoleColors.OKGREEN}✓ Agendamento até Limite de Quota selecionado{ConsoleColors.ENDC}")
                print(f"{ConsoleColors.OKCYAN}  → Calculado: {quota_days} dia(s) para {quota_limited} vídeos (maximiza quota de {MAX_VIDEOS_PER_DAY}){ConsoleColors.ENDC}")
                if quota_limited < MAX_VIDEOS_PER_DAY and total_available > 0:
                    print(f"{ConsoleColors.WARNING}  ⚠ Limitado por vídeos disponíveis ({total_available}) ou quota ({MAX_VIDEOS_PER_DAY}){ConsoleColors.ENDC}")
                return (True, True, quota_days, 0, False)
            
            elif choice == "5":
                print(f"\n{ConsoleColors.OKGREEN}✓ Usando configuração do arquivo{ConsoleColors.ENDC}\n")
                return (ENABLE_SCHEDULING, ENABLE_TRIPLE_SCHEDULING, NUM_DAYS_TO_SCHEDULE, 0, False)
            
            elif choice == "6":
                print(f"\n{ConsoleColors.OKGREEN}✓ Agendamento Triplo Light selecionado{ConsoleColors.ENDC}")
                return (True, True, NUM_DAYS_TO_SCHEDULE, light_videos_per_slot, False)
            
            elif choice == "7":
                print(f"\n{ConsoleColors.OKGREEN}✓ Agendamento Triplo Balanceado selecionado{ConsoleColors.ENDC}")
                print(f"{ConsoleColors.OKCYAN}  → Distribuição: 3 vídeos PT-BR + 3 EN-US + 3 ES-ES por dia{ConsoleColors.ENDC}")
                return (True, True, NUM_DAYS_TO_SCHEDULE, balanced_videos_per_slot, True)
            
            else:
                print(f"{ConsoleColors.FAIL}❌ Opção inválida. Digite um número entre 1 e 7.{ConsoleColors.ENDC}\n")
        
        except KeyboardInterrupt:
            print(f"\n\n{ConsoleColors.WARNING}Operação cancelada pelo usuário.{ConsoleColors.ENDC}")
            sys.exit(0)
        except Exception as e:
            print(f"{ConsoleColors.FAIL}Erro ao processar escolha: {e}{ConsoleColors.ENDC}\n")

# --- Interactive Menu for Sync Strategy Selection ---
def show_sync_strategy_menu() -> Tuple[bool, str, bool]:
    """
    Exibe um menu interativo para o usuário escolher a estratégia de sincronização.
    
    ⚠️ AVISO PARA IAs: Se você MODIFICAR qualquer opção deste menu, é OBRIGATÓRIO:
    1. Atualizar GUIA_MENUS_SIMPLES.md - Seção "MENU 2: ESTRATÉGIA DE SINCRONIZAÇÃO"
    2. Atualizar README.md se o fluxo principal mudar
    3. Atualizar CHANGELOG.md com a mudança
    4. Atualizar estes comentários para refletir as novas opções
    5. Testar TODAS as opções após a mudança
    
    MUDANÇAS QUE REQUEREM ATUALIZAÇÃO:
    - Adição/remoção de opções do menu
    - Mudança em estratégias de sincronização
    - Mudança em limites de vídeos/sincronizações
    - Mudança em lógica de quota
    - Mudança em nomes/descrições das opções
    - Mudança na interação com MAX_VIDEOS_PER_DAY
    
    Returns:
        Tuple contendo:
        - enable_sync (bool): Se deve habilitar sincronização automática
        - strategy (str): Estratégia escolhida ("none", "full_sync_day", "hybrid_10_videos", "hybrid_20_videos")
        - skip_uploads (bool): Se deve pular uploads no modo de sincronização completa
    """
    print("\n" + "="*80)
    print(f"{ConsoleColors.HEADER}{ConsoleColors.BOLD}=== MENU DE ESTRATÉGIA DE SINCRONIZAÇÃO ==={ConsoleColors.ENDC}")
    print("="*80)
    print(f"\n{ConsoleColors.OKCYAN}Escolha uma estratégia para sincronização de playlists:{ConsoleColors.ENDC}\n")
    
    print(f"{ConsoleColors.OKGREEN}[1]{ConsoleColors.ENDC} Modo Normal - Sem sincronização automática (economiza quota)")
    print(f"    → Foca apenas em uploads de vídeos novos")
    print(f"    → Quota: ~34.000 unidades disponíveis para uploads\n")
    
    print(f"{ConsoleColors.OKGREEN}[2]{ConsoleColors.ENDC} Sincronização Completa (1 dia)")
    print(f"    → Sincroniza até {MAX_VIDEOS_PER_DAY} vídeos por dia (respeitando limite diário)")
    print(f"    → NÃO envia vídeos novos neste dia")
    print(f"    → Ideal para: Sincronizar vídeos existentes (máximo {MAX_VIDEOS_PER_DAY} por dia)\n")
    
    print(f"{ConsoleColors.OKGREEN}[3]{ConsoleColors.ENDC} Híbrido - 10 vídeos + sincronização")
    print(f"    → Envia até 10 vídeos novos (~17.000 quota)")
    print(f"    → Sincroniza até {MAX_VIDEOS_PER_DAY - 10} vídeos (respeitando limite de {MAX_VIDEOS_PER_DAY} total)")
    print(f"    → Ideal para: Balancear uploads e sincronização\n")
    
    print(f"{ConsoleColors.OKGREEN}[4]{ConsoleColors.ENDC} Híbrido - 20 vídeos + sincronização")
    print(f"    → Envia até 20 vídeos novos (~34.000 quota)")
    print(f"    → Sincroniza apenas se houver espaço (máximo {MAX_VIDEOS_PER_DAY} total)")
    print(f"    → Ideal para: Priorizar uploads (se enviar 20, não sincroniza)\n")
    
    print(f"{ConsoleColors.OKGREEN}[5]{ConsoleColors.ENDC} Usar configuração do arquivo (padrão)")
    print(f"    → Usa as configurações definidas no código")
    print(f"    → ENABLE_AUTO_PLAYLIST_FIX_IN_SANITIZATION = {ENABLE_AUTO_PLAYLIST_FIX_IN_SANITIZATION}")
    print(f"    → SANITIZATION_SYNC_STRATEGY = {SANITIZATION_SYNC_STRATEGY}\n")
    
    while True:
        try:
            choice = input(f"{ConsoleColors.OKCYAN}Digite sua escolha (1-5): {ConsoleColors.ENDC}").strip()
            
            if choice == "1":
                print(f"\n{ConsoleColors.OKGREEN}✓ Modo Normal selecionado{ConsoleColors.ENDC}")
                return (False, "none", False)
            
            elif choice == "2":
                print(f"\n{ConsoleColors.OKGREEN}✓ Sincronização Completa selecionada{ConsoleColors.ENDC}")
                print(f"{ConsoleColors.WARNING}⚠ Aviso: Nenhum vídeo novo será enviado neste dia.{ConsoleColors.ENDC}\n")
                return (True, "full_sync_day", True)
            
            elif choice == "3":
                sync_limit = MAX_VIDEOS_PER_DAY - 10  # 10 vídeos novos + até 10 sincronizações = 20 total
                print(f"\n{ConsoleColors.OKGREEN}✓ Híbrido (10 vídeos + até {sync_limit} sincronizações) selecionado{ConsoleColors.ENDC}\n")
                return (True, "hybrid_10_videos", False)
            
            elif choice == "4":
                sync_limit = MAX_VIDEOS_PER_DAY - 20  # 20 vídeos novos + sincronização apenas se houver espaço
                sync_limit_display = sync_limit if sync_limit > 0 else 0
                print(f"\n{ConsoleColors.OKGREEN}✓ Híbrido (20 vídeos + até {sync_limit_display} sincronizações) selecionado{ConsoleColors.ENDC}\n")
                return (True, "hybrid_20_videos", False)
            
            elif choice == "5":
                print(f"\n{ConsoleColors.OKGREEN}✓ Usando configuração do arquivo{ConsoleColors.ENDC}\n")
                return (ENABLE_AUTO_PLAYLIST_FIX_IN_SANITIZATION, SANITIZATION_SYNC_STRATEGY, SKIP_UPLOADS_ON_FULL_SYNC_DAY)
            
            else:
                print(f"{ConsoleColors.FAIL}❌ Opção inválida. Digite um número entre 1 e 5.{ConsoleColors.ENDC}\n")
        
        except KeyboardInterrupt:
            print(f"\n\n{ConsoleColors.WARNING}Operação cancelada pelo usuário.{ConsoleColors.ENDC}")
            sys.exit(0)
        except Exception as e:
            print(f"{ConsoleColors.FAIL}Erro ao processar escolha: {e}{ConsoleColors.ENDC}\n")

# --- Main Execution ---
def main():
    """
    Função principal que orquestra o processo de upload de vídeos para o YouTube.
    
    Esta função gerencia todo o fluxo de trabalho:
    1. Exibe menu interativo para escolha de estratégia (se habilitado)
    2. Conecta ao banco de dados SQLite
    3. Autentica com a API do YouTube
    4. Executa saneamento pré-processamento (verifica consistência)
    5. Busca/cria playlists necessárias
    6. Processa uploads de vídeos conforme configuração
    7. Executa saneamento pós-processamento
    8. Gera relatório final
    
    Modos de Operação (em ordem de prioridade):
    - MODO 1: SOMENTE_ENVIAR_VIDEOS_LONGOS = True → Apenas vídeos longos (Landscape)
    - MODO 2: ENVIAR_SOMENTE_SHORTS_SALMOS = True → Apenas shorts de salmos
    - MODO 3: MODO_ENVIO_CONTINUO = True → Loop contínuo até não haver mais vídeos
    - MODO 4: Modo padrão → Agendamento normal ou uploads imediatos
    
    Returns:
        None (exit code é definido internamente)
    """
    # Inicializar dados de resumo para estatísticas
    summary_data = initialize_summary_data()
    summary_data["script_start_time"] = datetime.now()
    
    # Variáveis de escopo para garantir limpeza adequada no finally
    db_conn: Optional[sqlite3.Connection] = None
    youtube_service: Optional[build] = None # type: ignore
    exit_code = 0 # Default to success

    try:
        # --- MENU INTERATIVO DE MODO DE AGENDAMENTO ---
        # Permite ao usuário escolher entre upload imediato ou agendado
        enable_scheduling, enable_triple, num_days, videos_per_slot_override, use_balanced_sequence = show_scheduling_mode_menu()
        
        # Aplicar escolhas do usuário (sobrescrevem configurações do arquivo)
        global ENABLE_SCHEDULING, ENABLE_TRIPLE_SCHEDULING, NUM_DAYS_TO_SCHEDULE, NUM_IMMEDIATE_UPLOAD_CYCLES
        ENABLE_SCHEDULING = enable_scheduling
        ENABLE_TRIPLE_SCHEDULING = enable_triple
        if not enable_scheduling:
            NUM_IMMEDIATE_UPLOAD_CYCLES = num_days  # Reutiliza a variável para ciclos imediatos
        else:
            NUM_DAYS_TO_SCHEDULE = num_days
        
        # Determinar qual sequência usar
        upload_sequence = INTERLEAVED_UPLOAD_SEQUENCE_BALANCED_BY_LANG if use_balanced_sequence else INTERLEAVED_UPLOAD_SEQUENCE
        
        logging.info(f"Scheduling mode selected: enable={enable_scheduling}, triple={enable_triple}, days/cycles={num_days}, videos_per_slot_override={videos_per_slot_override}, use_balanced_sequence={use_balanced_sequence}")
        
        # --- MENU INTERATIVO DE ESTRATÉGIA DE SINCRONIZAÇÃO ---
        # Permite ao usuário escolher a estratégia antes de iniciar o processamento
        # Isso é útil para ajustar o comportamento sem editar o código
        enable_sync, strategy, skip_uploads = show_sync_strategy_menu()
        
        # Aplicar escolhas do usuário (sobrescrevem configurações do arquivo)
        global ENABLE_AUTO_PLAYLIST_FIX_IN_SANITIZATION, SANITIZATION_SYNC_STRATEGY, SKIP_UPLOADS_ON_FULL_SYNC_DAY
        ENABLE_AUTO_PLAYLIST_FIX_IN_SANITIZATION = enable_sync
        SANITIZATION_SYNC_STRATEGY = strategy
        SKIP_UPLOADS_ON_FULL_SYNC_DAY = skip_uploads
        
        logging.info(f"Sync strategy selected: enable={enable_sync}, strategy={strategy}, skip_uploads={skip_uploads}")
        
        # --- LÓGICA DE DECISÃO DE MODO DE OPERAÇÃO ---
        # O script verifica as configurações a seguir em ordem de prioridade.
        # A primeira condição que for verdadeira será executada, e as outras serão ignoradas.

        # MODO 1 (Prioridade Máxima): Enviar apenas vídeos longos (Landscape).
        # Se SOMENTE_ENVIAR_VIDEOS_LONGOS for True, o script executará APENAS a lógica
        # para enviar os vídeos da configuração "Long_Psalms" (pastas 'Landscape').
        # Todas as outras lógicas de envio e agendamento são ignoradas.
        if SOMENTE_ENVIAR_VIDEOS_LONGOS:
            print(f"'''{ConsoleColors.HEADER}{ConsoleColors.BOLD}--- Starting YouTube Upload Script in LONG VIDEOS ONLY Mode ---{ConsoleColors.ENDC}'''")
            logging.info("--- Starting YouTube Upload Script in LONG VIDEOS ONLY Mode ---")
            
            db_conn = connect_db(DB_PATH)
            if not db_conn:
                err_msg = "Database connection failed. Exiting."
                logging.critical(err_msg)
                print(f"{ConsoleColors.FAIL}{ConsoleColors.BOLD}{err_msg}{ConsoleColors.ENDC}")
                print(f"{ConsoleColors.WARNING}Caminho tentado: {DB_PATH}{ConsoleColors.ENDC}")
                print(f"{ConsoleColors.WARNING}Para usar outro arquivo, defina: BLESSED_QUIZ_DB_PATH=<caminho>{ConsoleColors.ENDC}")
                summary_data["errors_encountered"].append(("Initialization", "DB Connection Failed", err_msg))
                summary_data["final_status_message"] = "FAILED: Database connection error."
                exit_code = 1
                return

            initialize_db(db_conn, VIDEO_TYPES, summary_data)

            youtube_service = get_authenticated_service(summary_data)
            if not youtube_service:
                # ... (error handling identical to original)
                err_msg = "YouTube authentication failed. Exiting."
                logging.critical(err_msg)
                summary_data["final_status_message"] = "FAILED: YouTube authentication error."
                exit_code = 1
                return

            # Criar ProgressManager para sanitização e uploads
            # Estima um número alto para cobrir sanitização + uploads
            estimated_total_operations = 2000  # Estimativa conservadora
            with ProgressManager(total_videos=estimated_total_operations) as progress_manager:
                # V25: SANEAMENTO PRÉ-PROCESSAMENTO
                # Ajustar limite de sincronização baseado no limite diário antes de iniciar
                adjusted_sync_limit = None
                if ENABLE_AUTO_PLAYLIST_FIX_IN_SANITIZATION:
                    adjusted_sync_limit = adjust_sync_limit_based_on_daily_limit(db_conn, SANITIZATION_SYNC_STRATEGY)
                
                logging.info("--- V25: Executing PRE-PROCESSING sanitization ---")
                sanitize_stats_pre = sanitize_database_and_files(youtube_service, db_conn, summary_data, phase="pre", progress_manager=progress_manager, adjusted_sync_limit=adjusted_sync_limit)
                summary_data.setdefault("sanitize_stats", {})["pre"] = sanitize_stats_pre
                
                # V25: CORREÇÃO AUTOMÁTICA DE UPLOADS PARCIAIS (pré-processamento)
                fix_stats_pre = auto_fix_partial_uploads(youtube_service, db_conn, summary_data)
                summary_data.setdefault("auto_fix_stats", {})["pre"] = fix_stats_pre
                
                # V25: VALIDAÇÃO E LIMPEZA DE VÍDEOS DEFEITUOSOS (pré-processamento)
                validation_stats_pre = validate_and_clean_defective_videos(youtube_service, db_conn, summary_data)
                summary_data.setdefault("validation_stats", {})["pre"] = validation_stats_pre

                # Processar apenas o tipo de vídeo "Long_Psalms"
                process_long_psalm_uploads(youtube_service, db_conn, summary_data)
                
                # V25: SANEAMENTO PÓS-PROCESSAMENTO
                logging.info("--- V25: Executing POST-PROCESSING sanitization ---")
                sanitize_stats_post = sanitize_database_and_files(youtube_service, db_conn, summary_data, phase="post", progress_manager=progress_manager)
                summary_data.setdefault("sanitize_stats", {})["post"] = sanitize_stats_post
                
                # V26: Executar Report Generator após sincronização de playlists
                sync_performed = sanitize_stats_post.get("videos_fixed_in_playlist", 0) > 0 if sanitize_stats_post else False
                if sync_performed or ENABLE_AUTO_PLAYLIST_FIX_IN_SANITIZATION:
                    should_run, report_mode = should_run_report(
                        context="after_sync",
                        videos_uploaded=0,
                        quota_remaining=summary_data.get("quota_limit", DAILY_QUOTA_LIMIT) - summary_data.get("estimated_quota_used", 0),
                        sync_performed=True
                    )
                    if should_run:
                        report_result = run_report_generator(
                            mode=report_mode,
                            youtube_service=youtube_service,
                            db_conn=db_conn,
                            summary_data=summary_data,
                            progress_manager=progress_manager
                        )
                        if report_result.get("success"):
                            summary_data.setdefault("report_generator_runs", []).append({
                                "context": "after_sync",
                                "mode": report_mode,
                                "success": True
                            })
                
                # V25: CORREÇÃO AUTOMÁTICA DE UPLOADS PARCIAIS (pós-processamento)
                fix_stats_post = auto_fix_partial_uploads(youtube_service, db_conn, summary_data)
                summary_data.setdefault("auto_fix_stats", {})["post"] = fix_stats_post
                
                # V25: VALIDAÇÃO E LIMPEZA DE VÍDEOS DEFEITUOSOS (pós-processamento)
                validation_stats_post = validate_and_clean_defective_videos(youtube_service, db_conn, summary_data)
                summary_data.setdefault("validation_stats", {})["post"] = validation_stats_post

            summary_data["final_status_message"] = "Long video upload process completed."
            exit_code = 0
            # A execução do modo de vídeos longos termina aqui e vai para o 'finally'
            return

        # MODO 2 (Segunda Prioridade): Enviar apenas Shorts de Salmos.
        # Se o Modo 1 estiver desativado e ENVIAR_SOMENTE_SHORTS_SALMOS estiver configurado
        # (com 'ALL', 'PT-BR', etc.), o script executará APENAS a lógica para enviar
        # os vídeos da configuração "Shorts_Salmos", publicando-os imediatamente.
        # A lógica de agendamento normal é ignorada.
        # >>> NOVA LÓGICA DE CONTROLE PARA SHORTS DE SALMOS <<<
        elif ENVIAR_SOMENTE_SHORTS_SALMOS:
            print(f"'''{ConsoleColors.HEADER}{ConsoleColors.BOLD}--- Starting YouTube Upload Script in SHORTS SALMOS ONLY Mode ---{ConsoleColors.ENDC}'''")
            logging.info(f"--- Starting YouTube Upload Script in SHORTS SALMOS ONLY Mode (Mode: {ENVIAR_SOMENTE_SHORTS_SALMOS}) ---")
            
            db_conn = connect_db(DB_PATH)
            if not db_conn:
                # ... (o tratamento de erro aqui é idêntico ao do modo de vídeos longos)
                return
            initialize_db(db_conn, VIDEO_TYPES, summary_data)
            youtube_service = get_authenticated_service(summary_data)
            if not youtube_service:
                # ... (o tratamento de erro aqui é idêntico ao do modo de vídeos longos)
                return

            # V25: SANEAMENTO PRÉ-PROCESSAMENTO
            sanitize_stats_pre = sanitize_database_and_files(youtube_service, db_conn, summary_data, phase="pre")
            summary_data.setdefault("sanitize_stats", {})["pre"] = sanitize_stats_pre
            fix_stats_pre = auto_fix_partial_uploads(youtube_service, db_conn, summary_data)
            summary_data.setdefault("auto_fix_stats", {})["pre"] = fix_stats_pre
            validation_stats_pre = validate_and_clean_defective_videos(youtube_service, db_conn, summary_data)
            summary_data.setdefault("validation_stats", {})["pre"] = validation_stats_pre

            process_shorts_salmos_only_uploads(youtube_service, db_conn, summary_data)

            # V25: SANEAMENTO PÓS-PROCESSAMENTO
            sanitize_stats_post = sanitize_database_and_files(youtube_service, db_conn, summary_data, phase="post", progress_manager=None)
            summary_data.setdefault("sanitize_stats", {})["post"] = sanitize_stats_post
            fix_stats_post = auto_fix_partial_uploads(youtube_service, db_conn, summary_data)
            summary_data.setdefault("auto_fix_stats", {})["post"] = fix_stats_post
            validation_stats_post = validate_and_clean_defective_videos(youtube_service, db_conn, summary_data)
            summary_data.setdefault("validation_stats", {})["post"] = validation_stats_post

            summary_data["final_status_message"] = "Shorts Salmos Only upload process completed."
            exit_code = 0
            return

        # MODO 2.5 (Prioridade Intermediária): Envio Contínuo Imediato.
        # Se os modos 1 e 2 estiverem desativados e MODO_ENVIO_CONTINUO for True,
        # o script entra em um loop infinito para enviar vídeos da sequência intercalada
        # até não haver mais vídeos ou ocorrer um erro de quota.
        elif MODO_ENVIO_CONTINUO:
            print(f"'''{ConsoleColors.HEADER}{ConsoleColors.BOLD}--- Starting YouTube Upload Script in CONTINUOUS UPLOAD Mode ---{ConsoleColors.ENDC}'''")
            logging.info("--- Starting YouTube Upload Script in CONTINUOUS UPLOAD Mode ---")

            db_conn = connect_db(DB_PATH)
            if not db_conn: return
            initialize_db(db_conn, VIDEO_TYPES, summary_data)
            
            # Verificar quantos vídeos já foram enviados hoje
            videos_sent_today = count_videos_sent_today(db_conn)
            if videos_sent_today >= MAX_VIDEOS_PER_DAY:
                print(f"\n{ConsoleColors.WARNING}{'='*80}{ConsoleColors.ENDC}")
                print(f"{ConsoleColors.WARNING}⚠ ATENÇÃO: Limite diário já atingido ou excedido!{ConsoleColors.ENDC}")
                print(f"{ConsoleColors.WARNING}  Vídeos enviados hoje: {videos_sent_today}{ConsoleColors.ENDC}")
                print(f"{ConsoleColors.WARNING}  Limite diário: {MAX_VIDEOS_PER_DAY} vídeos{ConsoleColors.ENDC}")
                print(f"{ConsoleColors.WARNING}  O script não tentará enviar mais vídeos hoje.{ConsoleColors.ENDC}")
                if videos_sent_today > MAX_VIDEOS_PER_DAY:
                    print(f"{ConsoleColors.FAIL}  ⚠ EXCEDIDO: {videos_sent_today - MAX_VIDEOS_PER_DAY} vídeos acima do limite!{ConsoleColors.ENDC}")
                    print(f"{ConsoleColors.WARNING}  Sugestão: Verifique a data dos vídeos no banco de dados.{ConsoleColors.ENDC}")
                print(f"{ConsoleColors.WARNING}{'='*80}{ConsoleColors.ENDC}\n")
                logging.warning(f"Limite diário já atingido: {videos_sent_today} vídeos enviados hoje (limite: {MAX_VIDEOS_PER_DAY})")
            
            youtube_service = get_authenticated_service(summary_data)
            if not youtube_service: return

            # Criar ProgressManager para sanitização e uploads
            estimated_total_operations = 2000
            with ProgressManager(total_videos=estimated_total_operations) as progress_manager:
                # V25: SANEAMENTO PRÉ-PROCESSAMENTO
                # Ajustar limite de sincronização baseado no limite diário antes de iniciar
                adjusted_sync_limit = None
                if ENABLE_AUTO_PLAYLIST_FIX_IN_SANITIZATION:
                    adjusted_sync_limit = adjust_sync_limit_based_on_daily_limit(db_conn, SANITIZATION_SYNC_STRATEGY)
                
                sanitize_stats_pre = sanitize_database_and_files(youtube_service, db_conn, summary_data, phase="pre", progress_manager=progress_manager, adjusted_sync_limit=adjusted_sync_limit)
                summary_data.setdefault("sanitize_stats", {})["pre"] = sanitize_stats_pre
                
                # V26: Executar Report Generator após sincronização pré-processamento (se houver)
                sync_performed_pre = sanitize_stats_pre.get("videos_fixed_in_playlist", 0) > 0 if sanitize_stats_pre else False
                if sync_performed_pre or ENABLE_AUTO_PLAYLIST_FIX_IN_SANITIZATION:
                    should_run, report_mode = should_run_report(
                        context="after_sync",
                        videos_uploaded=0,
                        quota_remaining=summary_data.get("quota_limit", DAILY_QUOTA_LIMIT) - summary_data.get("estimated_quota_used", 0),
                        sync_performed=True
                    )
                    if should_run:
                        report_result = run_report_generator(
                            mode=report_mode,
                            youtube_service=youtube_service,
                            db_conn=db_conn,
                            summary_data=summary_data,
                            progress_manager=progress_manager
                        )
                        if report_result.get("success"):
                            summary_data.setdefault("report_generator_runs", []).append({
                                "context": "after_sync_pre",
                                "mode": report_mode,
                                "success": True
                            })
                
                fix_stats_pre = auto_fix_partial_uploads(youtube_service, db_conn, summary_data)
                summary_data.setdefault("auto_fix_stats", {})["pre"] = fix_stats_pre
                validation_stats_pre = validate_and_clean_defective_videos(youtube_service, db_conn, summary_data)
                summary_data.setdefault("validation_stats", {})["pre"] = validation_stats_pre

                # Prepara as playlists uma vez
                for video_type_key, video_type_config in VIDEO_TYPES.items():
                    if video_type_config.get("enabled", True) and video_type_key != "Long_Psalms":
                        for lang_code, lang_config in video_type_config.get("languages", {}).items():
                            playlist_name = lang_config.get("playlist_name")
                            if playlist_name:
                                playlist_id = get_or_create_playlist(youtube_service, playlist_name, summary_data)
                                if playlist_id: VIDEO_TYPES[video_type_key]["languages"].get(lang_code, {})["playlist_id"] = playlist_id

                cycle_count = 0
                quota_exceeded_flag = False
                max_cycles = 10000  # Proteção contra loops infinitos
                consecutive_empty_cycles = 0
                max_consecutive_empty = 10  # Sair após 10 ciclos vazios consecutivos (aumentado para evitar parar prematuramente)
                
                # Calcular estimativa de vídeos baseada na quota disponível
                # Cada vídeo consome ~1.700 unidades (upload + thumbnail + playlist)
                quota_limit = summary_data.get("quota_limit", 35000)
                estimated_quota_used = summary_data.get("estimated_quota_used", 0)
                quota_available = max(0, quota_limit - estimated_quota_used)
                estimated_videos_possible = int(quota_available / 1700)  # Estimativa conservadora
                # Garantir um mínimo de 100 vídeos para a barra não ficar muito pequena
                total_videos_for_progress = max(100, estimated_videos_possible + 50)
                
                # Criar ProgressManager UMA VEZ antes do loop (barra global fixa)
                # A barra global mostrará o progresso acumulado de todos os ciclos
                # Debug: Verificar se RICH_AVAILABLE está definido corretamente
                logging.info(f"RICH_AVAILABLE = {RICH_AVAILABLE}")
                if RICH_AVAILABLE:
                    print(f"{ConsoleColors.OKBLUE}✓ Rich disponível - Inicializando barras de progresso...{ConsoleColors.ENDC}")
                    logging.info("Rich está disponível, inicializando ProgressManager")
                else:
                    print(f"{ConsoleColors.WARNING}⚠ Biblioteca Rich não está disponível. Barras de progresso desabilitadas.{ConsoleColors.ENDC}")
                    print(f"{ConsoleColors.WARNING}  Instale com: pip install rich{ConsoleColors.ENDC}")
                    logging.warning("Rich NÃO está disponível - tentando importar novamente para debug")
                    try:
                        from rich.console import Console
                        logging.warning("Rich pode ser importado manualmente! RICH_AVAILABLE pode estar incorreto.")
                    except ImportError as e:
                        logging.error(f"Rich realmente não pode ser importado: {e}")
                    print()
                
                # Usar o mesmo progress_manager já criado no início do bloco with
                video_counter = 0  # Contador global de vídeos processados (baseado em uploads reais)
                
                # Verificar se o ProgressManager foi inicializado corretamente
                if RICH_AVAILABLE:
                    if progress_manager.progress:
                        print(f"{ConsoleColors.OKGREEN}✓ Barras de progresso inicializadas com sucesso!{ConsoleColors.ENDC}\n")
                    else:
                        print(f"{ConsoleColors.WARNING}⚠ ProgressManager não conseguiu inicializar as barras.{ConsoleColors.ENDC}\n")
                
                # Verificar se deve pular uploads (modo de sincronização completa) ANTES do loop
                if SKIP_UPLOADS_ON_FULL_SYNC_DAY:
                    logging.info("SKIP_UPLOADS_ON_FULL_SYNC_DAY está ativo. Pulando uploads de vídeos novos.")
                    print(f"{ConsoleColors.WARNING}⚠ Modo de Sincronização Completa: Uploads de vídeos novos estão desabilitados.{ConsoleColors.ENDC}")
                    print(f"{ConsoleColors.OKCYAN}  Apenas sincronização de playlists será executada.{ConsoleColors.ENDC}")
                    print(f"{ConsoleColors.OKCYAN}  Pulando loop de uploads contínuos...{ConsoleColors.ENDC}\n")
                    # Não entrar no loop de uploads, mas continuar para permitir sanitização pós-processamento
                else:
                    while cycle_count < max_cycles: # Loop com proteção
                        cycle_count += 1
                        logging.info(f"--- Starting Continuous Upload Cycle #{cycle_count} ---")
                        print(f"'''\n{ConsoleColors.OKCYAN}{ConsoleColors.BOLD}--- Iniciando Ciclo de Envio Contínuo #{cycle_count} ---{ConsoleColors.ENDC}'''")
                        
                        uploads_in_this_cycle = 0
                        estimated_videos_per_cycle = len(upload_sequence)
                        
                        # Mostrar estatísticas acumuladas
                        total_uploads_so_far = summary_data.get("successful_uploads", 0)
                        estimated_quota_used = summary_data.get("estimated_quota_used", 0)
                        quota_limit = summary_data.get("quota_limit", 35000)
                        quota_percentage = (estimated_quota_used / quota_limit * 100) if quota_limit > 0 else 0
                        
                        print(f"{ConsoleColors.OKBLUE}📊 Estatísticas Acumuladas:{ConsoleColors.ENDC}")
                        print(f"{ConsoleColors.OKGREEN}  ✓ Uploads bem-sucedidos: {total_uploads_so_far}{ConsoleColors.ENDC}")
                        print(f"{ConsoleColors.OKCYAN}  📈 Quota usada: {estimated_quota_used:,} / {quota_limit:,} unidades ({quota_percentage:.1f}%){ConsoleColors.ENDC}")
                        print(f"{ConsoleColors.OKCYAN}  🔄 Ciclo atual: {cycle_count}{ConsoleColors.ENDC}\n")
                        
                        for item_idx, (video_type, lang_code) in enumerate(upload_sequence):
                            # Verificar se há override de vídeos por slot (opção 6 - Light mode)
                            if videos_per_slot_override > 0 and item_idx >= videos_per_slot_override:
                                if not ENABLE_OPTIMIZED_LOGS:
                                    logging.info(f"Limite de {videos_per_slot_override} vídeos/ciclo atingido (Light Mode). Próximo ciclo.")
                                break
                            
                            log_prefix = f"[Cycle {cycle_count} | Item {item_idx+1}/{len(upload_sequence)} ({video_type}/{lang_code})]: "
                            video_type_config = VIDEO_TYPES.get(video_type)
                            if not video_type_config or not video_type_config.get("enabled", True): continue
                            if lang_code not in video_type_config.get("languages", {}): continue

                            try:
                                # Incrementar contador apenas quando realmente processar um vídeo
                                # O video_index será baseado no número real de uploads bem-sucedidos
                                current_upload_count = summary_data.get("successful_uploads", 0)
                                if process_single_upload_for_type_lang(
                                    youtube_service, db_conn, video_type, video_type_config, lang_code, None, 
                                    log_prefix, summary_data, progress_manager=progress_manager, video_index=current_upload_count + 1
                                ):
                                    uploads_in_this_cycle += 1
                                    consecutive_empty_cycles = 0  # Reset contador se houver progresso
                                    video_counter += 1  # Incrementar apenas após upload bem-sucedido
                                    time.sleep(5)
                            except QuotaExceededError as qe:
                                err_msg = f"STOPPING UPLOAD CYCLES DUE TO YOUTUBE QUOTA (during processing of type '{video_type}'): {qe}"
                                logging.critical(err_msg)
                                print(f"{ConsoleColors.FAIL}{ConsoleColors.BOLD}CRITICAL: {err_msg}{ConsoleColors.ENDC}")
                                summary_data["quota_exceeded_event"] = True
                                summary_data["final_status_message"] = f"HALTED: YouTube API Quota Exceeded - {qe}"
                                summary_data["errors_encountered"].append((f"Continuous Upload ({video_type})", "QuotaExceededError", str(qe)))
                                quota_exceeded_flag = True
                                break # Break from the for loop
                            except InsufficientPermissionsError as pe:
                                err_msg = f"STOPPING UPLOAD CYCLES DUE TO INSUFFICIENT PERMISSIONS (during processing of type '{video_type}'): {pe}"
                                logging.critical(err_msg)
                                print(f"{ConsoleColors.FAIL}{ConsoleColors.BOLD}CRITICAL: {err_msg}{ConsoleColors.ENDC}")
                                print(f"{ConsoleColors.WARNING}O token de autenticação precisa ser atualizado com novos escopos.{ConsoleColors.ENDC}")
                                print(f"{ConsoleColors.WARNING}Removendo token antigo e solicitando nova autenticação...{ConsoleColors.ENDC}")
                                token_path = Path(TOKEN_PICKLE_FILE)
                                try:
                                    if token_path.exists():
                                        token_path.unlink()
                                        logging.info(f"Removed token file: {token_path}")
                                except Exception as e:
                                    logging.error(f"Error removing token file: {e}")
                                summary_data["final_status_message"] = f"HALTED: YouTube API Insufficient Permissions - {pe}"
                                summary_data["errors_encountered"].append((f"Continuous Upload ({video_type})", "InsufficientPermissionsError", str(pe)))
                                quota_exceeded_flag = True
                                break # Break from the for loop

                        # Resumo do ciclo
                        total_uploads_now = summary_data.get("successful_uploads", 0)
                        estimated_quota_now = summary_data.get("estimated_quota_used", 0)
                        quota_percentage_now = (estimated_quota_now / quota_limit * 100) if quota_limit > 0 else 0
                        quota_remaining_now = quota_limit - estimated_quota_now
                        
                        print(f"\n{ConsoleColors.OKCYAN}{'='*80}{ConsoleColors.ENDC}")
                        print(f"{ConsoleColors.OKCYAN}Resumo do Ciclo #{cycle_count}:{ConsoleColors.ENDC}")
                        print(f"{ConsoleColors.OKBLUE}  Uploads neste ciclo: {uploads_in_this_cycle}{ConsoleColors.ENDC}")
                        print(f"{ConsoleColors.OKGREEN}  Total de uploads: {total_uploads_now}{ConsoleColors.ENDC}")
                        print(f"{ConsoleColors.OKCYAN}  Quota usada: {estimated_quota_now:,} / {quota_limit:,} ({quota_percentage_now:.1f}%){ConsoleColors.ENDC}")
                        print(f"{ConsoleColors.OKCYAN}{'='*80}{ConsoleColors.ENDC}\n")
                        
                        # V26: Executar Report Generator após uploads bem-sucedidos
                        if uploads_in_this_cycle > 0:
                            should_run, report_mode = should_run_report(
                                context="after_uploads",
                                videos_uploaded=uploads_in_this_cycle,
                                quota_remaining=quota_remaining_now,
                                sync_performed=False
                            )
                            if should_run:
                                report_result = run_report_generator(
                                    mode=report_mode,
                                    youtube_service=youtube_service,
                                    db_conn=db_conn,
                                    summary_data=summary_data,
                                    progress_manager=progress_manager
                                )
                                if report_result.get("success"):
                                    summary_data.setdefault("report_generator_runs", []).append({
                                        "context": "after_uploads",
                                        "mode": report_mode,
                                        "cycle": cycle_count,
                                        "success": True
                                    })
                        
                        # V26: Verificar se quota está baixa e executar report generator
                        if quota_remaining_now < REPORT_QUOTA_THRESHOLD:
                            should_run, report_mode = should_run_report(
                                context="quota_low",
                                videos_uploaded=uploads_in_this_cycle,
                                quota_remaining=quota_remaining_now,
                                sync_performed=False
                            )
                            if should_run:
                                report_result = run_report_generator(
                                    mode=report_mode,
                                    youtube_service=youtube_service,
                                    db_conn=db_conn,
                                    summary_data=summary_data,
                                    progress_manager=progress_manager
                                )
                                if report_result.get("success"):
                                    summary_data.setdefault("report_generator_runs", []).append({
                                        "context": "quota_low",
                                        "mode": report_mode,
                                        "cycle": cycle_count,
                                        "success": True
                                    })
                        
                        if uploads_in_this_cycle == 0 and not quota_exceeded_flag:
                            consecutive_empty_cycles += 1
                            logging.info(f"Nenhum vídeo foi enviado neste ciclo completo. Ciclos vazios consecutivos: {consecutive_empty_cycles}/{max_consecutive_empty}")
                            print(f"{ConsoleColors.WARNING}⚠ Nenhum vídeo enviado neste ciclo. Ciclos vazios consecutivos: {consecutive_empty_cycles}/{max_consecutive_empty}{ConsoleColors.ENDC}")
                            if consecutive_empty_cycles >= max_consecutive_empty:
                                logging.info("Múltiplos ciclos vazios consecutivos detectados. Encerrando o script, pois não há mais vídeos disponíveis.")
                                print(f"{ConsoleColors.OKGREEN}{ConsoleColors.BOLD}Nenhum vídeo enviado em {consecutive_empty_cycles} ciclos consecutivos. Provavelmente não há mais vídeos disponíveis. Encerrando.{ConsoleColors.ENDC}")
                                break # Sai do loop while
                        
                        if quota_exceeded_flag:
                            logging.info("YouTube quota exceeded. Stopping continuous upload loop.")
                            print(f"\n{ConsoleColors.FAIL}{ConsoleColors.BOLD}{'='*80}{ConsoleColors.ENDC}")
                            print(f"{ConsoleColors.FAIL}{ConsoleColors.BOLD}🚫 QUOTA DO YOUTUBE ESTOURADA!{ConsoleColors.ENDC}")
                            print(f"{ConsoleColors.FAIL}  Total de uploads realizados: {total_uploads_now}{ConsoleColors.ENDC}")
                            print(f"{ConsoleColors.FAIL}  Quota usada: {estimated_quota_now:,} / {quota_limit:,} unidades{ConsoleColors.ENDC}")
                            print(f"{ConsoleColors.FAIL}{ConsoleColors.BOLD}{'='*80}{ConsoleColors.ENDC}\n")
                            break # Break from the while loop
            
            if cycle_count >= max_cycles:
                logging.warning(f"Limite máximo de ciclos ({max_cycles}) atingido. Encerrando para evitar loop infinito.")
                print(f"{ConsoleColors.WARNING}{ConsoleColors.BOLD}Limite máximo de ciclos atingido. Encerrando.{ConsoleColors.ENDC}")

            # V25: SANEAMENTO PÓS-PROCESSAMENTO
            sanitize_stats_post = sanitize_database_and_files(youtube_service, db_conn, summary_data, phase="post", progress_manager=None)
            summary_data.setdefault("sanitize_stats", {})["post"] = sanitize_stats_post
            
            # V26: Executar Report Generator após sincronização pós-processamento (se houver)
            sync_performed_post = sanitize_stats_post.get("videos_fixed_in_playlist", 0) > 0 if sanitize_stats_post else False
            if sync_performed_post or ENABLE_AUTO_PLAYLIST_FIX_IN_SANITIZATION:
                should_run, report_mode = should_run_report(
                    context="after_sync",
                    videos_uploaded=summary_data.get("successful_uploads", 0),
                    quota_remaining=summary_data.get("quota_limit", DAILY_QUOTA_LIMIT) - summary_data.get("estimated_quota_used", 0),
                    sync_performed=True
                )
                if should_run:
                    report_result = run_report_generator(
                        mode=report_mode,
                        youtube_service=youtube_service,
                        db_conn=db_conn,
                        summary_data=summary_data,
                        progress_manager=None
                    )
                    if report_result.get("success"):
                        summary_data.setdefault("report_generator_runs", []).append({
                            "context": "after_sync_post",
                            "mode": report_mode,
                            "success": True
                        })
            
            fix_stats_post = auto_fix_partial_uploads(youtube_service, db_conn, summary_data)
            summary_data.setdefault("auto_fix_stats", {})["post"] = fix_stats_post

            summary_data["final_status_message"] = "Continuous upload process completed."
            return

        # MODO 3 (Padrão): Agendamento Normal de Shorts.
        # Se os Modos 1 e 2 estiverem desativados, o script executa sua lógica padrão:
        # Ele segue a sequência definida em INTERLEAVED_UPLOAD_SEQUENCE e as regras de
        # agendamento (ENABLE_SCHEDULING, TRIPLE_SCHEDULE_TIMES_HHMMSS, etc.).
        # Se SOMENTE_ENVIAR_VIDEOS_LONGOS for False, o código abaixo é executado
        
        # Verificar se deve pular uploads para focar em sincronização
        skip_uploads_for_sync = (ENABLE_AUTO_PLAYLIST_FIX_IN_SANITIZATION and 
                                 SANITIZATION_SYNC_STRATEGY == "full_sync_day" and 
                                 SKIP_UPLOADS_ON_FULL_SYNC_DAY)
        
        if skip_uploads_for_sync:
            print(f"'''{ConsoleColors.HEADER}{ConsoleColors.BOLD}--- Starting YouTube Upload Script in SYNC-ONLY Mode ---{ConsoleColors.ENDC}'''")
            print(f"{ConsoleColors.WARNING}Modo de sincronização completa ativado. Uploads de vídeos serão pulados para focar na sincronização de playlists.{ConsoleColors.ENDC}")
            logging.info("--- Starting YouTube Upload Script in SYNC-ONLY Mode ---")
            logging.info("Sync-only mode: Video uploads will be skipped to focus on playlist synchronization")
        else:
            print(f"'''{ConsoleColors.HEADER}{ConsoleColors.BOLD}--- Starting Multi-Type/Language YouTube Upload Script (V25) ---{ConsoleColors.ENDC}'''")
            logging.info("--- Starting Multi-Type/Language YouTube Upload Script (V25) ---")

        db_conn = connect_db(DB_PATH)
        if not db_conn:
            err_msg = "Database connection failed. Exiting."
            logging.critical(err_msg)
            print(f"{ConsoleColors.FAIL}{ConsoleColors.BOLD}{err_msg}{ConsoleColors.ENDC}")
            print(f"{ConsoleColors.WARNING}Caminho tentado: {DB_PATH}{ConsoleColors.ENDC}")
            print(f"{ConsoleColors.WARNING}Para usar outro arquivo, defina a variável de ambiente: BLESSED_QUIZ_DB_PATH=<caminho>{ConsoleColors.ENDC}")
            summary_data["errors_encountered"].append(("Initialization", "DB Connection Failed", err_msg))
            summary_data["final_status_message"] = "FAILED: Database connection error."
            exit_code = 1
            return # Goes to finally

        initialize_db(db_conn, VIDEO_TYPES, summary_data)

        # Verificar quantos vídeos já foram enviados hoje ANTES de autenticar
        videos_sent_today = count_videos_sent_today(db_conn)
        if videos_sent_today >= MAX_VIDEOS_PER_DAY:
            print(f"\n{ConsoleColors.WARNING}{'='*80}{ConsoleColors.ENDC}")
            print(f"{ConsoleColors.WARNING}⚠ ATENÇÃO: Limite diário já atingido ou excedido!{ConsoleColors.ENDC}")
            print(f"{ConsoleColors.WARNING}  Vídeos enviados hoje: {videos_sent_today}{ConsoleColors.ENDC}")
            print(f"{ConsoleColors.WARNING}  Limite diário: {MAX_VIDEOS_PER_DAY} vídeos{ConsoleColors.ENDC}")
            print(f"{ConsoleColors.WARNING}  O script não tentará enviar mais vídeos hoje.{ConsoleColors.ENDC}")
            if videos_sent_today > MAX_VIDEOS_PER_DAY:
                print(f"{ConsoleColors.FAIL}  ⚠ EXCEDIDO: {videos_sent_today - MAX_VIDEOS_PER_DAY} vídeos acima do limite!{ConsoleColors.ENDC}")
            print(f"{ConsoleColors.WARNING}{'='*80}{ConsoleColors.ENDC}\n")
            logging.warning(f"Limite diário já atingido: {videos_sent_today} vídeos enviados hoje (limite: {MAX_VIDEOS_PER_DAY})")

        youtube_service = get_authenticated_service(summary_data)
        
        # V25: SANEAMENTO PRÉ-PROCESSAMENTO
        # Ajustar limite de sincronização baseado no limite diário antes de iniciar
        adjusted_sync_limit = None
        if ENABLE_AUTO_PLAYLIST_FIX_IN_SANITIZATION:
            adjusted_sync_limit = adjust_sync_limit_based_on_daily_limit(db_conn, SANITIZATION_SYNC_STRATEGY)
        
        sanitize_stats_pre = sanitize_database_and_files(
            youtube_service,
            db_conn,
            summary_data,
            phase="pre",
            adjusted_sync_limit=adjusted_sync_limit,
        )
        summary_data.setdefault("sanitize_stats", {})["pre"] = sanitize_stats_pre
        
        # V26: Executar Report Generator após sincronização pré-processamento (se houver)
        sync_performed_pre = sanitize_stats_pre.get("videos_fixed_in_playlist", 0) > 0 if sanitize_stats_pre else False
        if sync_performed_pre or ENABLE_AUTO_PLAYLIST_FIX_IN_SANITIZATION:
            should_run, report_mode = should_run_report(
                context="after_sync",
                videos_uploaded=0,
                quota_remaining=summary_data.get("quota_limit", DAILY_QUOTA_LIMIT) - summary_data.get("estimated_quota_used", 0),
                sync_performed=True
            )
            if should_run:
                # Neste ponto do fluxo padrão ainda não existe um ProgressManager ativo.
                # Passamos None explicitamente para evitar uso de variável local não inicializada.
                report_result = run_report_generator(
                    mode=report_mode,
                    youtube_service=youtube_service,
                    db_conn=db_conn,
                    summary_data=summary_data,
                    progress_manager=None,
                )
                if report_result.get("success"):
                    summary_data.setdefault("report_generator_runs", []).append({
                        "context": "after_sync_pre",
                        "mode": report_mode,
                        "success": True
                    })
        
        fix_stats_pre = auto_fix_partial_uploads(youtube_service, db_conn, summary_data)
        summary_data.setdefault("auto_fix_stats", {})["pre"] = fix_stats_pre
        validation_stats_pre = validate_and_clean_defective_videos(youtube_service, db_conn, summary_data)
        summary_data.setdefault("validation_stats", {})["pre"] = validation_stats_pre
        if not youtube_service:
            err_msg = "YouTube authentication failed. Exiting."
            logging.critical(err_msg)
            # get_authenticated_service already prints and updates summary
            summary_data["final_status_message"] = "FAILED: YouTube authentication error."
            exit_code = 1
            return # Goes to finally

        logging.info("--- Starting Playlist ID Fetch/Create Phase ---")
        print(f"'''{ConsoleColors.OKBLUE}--- Starting Playlist ID Fetch/Create Phase ---{ConsoleColors.ENDC}'''")
        for video_type_key, video_type_config in VIDEO_TYPES.items():
            if not video_type_config.get("enabled", True):
                logging.info(f"Skipping playlist fetch/create for disabled video type: {video_type_key}")
                continue
            # >>> Adicionado: Não buscar playlists de vídeos longos no modo normal <<<
            if video_type_key == "Long_Psalms":
                continue
            for lang_code, lang_config in video_type_config.get("languages", {}).items():
                playlist_name = lang_config.get("playlist_name")
                if not playlist_name:
                    logging.warning(f"No playlist_name for VT '{video_type_key}', Lang '{lang_code}'. Skipping.")
                    continue
                
                playlist_id = get_or_create_playlist(youtube_service, playlist_name, summary_data)
                if playlist_id: VIDEO_TYPES[video_type_key]["languages"].get(lang_code, {})["playlist_id"] = playlist_id

        logging.info("--- Finished Playlist ID Fetch/Create Phase ---")
        print(f"'''{ConsoleColors.OKBLUE}--- Finished Playlist ID Fetch/Create Phase ---{ConsoleColors.ENDC}'''")
        
        start_date_for_scheduling = date.today()
        if ENABLE_SCHEDULING and START_SCHEDULING_AFTER_LAST_UPLOADED:
            latest_scheduled_dt_utc = get_latest_scheduled_upload_time(youtube_service, summary_data)
            if latest_scheduled_dt_utc:
                start_date_for_scheduling = latest_scheduled_dt_utc.date() + timedelta(days=1)
                logging.info(f"Last scheduled: {latest_scheduled_dt_utc.date()}. New scheduling from {start_date_for_scheduling}.")
            else:
                logging.info(f"No future-scheduled videos. Scheduling from today: {start_date_for_scheduling}.")
        elif ENABLE_SCHEDULING:
            logging.info(f"Scheduling from today: {start_date_for_scheduling} (START_SCHEDULING_AFTER_LAST_UPLOADED is False).")

        # Determine the number of main loops (iterations) to run.
        videos_per_cycle = len(upload_sequence)  # Definir aqui para uso posterior
        
        if ENABLE_SCHEDULING:
            iterations = NUM_DAYS_TO_SCHEDULE if NUM_DAYS_TO_SCHEDULE > 0 else 1
            logging.info(f"SCHEDULING ENABLED: Script will run for {iterations} day(s).")
        else:
            # Use a new variable for immediate upload cycles.
            iterations = NUM_IMMEDIATE_UPLOAD_CYCLES if 'NUM_IMMEDIATE_UPLOAD_CYCLES' in globals() and NUM_IMMEDIATE_UPLOAD_CYCLES > 0 else 1
            logging.info(f"SCHEDULING DISABLED: Script will run for {iterations} immediate upload cycle(s).")

        print(f"{ConsoleColors.OKBLUE}Total upload iterations to perform: {iterations}{ConsoleColors.ENDC}")

        base_schedule_time_str = "21:00:00"
        base_schedule_offset_str = "+00:00"
        if ENABLE_SCHEDULING:
            match = re.search(r"T(\d{2}:\d{2}:\d{2})(.*)", SCHEDULE_BASE_DATETIME_ISO)
            if match:
                base_schedule_time_str = match.group(1)
                offset_part = match.group(2)
                if offset_part == 'Z' or re.match(r"^[+-]\d{2}:\d{2}$", offset_part):
                    base_schedule_offset_str = offset_part
                logging.info(f"Using schedule time '{base_schedule_time_str}' and offset '{base_schedule_offset_str}'.")
            else:
                logging.warning(f"Could not parse SCHEDULE_BASE_DATETIME_ISO. Using defaults.")

        # Calcular quantos vídeos extras podem ser enviados no primeiro dia
        extra_videos_first_day = 0
        if ENABLE_SCHEDULING and ENABLE_TRIPLE_SCHEDULING:
            base_videos_per_day = len(TRIPLE_SCHEDULE_TIMES_HHMMSS) * videos_per_cycle
            if base_videos_per_day < MAX_VIDEOS_PER_DAY:
                extra_videos_first_day = MAX_VIDEOS_PER_DAY - base_videos_per_day
                logging.info(f"Agendamento triplo: {base_videos_per_day} vídeos base + {extra_videos_first_day} extras = {MAX_VIDEOS_PER_DAY} vídeos no primeiro dia")

        for day_offset in range(iterations):
            publish_date = start_date_for_scheduling + timedelta(days=day_offset)
            schedule_slots_for_this_day: List[Optional[str]] = []
            day_description_for_log = f"Day {day_offset+1}/{iterations} ({publish_date.strftime('%Y-%m-%d')})"
            
            # Armazenar quantos slots normais existem (para identificar slots extras depois)
            normal_slots_count = 0
            
            if ENABLE_SCHEDULING:
                times_to_schedule = TRIPLE_SCHEDULE_TIMES_HHMMSS if ENABLE_TRIPLE_SCHEDULING else [base_schedule_time_str]
                
                # Primeiro, adicionar os slots normais
                logging.info(f"[{day_description_for_log}] Preparing {len(times_to_schedule)} schedule slot(s).")
                for time_hhmmss in times_to_schedule:
                    try:
                        slot_iso = f"{publish_date.strftime('%Y-%m-%d')}T{time_hhmmss}{base_schedule_offset_str}"
                        schedule_slots_for_this_day.append(slot_iso)
                        normal_slots_count += 1
                    except Exception as e:
                        logging.error(f"[{day_description_for_log}] Error constructing ISO for slot {time_hhmmss}: {e}. Slot skipped.")
                
                # No primeiro dia, adicionar slots extras se houver espaço na quota
                if day_offset == 0 and extra_videos_first_day > 0:
                    # Calcular quantos slots extras são necessários
                    # Se temos 3 vídeos extras e cada slot envia 6, precisamos de 1 slot (mas limitaremos a 3 vídeos)
                    extra_slots_needed = 1 if extra_videos_first_day > 0 else 0
                    # Adicionar um horário extra (usar o último horário + 1 hora como padrão)
                    last_time = TRIPLE_SCHEDULE_TIMES_HHMMSS[-1] if ENABLE_TRIPLE_SCHEDULING else base_schedule_time_str
                    try:
                        # Parsear hora e adicionar 1 hora
                        from datetime import datetime as dt
                        time_obj = dt.strptime(last_time, "%H:%M:%S").time()
                        extra_hour = (time_obj.hour + 1) % 24
                        extra_time = f"{extra_hour:02d}:{time_obj.minute:02d}:{time_obj.second:02d}"
                        for _ in range(extra_slots_needed):
                            slot_iso = f"{publish_date.strftime('%Y-%m-%d')}T{extra_time}{base_schedule_offset_str}"
                            schedule_slots_for_this_day.append(slot_iso)
                        logging.info(f"[{day_description_for_log}] Adicionando {extra_slots_needed} slot(s) extra(s) para maximizar quota (horário: {extra_time}, {extra_videos_first_day} vídeos extras de {videos_per_cycle} possíveis)")
                        # Armazenar informação sobre quantos vídeos extras devem ser enviados neste slot
                        # Isso será verificado durante o processamento do slot
                    except Exception as e:
                        logging.warning(f"[{day_description_for_log}] Erro ao criar slots extras: {e}. Continuando sem extras.")
            else:
                logging.info(f"--- Upload Cycle: Immediate Upload (Scheduling Disabled) ---")
                schedule_slots_for_this_day.append(None)

            if not schedule_slots_for_this_day and ENABLE_SCHEDULING:
                logging.warning(f"[{day_description_for_log}] No valid schedule slots prepared. Skipping this day.")
                continue

            for slot_index, current_schedule_iso_for_slot in enumerate(schedule_slots_for_this_day):
                slot_desc_log = f"Slot {slot_index+1}/{len(schedule_slots_for_this_day)}" if ENABLE_SCHEDULING else "Immediate"
                day_log_prefix = f"[{day_description_for_log} | {slot_desc_log} - Target: {current_schedule_iso_for_slot or 'Now'}] "
                logging.info(f"--- Processing {day_log_prefix}---")
                print(f"'''\n{ConsoleColors.OKCYAN}{ConsoleColors.BOLD}--- Processing {day_log_prefix}---{ConsoleColors.ENDC}'''")
                
                # Pular uploads se estiver em modo de sincronização completa
                if skip_uploads_for_sync:
                    logging.info(f"{day_log_prefix}Sync-only mode: Skipping video uploads to preserve quota for playlist synchronization")
                    print(f"{ConsoleColors.WARNING}{day_log_prefix}Modo de sincronização: Uploads de vídeos pulados.{ConsoleColors.ENDC}")
                    continue
                
                if INTERLEAVE_QUIZ_PSALM_SENDING:
                    logging.info(f"{day_log_prefix}Interleaved sending enabled. Processing sequence...")
                    print(f"{ConsoleColors.OKCYAN}{day_log_prefix}Modo Intercalado: Processando {len(upload_sequence)} itens por ciclo, {iterations} ciclo(s) total(is){ConsoleColors.ENDC}")
                    
                    # Inicializar ProgressManager para este slot/dia
                    # Estima número de vídeos baseado no número de itens na sequência
                    estimated_videos = len(upload_sequence) * iterations
                    print(f"{ConsoleColors.OKBLUE}Total estimado de tentativas: {estimated_videos} ({len(upload_sequence)} itens × {iterations} ciclos){ConsoleColors.ENDC}")
                    
                    # Estatísticas para este slot
                    slot_stats = {
                        "total_attempts": 0,
                        "successful_uploads": 0,
                        "skipped_no_videos": 0,
                        "failed_uploads": 0
                    }
                    
                    with ProgressManager(total_videos=estimated_videos) as progress_manager:
                        video_counter = 0
                        # Verificar se este é um slot extra no primeiro dia
                        is_extra_slot = (day_offset == 0 and ENABLE_SCHEDULING and slot_index >= normal_slots_count)
                        
                        for item_idx, (video_type_to_process, lang_to_process) in enumerate(upload_sequence):
                            # Verificar se há override de vídeos por slot (opção 6 - Light mode)
                            if videos_per_slot_override > 0 and item_idx >= videos_per_slot_override:
                                if not ENABLE_OPTIMIZED_LOGS:
                                    logging.info(f"{day_log_prefix}Limite de {videos_per_slot_override} vídeos/slot atingido (Light Mode). Próximo slot.")
                                break
                            
                            item_specific_log_prefix = f"{day_log_prefix}Interleave Item {item_idx+1}/{len(upload_sequence)} ({video_type_to_process}/{lang_to_process}): "
                            
                            # Verificar limite no slot extra do primeiro dia
                            if is_extra_slot:
                                videos_sent_today = count_videos_sent_today(db_conn)
                                if videos_sent_today >= MAX_VIDEOS_PER_DAY:
                                    logging.info(f"{item_specific_log_prefix}Limite de {MAX_VIDEOS_PER_DAY} vídeos atingido no primeiro dia. Parando slot extra.")
                                    print(f"{ConsoleColors.WARNING}{item_specific_log_prefix}Limite de {MAX_VIDEOS_PER_DAY} vídeos atingido. Slot extra interrompido.{ConsoleColors.ENDC}")
                                    break
                            
                            video_type_config = VIDEO_TYPES.get(video_type_to_process)
                            if not video_type_config or not video_type_config.get("enabled", True):
                                if not ENABLE_OPTIMIZED_LOGS:  # V26.4: Reduzir logs repetitivos
                                    logging.warning(f"{item_specific_log_prefix}VT '{video_type_to_process}' not found or disabled. Skipping.")
                                continue

                            if lang_to_process not in video_type_config.get("languages", {}):
                                if not ENABLE_OPTIMIZED_LOGS:  # V26.4: Reduzir logs repetitivos
                                    logging.warning(f"{item_specific_log_prefix}Lang '{lang_to_process}' not configured for VT '{video_type_to_process}'. Skipping.")
                                continue
                            
                            # V26.4: Detecção inteligente de categorias disponíveis
                            if ENABLE_SMART_CATEGORY_DETECTION:
                                if not check_category_has_videos(video_type_to_process, lang_to_process, video_type_config):
                                    slot_stats["skipped_no_videos"] += 1
                                    if ENABLE_OPTIMIZED_LOGS:
                                        # Log silencioso, apenas incrementa contador
                                        pass
                                    else:
                                        logging.info(f"{item_specific_log_prefix}⚠ Categoria sem vídeos disponíveis (detectado via cache). Pulando.")
                                        print(f"{ConsoleColors.WARNING}{item_specific_log_prefix}⚠ Sem vídeos disponíveis (cache). ({slot_stats['skipped_no_videos']} pulos){ConsoleColors.ENDC}")
                                continue
                            
                            # Incrementar contador antes de processar
                            video_counter += 1
                            slot_stats["total_attempts"] += 1
                            
                            # Verificar limite novamente após incrementar (para slot extra)
                            if is_extra_slot:
                                videos_sent_today = count_videos_sent_today(db_conn)
                                if videos_sent_today >= MAX_VIDEOS_PER_DAY:
                                    logging.info(f"{item_specific_log_prefix}Limite de {MAX_VIDEOS_PER_DAY} vídeos atingido antes de processar este item. Parando slot extra.")
                                    break
                            
                            # This function now handles file movement for failed uploads based on config
                            upload_succeeded = process_single_upload_for_type_lang(
                                youtube_service, db_conn, video_type_to_process, video_type_config,
                                lang_to_process, current_schedule_iso_for_slot, item_specific_log_prefix, summary_data,
                                progress_manager=progress_manager, video_index=video_counter
                            )
                            if upload_succeeded:
                                slot_stats["successful_uploads"] += 1
                                logging.info(f"{item_specific_log_prefix}✓ Upload bem-sucedido! ({slot_stats['successful_uploads']}/{slot_stats['total_attempts']} sucessos até agora)")
                                print(f"{ConsoleColors.OKGREEN}{item_specific_log_prefix}✓ Upload bem-sucedido! ({slot_stats['successful_uploads']}/{slot_stats['total_attempts']} sucessos){ConsoleColors.ENDC}")
                                # time.sleep(10) # Pause between different types/languages in interleaved
                                time.sleep(5) # Pause between different types/languages in interleaved
                            else:
                                slot_stats["skipped_no_videos"] += 1
                                if ENABLE_OPTIMIZED_LOGS:
                                    # V26.4: Log silencioso, mostrar apenas no resumo do slot
                                    logging.debug(f"{item_specific_log_prefix}⚠ Processamento pulado (sem vídeos disponíveis ou falha).")
                                else:
                                    logging.info(f"{item_specific_log_prefix}⚠ Processamento pulado (sem vídeos disponíveis ou falha). ({slot_stats['skipped_no_videos']} pulos até agora)")
                                    print(f"{ConsoleColors.WARNING}{item_specific_log_prefix}⚠ Sem vídeos disponíveis ou falha. ({slot_stats['skipped_no_videos']} pulos){ConsoleColors.ENDC}")
                        
                        # Resumo do slot (V26.4: Mais informativo e colorido)
                        success_rate = (slot_stats['successful_uploads'] / slot_stats['total_attempts'] * 100) if slot_stats['total_attempts'] > 0 else 0
                        print(f"\n{ConsoleColors.OKCYAN}{'='*80}{ConsoleColors.ENDC}")
                        print(f"{ConsoleColors.BOLD}{ConsoleColors.OKCYAN}📊 Resumo do Slot:{ConsoleColors.ENDC}")
                        print(f"{ConsoleColors.OKBLUE}  ├─ Tentativas: {slot_stats['total_attempts']}{ConsoleColors.ENDC}")
                        print(f"{ConsoleColors.OKGREEN}  ├─ ✓ Uploads bem-sucedidos: {slot_stats['successful_uploads']}{ConsoleColors.ENDC}")
                        if slot_stats['skipped_no_videos'] > 0:
                            print(f"{ConsoleColors.WARNING}  ├─ ⊘ Pulos (sem vídeos): {slot_stats['skipped_no_videos']}{ConsoleColors.ENDC}")
                        if slot_stats['failed_uploads'] > 0:
                            print(f"{ConsoleColors.FAIL}  ├─ ✗ Falhas: {slot_stats['failed_uploads']}{ConsoleColors.ENDC}")
                        
                        # Taxa de sucesso com cor dinâmica
                        if success_rate >= 80:
                            rate_color = ConsoleColors.OKGREEN
                            rate_icon = "🎯"
                        elif success_rate >= 50:
                            rate_color = ConsoleColors.WARNING
                            rate_icon = "⚠️"
                        else:
                            rate_color = ConsoleColors.FAIL
                            rate_icon = "❌"
                        print(f"{rate_color}  └─ {rate_icon} Taxa de Sucesso: {success_rate:.1f}%{ConsoleColors.ENDC}")
                        print(f"{ConsoleColors.OKCYAN}{'='*80}{ConsoleColors.ENDC}\n")
                        logging.info(f"{day_log_prefix}Slot summary: {slot_stats} (Success rate: {success_rate:.1f}%)")
                else: 
                    logging.info(f"{day_log_prefix}Batch sending enabled (by video type, then all its languages).")
                    for video_type_key, video_type_config in VIDEO_TYPES.items():
                        if not video_type_config.get("enabled", True):
                            logging.info(f"{day_log_prefix}Skipping disabled video type: {video_type_key}")
                            continue
                        
                        # When not interleaved, process_single_upload_for_type_lang is called for each lang individually
                        languages_for_type = video_type_config.get("languages", {})
                        if not languages_for_type:
                            logging.warning(f"{day_log_prefix}No languages configured for video type '{video_type_key}'. Skipping.")
                            continue
                        
                        for lang_code, lang_config in languages_for_type.items():
                            item_specific_log_prefix = f"{day_log_prefix}[Batch {video_type_key}/{lang_code}]: "
                            upload_succeeded = process_single_upload_for_type_lang(
                                youtube_service, db_conn, video_type_key, video_type_config,
                                lang_code, current_schedule_iso_for_slot, item_specific_log_prefix, summary_data
                            )
                            if upload_succeeded:
                                # time.sleep(10) # Pause between uploads within the same batch/language
                                time.sleep(5) # Pause between uploads within the same batch/language
                            else:
                                logging.info(f"{item_specific_log_prefix}Processing failed or skipped for this item. Proceeding to next language/type.")
                
                logging.info(f"{day_log_prefix}--- Finished processing slot. ---")
            logging.info(f"--- Finished all processing for {day_description_for_log}. ---")
            print(f"'''{ConsoleColors.OKCYAN}{ConsoleColors.BOLD}--- Finished all processing for {day_description_for_log}. ---{ConsoleColors.ENDC}'''")

        # V25: SANEAMENTO PÓS-PROCESSAMENTO
        sanitize_stats_post = sanitize_database_and_files(youtube_service, db_conn, summary_data, phase="post", progress_manager=None)
        summary_data.setdefault("sanitize_stats", {})["post"] = sanitize_stats_post
        fix_stats_post = auto_fix_partial_uploads(youtube_service, db_conn, summary_data)
        summary_data.setdefault("auto_fix_stats", {})["post"] = fix_stats_post
        validation_stats_post = validate_and_clean_defective_videos(youtube_service, db_conn, summary_data)
        summary_data.setdefault("validation_stats", {})["post"] = validation_stats_post

        # Determine final status message if no major error occurred
        if not summary_data["quota_exceeded_event"] and exit_code == 0:
            if summary_data["failed_uploads"] > 0 or \
               summary_data["playlists_managed"]["failed"] > 0 or \
               summary_data["playlists_managed"]["add_failed"] > 0 or \
               summary_data["thumbnails_set_failed"] > 0 or \
               summary_data["subtitles_uploaded_failed"] > 0 or \
               summary_data["files_moved_failed"] > 0 or \
               summary_data["files_moved_to_failed_folder_failed"] > 0 or \
               summary_data["db_updates_failed"] > 0:
                summary_data["final_status_message"] = "Script completed operations with some errors."
                exit_code = 2 # Completed with non-critical errors
            else:
                summary_data["final_status_message"] = "Script completed all planned operations successfully."
                exit_code = 0 # All good

    except QuotaExceededError as qe:
        # Determine which video type was being processed when quota was hit
        failed_context_type = "Unknown"
        try:
            # These variables should be in scope from the loop where the error occurred
            if 'video_type_to_process' in locals():
                failed_context_type = video_type_to_process
            elif 'video_type_key' in locals():
                failed_context_type = video_type_key
        except NameError:
            pass # Stick with "Unknown"
        err_msg = f"STOPPING SCRIPT DUE TO YOUTUBE QUOTA (during processing of type '{failed_context_type}'): {qe}"
        logging.critical(err_msg)
        print(f"{ConsoleColors.FAIL}{ConsoleColors.BOLD}CRITICAL: {err_msg}{ConsoleColors.ENDC}")
        summary_data["quota_exceeded_event"] = True
        summary_data["final_status_message"] = f"HALTED: YouTube API Quota Exceeded - {qe}"
        summary_data["errors_encountered"].append((f"Global (Processing Type: {failed_context_type})", "QuotaExceededError", str(qe)))
        exit_code = 1
    except InsufficientPermissionsError as pe:
        # Determine which video type was being processed when permissions error was hit
        failed_context_type = "Unknown"
        try:
            if 'video_type_to_process' in locals():
                failed_context_type = video_type_to_process
            elif 'video_type_key' in locals():
                failed_context_type = video_type_key
        except NameError:
            pass
        err_msg = f"STOPPING SCRIPT DUE TO INSUFFICIENT PERMISSIONS (during processing of type '{failed_context_type}'): {pe}"
        logging.critical(err_msg)
        print(f"{ConsoleColors.FAIL}{ConsoleColors.BOLD}CRITICAL: {err_msg}{ConsoleColors.ENDC}")
        print(f"{ConsoleColors.WARNING}O token de autenticação precisa ser atualizado com novos escopos.{ConsoleColors.ENDC}")
        print(f"{ConsoleColors.WARNING}Removendo token antigo. Na próxima execução, será solicitada nova autenticação.{ConsoleColors.ENDC}")
        token_path = Path(TOKEN_PICKLE_FILE)
        try:
            if token_path.exists():
                token_path.unlink()
                logging.info(f"Removed token file: {token_path}")
        except Exception as e:
            logging.error(f"Error removing token file: {e}")
        summary_data["final_status_message"] = f"HALTED: YouTube API Insufficient Permissions - {pe}"
        summary_data["errors_encountered"].append((f"Global (Processing Type: {failed_context_type})", "InsufficientPermissionsError", str(pe)))
        exit_code = 1
    except KeyboardInterrupt:
        logging.warning("Script execution interrupted by user (Ctrl+C).")
        print(f"\n{ConsoleColors.WARNING}{ConsoleColors.BOLD}Script execution interrupted by user (Ctrl+C).{ConsoleColors.ENDC}")
        summary_data["final_status_message"] = "INTERRUPTED: By user (Ctrl+C)."
        exit_code = 1
    except Exception as e:
        err_msg = f"An unexpected critical error occurred in main execution: {e}"
        logging.critical(err_msg, exc_info=True)
        print(f"{ConsoleColors.FAIL}{ConsoleColors.BOLD}CRITICAL: {err_msg}{ConsoleColors.ENDC}")
        summary_data["final_status_message"] = f"FAILED: Unexpected critical error - {e}"
        summary_data["errors_encountered"].append(("Global", "CriticalError", str(e)))
        exit_code = 1
    finally:
        summary_data["script_end_time"] = datetime.now()
        
        # V25: VALIDAÇÃO COMPLETA DE TODOS OS VÍDEOS PUBLICADOS (após todo processamento)
        # Executa duas validações: primeiro dry-run, depois completa
        # IMPORTANTE: Executar ANTES de fechar a conexão do banco
        # V26.4: Agora respeitando a flag ENABLE_COMPLETE_VALIDATION (economiza quota)
        if youtube_service and db_conn and ENABLE_COMPLETE_VALIDATION:
            try:
                logging.info("=" * 80)
                logging.info("V25: Starting COMPLETE VALIDATION of all published videos")
                logging.info("=" * 80)
                print(f"\n{ConsoleColors.OKCYAN}{'='*80}{ConsoleColors.ENDC}")
                print(f"{ConsoleColors.BOLD}{ConsoleColors.OKCYAN}V25: VALIDAÇÃO COMPLETA DE TODOS OS VÍDEOS PUBLICADOS{ConsoleColors.ENDC}")
                print(f"{ConsoleColors.OKCYAN}{'='*80}{ConsoleColors.ENDC}\n")
                
                # 1. Validação DRY-RUN (apenas valida, não deleta)
                logging.info("--- Phase 1: DRY-RUN Validation (no deletion) ---")
                print(f"{ConsoleColors.WARNING}--- Fase 1: Validação DRY-RUN (sem deletar) ---{ConsoleColors.ENDC}")
                validation_dryrun = validate_all_published_videos(
                    youtube_service,
                    db_conn,
                    summary_data,
                    delete_defective=False
                )
                summary_data.setdefault("complete_validation", {})["dry_run"] = validation_dryrun
                
                logging.info("--- Phase 1 (DRY-RUN) completed ---")
                print(f"{ConsoleColors.OKGREEN}--- Fase 1 (DRY-RUN) concluída ---{ConsoleColors.ENDC}\n")
                
                # 2. Validação COMPLETA (valida e deleta defeituosos)
                logging.info("--- Phase 2: COMPLETE Validation (with deletion) ---")
                print(f"{ConsoleColors.WARNING}--- Fase 2: Validação COMPLETA (com deleção) ---{ConsoleColors.ENDC}")
                print(f"{ConsoleColors.FAIL}ATENÇÃO: Vídeos defeituosos serão DELETADOS permanentemente!{ConsoleColors.ENDC}")
                
                validation_complete = validate_all_published_videos(
                    youtube_service,
                    db_conn,
                    summary_data,
                    delete_defective=True
                )
                summary_data.setdefault("complete_validation", {})["complete"] = validation_complete
                
                logging.info("--- Phase 2 (COMPLETE) completed ---")
                print(f"{ConsoleColors.OKGREEN}--- Fase 2 (COMPLETA) concluída ---{ConsoleColors.ENDC}\n")
                
                # Resumo das validações completas
                total_found = validation_complete.get("total_videos_found", 0)
                total_validated = validation_complete.get("videos_validated", 0)
                total_defective = validation_complete.get("videos_defective", 0)
                total_deleted = validation_complete.get("videos_deleted", 0)
                
                logging.info(f"Complete validation summary: {total_found} found, {total_validated} validated, {total_defective} defective, {total_deleted} deleted")
                print(f"{ConsoleColors.OKGREEN}Resumo da Validação Completa:{ConsoleColors.ENDC}")
                print(f"  Total encontrados: {total_found}")
                print(f"  Validados: {total_validated}")
                print(f"  Defeituosos: {total_defective}")
                print(f"  Deletados: {total_deleted}")
                
            except QuotaExceededError as qe:
                logging.warning(f"Quota exceeded during complete validation: {qe}")
                print(f"{ConsoleColors.WARNING}Quota excedida durante validação completa. Parando.{ConsoleColors.ENDC}")
            except Exception as e:
                logging.error(f"Error during complete validation: {e}", exc_info=True)
                print(f"{ConsoleColors.FAIL}Erro durante validação completa: {e}{ConsoleColors.ENDC}")
        elif youtube_service and db_conn and not ENABLE_COMPLETE_VALIDATION:
            # V26.4: Validação completa desabilitada (economiza quota)
            logging.info("Complete validation DISABLED (ENABLE_COMPLETE_VALIDATION=False). Saving quota.")
            print(f"\n{ConsoleColors.OKCYAN}{'='*80}{ConsoleColors.ENDC}")
            print(f"{ConsoleColors.OKGREEN}✓ Validação Completa DESABILITADA (economizando quota){ConsoleColors.ENDC}")
            print(f"{ConsoleColors.OKCYAN}  → ENABLE_COMPLETE_VALIDATION = False{ConsoleColors.ENDC}")
            print(f"{ConsoleColors.OKCYAN}  → Para habilitar, altere a configuração no script{ConsoleColors.ENDC}")
            print(f"{ConsoleColors.OKCYAN}{'='*80}{ConsoleColors.ENDC}\n")
        
        # Fechar conexão do banco após validações
        if db_conn:
            db_conn.close()
            logging.info("Database connection closed.")

        # V26: Executar Report Generator no final da execução (antes de fechar conexão)
        if youtube_service:
            should_run, report_mode = should_run_report(
                context="at_end",
                videos_uploaded=summary_data.get("successful_uploads", 0),
                quota_remaining=summary_data.get("quota_limit", DAILY_QUOTA_LIMIT) - summary_data.get("estimated_quota_used", 0),
                sync_performed=ENABLE_AUTO_PLAYLIST_FIX_IN_SANITIZATION
            )
            if should_run:
                print(f"\n{ConsoleColors.OKBLUE}{'='*80}{ConsoleColors.ENDC}")
                print(f"{ConsoleColors.OKBLUE}📊 Executando Report Generator Final (modo: {report_mode})...{ConsoleColors.ENDC}")
                print(f"{ConsoleColors.OKBLUE}{'='*80}{ConsoleColors.ENDC}\n")
                
                # Verificar se db_conn ainda está válido (sqlite3 não tem atributo 'closed')
                db_conn_valid = None
                if db_conn:
                    try:
                        # Tentar executar uma query simples para verificar se a conexão está aberta
                        db_conn.execute("SELECT 1").fetchone()
                        db_conn_valid = db_conn
                    except (sqlite3.Error, sqlite3.ProgrammingError):
                        # Conexão foi fechada, tentar reabrir
                        try:
                            db_conn_valid = connect_db(DB_PATH)
                        except Exception:
                            db_conn_valid = None
                
                report_result = run_report_generator(
                    mode=report_mode,
                    youtube_service=youtube_service,
                    db_conn=db_conn_valid,
                    summary_data=summary_data,
                    progress_manager=None  # Progress manager pode não estar mais disponível
                )
                if report_result.get("success"):
                    summary_data.setdefault("report_generator_runs", []).append({
                        "context": "at_end",
                        "mode": report_mode,
                        "success": True
                    })
                    print(f"{ConsoleColors.OKGREEN}✓ Report Generator final executado com sucesso{ConsoleColors.ENDC}\n")
                else:
                    logging.warning(f"Report Generator final falhou: {report_result.get('error', 'Unknown error')}")
                    print(f"{ConsoleColors.WARNING}⚠ Report Generator final falhou{ConsoleColors.ENDC}\n")

        # --- Execute X (Twitter) Uploader Script if configured ---
        if EXECUTE_X_UPLOADER_SCRIPT:
            # Verificar se tweepy está instalado antes de rodar o script X (evita traceback no console)
            _tweepy_ok = subprocess.run(
                [sys.executable, "-c", "import tweepy"],
                capture_output=True,
                timeout=5,
            ).returncode == 0
            if not _tweepy_ok:
                summary_data["x_uploader_status"] = "Skipped: tweepy not installed (pip install tweepy)"
                logging.warning("X (Twitter) uploader script skipped: tweepy not installed.")
                print(f"{ConsoleColors.WARNING}X (Twitter) uploader ignorado: módulo 'tweepy' não instalado. Instale com: pip install tweepy{ConsoleColors.ENDC}")
            else:
                logging.info(f"--- Attempting to execute X (Twitter) uploader script: {X_UPLOADER_SCRIPT_NAME} ---")
                print(f"'''{ConsoleColors.OKBLUE}--- Attempting to execute X (Twitter) uploader script: {X_UPLOADER_SCRIPT_NAME} ---{ConsoleColors.ENDC}'''")
                try:
                    current_script_dir = Path(__file__).resolve().parent
                    path_to_x_script = current_script_dir / X_UPLOADER_SUBDIR / X_UPLOADER_SCRIPT_NAME
                    if path_to_x_script.is_file():
                        logging.info(f"Executing: {sys.executable} {str(path_to_x_script)}")
                        num_uploads_arg = str(summary_data.get("successful_uploads", 0))
                        wait_file_path = str(current_script_dir / X_UPLOADER_SUBDIR / "twitter_wait.flag")
                        result = subprocess.run([sys.executable, str(path_to_x_script), num_uploads_arg, "--wait-file", wait_file_path], check=False, text=True)
                        if result.returncode == 0:
                            summary_data["x_uploader_status"] = f"Successfully executed (exit code {result.returncode})."
                        else:
                            x_err_msg = f"Finished with non-zero exit code {result.returncode}. Check X uploader logs."
                            summary_data["x_uploader_status"] = x_err_msg
                            summary_data["errors_encountered"].append(("X Uploader", "ExecutionError", f"Script {X_UPLOADER_SCRIPT_NAME} exit code {result.returncode}"))
                            if exit_code == 0 : exit_code = 2
                    else:
                        x_err_msg = f"X Uploader script not found at: {str(path_to_x_script)}"
                        logging.error(x_err_msg)
                        summary_data["x_uploader_status"] = x_err_msg
                        summary_data["errors_encountered"].append(("X Uploader", "File Not Found", x_err_msg))
                        if exit_code == 0 : exit_code = 2
                except Exception as e_x:
                    x_err_msg = f"Failed to execute X (Twitter) uploader script: {e_x}"
                    logging.error(x_err_msg, exc_info=True)
                    print(f"{ConsoleColors.FAIL}{x_err_msg}{ConsoleColors.ENDC}")
                    summary_data["x_uploader_status"] = f"Failed to execute: {e_x}"
                    summary_data["errors_encountered"].append(("X Uploader", "ExecutionError", f"Failed to run: {e_x}"))
                    if exit_code == 0 : exit_code = 2
        else:
            summary_data["x_uploader_status"] = "Execution disabled by configuration."

        # Generate beautiful Rich summary
        generate_rich_summary(summary_data, VIDEO_TYPES)
        
        logging.info(f"--- YouTube Upload Script (V25) Finished with exit code {exit_code} ---")
        print(f"'''{ConsoleColors.HEADER}{ConsoleColors.BOLD}--- YouTube Upload Script (V25) Finished with exit code {exit_code} ---{ConsoleColors.ENDC}'''")
        sys.exit(exit_code)

# --- NEW SECTION: LOGIC FOR LONG VIDEOS ---

def get_sent_long_psalms(conn: sqlite3.Connection, lang_code: str, table_name: str) -> Set[int]:
    """
    Busca no banco de dados os números dos salmos longos que já foram enviados para um idioma específico.
    """
    sent_psalms = set()
    logging.info(f"Checking DB table '{table_name}' for already sent long psalms for language '{lang_code}'.")
    try:
        cursor = conn.cursor()
        query = f"SELECT psalm_number FROM {table_name} WHERE language_code = ? AND (dt_envio_youtube IS NOT NULL AND dt_envio_youtube != '');"
        cursor.execute(query, (lang_code,))
        rows = cursor.fetchall()
        sent_psalms = {row['psalm_number'] for row in rows}
        logging.info(f"Found {len(sent_psalms)} previously sent long psalms for '{lang_code}': {sent_psalms}")
    except sqlite3.Error as e:
        logging.error(f"Error fetching sent long psalms from DB for lang '{lang_code}': {e}", exc_info=True)
    return sent_psalms

def find_eligible_long_psalm_folders(source_dir: Path, sended_folder_name: str, sent_psalms: Set[int]) -> List[Path]:
    """
    Escaneia o diretório de origem em busca de pastas de salmos longos (`VideoLongo_*`)
    que ainda não foram enviadas.
    """
    eligible_folders = []
    if not source_dir.is_dir():
        logging.error(f"Long video source directory not found: {source_dir}")
        return []

    logging.info(f"Scanning for eligible long video folders in '{source_dir}', excluding already sent psalms.")
    for item in source_dir.iterdir():
        if item.is_dir() and item.name.lower() not in [sended_folder_name.lower(), FAILED_FOLDER_NAME.lower()]:
            match = re.match(r"VideoLongo_(\d+)", item.name, re.IGNORECASE)
            if match:
                psalm_num = int(match.group(1))
                if psalm_num in sent_psalms:
                    logging.debug(f"Skipping folder '{item.name}': Psalm {psalm_num} already sent for this language.")
                    continue
                
                if any(item.glob(f'*{ext}') for ext in ALLOWED_VIDEO_EXTENSIONS):
                    logging.debug(f"Found eligible, unsent long video folder: {item.name}")
                    eligible_folders.append(item)
                else:
                    logging.debug(f"Skipping folder '{item.name}' (Psalm {psalm_num}): No video files found.")
            else:
                 logging.debug(f"Skipping folder '{item.name}': Does not match 'VideoLongo_*' format.")

    if not eligible_folders:
        logging.warning(f"No new, eligible long psalm folders found in {source_dir}")
    
    # Ordena as pastas pelo número do salmo para envio em ordem
    eligible_folders.sort(key=lambda p: int(re.match(r"VideoLongo_(\d+)", p.name, re.IGNORECASE).group(1)))
    return eligible_folders

def format_long_psalm_metadata(video_path: Path, folder_name: str, lang_config: Dict[str, Any], subtitle_content: Optional[str] = None) -> Tuple[str, str, List[str]]:
    """
    Formata metadados especificamente para vídeos longos de salmos.
    """
    logging.info(f"Formatting metadata for long video '{video_path.name}' from folder '{folder_name}'.")
    psalm_num_str = "N/A"
    match = re.search(r"(\d+)", folder_name)
    if match:
        psalm_num_str = match.group(1)

    subtitle_text_for_desc = SUBTITLE_DESCRIPTION_PLACEHOLDER
    if APPEND_SUBTITLES_TO_DESCRIPTION and subtitle_content:
        parsed_text = parse_srt_to_text(subtitle_content)
        if parsed_text:
            subtitle_text_for_desc = parsed_text    
    else:
        logging.debug("No subtitle content provided or appending is disabled. Using placeholder for description.")

    replacements = {"psalm_num": psalm_num_str, "subtitle_text": subtitle_text_for_desc}
    
    title_template = lang_config.get("title_template", "Psalm {psalm_num}")
    description_template = lang_config.get("description_template", "{subtitle_text}")
    base_tags = lang_config.get("tags", [])

    title = title_template.format(**replacements)    
    description_raw = description_template.format(**replacements)

    # Limpa a descrição de caracteres inválidos como '<' e '>' que causam erro na API.
    description = re.sub(r'[<>]', '', description_raw)

    # Garante que a descrição não exceda o limite de 5000 bytes do YouTube.
    max_desc_bytes = 5000
    description_bytes = description.encode('utf-8')
    if len(description_bytes) > max_desc_bytes:
        logging.warning(f"Formatted long video description exceeds {max_desc_bytes} bytes ({len(description_bytes)}), truncating.")
        # Tenta não cortar uma palavra ao meio
        if ' ' in description:
            description = description.rsplit(' ', 1)[0]
        description += "\n\n[... Description truncated due to length limit ...]"
        logging.warning(f"Truncated description (start): {description[:150]}...")

    # Formata as tags, substituindo o placeholder
    tags_list = [tag.format(**replacements) for tag in base_tags]

    logging.debug(f"Formatted Long Video Title: {title}")
    return title, description, tags_list

def mark_long_psalm_as_sent(conn: sqlite3.Connection, psalm_number: int, lang_code: str, video_id: str,
                              db_table: str, summary_data: Dict[str, Any]) -> bool:
    """
    Marca um salmo longo como enviado na tabela dedicada.
    """
    send_date = date.today().strftime('%d/%m/%Y')
    send_time = datetime.now().strftime('%H:%M:%S')
    logging.info(f"Marking long Psalm {psalm_number} ({lang_code}) as sent in table '{db_table}'.")
    context = f"DB Update (Long Psalm {psalm_number}, {lang_code})"
    try:
        cursor = conn.cursor()
        # Usa INSERT OR IGNORE para o caso de a entrada já existir, e depois UPDATE.
        # Isso lida com o caso de uma falha anterior após a inserção.
        query_insert = f"INSERT OR IGNORE INTO {db_table} (psalm_number, language_code) VALUES (?, ?);"
        cursor.execute(query_insert, (psalm_number, lang_code))

        query_update = f'''
            UPDATE {db_table} 
            SET dt_envio_youtube = ?, hr_envio_youtube = ?, video_id_youtube = ? 
            WHERE psalm_number = ? AND language_code = ?;
            '''
        cursor.execute(query_update, (send_date, send_time, video_id, psalm_number, lang_code))
        conn.commit()
        
        if cursor.rowcount > 0:
            logging.info(f"Successfully marked long Psalm {psalm_number} ({lang_code}) as sent.")
            summary_data["db_updates_success"] += 1
            return True
        else:
            # Isso pode acontecer se o registro já estiver lá com os mesmos dados, o que não é um erro
            logging.warning(f"No rows were updated for long Psalm {psalm_number} ({lang_code}). It might have been already marked.")
            # Não contamos como falha, mas também não como sucesso novo.
            return True

    except sqlite3.Error as e:
        err_msg = f"SQLite error marking long Psalm {psalm_number} ({lang_code}) as sent: {e}"
        logging.error(err_msg, exc_info=True)
        summary_data["errors_encountered"].append((context, "SQLite Error", err_msg))
        summary_data["db_updates_failed"] += 1
        conn.rollback()
        return False
    return False

def process_long_psalm_uploads(youtube_service: build, db_conn: sqlite3.Connection, summary_data: Dict[str, Any]):
    """
    Lógica de orquestração para encontrar e enviar vídeos longos de salmos
    de forma intercalada (round-robin) entre os idiomas.
    """
    logging.info("--- Starting Interleaved Long Psalm Upload Process ---")
    video_type_key = "Long_Psalms"
    config = VIDEO_TYPES.get(video_type_key)

    if not config or not config.get("enabled"):
        logging.warning("Long Psalm upload is not configured or is disabled. Aborting.")
        return

    db_table = config["db_table"]
    
    # 1. Preparar Playlists para todos os idiomas primeiro
    logging.info("--- Preparing Playlists for Long Psalms ---")
    for lang_code, lang_config in config.get("languages", {}).items():
        playlist_name = lang_config.get("playlist_name")
        if playlist_name:
            playlist_id = get_or_create_playlist(youtube_service, playlist_name, summary_data)
            if playlist_id: VIDEO_TYPES[video_type_key]["languages"].get(lang_code, {})["playlist_id"] = playlist_id
            else:
                logging.error(f"Could not get/create playlist for {lang_code}. Videos for this language won't be added to a playlist.")

    # 2. Mapear TODOS os vídeos elegíveis para CADA idioma antes de começar a enviar
    eligible_by_lang: Dict[str, List[Path]] = {}
    language_order = [lang_code for lang_code in config.get("languages", {}).keys()] # Define a ordem: PT-BR, EN-US, ES-ES...
    
    logging.info("--- Mapping all eligible long videos for all languages ---")
    for lang_code in language_order:
        lang_config = config["languages"].get(lang_code)
        if not lang_config: continue # Should not happen if language_order is correct
        
        # NOVA FUNCIONALIDADE: Busca com fallback
        original_source_dir = lang_config.get("source_path")
        sended_dir = lang_config.get("sended_path")

        if not original_source_dir or not sended_dir:
            logging.error(f"Source/Sended path not configured for {lang_code}. Skipping this language.")
            eligible_by_lang[lang_code] = []
            continue
        
        source_dir, _ = find_source_path_with_fallback(
            original_source_dir,
            video_type_key,
            lang_code
        )
        
        if not source_dir:
            logging.error(f"Source directory not found for {lang_code} after fallback. Skipping this language.")
            eligible_by_lang[lang_code] = []
            continue
        
        sent_psalms = get_sent_long_psalms(db_conn, lang_code, db_table)
        eligible_folders = find_eligible_long_psalm_folders(source_dir, sended_dir.name, sent_psalms)
        eligible_by_lang[lang_code] = eligible_folders
        logging.info(f"Found {len(eligible_folders)} new long psalms to upload for {lang_code}.")

    # 3. Iniciar o ciclo de envio intercalado (round-robin)
    logging.info("--- Starting interleaved upload cycle ---")
    
    # Verificar se há vídeos para processar antes de entrar no loop
    total_eligible = sum(len(videos) for videos in eligible_by_lang.values())
    if total_eligible == 0:
        logging.info("No eligible videos found. Skipping upload cycle.")
        return
    
    cycle_count = 0
    max_cycles = 1000  # Proteção contra loops infinitos
    consecutive_empty_cycles = 0
    max_consecutive_empty = 3  # Sair após 3 ciclos vazios consecutivos
    
    while cycle_count < max_cycles:
        cycle_count += 1
        videos_uploaded_in_this_cycle = 0
        
        # Verificar se ainda há vídeos disponíveis
        total_remaining = sum(len(videos) for videos in eligible_by_lang.values())
        if total_remaining == 0:
            logging.info("No more videos available in any language. Ending cycle.")
            break
        
        logging.info(f"--- Cycle {cycle_count}: {total_remaining} videos remaining across all languages ---")
        
        for lang_code in language_order:
            if eligible_by_lang[lang_code]:
                # Pega o próximo vídeo da fila para este idioma
                folder_path = eligible_by_lang[lang_code].pop(0)
                lang_config = config["languages"].get(lang_code)
                if not lang_config: continue # Should not happen
                sended_dir = lang_config["sended_path"]
                
                logging.info(f"--- Processing next in queue for {lang_code}: folder '{folder_path.name}' ---")
                summary_data["total_videos_processed_attempts"] += 1
                origin_folder = folder_path.name
                
                video_files = [f for ext in ALLOWED_VIDEO_EXTENSIONS for f in folder_path.glob(f'*{ext}')]
                if not video_files:
                    logging.warning(f"No video file found in eligible folder '{origin_folder}'. Skipping.")
                    continue
                video_to_upload = video_files[0]
                
                psalm_num_match = re.search(r"(\d+)", origin_folder)
                if not psalm_num_match:
                    logging.error(f"Could not extract psalm number from folder '{origin_folder}'. Skipping.")
                    continue
                psalm_number = int(psalm_num_match.group(1))

                logging.info(f"Uploading '{video_to_upload.name}' from folder '{origin_folder}'")

                subtitle_to_upload, subtitle_content = None, None
                if ENABLE_SUBTITLE_UPLOAD or APPEND_SUBTITLES_TO_DESCRIPTION:
                    subtitle_to_upload = find_subtitle_for_video(video_to_upload)
                    if subtitle_to_upload:
                        subtitle_content = read_srt_content(subtitle_to_upload)

                title, description, tags = format_long_psalm_metadata(video_to_upload, origin_folder, lang_config, subtitle_content)
                
                uploaded_video_id, avg_speed = upload_video(youtube_service, video_to_upload, title, description, tags, 
                                                 lang_config.get("category_id", "22"), VIDEO_PRIVACY_STATUS, 
                                                 lang_config, summary_data, schedule_iso=None)
                
                if uploaded_video_id:
                    if ENABLE_AUTO_CHUNK_SIZE and avg_speed > 0:
                        new_chunk_size = adjust_chunk_size(avg_speed)
                        upload_performance_state["current_chunk_size_mb"] = new_chunk_size

                    videos_uploaded_in_this_cycle += 1
                    summary_data["successful_uploads"] += 1
                    summary_data["successful_uploads_details"].append({
                        "title": title, "video_id": uploaded_video_id, "language": lang_code,
                        "type": video_type_key, "folder": origin_folder, "schedule_time": "Immediate"
                    })
                    time.sleep(2)

                    thumbnail_to_upload = find_thumbnail_for_video(video_to_upload)
                    if ENABLE_CUSTOM_THUMBNAIL and thumbnail_to_upload:
                        set_thumbnail(youtube_service, uploaded_video_id, thumbnail_to_upload, summary_data)
                    
                    if ENABLE_SUBTITLE_UPLOAD and subtitle_to_upload:
                        upload_subtitle(youtube_service, uploaded_video_id, subtitle_to_upload, lang_config.get('lang_code_iso', 'en'), lang_config.get('subtitle_track_name', 'Subtitles'), summary_data)
                    
                    playlist_id = lang_config.get("playlist_id")
                    if playlist_id:
                        add_video_to_playlist(youtube_service, uploaded_video_id, playlist_id, summary_data)

                    move_video_and_associated_files(video_to_upload, thumbnail_to_upload, subtitle_to_upload, sended_dir, origin_folder, summary_data)
                    mark_long_psalm_as_sent(db_conn, psalm_number, lang_code, uploaded_video_id, db_table, summary_data)
                    
                    logging.info(f"--- Successfully uploaded Long Psalm {psalm_number} for {lang_code}. Pausing before next language. ---")
                    time.sleep(10) # Pausa entre envios de idiomas diferentes
            else:
                logging.debug(f"No more videos in queue for {lang_code}.")

        # Se nenhum vídeo foi enviado em um ciclo completo, incrementar contador
        if videos_uploaded_in_this_cycle == 0:
            consecutive_empty_cycles += 1
            logging.info(f"Empty cycle {consecutive_empty_cycles}/{max_consecutive_empty}. No videos uploaded in this cycle.")
            if consecutive_empty_cycles >= max_consecutive_empty:
                logging.info("Multiple consecutive empty cycles detected. All eligible long videos have been uploaded. Ending cycle.")
                break
        else:
            consecutive_empty_cycles = 0  # Reset contador se houver progresso
    
    if cycle_count >= max_cycles:
        logging.warning(f"Maximum cycle limit ({max_cycles}) reached. Stopping to prevent infinite loop.")

def process_shorts_salmos_only_uploads(youtube_service: build, db_conn: sqlite3.Connection, summary_data: Dict[str, Any]) -> None:
    """
    Lógica de orquestração para encontrar e enviar apenas vídeos de "Shorts_Salmos".
    - Se ENVIAR_SOMENTE_SHORTS_SALMOS == "ALL", envia de forma intercalada entre os idiomas.
    - Se ENVIAR_SOMENTE_SHORTS_SALMOS == "PT-BR" (ou outro idioma), envia todos daquele idioma.
    """
    mode = ENVIAR_SOMENTE_SHORTS_SALMOS
    logging.info(f"--- Executing 'Shorts Salmos Only' Upload Process (Mode: {mode}) ---")
    print(f"'''{ConsoleColors.OKCYAN}--- Iniciando processo de envio exclusivo de Shorts de Salmos (Modo: {mode}) ---{ConsoleColors.ENDC}'''")
 
    video_type_key = "Shorts_Salmos"
    config = VIDEO_TYPES.get(video_type_key)
 
    if not config or not config.get("enabled"):
        logging.warning(f"O tipo de vídeo '{video_type_key}' não está configurado ou está desabilitado. Abortando.")
        print(f"{ConsoleColors.FAIL}Configuração para '{video_type_key}' não encontrada ou desabilitada.{ConsoleColors.ENDC}")
        return
 
    # Preparar Playlists para os idiomas relevantes
    logging.info("--- Preparing Playlists for Shorts Salmos ---")
    for lang_code, lang_config in config.get("languages", {}).items():
        playlist_name = lang_config.get("playlist_name")
        if playlist_name:
            playlist_id = get_or_create_playlist(youtube_service, playlist_name, summary_data)
            if playlist_id: VIDEO_TYPES[video_type_key]["languages"].get(lang_code, {})["playlist_id"] = playlist_id
            else:
                logging.error(f"Could not get/create playlist for {lang_code}. Videos for this language won't be added to a playlist.")
 
    # 1. Determinar quais idiomas processar
    languages_to_process = []
    if mode == "ALL":
        languages_to_process = list(config.get("languages", {}).keys())
        logging.info(f"Modo 'ALL' selecionado. Idiomas a processar em rodízio: {languages_to_process}")
    elif mode in config.get("languages", {}).keys():
        languages_to_process = [mode]
        logging.info(f"Modo de idioma único selecionado: {mode}")
    else:
        logging.error(f"Modo '{mode}' inválido para ENVIAR_SOMENTE_SHORTS_SALMOS. Opções válidas: 'ALL' ou um código de idioma configurado (ex: 'PT-BR').")
        print(f"{ConsoleColors.FAIL}Modo '{mode}' inválido. Verifique a variável ENVIAR_SOMENTE_SHORTS_SALMOS.{ConsoleColors.ENDC}")
        return
 
    # 3. Iniciar o ciclo de envio
    logging.info("--- Iniciando ciclo de envio de Shorts de Salmos ---")
    print(f"'''{ConsoleColors.OKBLUE}--- Iniciando ciclo de envio... ---{ConsoleColors.ENDC}'''")
 
    if mode != "ALL":
        # Processar todos os vídeos de um único idioma
        lang_code = languages_to_process[0]
        lang_config = config["languages"].get(lang_code)
        if not lang_config: return # Should not happen
        
        # NOVA FUNCIONALIDADE: Busca com fallback
        original_source_dir = lang_config.get("source_path")
        sended_dir_name = lang_config.get("sended_path").name
        
        source_dir, _ = find_source_path_with_fallback(
            original_source_dir,
            video_type_key,
            lang_code
        )
        
        if not source_dir:
            logging.error(f"Source directory not found for {lang_code} after fallback. Cannot proceed.")
            return
        
        initial_count = len(find_eligible_folders(source_dir, sended_dir_name))
        logging.info(f"Encontrados {initial_count} vídeos para o idioma {lang_code}. Iniciando uploads em sequência.")
        print(f"Encontrados {initial_count} vídeos para o idioma {lang_code}. Iniciando uploads em sequência.")
 
        uploaded_count = 0
        max_attempts = initial_count + 10  # Proteção: permitir alguns tentativas extras para erros
        consecutive_failures = 0
        max_consecutive_failures = 3  # Sair após 3 falhas consecutivas
        
        while uploaded_count < max_attempts:
            item_log_prefix = f"[Shorts Salmos Only - {lang_code} | Vídeo {uploaded_count + 1}/{initial_count}] "

            # A função process_single_upload_for_type_lang já busca e seleciona um vídeo aleatório.
            # Se ela retornar False, significa que não encontrou mais vídeos ou falhou.
            upload_succeeded = process_single_upload_for_type_lang(
                youtube_service, db_conn, video_type_key, config,
                lang_code, None, item_log_prefix, summary_data
            )

            if upload_succeeded:
                uploaded_count += 1
                consecutive_failures = 0  # Reset contador de falhas
                logging.info(f"Upload {uploaded_count} de {initial_count} concluído para {lang_code}. Pausando...")
                time.sleep(10) # Pausa entre os uploads
            else:
                consecutive_failures += 1
                # Se a função falhou, pode ser porque não há mais vídeos ou ocorreu um erro.
                # A própria função já logou o motivo.
                if consecutive_failures >= max_consecutive_failures:
                    logging.info(f"Encerrando o loop para {lang_code}. {consecutive_failures} falhas consecutivas detectadas.")
                    break
                else:
                    logging.warning(f"Upload falhou para {lang_code}. Tentativas consecutivas: {consecutive_failures}/{max_consecutive_failures}")
                    time.sleep(5)  # Pequena pausa antes de tentar novamente
        
        if uploaded_count >= max_attempts:
            logging.warning(f"Limite máximo de tentativas ({max_attempts}) atingido para {lang_code}. Encerrando loop.")

    else: # Modo "ALL"
        logging.info("Iniciando ciclo de envio intercalado para 'ALL'.")
        # Mapeia os vídeos elegíveis uma vez no início para saber se deve continuar
        eligible_by_lang: Dict[str, List[Path]] = {
            lang: find_eligible_folders(config["languages"].get(lang).get("source_path"), config["languages"].get(lang).get("sended_path").name)
            for lang in languages_to_process
        }
        # Adiciona um log inicial para informar sobre idiomas sem vídeos
        for lang, videos in eligible_by_lang.items():
            if not videos:
                logging.warning(f"Nenhum vídeo elegível encontrado para o idioma '{lang}' no início do processo. Este idioma será pulado.")
                print(f"{ConsoleColors.WARNING}AVISO: Nenhum vídeo elegível encontrado para '{lang}'. Este idioma será pulado.{ConsoleColors.ENDC}")
        
        # Verificar se há vídeos para processar antes de entrar no loop
        total_eligible = sum(len(videos) for videos in eligible_by_lang.values())
        if total_eligible == 0:
            logging.info("Nenhum vídeo elegível encontrado para processar. Encerrando.")
            return
        
        cycle_count = 0
        max_cycles = 10000  # Proteção contra loops infinitos
        consecutive_empty_cycles = 0
        max_consecutive_empty = 5  # Sair após 5 ciclos vazios consecutivos
        
        while any(eligible_by_lang.values()) and cycle_count < max_cycles:
            cycle_count += 1
            uploads_in_cycle = 0
            
            # Verificar quantos vídeos restam
            total_remaining = sum(len(videos) for videos in eligible_by_lang.values())
            logging.info(f"--- Ciclo {cycle_count}: {total_remaining} vídeos restantes ---")
            
            for lang_code in languages_to_process:
                # Verifica se ainda há vídeos para este idioma
                if eligible_by_lang[lang_code]:
                    item_log_prefix = f"[Shorts Salmos Only - ALL | Interleave {lang_code}] "
                    print(f"\n{ConsoleColors.OKCYAN}{item_log_prefix}Selecionando próximo vídeo para {lang_code}...{ConsoleColors.ENDC}")
 
                    upload_succeeded = process_single_upload_for_type_lang(
                        youtube_service, db_conn, video_type_key, config,
                        lang_code, None, item_log_prefix, summary_data
                    )
 
                    if upload_succeeded:
                        uploads_in_cycle += 1
                        consecutive_empty_cycles = 0  # Reset contador se houver progresso
                        # Atualiza a lista de elegíveis para este idioma após o envio bem-sucedido
                        eligible_by_lang[lang_code] = find_eligible_folders(config["languages"].get(lang_code).get("source_path"), config["languages"].get(lang_code).get("sended_path").name)
                        time.sleep(10) # Pausa entre os idiomas
                    else:
                        # Se o upload falhou, remove todos os vídeos deste idioma da lista para evitar loops infinitos em caso de erro persistente.
                        logging.warning(f"Upload para {lang_code} falhou. Removendo-o do ciclo atual para evitar repetições.")
                        eligible_by_lang[lang_code] = []
            
            # Verificar se houve progresso neste ciclo
            if uploads_in_cycle == 0:
                consecutive_empty_cycles += 1
                logging.warning(f"Ciclo {cycle_count} vazio. Ciclos vazios consecutivos: {consecutive_empty_cycles}/{max_consecutive_empty}")
                if consecutive_empty_cycles >= max_consecutive_empty:
                    logging.info("Múltiplos ciclos vazios consecutivos detectados. Encerrando loop.")
                    break
            else:
                consecutive_empty_cycles = 0  # Reset contador se houver progresso
        
        if cycle_count >= max_cycles:
            logging.warning(f"Limite máximo de ciclos ({max_cycles}) atingido. Encerrando para evitar loop infinito.")
 
    logging.info("--- Processo de envio exclusivo de Shorts de Salmos concluído. ---")
    print(f"'''{ConsoleColors.OKGREEN}--- Processo de envio exclusivo de Shorts de Salmos concluído. ---{ConsoleColors.ENDC}'''")

if __name__ == "__main__":
    # Verificar e corrigir status do Rich se necessário
    if not RICH_AVAILABLE:
        # Tentar importar novamente - pode ser que o ambiente tenha mudado
        try:
            from rich.console import Console
            from rich.progress import Progress, BarColumn, TextColumn, TimeRemainingColumn, SpinnerColumn
            # Se conseguirmos importar, atualizar a variável global
            import sys
            # Encontrar o módulo atual e atualizar RICH_AVAILABLE
            current_module = sys.modules[__name__]
            current_module.RICH_AVAILABLE = True
            # Atualizar também o console
            try:
                current_module.console = Console()
                if not current_module.console.is_terminal:
                    current_module.console = Console(force_terminal=True)
            except Exception:
                current_module.console = Console()
            logging.info("Rich foi detectado e habilitado durante a execução!")
        except ImportError as e:
            logging.warning(f"Rich não está disponível: {e}")
    
    # Iniciando execução principal
    main()
