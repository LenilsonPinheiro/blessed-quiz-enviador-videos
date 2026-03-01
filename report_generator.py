# -*- coding: utf-8 -*-
"""
Script de Análise de Dados, Business Intelligence e Sincronização para o Projeto Blessed Quiz (v7.5)

Autor: Gemini (atuando como Analista de Sistemas, Cientista de Dados, Programador Sênior, 
        YouTuber Experiente e Especialista em Marketing Digital)
Versão: 7.7 - Melhorias de Layout e Métricas Avançadas

v7.5 - Otimização de Performance na Análise de Discrepâncias
v7.3 - Correção da Lógica de Envios Fantasmas (considera pasta Sended apagada)

Funcionalidade:
- **Dashboard de BI Completo:** Gera um relatório em PDF com múltiplas páginas, funcionando como um dashboard de Business Intelligence.
- **Análise de Performance:** Busca dados de engajamento da API do YouTube (views, likes, comments) e calcula KPIs como Taxa de Engajamento e Views por Dia.
- **Análise Temporal:** Identifica os melhores dias da semana e horas do dia para publicação, analisando a performance histórica.
- **Visualização de Dados:** Cria e anexa gráficos para ilustrar a performance por categoria, idioma, status, e as novas análises temporais.
- **Insights Acionáveis:** Inclui seções que interpretam os dados e sugerem ações concretas para otimização de conteúdo, horários e correção de problemas.
- **Sincronização de Três Vias:** Mantém a robusta verificação de consistência entre arquivos locais, banco de dados e vídeos publicados no YouTube.
- **Saúde do Sistema:** Monitora e reporta a "Taxa de Falha de Upload" (Envios Fantasmas).
- **Limpeza Automática de Envios Falhos:** Remove pastas e arquivos de envios que falharam, revertendo registros no banco de dados.
- **Limpeza Inteligente de Envios Bem-Sucedidos:** Remove arquivos desnecessários (exceto .mp3) de pastas de envios confirmados no YouTube.
- **Sincronização do Banco de Dados:** Atualiza o banco de dados com informações do YouTube (video_id, datas de publicação).
- **Exportação de Dados:** Exporta dados para CSV para análise externa.
- **Modo Dry-Run:** Permite simular ações sem executá-las.

---
⚠️ AVISO OBRIGATÓRIO PARA IAs E DESENVOLVEDORES ⚠️

ANTES DE QUALQUER MODIFICAÇÃO NESTE ARQUIVO, VOCÊ DEVE:

1. LER COMPLETAMENTE o arquivo AVISOS_OBRIGATORIOS_IA.md
2. ENTENDER o contexto completo e dependências
3. ATUAR como as personas definidas (YouTuber experiente, Analista de Negócios, etc.)
4. MANTER sincronia com BlessedQuizz_Short_youtube_sender_Choicer_V25.py
5. ATUALIZAR toda documentação relacionada (README.md, README_REPORT_GENERATOR.md)
6. TESTAR completamente antes de finalizar
7. VALIDAR qualidade dos dados e análises

Este arquivo é parte de um sistema integrado. Modificações devem considerar:
- Estrutura de pastas do gerador de vídeos
- Nomes de tabelas no banco de dados
- Formato de títulos dos vídeos
- Sincronização de três vias (local, DB, YouTube)
- Resumos executivos obrigatórios (qualitativo, quantitativo, técnico, executivo)

IGNORAR ESTES AVISOS RESULTARÁ EM CÓDIGO INCONSISTENTE E QUEBRADO.

Para detalhes completos, consulte: AVISOS_OBRIGATORIOS_IA.md
---
"""

# --- MÓDULO 1: Importações e Configuração --- #
import sqlite3
import logging
import re
import json
import time
import argparse
import shutil
import sys
from pathlib import Path
from typing import Dict, Any, List, Optional, Tuple
import pandas as pd
from datetime import datetime, timedelta, timezone
import numpy as np
# Nota: scipy.stats e Counter podem ser usados no futuro para análises estatísticas avançadas
# Atualmente não são utilizados, mas mantidos comentados para referência futura

# Libs de Visualização e Relatório
import matplotlib.pyplot as plt
import seaborn as sns
from reportlab.lib.pagesizes import letter, landscape
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak, Image
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY

# Libs da API do Google
import google.oauth2.credentials
import google_auth_oauthlib.flow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from google.auth.transport.requests import Request

# --- Configurações Globais --- #
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
DB_PATH = Path(r'G:\Outros computadores\DELL ALIENWARE\python\Blessed_Quiz\GERA SALMOS\Blessed_Quiz.db')
CLIENT_SECRETS_FILE = 'client_secret_Enviador_BlessedQUIZ.json'
TOKEN_PICKLE_FILE = 'token.json'
SCOPES = [
    'https://www.googleapis.com/auth/youtube.upload',
    'https://www.googleapis.com/auth/youtube.force-ssl'
]
CACHE_FILE = Path("youtube_videos_cache.json")
CACHE_DURATION_SECONDS = 3600  # 1 hora
GRAPH_DIR = Path("./graphs")
GRAPH_DIR.mkdir(exist_ok=True) # Cria a pasta para salvar os gráficos

# Configurações de qualidade dos gráficos
PLOT_DPI = 300  # Alta resolução para gráficos profissionais
PLOT_FIGSIZE_LARGE = (14, 8)  # Tamanho grande para gráficos principais
PLOT_FIGSIZE_MEDIUM = (12, 7)  # Tamanho médio
PLOT_FIGSIZE_SMALL = (10, 6)  # Tamanho pequeno
PLOT_STYLE = 'seaborn-v0_8-darkgrid'  # Estilo profissional
PLOT_COLORS_PROFESSIONAL = {
    'primary': '#2E86AB',      # Azul profissional
    'secondary': '#A23B72',    # Roxo
    'success': '#06A77D',      # Verde sucesso
    'warning': '#F18F01',      # Laranja
    'danger': '#C73E1D',        # Vermelho
    'info': '#6C757D',         # Cinza
    'accent': '#FFC107'        # Amarelo
}

# (A estrutura VIDEO_TYPES permanece a mesma da v3)
VIDEO_TYPES: Dict[str, Dict[str, Any]] = {
    "Quizzes": {
        "db_table": "Quizzes", "db_key_column_psalm": "psalm_number", "db_key_column_verse": "verse_number",
        "languages": {
            "EN-US": {"sended_path": Path(r'C:\Medias Blessed Quiz\Shorts\EN-US\Sended'), "title_template": "#Blessed #Quiz #Psalm {psalm_num} #Verse {verse_num} #Shorts {srt_name_part}"},
            "PT-BR": {"sended_path": Path(r'C:\Medias Blessed Quiz\Shorts\PT-BR\Sended'), "title_template": "#Blessed #Quiz #Salmo {psalm_num} #Versículo {verse_num} #Shorts {srt_name_part}"},
            "ES-ES": {"sended_path": Path(r'C:\Medias Blessed Quiz\Shorts\ES-ES\Sended'), "title_template": "#Blessed #Quiz #Salmo {psalm_num} #Versículo {verse_num} #Shorts {srt_name_part}"},
        }
    },
    "Shorts_Salmos": {
        "db_table": "Psalms", "db_key_column_psalm": "psalm_number", "db_key_column_verse": "verse_number",
        "languages": {
            "EN-US": {"sended_path": Path(r'C:\Medias Blessed Quiz\Shorts Salmos\Portrait\EN-US\Sended'), "title_template": "#Blessed #ShortsPSalms #Psalm {psalm_num} #Verse {verse_num} #Shorts {srt_name_part}"},
            "PT-BR": {"sended_path": Path(r'C:\Medias Blessed Quiz\Shorts Salmos\Portrait\PT-BR\Sended'), "title_template": "#Blessed #ShortsSalmos #Salmo {psalm_num} #Versículo {verse_num} #Shorts {srt_name_part}"},
            "ES-ES": {"sended_path": Path(r'C:\Medias Blessed Quiz\Shorts Salmos\Portrait\ES-ES\Sended'), "title_template": "#Blessed #ShortsSalmos #Salmo {psalm_num} #Versículo {verse_num} #Shorts {srt_name_part}"},
        }
    },
    "Long_Psalms": {
        "db_table": "Psalms_Long", "db_key_column_psalm": "psalm_number", "db_key_column_verse": None,
        "languages": {
            "EN-US": {"sended_path": Path(r'C:\Medias Blessed Quiz\Shorts Salmos\Landscape\EN-US\Sended'), "title_template": "Psalm {psalm_num} - Complete Psalm with Narration | Word of God"},
            "PT-BR": {"sended_path": Path(r'C:\Medias Blessed Quiz\Shorts Salmos\Landscape\PT-BR\Sended'), "title_template": "Salmo {psalm_num} - Salmo Completo com Narração | Palavra de Deus"},
            "ES-ES": {"sended_path": Path(r'C:\Medias Blessed Quiz\Shorts Salmos\Landscape\ES-ES\Sended'), "title_template": "Salmo {psalm_num} - Salmo Completo con Narración | Palabra de Dios"},
        }
    }
}


# --- MÓDULO 2: Coleta e Processamento de Dados --- #

# --- Sistema de Checkpoint para Report Generator --- #
def create_report_generator_checkpoint_table(conn: sqlite3.Connection) -> None:
    """
    Cria a tabela de checkpoint para o Report Generator se não existir.
    Permite continuar operações de onde parou quando quota é excedida.
    """
    try:
        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS report_generator_checkpoint (
                operation_type TEXT NOT NULL,
                last_processed_key TEXT,
                last_processed_index INTEGER,
                total_processed INTEGER DEFAULT 0,
                last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                operation_data TEXT,
                PRIMARY KEY (operation_type)
            )
        """)
        conn.commit()
        logging.debug("Report Generator checkpoint table initialized.")
    except sqlite3.Error as e:
        logging.warning(f"Erro ao criar tabela de checkpoint: {e}", exc_info=True)

def save_report_generator_checkpoint(
    conn: sqlite3.Connection,
    operation_type: str,
    last_processed_key: Optional[str] = None,
    last_processed_index: int = 0,
    total_processed: int = 0,
    operation_data: Optional[str] = None
) -> None:
    """
    Salva checkpoint de uma operação do Report Generator.
    
    Args:
        conn: Conexão com o banco de dados
        operation_type: Tipo de operação ('fetch_playlists', 'fetch_videos', 'sync_db', 'clean_failed', 'clean_success', 'move_videos')
        last_processed_key: Última chave processada (ex: playlist_id, video_id)
        last_processed_index: Índice do último item processado
        total_processed: Total de itens processados até agora
        operation_data: Dados adicionais em JSON (opcional)
    """
    try:
        create_report_generator_checkpoint_table(conn)
        cursor = conn.cursor()
        cursor.execute("""
            INSERT OR REPLACE INTO report_generator_checkpoint 
            (operation_type, last_processed_key, last_processed_index, total_processed, operation_data, last_updated)
            VALUES (?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
        """, (operation_type, last_processed_key, last_processed_index, total_processed, operation_data))
        conn.commit()
        logging.debug(f"Checkpoint salvo: {operation_type} - índice {last_processed_index}, {total_processed} processados")
    except Exception as e:
        logging.warning(f"Erro ao salvar checkpoint: {e}", exc_info=True)

def load_report_generator_checkpoint(
    conn: sqlite3.Connection,
    operation_type: str
) -> Optional[Dict[str, Any]]:
    """
    Carrega checkpoint de uma operação do Report Generator.
    
    Args:
        conn: Conexão com o banco de dados
        operation_type: Tipo de operação
    
    Returns:
        Dict com informações do checkpoint ou None se não houver checkpoint
    """
    try:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT last_processed_key, last_processed_index, total_processed, operation_data, last_updated
            FROM report_generator_checkpoint
            WHERE operation_type = ?
        """, (operation_type,))
        result = cursor.fetchone()
        if result:
            return {
                "last_processed_key": result[0],
                "last_processed_index": result[1] or 0,
                "total_processed": result[2] or 0,
                "operation_data": result[3],
                "last_updated": result[4]
            }
    except Exception as e:
        logging.warning(f"Erro ao carregar checkpoint: {e}", exc_info=True)
    return None

def clear_report_generator_checkpoint(
    conn: sqlite3.Connection,
    operation_type: Optional[str] = None
) -> None:
    """
    Limpa checkpoint(s) do Report Generator.
    
    Args:
        conn: Conexão com o banco de dados
        operation_type: Tipo de operação (None para limpar todos)
    """
    try:
        cursor = conn.cursor()
        if operation_type:
            cursor.execute("DELETE FROM report_generator_checkpoint WHERE operation_type = ?", (operation_type,))
        else:
            cursor.execute("DELETE FROM report_generator_checkpoint")
        conn.commit()
        logging.debug(f"Checkpoint(s) limpo(s): {operation_type or 'todos'}")
    except Exception as e:
        logging.warning(f"Erro ao limpar checkpoint: {e}", exc_info=True)

def get_authenticated_service() -> Optional[build]:
    # (Função permanece a mesma da v3)
    credentials = None
    token_path = Path(TOKEN_PICKLE_FILE)
    secrets_path = Path(CLIENT_SECRETS_FILE)

    logging.info("Autenticando com a API do YouTube...")
    if not secrets_path.is_file():
        logging.critical(f"Arquivo de segredos do cliente OAuth não encontrado: {CLIENT_SECRETS_FILE}")
        return None

    if token_path.exists():
        credentials = google.oauth2.credentials.Credentials.from_authorized_user_file(str(token_path), SCOPES)

    if not credentials or not credentials.valid:
        if credentials and credentials.expired and credentials.refresh_token:
            try:
                credentials.refresh(Request())
            except Exception as e:
                logging.warning(f"Não foi possível atualizar o token: {e}. Requer nova autenticação.")
                if token_path.exists(): token_path.unlink()
                credentials = None
        
        if not credentials:
            flow = google_auth_oauthlib.flow.InstalledAppFlow.from_client_secrets_file(str(secrets_path), SCOPES)
            print("\n*** AÇÃO NECESSÁRIA: Uma janela do navegador será aberta para autorização. ***\n")
            credentials = flow.run_local_server(port=0)
        
        with token_path.open('w') as token_file:
            token_file.write(credentials.to_json())

    logging.info("Serviço do YouTube autenticado com sucesso.")
    return build('youtube', 'v3', credentials=credentials)


def _is_quota_exceeded_error(e: HttpError) -> bool:
    """Verifica se o erro é de quota excedida."""
    if not isinstance(e, HttpError) or e.resp.status != 403:
        return False
    try:
        error_content = json.loads(e.content.decode('utf-8'))
        error_details = error_content.get('error', {}).get('errors', [])
        for error_detail in error_details:
            if error_detail.get('reason') == 'quotaExceeded':
                return True
    except (json.JSONDecodeError, AttributeError, KeyError):
        # Se não conseguir parsear, verifica na mensagem de erro
        error_str = str(e).lower()
        if 'quota' in error_str and 'exceeded' in error_str:
            return True
    return False

def get_all_channel_videos_with_stats(youtube: build, force_refresh: bool = False) -> Dict[str, Dict[str, Any]]:
    """
    Busca todos os vídeos e suas estatísticas de TODAS as playlists do canal.
    CORRIGIDO v7.8: Agora busca de todas as playlists, não apenas 'uploads'.
    V26.2: Adicionado sistema de checkpoint para continuar de onde parou quando quota é excedida.
    """
    # (Lógica de cache e busca de playlist principal da v3)
    if force_refresh and CACHE_FILE.exists():
        CACHE_FILE.unlink()
        # Limpar checkpoint ao forçar refresh
        try:
            conn = sqlite3.connect(str(DB_PATH))
            clear_report_generator_checkpoint(conn, 'fetch_playlists')
            clear_report_generator_checkpoint(conn, 'fetch_videos')
            conn.close()
        except Exception as e:
            logging.warning(f"Erro ao limpar checkpoint: {e}")

    # Sempre tentar usar cache primeiro se disponível (mas não se force_refresh)
    if not force_refresh and CACHE_FILE.exists() and (time.time() - CACHE_FILE.stat().st_mtime) < CACHE_DURATION_SECONDS:
        logging.info("Carregando vídeos e estatísticas do cache.")
        with CACHE_FILE.open('r', encoding='utf-8') as f:
            cached_data = json.load(f).get('videos', {})
            if cached_data:
                logging.info(f"Cache carregado: {len(cached_data)} vídeos encontrados.")
                return cached_data

    logging.info("Buscando TODOS os vídeos do canal de TODAS as playlists via API...")
    all_video_ids = []  # Lista para manter TODOS os vídeos, incluindo duplicatas
    quota_exceeded = False
    
    # Conectar ao banco para checkpoint
    conn = None
    try:
        conn = sqlite3.connect(str(DB_PATH))
        create_report_generator_checkpoint_table(conn)
        
        # Carregar checkpoint de playlists
        checkpoint_playlists = load_report_generator_checkpoint(conn, 'fetch_playlists')
        start_from_playlist_index = 0
        if checkpoint_playlists:
            start_from_playlist_index = checkpoint_playlists.get('last_processed_index', 0)
            logging.info(f"📌 Continuando busca de playlists de onde parou: índice {start_from_playlist_index}")
        
        # PASSO 1: Buscar todas as playlists do canal
        logging.info("PASSO 1: Buscando todas as playlists do canal...")
        all_playlists = []
        next_page_token = None
        
        # Se temos checkpoint, tentar continuar da última página
        if checkpoint_playlists and checkpoint_playlists.get('last_processed_key'):
            next_page_token = checkpoint_playlists.get('last_processed_key')
            logging.info(f"📌 Continuando busca de playlists da página: {next_page_token[:20]}...")
        
        while True:
            request = youtube.playlists().list(
                part="id,snippet,contentDetails",
                mine=True,
                maxResults=50,
                pageToken=next_page_token
            )
            response = request.execute()
            playlists = response.get("items", [])
            all_playlists.extend(playlists)
            logging.info(f"  Encontradas {len(playlists)} playlists nesta página. Total: {len(all_playlists)} playlists")
            
            # Salvar checkpoint após cada página
            next_page_token = response.get("nextPageToken")
            save_report_generator_checkpoint(
                conn, 'fetch_playlists',
                last_processed_key=next_page_token,
                last_processed_index=len(all_playlists),
                total_processed=len(all_playlists)
            )
            
            if not next_page_token:
                break
            time.sleep(0.1)
        
        logging.info(f"Total de playlists encontradas: {len(all_playlists)}")
        
        # PASSO 2: Para cada playlist, buscar todos os vídeos
        logging.info("PASSO 2: Buscando vídeos de cada playlist...")
        logging.info("IMPORTANTE: Vídeos duplicados serão mantidos e contabilizados (um vídeo pode estar em múltiplas playlists)")
        
        # Carregar checkpoint de vídeos
        checkpoint_videos = load_report_generator_checkpoint(conn, 'fetch_videos')
        start_from_playlist_index = 0
        if checkpoint_videos:
            start_from_playlist_index = checkpoint_videos.get('last_processed_index', 0)
            logging.info(f"📌 Continuando busca de vídeos de onde parou: playlist índice {start_from_playlist_index}")
        
        playlist_count = start_from_playlist_index
        
        for idx in range(start_from_playlist_index, len(all_playlists)):
            playlist = all_playlists[idx]
            playlist_id = playlist.get("id")
            playlist_title = playlist.get("snippet", {}).get("title", "Unknown")
            playlist_count = idx + 1
            
            if playlist_count % 10 == 0 or playlist_count == 1:
                logging.info(f"  Processando playlist {playlist_count}/{len(all_playlists)}: '{playlist_title}'")
            
            try:
                next_page_token = None
                videos_in_playlist = 0
                
                while True:
                    request = youtube.playlistItems().list(
                        part="snippet,contentDetails",
                        playlistId=playlist_id,
                        maxResults=50,
                        pageToken=next_page_token
                    )
                    response = request.execute()
                    items = response.get("items", [])
                    
                    for item in items:
                        video_id = item.get("contentDetails", {}).get("videoId")
                        if video_id:
                            all_video_ids.append(video_id)  # Lista mantém TODOS os vídeos, incluindo duplicatas
                            videos_in_playlist += 1
                    
                    next_page_token = response.get("nextPageToken")
                    if not next_page_token:
                        break
                    time.sleep(0.1)
                
                if videos_in_playlist > 0:
                    logging.debug(f"    Playlist '{playlist_title}': {videos_in_playlist} vídeos encontrados")
                
                # Salvar checkpoint após cada playlist
                save_report_generator_checkpoint(
                    conn, 'fetch_videos',
                    last_processed_key=playlist_id,
                    last_processed_index=playlist_count,
                    total_processed=len(all_video_ids)
                )
                    
            except HttpError as e:
                if _is_quota_exceeded_error(e):
                    logging.warning(f"⚠️ Quota excedida ao buscar vídeos da playlist '{playlist_title}'. Salvando checkpoint...")
                    # Salvar checkpoint antes de sair
                    save_report_generator_checkpoint(
                        conn, 'fetch_videos',
                        last_processed_key=playlist_id,
                        last_processed_index=playlist_count,
                        total_processed=len(all_video_ids)
                    )
                    quota_exceeded = True
                    break
                else:
                    logging.warning(f"Erro ao buscar vídeos da playlist '{playlist_title}': {e}. Continuando...")
                    continue
            except Exception as e:
                logging.warning(f"Erro inesperado ao processar playlist '{playlist_title}': {e}. Continuando...")
                continue
        
        # Contar vídeos únicos e totais (incluindo duplicatas)
        unique_video_ids = set(all_video_ids)
        total_videos = len(all_video_ids)
        unique_count = len(unique_video_ids)
        duplicates_count = total_videos - unique_count
        
        logging.info(f"Total de vídeos encontrados (incluindo duplicatas): {total_videos}")
        logging.info(f"  - Vídeos únicos: {unique_count}")
        logging.info(f"  - Ocorrências duplicadas: {duplicates_count} (vídeos que aparecem em múltiplas playlists)")
        
        # Se quota foi excedida mas temos alguns vídeos, continuar com o que temos
        if quota_exceeded and len(all_video_ids) == 0:
            # Tentar usar cache mesmo que expirado
            if CACHE_FILE.exists():
                logging.warning("Usando cache expirado devido à quota excedida...")
                with CACHE_FILE.open('r', encoding='utf-8') as f:
                    cached_data = json.load(f).get('videos', {})
                    if cached_data:
                        logging.info(f"Cache expirado carregado: {len(cached_data)} vídeos encontrados.")
                        if conn:
                            conn.close()
                        return cached_data
            if conn:
                conn.close()
            return {}
        
    except HttpError as e:
        if _is_quota_exceeded_error(e):
            logging.critical("QUOTA DA API DO YOUTUBE EXCEDIDA ao buscar playlists!")
            logging.critical("Tentando usar cache existente (mesmo que expirado)...")
            quota_exceeded = True
            # Tentar usar cache mesmo que expirado
            if CACHE_FILE.exists():
                try:
                    logging.warning("Usando cache expirado devido à quota excedida...")
                    with CACHE_FILE.open('r', encoding='utf-8') as f:
                        cached_data = json.load(f).get('videos', {})
                        if cached_data:
                            logging.info(f"Cache expirado carregado: {len(cached_data)} vídeos encontrados.")
                            logging.warning("ATENCAO: Dados podem estar desatualizados. Aguarde renovacao da quota para atualizar.")
                            if conn:
                                conn.close()
                            return cached_data
                        else:
                            logging.warning("Cache existe mas está vazio.")
                except Exception as cache_error:
                    logging.error(f"Erro ao ler cache: {cache_error}")
            else:
                logging.error("Nenhum cache disponivel. Aguarde a renovacao da quota da API do YouTube.")
            if conn:
                conn.close()
            return {}
        logging.error(f"Erro HTTP ao buscar playlists: {e}")
        if conn:
            conn.close()
        return {}
    except Exception as e:
        logging.error(f"Erro inesperado ao buscar playlists: {e}", exc_info=True)
        if conn:
            conn.close()
        return {}
    finally:
        if conn:
            conn.close()

    # IMPORTANTE: Para evitar chamadas duplicadas à API, vamos buscar estatísticas apenas dos vídeos únicos
    # mas manteremos a contagem total de ocorrências (incluindo duplicatas)
    unique_video_ids = list(set(all_video_ids))
    video_occurrence_count = {}  # Contar quantas vezes cada vídeo aparece
    for video_id in all_video_ids:
        video_occurrence_count[video_id] = video_occurrence_count.get(video_id, 0) + 1
    
    logging.info(f"PASSO 3: Buscando estatísticas de {len(unique_video_ids)} vídeos únicos (de {len(all_video_ids)} ocorrências totais incluindo duplicatas)")
    
    # Reconectar para checkpoint de estatísticas
    conn = None
    try:
        conn = sqlite3.connect(str(DB_PATH))
        create_report_generator_checkpoint_table(conn)
        
        # Carregar checkpoint de estatísticas
        checkpoint_stats = load_report_generator_checkpoint(conn, 'fetch_video_stats')
        start_from_chunk = 0
        if checkpoint_stats:
            start_from_chunk = checkpoint_stats.get('last_processed_index', 0)
            logging.info(f"📌 Continuando busca de estatísticas de onde parou: chunk {start_from_chunk}")
        
        all_videos_with_stats = {}
        quota_exceeded_during_fetch = False
        
        # Se temos checkpoint e já temos alguns vídeos no cache, carregar do cache primeiro
        if checkpoint_stats and CACHE_FILE.exists():
            try:
                with CACHE_FILE.open('r', encoding='utf-8') as f:
                    cached_data = json.load(f).get('videos', {})
                    if cached_data:
                        all_videos_with_stats = cached_data
                        logging.info(f"📌 Carregados {len(all_videos_with_stats)} vídeos do cache para continuar de onde parou")
            except Exception as e:
                logging.warning(f"Erro ao carregar cache para checkpoint: {e}")
        
        total_chunks = (len(unique_video_ids) + 49) // 50
        
        # A API de vídeos permite buscar 50 IDs por vez
        for i in range(start_from_chunk * 50, len(unique_video_ids), 50):
            chunk_num = i // 50 + 1
            chunk_ids = unique_video_ids[i:i+50]
            
            if chunk_num % 10 == 0 or chunk_num == 1:
                logging.info(f"  Processando chunk {chunk_num}/{total_chunks} ({len(chunk_ids)} vídeos únicos)... Total recuperado: {len(all_videos_with_stats)}")
            
            try:
                request = youtube.videos().list(
                    part="snippet,statistics,status",
                    id=",".join(chunk_ids)
                )
                response = request.execute()
                for video in response.get("items", []):
                    stats = video.get('statistics', {})
                    snippet = video.get('snippet', {})
                    status = video.get('status', {})
                    video_id = video.get('id')
                    if video_id:
                        # Armazenar o vídeo com informações de ocorrências (quantas vezes aparece nas playlists)
                        occurrence_count = video_occurrence_count.get(video_id, 1)
                        all_videos_with_stats[video_id] = {
                            "video_id": video_id,
                            "published_at": snippet.get('publishedAt'),
                            "title": snippet.get('title'),
                            "view_count": int(stats.get('viewCount', 0)),
                            "like_count": int(stats.get('likeCount', 0)),
                            "comment_count": int(stats.get('commentCount', 0)),
                            "privacy_status": status.get('privacyStatus', 'unknown'),
                            "channel_title": snippet.get('channelTitle', ''),
                            "category_id": snippet.get('categoryId', ''),
                            "occurrence_count": occurrence_count,  # Quantas vezes este vídeo aparece nas playlists
                        }
                
                # Salvar checkpoint após cada chunk
                save_report_generator_checkpoint(
                    conn, 'fetch_video_stats',
                    last_processed_key=chunk_ids[-1] if chunk_ids else None,
                    last_processed_index=chunk_num,
                    total_processed=len(all_videos_with_stats)
                )
                
                # Pequeno delay entre chunks para evitar exceder quota
                time.sleep(0.2)
            except HttpError as e:
            if _is_quota_exceeded_error(e):
                logging.critical(f"⚠️ QUOTA EXCEDIDA durante busca de detalhes dos vídeos (chunk {chunk_num})!")
                logging.critical(f"Vídeos recuperados até agora: {len(all_videos_with_stats)}")
                quota_exceeded_during_fetch = True
                # Salvar checkpoint antes de sair
                save_report_generator_checkpoint(
                    conn, 'fetch_video_stats',
                    last_processed_key=chunk_ids[-1] if chunk_ids else None,
                    last_processed_index=chunk_num,
                    total_processed=len(all_videos_with_stats)
                )
                # Salvar o que foi recuperado até agora
                if all_videos_with_stats:
                    logging.warning("Salvando dados parciais no cache...")
                    with CACHE_FILE.open('w', encoding='utf-8') as f:
                        json.dump({'timestamp': time.time(), 'videos': all_videos_with_stats, 'partial': True}, f)
                # Tentar usar cache completo se disponível
                if CACHE_FILE.exists() and not all_videos_with_stats:
                    logging.warning("Tentando usar cache completo devido à quota excedida...")
                    with CACHE_FILE.open('r', encoding='utf-8') as f:
                        cached_data = json.load(f).get('videos', {})
                        if cached_data:
                            logging.info(f"Cache completo carregado: {len(cached_data)} vídeos encontrados.")
                            if conn:
                                conn.close()
                            return cached_data
                break
            else:
                logging.warning(f"Erro HTTP ao buscar detalhes dos vídeos (chunk {chunk_num}): {e}")
                continue
    finally:
        if conn:
            conn.close()
    
    # Calcular totais incluindo duplicatas
    total_occurrences = sum(v.get('occurrence_count', 1) for v in all_videos_with_stats.values())
    
    if quota_exceeded_during_fetch and all_videos_with_stats:
        logging.warning(f"Busca parcial concluída devido à quota excedida.")
        logging.warning(f"  - Vídeos únicos recuperados: {len(all_videos_with_stats)}")
        logging.warning(f"  - Ocorrências totais (incluindo duplicatas): {total_occurrences}")
        logging.warning("Dica: Use --force-refresh após a renovação da quota para buscar todos os vídeos.")
    else:
        logging.info(f"Busca da API concluída.")
        logging.info(f"  - Vídeos únicos com estatísticas: {len(all_videos_with_stats)}")
        logging.info(f"  - Ocorrências totais (incluindo duplicatas): {total_occurrences}")
        logging.info(f"  - Total de vídeos encontrados em todas as playlists: {len(all_video_ids)}")
    
    # Salvar no cache apenas se não foi quota excedida ou se temos dados parciais
    if all_videos_with_stats:
        with CACHE_FILE.open('w', encoding='utf-8') as f:
            json.dump({'timestamp': time.time(), 'videos': all_videos_with_stats, 'total_occurrences': total_occurrences}, f)
        logging.info(f"Cache atualizado com {len(all_videos_with_stats)} vídeos únicos ({total_occurrences} ocorrências totais).")

    return all_videos_with_stats

def get_local_sended_videos() -> Dict[str, Dict[str, Any]]:
    """
    Identifica vídeos locais tanto nas pastas 'Sended' quanto nas pastas de geração.
    Compatível com o script de geração de vídeos que salva em:
    {_PASTA_SAIDA_RAIZ}/{formato}/{lingua}/{salmo}_{versiculo}/
    """
    logging.info("Verificando arquivos .mp4 nas pastas 'Sended' e pastas de geração...")
    local_videos = {}
    
    # Pastas de geração base (compatível com o script de geração)
    GENERATION_BASE_PATHS = {
        "Shorts_Salmos": {
            "EN-US": Path(r'C:\Medias Blessed Quiz\Shorts Salmos\Portrait\EN-US'),
            "PT-BR": Path(r'C:\Medias Blessed Quiz\Shorts Salmos\Portrait\PT-BR'),
            "ES-ES": Path(r'C:\Medias Blessed Quiz\Shorts Salmos\Portrait\ES-ES'),
        },
        "Long_Psalms": {
            "EN-US": Path(r'C:\Medias Blessed Quiz\Shorts Salmos\Landscape\EN-US'),
            "PT-BR": Path(r'C:\Medias Blessed Quiz\Shorts Salmos\Landscape\PT-BR'),
            "ES-ES": Path(r'C:\Medias Blessed Quiz\Shorts Salmos\Landscape\ES-ES'),
        }
    }
    
    # 1. Verificar pastas "Sended" (vídeos já enviados)
    for video_type, type_config in VIDEO_TYPES.items():
        for lang, lang_config in type_config["languages"].items():
            sended_path = lang_config["sended_path"]
            if sended_path.is_dir():
                for item in sended_path.iterdir():
                    if not item.is_dir():
                        continue
                    
                    has_mp4 = any(f.suffix == '.mp4' for f in item.iterdir())
                    if not has_mp4:
                        continue

                    nums = re.findall(r'\d+', item.name)
                    if not nums:
                        continue
                    
                    psalm_num = nums[0]
                    verse_num = nums[1] if len(nums) > 1 else None
                    
                    srt_file = next((f for f in item.iterdir() if f.suffix == '.srt'), None)
                    srt_name_part = srt_file.stem if srt_file else ''

                    template = lang_config["title_template"]
                    expected_title = template.format(
                        psalm_num=psalm_num, 
                        verse_num=verse_num, 
                        srt_name_part=srt_name_part
                    ).replace('  ', ' ').strip()

                    local_videos[expected_title] = {
                        "path": str(item),
                        "type": video_type,
                        "lang": lang,
                        "psalm_num": psalm_num,
                        "verse_num": verse_num,
                        "status": "sended"  # Já foi enviado
                    }
    
    # 2. Verificar pastas de geração (vídeos gerados mas não enviados)
    for video_type, generation_paths in GENERATION_BASE_PATHS.items():
        if video_type not in VIDEO_TYPES:
            continue
        
        type_config = VIDEO_TYPES[video_type]
        for lang, base_path in generation_paths.items():
            if not base_path.is_dir():
                continue
            
            lang_config = type_config["languages"].get(lang)
            if not lang_config:
                continue
            
            # Verificar todas as subpastas (exceto "Sended" e "Failed")
            for item in base_path.iterdir():
                if not item.is_dir() or item.name.lower() in ['sended', 'failed', 'testes']:
                    continue
                
                # Verificar formato de pasta: {salmo}_{versiculo}
                match = re.match(r'^(\d+)_(\d+)$', item.name)
                if not match:
                    continue
                
                psalm_num = match.group(1)
                verse_num = match.group(2)
                
                # Verificar se há arquivo .mp4
                mp4_files = [f for f in item.iterdir() if f.suffix == '.mp4']
                if not mp4_files:
                    continue
                
                # Usar o arquivo .mp4 mais recente
                latest_mp4 = max(mp4_files, key=lambda f: f.stat().st_mtime)
                
                # Tentar encontrar arquivo .srt correspondente
                srt_file = next((f for f in item.iterdir() if f.suffix == '.srt'), None)
                srt_name_part = srt_file.stem if srt_file else ''
                
                template = lang_config["title_template"]
                expected_title = template.format(
                    psalm_num=psalm_num, 
                    verse_num=verse_num, 
                    srt_name_part=srt_name_part
                ).replace('  ', ' ').strip()
                
                # Só adiciona se não existir já (prioriza "Sended")
                if expected_title not in local_videos:
                    local_videos[expected_title] = {
                        "path": str(item),
                        "type": video_type,
                        "lang": lang,
                        "psalm_num": psalm_num,
                        "verse_num": verse_num,
                        "status": "generated",  # Gerado mas não enviado
                        "video_file": str(latest_mp4)
                    }

    logging.info(f"Encontrados {len(local_videos)} vídeos processados localmente ({sum(1 for v in local_videos.values() if v.get('status') == 'sended')} enviados, {sum(1 for v in local_videos.values() if v.get('status') == 'generated')} gerados).")
    return local_videos

def normalize_title(title: str) -> str:
    """
    Normaliza um título para comparação mais robusta.
    Remove espaços extras, normaliza case, remove caracteres especiais problemáticos.
    """
    if not title:
        return ""
    # Converter para minúsculas
    normalized = title.lower()
    # Remover múltiplos espaços e substituir por um único espaço
    normalized = re.sub(r'\s+', ' ', normalized)
    # Remover espaços no início e fim
    normalized = normalized.strip()
    # Normalizar caracteres Unicode (remover acentos pode ser opcional, mas não faremos para preservar idiomas)
    return normalized

def find_similar_title(local_title: str, youtube_titles: Dict[str, Any], threshold: float = 0.75) -> Optional[str]:
    """
    Tenta encontrar um título similar no YouTube usando múltiplos métodos de matching.
    MELHORADO v7.2: Usa múltiplos critérios para aumentar taxa de correspondência > 80%.
    
    Métodos usados:
    1. Comparação exata após normalização
    2. Matching por salmo + versículo + idioma (mais robusto)
    3. Similaridade de strings usando difflib
    4. Matching parcial (substring)
    
    NOTA: Para melhor performance, use find_similar_title_optimized com cache pré-processado.
    """
    normalized_local = normalize_title(local_title)
    parsed_local = parse_title(local_title)
    
    # Criar cache simples para esta chamada
    youtube_normalized_cache = {}
    youtube_parsed_cache = {}
    for yt_title in youtube_titles.keys():
        youtube_normalized_cache[yt_title] = normalize_title(yt_title)
        parsed = parse_title(yt_title)
        if parsed:
            youtube_parsed_cache[yt_title] = parsed
    
    return find_similar_title_optimized(
        local_title, normalized_local, parsed_local,
        youtube_titles, youtube_normalized_cache, youtube_parsed_cache,
        threshold=threshold
    )

def find_similar_title_optimized(
    local_title: str,
    normalized_local: str,
    parsed_local: Optional[Dict[str, str]],
    youtube_titles: Dict[str, Any],
    youtube_normalized_cache: Dict[str, str],
    youtube_parsed_cache: Dict[str, Dict[str, str]],
    threshold: float = 0.75
) -> Optional[str]:
    """
    Versão otimizada de find_similar_title que usa cache pré-processado.
    MELHORADO v7.5: Performance otimizada com cache e early exit.
    """
    from difflib import SequenceMatcher
    
    best_match = None
    best_score = 0.0
    
    for yt_title in youtube_titles.keys():
        normalized_yt = youtube_normalized_cache.get(yt_title)
        if normalized_yt is None:
            normalized_yt = normalize_title(yt_title)
            youtube_normalized_cache[yt_title] = normalized_yt
        
        # Método 1: Comparação exata após normalização (early exit)
        if normalized_local == normalized_yt:
            return yt_title
        
        # Método 2: Matching por metadados (salmo + versículo + idioma) - MUITO RÁPIDO
        if parsed_local:
            parsed_yt = youtube_parsed_cache.get(yt_title)
            if parsed_yt:
                # Comparar metadados extraídos
                if (parsed_local.get('psalm_num') == parsed_yt.get('psalm_num') and
                    parsed_local.get('verse_num') == parsed_yt.get('verse_num') and
                    parsed_local.get('lang') == parsed_yt.get('lang')):
                    # Mesmo salmo, versículo e idioma = match muito provável
                    return yt_title  # Early exit - match perfeito por metadados
        
        # Método 3: Similaridade usando SequenceMatcher (mais lento, só se necessário)
        # Só calcular se ainda não temos um match bom
        if best_score < 0.9:  # Early exit se já temos match muito bom
            similarity = SequenceMatcher(None, normalized_local, normalized_yt).ratio()
            if similarity > best_score and similarity >= threshold:
                best_score = similarity
                best_match = yt_title
                # Early exit se encontrou match perfeito
                if similarity >= 0.95:
                    return yt_title
        
        # Método 4: Matching parcial (substring significativa) - mais rápido que SequenceMatcher
        if len(normalized_local) > 15 and len(normalized_yt) > 15:
            min_len = min(len(normalized_local), len(normalized_yt))
            if min_len > 15:
                # Verificar substring apenas se ainda não temos match bom
                if best_score < 0.85:
                    if normalized_local[:min_len] in normalized_yt or normalized_yt[:min_len] in normalized_local:
                        max_len = max(len(normalized_local), len(normalized_yt))
                        overlap_score = min_len / max_len if max_len > 0 else 0.0
                        if overlap_score > best_score and overlap_score >= threshold:
                            best_score = overlap_score
                            best_match = yt_title
    
    return best_match

def analyze_discrepancies(local_videos: Dict[str, Any], youtube_videos: Dict[str, Any]) -> List[Dict[str, str]]:
    """
    Analisa discrepâncias (Envios Fantasmas) com comparação robusta de títulos.
    
    IMPORTANTE (v7.3): 
    - Um vídeo pode estar no YouTube mas não localmente (pasta Sended foi apagada) - isso NÃO é um problema
    - Um vídeo pode estar localmente mas não no YouTube - isso PODE ser um problema se estiver em "Sended"
    - Um vídeo em pastas de geração (não em Sended) não é considerado "fantasma" - ainda não foi enviado
    
    Retorna lista de discrepâncias encontradas (apenas vídeos em Sended que não estão no YouTube).
    
    Veja NOTA_IMPORTANTE_ENVIOS_FANTASMAS.md para detalhes completos.
    """
    logging.info("Analisando discrepâncias entre arquivos locais e YouTube...")
    
    local_titles = set(local_videos.keys())
    # Criar dicionário de títulos do YouTube para acesso rápido
    youtube_titles_dict = {v['title']: v for v in youtube_videos.values()}
    youtube_titles = set(youtube_titles_dict.keys())
    
    # Separar vídeos por status (v7.3)
    local_sended = {title: info for title, info in local_videos.items() if info.get('status') == 'sended'}
    local_generated = {title: info for title, info in local_videos.items() if info.get('status') == 'generated'}
    
    # Diagnóstico
    logging.info(f"Total de títulos locais: {len(local_titles)}")
    logging.info(f"  - Vídeos em 'Sended': {len(local_sended)}")
    logging.info(f"  - Vídeos gerados (não enviados): {len(local_generated)}")
    logging.info(f"Total de títulos no YouTube: {len(youtube_titles)}")
    
    # IMPORTANTE: Só consideramos "fantasmas" vídeos que estão em "Sended" mas não no YouTube
    # Vídeos gerados mas não enviados NÃO são fantasmas - ainda não foram enviados
    sended_titles = set(local_sended.keys())
    
    # Primeira passagem: correspondência exata (apenas vídeos em Sended)
    ghost_upload_titles = sended_titles - youtube_titles
    matched_titles = sended_titles & youtube_titles
    
    logging.info(f"Títulos em Sended correspondidos (exata): {len(matched_titles)} ({len(matched_titles)/len(sended_titles)*100:.1f}% de {len(sended_titles)} vídeos em Sended)")
    
    # Segunda passagem: tentar correspondência por similaridade (MELHORADO v7.2, OTIMIZADO v7.5)
    matched_by_similarity = {}
    remaining_fantasma = []
    
    # Otimização v7.5: Pré-processar títulos do YouTube para evitar recalcular
    youtube_normalized_cache = {}
    youtube_parsed_cache = {}
    for yt_title in youtube_titles_dict.keys():
        youtube_normalized_cache[yt_title] = normalize_title(yt_title)
        parsed = parse_title(yt_title)
        if parsed:
            youtube_parsed_cache[yt_title] = parsed
    
    # Tentar múltiplos thresholds para melhor matching
    thresholds = [0.75, 0.65, 0.55]  # Começar mais permissivo e ir reduzindo
    
    total_to_process = len(ghost_upload_titles)
    logging.info(f"Iniciando busca por similaridade em {total_to_process} títulos (pode levar alguns minutos)...")
    
    processed_count = 0
    last_log_time = time.time()
    
    # Carregar checkpoint para análise de discrepâncias
    conn = None
    checkpoint = None
    start_from_index = 0
    try:
        conn = sqlite3.connect(str(DB_PATH))
        create_report_generator_checkpoint_table(conn)
        checkpoint = load_report_generator_checkpoint(conn, 'analyze_discrepancies')
        if checkpoint:
            start_from_index = checkpoint.get('last_processed_index', 0)
            logging.info(f"📌 Continuando análise de discrepâncias de onde parou: índice {start_from_index}")
    except Exception as e:
        logging.warning(f"Erro ao carregar checkpoint para análise: {e}")
    
    # Converter para lista ordenada para permitir checkpoint
    ghost_upload_titles_list = list(ghost_upload_titles)
    
    for idx, local_title in enumerate(ghost_upload_titles_list[start_from_index:], start=start_from_index + 1):
        matched = False
        
        # Log de progresso a cada 50 títulos ou a cada 10 segundos
        current_time = time.time()
        if idx % 50 == 0 or (current_time - last_log_time) >= 10:
            progress_pct = (idx / total_to_process * 100) if total_to_process > 0 else 0.0
            logging.info(f"Progresso: {idx}/{total_to_process} ({progress_pct:.1f}%) - {len(matched_by_similarity)} correspondências encontradas até agora...")
            last_log_time = current_time
            
            # Salvar checkpoint periodicamente
            if conn:
                try:
                    save_report_generator_checkpoint(
                        conn, 'analyze_discrepancies',
                        last_processed_key=local_title,
                        last_processed_index=idx,
                        total_processed=processed_count
                    )
                except Exception as e:
                    logging.warning(f"Erro ao salvar checkpoint: {e}")
        
        # Pré-processar título local uma vez
        normalized_local = normalize_title(local_title)
        parsed_local = parse_title(local_title)
        
        # Otimização: Tentar matching por metadados primeiro (muito mais rápido)
        if parsed_local:
            # Buscar por metadados primeiro (muito mais rápido que SequenceMatcher)
            for yt_title, yt_parsed in youtube_parsed_cache.items():
                if (parsed_local.get('psalm_num') == yt_parsed.get('psalm_num') and
                    parsed_local.get('verse_num') == yt_parsed.get('verse_num') and
                    parsed_local.get('lang') == yt_parsed.get('lang')):
                    # Match encontrado por metadados!
                    if yt_title not in [m for m in matched_by_similarity.values()]:
                        matched_by_similarity[local_title] = yt_title
                        matched = True
                        break
            if matched:
                processed_count += 1
                continue
        
        # Se não encontrou por metadados, tentar por similaridade (mais lento)
        if not matched:
            for threshold in thresholds:
                # Usar versão otimizada com cache
                similar = find_similar_title_optimized(
                    local_title, normalized_local, parsed_local,
                    youtube_titles_dict, youtube_normalized_cache, youtube_parsed_cache,
                    threshold=threshold
                )
                if similar:
                    # Verificar se o título do YouTube já foi usado (evitar duplicatas)
                    if similar not in [m for m in matched_by_similarity.values()]:
                        matched_by_similarity[local_title] = similar
                        logging.debug(f"Título correspondido por similaridade (threshold={threshold}): '{local_title}' -> '{similar}'")
                        matched = True
                        break
        
        if not matched:
            remaining_fantasma.append(local_title)
        
        processed_count += 1
    
    if matched_by_similarity:
        logging.info(f"Títulos em Sended correspondidos (similaridade): {len(matched_by_similarity)}")
        logging.info(f"Total em Sended correspondido: {len(matched_titles) + len(matched_by_similarity)} ({(len(matched_titles) + len(matched_by_similarity))/len(sended_titles)*100:.1f}%)")
    
    # NOTA: Vídeos no YouTube mas não localmente (pasta Sended apagada) não são considerados problemas
    youtube_only_titles = youtube_titles - local_titles
    if youtube_only_titles:
        logging.info(f"Vídeos no YouTube mas não localmente (pasta Sended pode ter sido apagada): {len(youtube_only_titles)}")
        logging.info("  (Isso é normal se a pasta 'Sended' foi apagada manualmente)")
    
    logging.info(f"Títulos em Sended não encontrados no YouTube (fantasmas): {len(remaining_fantasma)} ({len(remaining_fantasma)/len(sended_titles)*100:.1f}% de {len(sended_titles)} vídeos em Sended)")
    
    # Se houver muitos fantasmas, mostrar alguns exemplos
    if len(remaining_fantasma) > 10:
        sample_fantasma = remaining_fantasma[:5]
        logging.warning(f"Exemplos de títulos 'fantasmas' (primeiros 5): {sample_fantasma}")
        # Tentar mostrar títulos similares do YouTube para comparação
        for sample in sample_fantasma[:3]:
            parsed = parse_title(sample)
            if parsed:
                logging.debug(f"  Título fantasma parseado: {sample} -> Tipo: {parsed.get('video_type')}, Salmo: {parsed.get('psalm_num')}, Verso: {parsed.get('verse_num')}")
    
    discrepancies = []
    for title in remaining_fantasma:
        discrepancies.append({
            "title": title,
            "path": local_sended[title]["path"],
            "type": local_sended[title]["type"],
            "lang": local_sended[title]["lang"]
        })
        
    logging.info(f"Encontradas {len(discrepancies)} discrepâncias (Envios Fantasmas) após comparação robusta.")
    logging.info(f"NOTA: {len(local_generated)} vídeos gerados ainda não foram enviados (não são considerados fantasmas).")
    return discrepancies

def parse_title(title: str) -> Optional[Dict[str, str]]:
    """
    Tenta analisar um título de vídeo do YouTube para extrair metadados.
    Compara o título com todos os templates definidos em VIDEO_TYPES.
    Retorna um dicionário com 'video_type', 'lang', 'psalm_num', 'verse_num' etc.
    ou None se nenhum template corresponder.
    
    Melhorado para lidar com variações nos títulos.
    """
    if not title:
        return None
    
    # Normalizar título para comparação
    normalized_title = normalize_title(title)
    
    # Tenta primeiro os padrões mais específicos (com versículo)
    for video_type, type_config in VIDEO_TYPES.items():
        if type_config.get("db_key_column_verse") is None:
            continue  # Pula os de salmo longo por enquanto

        for lang, lang_config in type_config["languages"].items():
            template = lang_config["title_template"]
            
            # Constrói um regex a partir do template
            # Primeiro, escapar o template
            regex_pattern = re.escape(template)
            # Substituir placeholders por grupos de captura
            regex_pattern = regex_pattern.replace(r'\{psalm_num\}', r'(\d+)')
            regex_pattern = regex_pattern.replace(r'\{verse_num\}', r'(\d+)')
            # {srt_name_part} pode ser qualquer coisa, incluindo vazio
            regex_pattern = regex_pattern.replace(r'\{srt_name_part\}', r'.*?')
            # Tornar o padrão mais flexível (espaços opcionais, case insensitive)
            regex_pattern = regex_pattern.replace(r'\ ', r'\s+')  # Espaços podem ser múltiplos
            
            # Tentar match no título original e normalizado
            for test_title in [title, normalized_title]:
                match = re.search(regex_pattern, test_title, re.IGNORECASE)
                if match:
                    try:
                        return {
                            "video_type": video_type,
                            "lang": lang,
                            "psalm_num": match.group(1),
                            "verse_num": match.group(2) if len(match.groups()) > 1 else None
                        }
                    except (IndexError, AttributeError):
                        continue

    # Tenta os padrões de salmo longo (sem versículo)
    for video_type, type_config in VIDEO_TYPES.items():
        if type_config.get("db_key_column_verse") is not None:
            continue

        for lang, lang_config in type_config["languages"].items():
            template = lang_config["title_template"]
            # Construir regex mais flexível
            regex_pattern = re.escape(template)
            regex_pattern = regex_pattern.replace(r'\{psalm_num\}', r'(\d+)')
            regex_pattern = regex_pattern.replace(r'\ ', r'\s+')  # Espaços podem ser múltiplos
            
            # Tentar match no título original e normalizado
            for test_title in [title, normalized_title]:
                match = re.search(regex_pattern, test_title, re.IGNORECASE)
                if match:
                    try:
                        return {
                            "video_type": video_type,
                            "lang": lang,
                            "psalm_num": match.group(1),
                            "verse_num": None
                        }
                    except (IndexError, AttributeError):
                        continue

    return None

def clean_failed_uploads(discrepancies: List[Dict[str, str]], dry_run: bool = False) -> Tuple[int, int]:
    """
    Limpa pastas de envios falhos e reverte registros no banco de dados.
    V26.2: Adicionado sistema de checkpoint para continuar de onde parou.
    Retorna (pastas_removidas, registros_revertidos).
    """
    if not discrepancies:
        logging.info("Nenhum envio falho encontrado para limpeza.")
        return (0, 0)
    
    logging.info(f"\n{'[DRY RUN] ' if dry_run else ''}Iniciando limpeza de {len(discrepancies)} envios falhos...")
    
    conn = None
    checkpoint = None
    start_from_index = 0
    pastas_removidas = 0
    registros_revertidos = 0
    
    try:
        if not dry_run:
            conn = sqlite3.connect(str(DB_PATH))
            create_report_generator_checkpoint_table(conn)
            
            # Carregar checkpoint
            checkpoint = load_report_generator_checkpoint(conn, 'clean_failed')
            if checkpoint:
                start_from_index = checkpoint.get('last_processed_index', 0)
                pastas_removidas = checkpoint.get('total_processed', 0)
                logging.info(f"📌 Continuando limpeza de envios falhos de onde parou: índice {start_from_index}")
            
            cursor = conn.cursor()
        
        for idx, disc in enumerate(discrepancies[start_from_index:], start=start_from_index):
            path = Path(disc["path"])
            video_type = disc["type"]
            lang = disc["lang"]
            
            if not path.exists():
                logging.warning(f"Pasta não encontrada: {path}")
                continue
            
            # Parse do título para obter metadados
            parsed = parse_title(disc["title"])
            if not parsed:
                logging.warning(f"Não foi possível parsear o título: {disc['title']}")
                # Mesmo assim, tenta remover a pasta
                if not dry_run:
                    try:
                        shutil.rmtree(path)
                        pastas_removidas += 1
                        logging.info(f"Pasta removida: {path}")
                    except Exception as e:
                        logging.error(f"Erro ao remover pasta {path}: {e}")
                else:
                    logging.info(f"[DRY RUN] Removeria pasta: {path}")
                    pastas_removidas += 1
                continue
            
            # Reverter registro no banco de dados
            if not dry_run:
                try:
                    type_config = VIDEO_TYPES[video_type]
                    table_name = type_config["db_table"]
                    psalm_col = type_config["db_key_column_psalm"]
                    verse_col = type_config.get("db_key_column_verse")
                    
                    psalm_num = parsed["psalm_num"]
                    verse_num = parsed.get("verse_num")
                    
                    if verse_col:
                        query = f"""UPDATE {table_name} 
                                   SET dt_envio_youtube = NULL, 
                                       hr_envio_youtube = NULL, 
                                       video_id_youtube = NULL 
                                   WHERE {psalm_col} = ? AND {verse_col} = ?"""
                        cursor.execute(query, (psalm_num, verse_num))
                    else:  # Long Psalms
                        query = f"""UPDATE {table_name} 
                                   SET dt_envio_youtube = NULL, 
                                       hr_envio_youtube = NULL, 
                                       video_id_youtube = NULL 
                                   WHERE {psalm_col} = ? AND language_code = ?"""
                        cursor.execute(query, (psalm_num, lang))
                    
                    if cursor.rowcount > 0:
                        registros_revertidos += 1
                        logging.info(f"Registro revertido: {table_name}, Salmo {psalm_num}, Verso {verse_num}")
                    
                    # Remover pasta
                    shutil.rmtree(path)
                    pastas_removidas += 1
                    logging.info(f"Pasta removida: {path}")
                    
                except sqlite3.Error as e:
                    logging.error(f"Erro SQL ao reverter registro: {e}")
                except Exception as e:
                    logging.error(f"Erro ao processar {path}: {e}")
            else:
                logging.info(f"[DRY RUN] Reverteria registro e removeria pasta: {path}")
                pastas_removidas += 1
                registros_revertidos += 1
            
            # Salvar checkpoint a cada 5 itens processados
            if not dry_run and conn and (idx + 1) % 5 == 0:
                save_report_generator_checkpoint(
                    conn, 'clean_failed',
                    last_processed_key=disc.get('title', ''),
                    last_processed_index=idx + 1,
                    total_processed=pastas_removidas
                )
        
        if not dry_run and conn:
            conn.commit()
            # Limpar checkpoint ao concluir
            clear_report_generator_checkpoint(conn, 'clean_failed')
            
    except Exception as e:
        logging.error(f"Erro durante limpeza de envios falhos: {e}", exc_info=True)
    finally:
        if conn:
            conn.close()
    
    logging.info(f"{'[DRY RUN] ' if dry_run else ''}Limpeza concluída: {pastas_removidas} pastas removidas, {registros_revertidos} registros revertidos.")
    return (pastas_removidas, registros_revertidos)

def clean_successful_uploads(local_videos: Dict[str, Any], youtube_videos: Dict[str, Any], dry_run: bool = False) -> int:
    """
    Limpa pastas de envios bem-sucedidos, removendo arquivos desnecessários mas preservando .mp3.
    V26.2: Adicionado sistema de checkpoint para continuar de onde parou.
    Retorna número de pastas processadas.
    """
    logging.info(f"\n{'[DRY RUN] ' if dry_run else ''}Iniciando limpeza de envios bem-sucedidos...")
    
    local_titles = set(local_videos.keys())
    youtube_titles = {v['title'] for v in youtube_videos.values()}
    successful_titles = list(local_titles & youtube_titles)  # Converter para lista ordenada
    
    if not successful_titles:
        logging.info("Nenhum envio bem-sucedido encontrado para limpeza.")
        return 0
    
    conn = None
    if not dry_run:
        try:
            conn = sqlite3.connect(str(DB_PATH))
            create_report_generator_checkpoint_table(conn)
            
            # Carregar checkpoint
            checkpoint = load_report_generator_checkpoint(conn, 'clean_success')
            start_from_index = 0
            if checkpoint:
                start_from_index = checkpoint.get('last_processed_index', 0)
                logging.info(f"📌 Continuando limpeza de envios bem-sucedidos de onde parou: índice {start_from_index}")
            
            pastas_processadas = checkpoint.get('total_processed', 0) if checkpoint else 0
        except Exception as e:
            logging.warning(f"Erro ao conectar ao banco para checkpoint: {e}")
            conn = None
            start_from_index = 0
            pastas_processadas = 0
    else:
        start_from_index = 0
    pastas_processadas = 0
    
    for idx, title in enumerate(successful_titles[start_from_index:], start=start_from_index):
        path = Path(local_videos[title]["path"])
        
        if not path.exists() or not path.is_dir():
            continue
        
        # Lista arquivos na pasta
        files_to_remove = []
        has_mp3 = False
        
        for file_path in path.iterdir():
            if file_path.is_file():
                if file_path.suffix.lower() == '.mp3':
                    has_mp3 = True
                else:
                    files_to_remove.append(file_path)
        
        if files_to_remove:
            if not dry_run:
                try:
                    for file_path in files_to_remove:
                        file_path.unlink()
                        logging.debug(f"Arquivo removido: {file_path}")
                    
                    # Se não há mais arquivos (exceto .mp3), remover a pasta também
                    remaining_files = [f for f in path.iterdir() if f.is_file()]
                    if not remaining_files:
                        path.rmdir()
                        logging.info(f"Pasta removida (vazia): {path}")
                    else:
                        logging.info(f"Pasta limpa (preservados {len(remaining_files)} arquivos .mp3): {path}")
                    
                    pastas_processadas += 1
                except Exception as e:
                    logging.error(f"Erro ao limpar pasta {path}: {e}")
            else:
                logging.info(f"[DRY RUN] Limparia {len(files_to_remove)} arquivos de: {path} (preservando .mp3)")
                pastas_processadas += 1
        
        # Salvar checkpoint a cada 10 itens processados
        if not dry_run and conn and (idx + 1) % 10 == 0:
            save_report_generator_checkpoint(
                conn, 'clean_success',
                last_processed_key=title,
                last_processed_index=idx + 1,
                total_processed=pastas_processadas
            )
    
    if not dry_run and conn:
        # Limpar checkpoint ao concluir
        clear_report_generator_checkpoint(conn, 'clean_success')
        conn.close()
    
    logging.info(f"{'[DRY RUN] ' if dry_run else ''}Limpeza de envios bem-sucedidos concluída: {pastas_processadas} pastas processadas.")
    return pastas_processadas

def sync_database_from_youtube(conn: sqlite3.Connection, youtube_videos: Dict[str, Any], dry_run: bool = False) -> int:
    """
    Sincroniza o banco de dados com dados do YouTube.
    Atualiza video_id_youtube, dt_envio_youtube, hr_envio_youtube.
    V26.2: Adicionado sistema de checkpoint para continuar de onde parou.
    Retorna número de registros atualizados.
    """
    logging.info(f"\n{'[DRY RUN] ' if dry_run else ''}Iniciando sincronização do banco de dados com YouTube...")
    
    create_report_generator_checkpoint_table(conn)
    
    # Carregar checkpoint
    checkpoint = load_report_generator_checkpoint(conn, 'sync_db')
    start_from_index = 0
    if checkpoint:
        start_from_index = checkpoint.get('last_processed_index', 0)
        logging.info(f"📌 Continuando sincronização de onde parou: índice {start_from_index}")
    
    updated_count = checkpoint.get('total_processed', 0) if checkpoint else 0
    cursor = conn.cursor()
    
    # Converter dict para lista ordenada para permitir checkpoint por índice
    video_items = list(youtube_videos.items())
    
    for idx, (video_id, video_data) in enumerate(video_items[start_from_index:], start=start_from_index):
        title = video_data.get('title')
        if not title:
            continue
        
        parsed_info = parse_title(title)
        if not parsed_info:
            continue
        
        video_type = parsed_info["video_type"]
        type_config = VIDEO_TYPES[video_type]
        table_name = type_config["db_table"]
        psalm_col = type_config["db_key_column_psalm"]
        verse_col = type_config.get("db_key_column_verse")
        
        psalm_num = parsed_info["psalm_num"]
        verse_num = parsed_info.get("verse_num")
        lang = parsed_info["lang"]
        
        # Converter published_at para formato do banco
        try:
            published_at = video_data.get('published_at')
            if published_at:
                dt_obj = pd.to_datetime(published_at)
                dt_envio = dt_obj.strftime('%Y-%m-%d')
                hr_envio = dt_obj.strftime('%H:%M:%S')
            else:
                continue
        except Exception as e:
            logging.warning(f"Erro ao processar data para vídeo {title}: {e}")
            continue
        
        if not dry_run:
            try:
                # Verifica se já está atualizado
                if verse_col:
                    # Para tabelas com versículo, precisa verificar também o language_id
                    # Primeiro, tenta encontrar pelo salmo e versículo
                    check_query = f"SELECT video_id_youtube FROM {table_name} WHERE {psalm_col} = ? AND {verse_col} = ?"
                    check_params = (psalm_num, verse_num)
                    update_query = f"""UPDATE {table_name} SET 
                                     dt_envio_youtube = ?, 
                                     hr_envio_youtube = ?, 
                                     video_id_youtube = ? 
                                     WHERE {psalm_col} = ? AND {verse_col} = ?"""
                    update_params = (dt_envio, hr_envio, video_id, psalm_num, verse_num)
                else:  # Long Psalms
                    check_query = f"SELECT video_id_youtube FROM {table_name} WHERE {psalm_col} = ? AND language_code = ?"
                    check_params = (psalm_num, lang)
                    update_query = f"""UPDATE {table_name} SET 
                                     dt_envio_youtube = ?, 
                                     hr_envio_youtube = ?, 
                                     video_id_youtube = ? 
                                     WHERE {psalm_col} = ? AND language_code = ?"""
                    update_params = (dt_envio, hr_envio, video_id, psalm_num, lang)
                
                cursor.execute(check_query, check_params)
                result = cursor.fetchone()
                
                if result and result[0] == video_id:
                    continue  # Já está atualizado
                
                cursor.execute(update_query, update_params)
                if cursor.rowcount > 0:
                    updated_count += 1
                    logging.info(f"✅ Registro atualizado: {table_name}, Salmo {psalm_num}" + (f":{verse_num}" if verse_num else "") + f" ({lang})")
                else:
                    logging.warning(f"⚠️ Nenhum registro encontrado para atualizar: {table_name}, Salmo {psalm_num}" + (f":{verse_num}" if verse_num else "") + f" ({lang})")
                    
            except sqlite3.Error as e:
                logging.error(f"Erro SQL ao atualizar {table_name}: {e}")
        else:
            logging.debug(f"[DRY RUN] Atualizaria: {table_name}, Salmo {psalm_num}" + (f":{verse_num}" if verse_num else "") + f", VideoID: {video_id}")
            updated_count += 1
        
        # Salvar checkpoint a cada 10 vídeos processados
        if (idx + 1) % 10 == 0:
            save_report_generator_checkpoint(
                conn, 'sync_db',
                last_processed_key=video_id,
                last_processed_index=idx + 1,
                total_processed=updated_count
            )
    
    if not dry_run:
        conn.commit()
        # Limpar checkpoint ao concluir
        clear_report_generator_checkpoint(conn, 'sync_db')
    
    logging.info(f"{'[DRY RUN] ' if dry_run else ''}Sincronização concluída: {updated_count} registros atualizados.")
    return updated_count

def move_confirmed_videos_to_sended(local_videos: Dict[str, Any], youtube_videos: Dict[str, Any], dry_run: bool = False) -> int:
    """
    Move vídeos confirmados no YouTube da pasta de geração para a pasta 'Sended'.
    V26.2: Adicionado sistema de checkpoint para continuar de onde parou.
    Compatível com o script de geração de vídeos.
    """
    logging.info(f"\n{'[DRY RUN] ' if dry_run else ''}Iniciando movimentação de vídeos confirmados para 'Sended'...")
    
    conn = None
    if not dry_run:
        try:
            conn = sqlite3.connect(str(DB_PATH))
            create_report_generator_checkpoint_table(conn)
            
            # Carregar checkpoint
            checkpoint = load_report_generator_checkpoint(conn, 'move_videos')
            start_from_index = 0
            if checkpoint:
                start_from_index = checkpoint.get('last_processed_index', 0)
                logging.info(f"📌 Continuando movimentação de vídeos de onde parou: índice {start_from_index}")
            
            moved_count = checkpoint.get('total_processed', 0) if checkpoint else 0
        except Exception as e:
            logging.warning(f"Erro ao conectar ao banco para checkpoint: {e}")
            conn = None
            start_from_index = 0
    moved_count = 0
    else:
        start_from_index = 0
        moved_count = 0
    
    youtube_titles = {normalize_title(v['title']): v for v in youtube_videos.values()}
    
    # Converter para lista ordenada para permitir checkpoint por índice
    local_items = list(local_videos.items())
    
    for idx, (local_title, local_data) in enumerate(local_items[start_from_index:], start=start_from_index):
        # Só processa vídeos que estão na pasta de geração (não em "Sended")
        if local_data.get('status') != 'generated':
            continue
        
        normalized_local = normalize_title(local_title)
        
        # Verificar se existe no YouTube
        found_in_youtube = False
        if normalized_local in youtube_titles:
            found_in_youtube = True
        else:
            # Tentar encontrar por similaridade
            similar = find_similar_title(local_title, youtube_titles)
            if similar:
                found_in_youtube = True
        
        if not found_in_youtube:
            continue
        
        # Salvar checkpoint antes de processar (para caso de erro)
        if not dry_run and conn and idx % 5 == 0:
            save_report_generator_checkpoint(
                conn, 'move_videos',
                last_processed_key=local_title,
                last_processed_index=idx,
                total_processed=moved_count
            )
        
        # Encontrado no YouTube - mover para "Sended"
        source_path = Path(local_data['path'])
        video_type = local_data['type']
        lang = local_data['lang']
        
        # Obter caminho de destino "Sended"
        type_config = VIDEO_TYPES.get(video_type)
        if not type_config:
            continue
        
        lang_config = type_config["languages"].get(lang)
        if not lang_config:
            continue
        
        sended_path = lang_config["sended_path"]
        target_folder = sended_path / source_path.name
        
        if not dry_run:
            try:
                # Criar pasta "Sended" se não existir
                sended_path.mkdir(parents=True, exist_ok=True)
                
                # Mover a pasta inteira
                if source_path.exists():
                    if target_folder.exists():
                        logging.warning(f"Pasta de destino já existe: {target_folder}. Pulando...")
                        continue
                    
                    shutil.move(str(source_path), str(target_folder))
                    moved_count += 1
                    logging.info(f"✅ Vídeo movido para 'Sended': {source_path.name} ({lang})")
                else:
                    logging.warning(f"Pasta de origem não existe: {source_path}")
                    
            except Exception as e:
                logging.error(f"Erro ao mover vídeo {source_path} para {target_folder}: {e}")
        else:
            logging.info(f"[DRY RUN] Moveria: {source_path} -> {target_folder}")
            moved_count += 1
        
        # Salvar checkpoint após cada movimento bem-sucedido
        if not dry_run and conn:
            save_report_generator_checkpoint(
                conn, 'move_videos',
                last_processed_key=local_title,
                last_processed_index=idx + 1,
                total_processed=moved_count
            )
    
    if not dry_run and conn:
        # Limpar checkpoint ao concluir
        clear_report_generator_checkpoint(conn, 'move_videos')
        conn.close()
    
    logging.info(f"{'[DRY RUN] ' if dry_run else ''}Movimentação concluída: {moved_count} vídeos movidos para 'Sended'.")
    return moved_count

def export_to_csv(df: pd.DataFrame, output_path: str = "dados_blessed_quiz.csv"):
    """Exporta o DataFrame para CSV."""
    try:
        df.to_csv(output_path, index=False, encoding='utf-8-sig')
        logging.info(f"Dados exportados para CSV: {output_path}")
        return True
    except Exception as e:
        logging.error(f"Erro ao exportar para CSV: {e}")
        return False

def get_full_content_dataframe(conn: sqlite3.Connection, youtube_videos: Dict[str, Any]) -> pd.DataFrame:
    """
    Cria um DataFrame unificado com dados do DB e do YouTube.
    (v5.2) - Implementa queries de fallback para robustez total contra qualquer schema de DB.
    """
    logging.info("Criando DataFrame unificado com dados do DB, YouTube e calculando métricas de BI...")
    
    df_list = []

    # --- Query para Salmos (Shorts) ---
    # Esta query já é a versão segura, pois sabemos que a tabela Psalms é a mais problemática.
    try:
        df_psalms = pd.read_sql_query("SELECT 'Salmo (Short)' AS Tipo, psalm_number, verse_number, 'N/A' AS Lingua, NULL AS dt_geracao, NULL AS dt_envio_youtube, NULL AS video_id_youtube FROM Psalms", conn)
        df_list.append(df_psalms)
    except pd.io.sql.DatabaseError as e:
        logging.error(f"Falha crítica ao ler a tabela 'Psalms': {e}. A tabela pode não existir. Ignorando.")

    # --- Query para Quizzes (com fallback) ---
    try:
        # Tenta a query ideal primeiro
        df_quizzes = pd.read_sql_query("SELECT 'Quiz' AS Tipo, quiz_id AS psalm_number, NULL AS verse_number, language AS Lingua, dt_geracao, dt_envio_youtube, video_id_youtube FROM Quizzes", conn)
        logging.info("Query ideal para 'Quizzes' bem-sucedida.")
    except pd.io.sql.DatabaseError:
        logging.warning("Query ideal para 'Quizzes' falhou. Tentando query de segurança (fallback).")
        # Query de fallback 100% segura
        df_quizzes = pd.read_sql_query("SELECT 'Quiz' AS Tipo, quiz_id AS psalm_number, NULL AS verse_number, language AS Lingua, NULL AS dt_geracao, NULL AS dt_envio_youtube, NULL AS video_id_youtube FROM Quizzes", conn)
    df_list.append(df_quizzes)

    # --- Query para Salmos Longos (com fallback) ---
    try:
        # Tenta a query ideal primeiro
        df_psalms_long = pd.read_sql_query("SELECT 'Salmo (Longo)' AS Tipo, psalm_number, NULL AS verse_number, language_code AS Lingua, dt_geracao, dt_envio_youtube, video_id_youtube FROM Psalms_Long", conn)
        logging.info("Query ideal para 'Psalms_Long' bem-sucedida.")
        df_list.append(df_psalms_long)
    except pd.io.sql.DatabaseError as e:
        # A falha pode ser porque a tabela não existe ou porque as colunas não existem.
        if "no such table: Psalms_Long" in str(e):
            logging.warning("Tabela 'Psalms_Long' não encontrada. Ignorando-a.")
        else:
            logging.warning(f"Query ideal para 'Psalms_Long' falhou: {e}. Tentando query de segurança (fallback).")
            try:
                # Query de fallback 100% segura
                df_psalms_long = pd.read_sql_query("SELECT 'Salmo (Longo)' AS Tipo, psalm_number, NULL AS verse_number, language_code AS Lingua, NULL AS dt_geracao, NULL AS dt_envio_youtube, NULL AS video_id_youtube FROM Psalms_Long", conn)
                df_list.append(df_psalms_long)
            except pd.io.sql.DatabaseError as e_fallback:
                logging.error(f"Query de fallback para 'Psalms_Long' também falhou: {e_fallback}. Ignorando esta tabela.")

    if not df_list:
        logging.critical("Nenhuma tabela de dados pôde ser lida do banco de dados. Abortando.")
        return pd.DataFrame()

    full_df = pd.concat(df_list, ignore_index=True)
    full_df.rename(columns={"psalm_number": "ID_Conteudo", "verse_number": "Versiculo"}, inplace=True)
    full_df['Versiculo'] = pd.to_numeric(full_df['Versiculo'], errors='coerce').astype('Int64')

    # Inicializar colunas para métricas de BI
    full_df['idade_conteudo'] = np.nan
    full_df['views_por_dia'] = np.nan
    full_df['dia_semana'] = np.nan
    full_df['hora_publicacao'] = np.nan

    # Mapear dados de performance do YouTube para o DataFrame
    if not youtube_videos:
        logging.warning("Nenhum vídeo do YouTube encontrado. Criando DataFrame vazio para merge.")
        yt_df = pd.DataFrame(columns=['video_id_youtube', 'title', 'view_count', 'like_count', 'comment_count', 'published_at', 'title_normalized'])
    else:
        # IMPORTANTE: Expandir vídeos duplicados (que aparecem em múltiplas playlists)
        # Cada ocorrência deve ser uma linha separada no DataFrame
        expanded_videos = []
        for video_data in youtube_videos.values():
            occurrence_count = video_data.get('occurrence_count', 1)
            # Criar uma linha para cada ocorrência do vídeo
            for _ in range(occurrence_count):
                expanded_videos.append({
                    'video_id': video_data.get('video_id'),
                    'title': video_data.get('title'),
                    'view_count': video_data.get('view_count', 0),
                    'like_count': video_data.get('like_count', 0),
                    'comment_count': video_data.get('comment_count', 0),
                    'published_at': video_data.get('published_at'),
                })
        
        yt_df = pd.DataFrame(expanded_videos)
        
        # Verificar se as colunas necessárias existem
        required_cols = ['video_id', 'title', 'view_count', 'like_count', 'comment_count', 'published_at']
        missing_cols = [col for col in required_cols if col not in yt_df.columns]
        if missing_cols:
            logging.error(f"Colunas faltando no DataFrame do YouTube: {missing_cols}")
            logging.error(f"Colunas disponíveis: {list(yt_df.columns)}")
            # Criar colunas faltantes com valores padrão
            for col in missing_cols:
                if col == 'video_id':
                    yt_df['video_id'] = yt_df.index if 'video_id' not in yt_df.columns else yt_df.get('video_id', yt_df.index)
                else:
                    yt_df[col] = None if col == 'published_at' else 0
        
        yt_df = yt_df[required_cols].copy()
        yt_df.rename(columns={'video_id': 'video_id_youtube'}, inplace=True)
        
        # Criar coluna de título normalizado para merge por título
        yt_df['title_normalized'] = yt_df['title'].apply(normalize_title)
        
        logging.info(f"DataFrame do YouTube expandido: {len(expanded_videos)} linhas (incluindo {len(expanded_videos) - len(youtube_videos)} duplicatas)")

    # Merge dos dados
    logging.info(f"Antes do merge: {len(full_df)} registros no DB, {len(yt_df)} vídeos do YouTube")
    
    # Verificar se video_id_youtube existe no full_df
    if 'video_id_youtube' not in full_df.columns:
        full_df['video_id_youtube'] = None
    logging.info(f"Registros no DB com video_id_youtube preenchido: {full_df['video_id_youtube'].notna().sum()}")
    
    # Inicializar colunas do YouTube se não existirem
    if 'view_count' not in full_df.columns:
        full_df['view_count'] = np.nan
    if 'like_count' not in full_df.columns:
        full_df['like_count'] = np.nan
    if 'comment_count' not in full_df.columns:
        full_df['comment_count'] = np.nan
    if 'published_at' not in full_df.columns:
        full_df['published_at'] = None
    
    # Primeiro merge: por video_id_youtube (método preferencial)
    yt_df_id = yt_df[['video_id_youtube', 'view_count', 'like_count', 'comment_count', 'published_at']].copy()
    yt_df_id.columns = ['video_id_youtube', 'view_count_yt', 'like_count_yt', 'comment_count_yt', 'published_at_yt']
    
    full_df = pd.merge(full_df, yt_df_id, on='video_id_youtube', how='left')
    
    # Preencher colunas com dados do YouTube quando disponíveis
    mask_has_yt_data = full_df['published_at_yt'].notna()
    full_df.loc[mask_has_yt_data, 'view_count'] = full_df.loc[mask_has_yt_data, 'view_count_yt']
    full_df.loc[mask_has_yt_data, 'like_count'] = full_df.loc[mask_has_yt_data, 'like_count_yt']
    full_df.loc[mask_has_yt_data, 'comment_count'] = full_df.loc[mask_has_yt_data, 'comment_count_yt']
    full_df.loc[mask_has_yt_data, 'published_at'] = full_df.loc[mask_has_yt_data, 'published_at_yt']
    
    # Remover colunas temporárias
    full_df = full_df.drop(columns=['view_count_yt', 'like_count_yt', 'comment_count_yt', 'published_at_yt'], errors='ignore')
    
    # Diagnóstico do merge por ID
    merged_by_id = full_df['published_at'].notna().sum()
    logging.info(f"Após merge por video_id: {merged_by_id} registros correspondidos")
    
    # Segundo merge: por título para registros sem video_id (fallback)
    unmapped_df = full_df[full_df['published_at'].isna()].copy()
    if not unmapped_df.empty:
        logging.info(f"Tentando corresponder {len(unmapped_df)} registros não mapeados por título...")
        
        # Construir título esperado para cada registro do DB
        def build_expected_title(row):
            """Constrói o título esperado baseado nos dados do registro."""
            tipo = row.get('Tipo', '')
            id_conteudo = str(row.get('ID_Conteudo', ''))
            versiculo = row.get('Versiculo')
            lingua = row.get('Lingua', '')
            
            # Mapear tipo para video_type
            tipo_map = {
                'Quiz': 'Quizzes',
                'Salmo (Short)': 'Shorts_Salmos',
                'Salmo (Longo)': 'Long_Psalms'
            }
            video_type = tipo_map.get(tipo)
            if not video_type or video_type not in VIDEO_TYPES:
                return None
            
            type_config = VIDEO_TYPES[video_type]
            lang_config = type_config.get('languages', {}).get(lingua)
            if not lang_config:
                return None
            
            template = lang_config.get('title_template', '')
            if not template:
                return None
            
            # Tentar construir título (pode não ter srt_name_part, então usar placeholder)
            try:
                if versiculo is not None and pd.notna(versiculo):
                    title = template.format(
                        psalm_num=id_conteudo,
                        verse_num=str(int(versiculo)),
                        srt_name_part=''
                    )
                else:
                    title = template.format(psalm_num=id_conteudo)
                return normalize_title(title)
            except:
                return None
        
        unmapped_df['expected_title_normalized'] = unmapped_df.apply(build_expected_title, axis=1)
        unmapped_df = unmapped_df[unmapped_df['expected_title_normalized'].notna()]
        
        if not unmapped_df.empty:
            # Merge por título normalizado
            yt_df_title = yt_df[['title_normalized', 'view_count', 'like_count', 'comment_count', 'published_at', 'video_id_youtube']].copy()
            yt_df_title.columns = ['title_normalized', 'view_count_title', 'like_count_title', 'comment_count_title', 'published_at_title', 'video_id_youtube_title']
            
            unmapped_df = pd.merge(unmapped_df, yt_df_title,
                                  left_on='expected_title_normalized', right_on='title_normalized', how='left')
            
            # Atualizar full_df com os dados encontrados por título
            for idx in unmapped_df.index:
                if pd.notna(unmapped_df.loc[idx, 'published_at_title']):
                    # Atualizar dados do YouTube encontrados por título
                    full_df.loc[idx, 'view_count'] = unmapped_df.loc[idx, 'view_count_title']
                    full_df.loc[idx, 'like_count'] = unmapped_df.loc[idx, 'like_count_title']
                    full_df.loc[idx, 'comment_count'] = unmapped_df.loc[idx, 'comment_count_title']
                    full_df.loc[idx, 'published_at'] = unmapped_df.loc[idx, 'published_at_title']
                    # Atualizar video_id_youtube se estava vazio
                    if pd.isna(full_df.loc[idx, 'video_id_youtube']):
                        full_df.loc[idx, 'video_id_youtube'] = unmapped_df.loc[idx, 'video_id_youtube_title']
            
            merged_by_title = unmapped_df['published_at_title'].notna().sum()
            if merged_by_title > 0:
                logging.info(f"Correspondidos por título: {merged_by_title} registros adicionais")
    
    # Diagnóstico final do merge
    merged_count = full_df['published_at'].notna().sum()
    logging.info(f"Após merge completo: {merged_count} registros correspondidos com dados do YouTube (de {len(full_df)} total)")
    logging.info(f"  - Por video_id: {merged_by_id}")
    logging.info(f"  - Por título: {merged_count - merged_by_id}")

    # --- ENRIQUECIMENTO DE DADOS E CÁLCULO DE KPIS DE BI ---

    full_df['published_at'] = pd.to_datetime(full_df['published_at'], errors='coerce')
    full_df['Status'] = np.where(full_df['published_at'].notna(), 'Publicado', 'Pendente')
    
    status_counts = full_df['Status'].value_counts()
    logging.info(f"Status dos vídeos: {dict(status_counts)}")
    
    # Calcular taxa de engajamento com tratamento de divisão por zero
    # Corrigido: np.where retorna numpy array, precisa converter para Series antes de fillna
    full_df['taxa_engajamento'] = pd.Series(
        np.where(
            full_df['view_count'] > 0,
            ((full_df['like_count'] + full_df['comment_count']) / full_df['view_count']),
            0
        ),
        index=full_df.index
    ).fillna(0)

    videos_publicados_df = full_df[full_df['Status'] == 'Publicado'].copy()

    if not videos_publicados_df.empty:
        # Corrigido: usa timezone UTC se disponível, senão usa timezone local
        now = datetime.now(timezone.utc)
        videos_publicados_df['idade_conteudo'] = (now - videos_publicados_df['published_at']).dt.days
        # Calcular views por dia com tratamento de divisão por zero
        # Corrigido: np.where retorna numpy array, precisa converter para Series antes de fillna
        videos_publicados_df['views_por_dia'] = pd.Series(
            np.where(
                videos_publicados_df['idade_conteudo'] >= 0,
                videos_publicados_df['view_count'] / (videos_publicados_df['idade_conteudo'] + 1),
                0
            ),
            index=videos_publicados_df.index,
            dtype='float64'
        ).fillna(0)

        dias_semana_map = {0: 'Segunda', 1: 'Terça', 2: 'Quarta', 3: 'Quinta', 4: 'Sexta', 5: 'Sábado', 6: 'Domingo'}
        videos_publicados_df['dia_semana'] = videos_publicados_df['published_at'].dt.dayofweek.map(dias_semana_map)
        videos_publicados_df['hora_publicacao'] = videos_publicados_df['published_at'].dt.hour
        
        # Converter dia_semana para tipo object explicitamente para evitar FutureWarning
        videos_publicados_df['dia_semana'] = videos_publicados_df['dia_semana'].astype('object')

        # Atualizar full_df com os dados calculados
        full_df = full_df.set_index('video_id_youtube')
        videos_publicados_df_indexed = videos_publicados_df.set_index('video_id_youtube')[['idade_conteudo', 'views_por_dia', 'dia_semana', 'hora_publicacao']]
        # Atualizar apenas colunas que são compatíveis
        for col in videos_publicados_df_indexed.columns:
            if col in full_df.columns:
                # Converter para object se necessário para evitar FutureWarning
                if videos_publicados_df_indexed[col].dtype == 'object' and full_df[col].dtype != 'object':
                    full_df[col] = full_df[col].astype('object')
                full_df.loc[videos_publicados_df_indexed.index, col] = videos_publicados_df_indexed[col]
        full_df = full_df.reset_index()

    logging.info("Cálculo de métricas de BI (temporais e de engajamento) concluído.")
    return full_df


# --- MÓDULO 2.5: Validação e Testes de Dados --- #

def continuous_validation(df: pd.DataFrame, youtube_videos: Dict[str, Any], local_videos: Dict[str, Any]) -> Dict[str, Any]:
    """
    Validação contínua do sistema (v7.2).
    Executa verificações automáticas e retorna relatório de saúde do sistema.
    """
    validation_report = {
        'timestamp': datetime.now().isoformat(),
        'status': 'healthy',
        'issues': [],
        'warnings': [],
        'info': [],
        'metrics': {}
    }
    
    # 1. Verificar taxa de correspondência
    local_titles = set(local_videos.keys()) if local_videos else set()
    youtube_titles = set(v['title'] for v in youtube_videos.values()) if youtube_videos else set()
    matched = len(local_titles & youtube_titles)
    match_rate = (matched / len(local_titles) * 100) if local_titles else 0
    
    validation_report['metrics']['match_rate'] = match_rate
    validation_report['metrics']['total_local'] = len(local_titles)
    validation_report['metrics']['total_youtube'] = len(youtube_titles)
    validation_report['metrics']['matched'] = matched
    
    if match_rate < 50:
        validation_report['status'] = 'critical'
        validation_report['issues'].append(f"Taxa de correspondência crítica: {match_rate:.1f}%")
    elif match_rate < 80:
        validation_report['status'] = 'warning'
        validation_report['warnings'].append(f"Taxa de correspondência abaixo do ideal: {match_rate:.1f}%")
    else:
        validation_report['info'].append(f"✅ Taxa de correspondência excelente: {match_rate:.1f}%")
    
    # 2. Verificar integridade do banco de dados
    if not df.empty:
        missing_video_ids = df['video_id_youtube'].isna().sum() if 'video_id_youtube' in df.columns else 0
        total_records = len(df)
        missing_rate = (missing_video_ids / total_records * 100) if total_records > 0 else 0
        
        validation_report['metrics']['missing_video_ids'] = missing_video_ids
        validation_report['metrics']['missing_rate'] = missing_rate
        
        if missing_rate > 50:
            validation_report['status'] = 'critical'
            validation_report['issues'].append(f"Mais de 50% dos registros sem video_id_youtube: {missing_rate:.1f}%")
        elif missing_rate > 20:
            validation_report['warnings'].append(f"Alto percentual de registros sem video_id_youtube: {missing_rate:.1f}%")
    
    # 3. Verificar dados do YouTube
    if not youtube_videos:
        validation_report['status'] = 'critical'
        validation_report['issues'].append("Nenhum vídeo encontrado no YouTube")
    else:
        validation_report['info'].append(f"✅ {len(youtube_videos)} vídeos encontrados no YouTube")
    
    return validation_report

def get_complete_validation_stats(youtube: build, youtube_videos: Dict[str, Any]) -> Dict[str, Any]:
    """
    V25: Coleta estatísticas básicas de validação completa dos vídeos do YouTube.
    Verifica vídeos sem legendas, com problemas de privacidade, etc.
    """
    validation_stats = {
        'total_videos': len(youtube_videos),
        'videos_without_captions': 0,
        'videos_private': 0,
        'videos_unlisted': 0,
        'videos_with_issues': [],
        'last_validation_date': None,
        'quota_warning': False
    }
    
    if not youtube_videos or not youtube:
        return validation_stats
    
    # Verificar legendas para uma amostra de vídeos (para não exceder quota)
    sample_size = min(50, len(youtube_videos))  # Limitar a 50 vídeos para não exceder quota
    video_ids_sample = list(youtube_videos.keys())[:sample_size]
    
    try:
        for video_id in video_ids_sample:
            video_info = youtube_videos.get(video_id, {})
            
            # Verificar privacidade
            if video_info.get('privacyStatus') == 'private':
                validation_stats['videos_private'] += 1
            elif video_info.get('privacyStatus') == 'unlisted':
                validation_stats['videos_unlisted'] += 1
            
            # Tentar verificar legendas (pode falhar por quota)
            try:
                captions = youtube.captions().list(part='snippet', videoId=video_id).execute()
                if not captions.get('items'):
                    validation_stats['videos_without_captions'] += 1
                    validation_stats['videos_with_issues'].append({
                        'video_id': video_id,
                        'title': video_info.get('title', 'Unknown'),
                        'issue': 'Sem legendas'
                    })
            except HttpError as e:
                if _is_quota_exceeded_error(e):
                    validation_stats['quota_warning'] = True
                    break  # Parar se quota excedida
                # Ignorar outros erros (vídeo pode não ter legendas ainda)
                pass
            except Exception:
                pass  # Ignorar erros de captions
            
            # Pequeno delay para evitar quota
            time.sleep(0.1)
        
        if sample_size < len(youtube_videos):
            validation_stats['quota_warning'] = True
            validation_stats['info'] = f"Validação parcial: apenas {sample_size} de {len(youtube_videos)} vídeos verificados (quota limitada)"
        
    except Exception as e:
        logging.warning(f"Erro ao coletar estatísticas de validação: {e}")
        validation_stats['error'] = str(e)
    
    return validation_stats

def get_complete_validation_stats(youtube: build, youtube_videos: Dict[str, Any]) -> Dict[str, Any]:
    """
    V25: Coleta estatísticas básicas de validação completa dos vídeos do YouTube.
    Verifica vídeos sem legendas, com problemas de privacidade, etc.
    """
    validation_stats = {
        'total_videos': len(youtube_videos),
        'videos_without_captions': 0,
        'videos_private': 0,
        'videos_unlisted': 0,
        'videos_with_issues': [],
        'last_validation_date': None,
        'quota_warning': False
    }
    
    if not youtube_videos or not youtube:
        return validation_stats
    
    # Verificar legendas para uma amostra de vídeos (para não exceder quota)
    sample_size = min(50, len(youtube_videos))  # Limitar a 50 vídeos para não exceder quota
    video_ids_sample = list(youtube_videos.keys())[:sample_size]
    
    try:
        for video_id in video_ids_sample:
            video_info = youtube_videos.get(video_id, {})
            
            # Verificar privacidade
            if video_info.get('privacyStatus') == 'private':
                validation_stats['videos_private'] += 1
            elif video_info.get('privacyStatus') == 'unlisted':
                validation_stats['videos_unlisted'] += 1
            
            # Tentar verificar legendas (pode falhar por quota)
            try:
                captions = youtube.captions().list(part='snippet', videoId=video_id).execute()
                if not captions.get('items'):
                    validation_stats['videos_without_captions'] += 1
                    validation_stats['videos_with_issues'].append({
                        'video_id': video_id,
                        'title': video_info.get('title', 'Unknown'),
                        'issue': 'Sem legendas'
                    })
            except HttpError as e:
                if _is_quota_exceeded_error(e):
                    validation_stats['quota_warning'] = True
                    break  # Parar se quota excedida
                # Ignorar outros erros (vídeo pode não ter legendas ainda)
                pass
            except Exception:
                pass  # Ignorar erros de captions
            
            # Pequeno delay para evitar quota
            time.sleep(0.1)
        
        if sample_size < len(youtube_videos):
            validation_stats['quota_warning'] = True
            validation_stats['info'] = f"Validação parcial: apenas {sample_size} de {len(youtube_videos)} vídeos verificados (quota limitada)"
        
    except Exception as e:
        logging.warning(f"Erro ao coletar estatísticas de validação: {e}")
        validation_stats['error'] = str(e)
    
    return validation_stats

def validate_data_quality(df: pd.DataFrame, youtube_videos: Dict[str, Any], local_videos: Dict[str, Any]) -> Dict[str, Any]:
    """
    Valida a qualidade dos dados coletados e retorna um relatório de validação.
    """
    validation_report = {
        'errors': [],
        'warnings': [],
        'info': [],
        'data_quality_score': 100.0
    }
    
    # 1. Validar DataFrame
    if df.empty:
        validation_report['errors'].append("DataFrame está vazio - nenhum dado para analisar")
        validation_report['data_quality_score'] = 0.0
        return validation_report
    
    # 2. Validar colunas essenciais
    required_columns = ['Tipo', 'Status', 'view_count', 'like_count']
    missing_columns = [col for col in required_columns if col not in df.columns]
    if missing_columns:
        validation_report['errors'].append(f"Colunas essenciais faltando: {missing_columns}")
        validation_report['data_quality_score'] -= 20.0
    
    # 3. Validar dados do YouTube
    if not youtube_videos:
        validation_report['warnings'].append("Nenhum vídeo encontrado no YouTube via API")
        validation_report['data_quality_score'] -= 15.0
    else:
        validation_report['info'].append(f"✅ {len(youtube_videos)} vídeos recuperados do YouTube")
    
    # 4. Validar dados locais
    if not local_videos:
        validation_report['warnings'].append("Nenhum vídeo local encontrado")
        validation_report['data_quality_score'] -= 10.0
    else:
        validation_report['info'].append(f"✅ {len(local_videos)} vídeos locais identificados")
    
    # 5. Validar consistência de dados numéricos
    if 'view_count' in df.columns:
        negative_views = (df['view_count'] < 0).sum()
        if negative_views > 0:
            validation_report['errors'].append(f"{negative_views} registros com visualizações negativas")
            validation_report['data_quality_score'] -= 5.0
        
        null_views = df['view_count'].isna().sum()
        if null_views > len(df) * 0.5:
            validation_report['warnings'].append(f"{null_views} registros ({null_views/len(df)*100:.1f}%) sem dados de visualizações")
            validation_report['data_quality_score'] -= 10.0
    
    # 6. Validar taxa de correspondência
    df_published = df[df['Status'] == 'Publicado']
    if len(df) > 0:
        match_rate = len(df_published) / len(df) * 100
        if match_rate < 5:
            validation_report['warnings'].append(f"Taxa de correspondência muito baixa: {match_rate:.1f}%")
            validation_report['data_quality_score'] -= 15.0
        else:
            validation_report['info'].append(f"✅ Taxa de correspondência: {match_rate:.1f}%")
    
    validation_report['data_quality_score'] = max(0.0, validation_report['data_quality_score'])
    
    return validation_report

def calculate_advanced_metrics(df: pd.DataFrame) -> pd.DataFrame:
    """
    Calcula métricas avançadas de performance e negócio.
    """
    df = df.copy()
    
    # CTR Estimado (Click-Through Rate) - baseado em views vs. impressões estimadas
    # Assumindo que vídeos com mais views têm melhor CTR
    if 'view_count' in df.columns and 'idade_conteudo' in df.columns:
        # CTR estimado baseado em views por dia (proxy para performance)
        df['ctr_estimado'] = df['views_por_dia'] / (df['views_por_dia'].max() + 1) * 100
        df['ctr_estimado'] = df['ctr_estimado'].fillna(0)
    
    # Taxa de Retenção Estimada (baseada em engagement)
    if 'taxa_engajamento' in df.columns:
        # Assumindo que alta taxa de engajamento indica boa retenção
        df['retencao_estimada'] = df['taxa_engajamento'] * 100
        df['retencao_estimada'] = df['retencao_estimada'].fillna(0)
    
    # Score de Performance (combinando múltiplas métricas)
    if all(col in df.columns for col in ['view_count', 'taxa_engajamento', 'views_por_dia']):
        # Normalizar métricas
        df['score_views_norm'] = (df['view_count'] / (df['view_count'].max() + 1)) * 100
        df['score_engagement_norm'] = (df['taxa_engajamento'] / (df['taxa_engajamento'].max() + 1)) * 100
        df['score_velocity_norm'] = (df['views_por_dia'] / (df['views_por_dia'].max() + 1)) * 100
        
        # Score combinado (pesos: 40% views, 30% engagement, 30% velocity)
        df['score_performance'] = (
            df['score_views_norm'] * 0.4 +
            df['score_engagement_norm'] * 0.3 +
            df['score_velocity_norm'] * 0.3
        )
        df['score_performance'] = df['score_performance'].fillna(0)
    
    # Categoria de Performance
    if 'score_performance' in df.columns:
        df['categoria_performance'] = pd.cut(
            df['score_performance'],
            bins=[0, 25, 50, 75, 100],
            labels=['Baixa', 'Média', 'Alta', 'Excelente']
        )
    
    # Tendência de Crescimento (baseado em idade vs. views)
    if all(col in df.columns for col in ['idade_conteudo', 'view_count']):
        # Vídeos mais novos com muitas views = tendência positiva
        df['tendencia_crescimento'] = np.where(
            (df['idade_conteudo'] <= 30) & (df['view_count'] > df['view_count'].median()),
            'Crescendo',
            np.where(
                df['views_por_dia'] > df['views_por_dia'].median(),
                'Estável',
                'Declinando'
            )
        )
    
    return df

def calculate_growth_metrics(df: pd.DataFrame) -> Dict[str, Any]:
    """
    Calcula métricas de crescimento do canal.
    """
    df_published = df[df['Status'] == 'Publicado'].copy()
    
    if df_published.empty:
        return {}
    
    growth_metrics = {}
    
    # Ordenar por data de publicação
    if 'published_at' in df_published.columns:
        df_published = df_published.sort_values('published_at')
        
        # Crescimento de visualizações ao longo do tempo
        if len(df_published) >= 2:
            # Dividir em períodos (primeira metade vs. segunda metade)
            mid_point = len(df_published) // 2
            first_half = df_published.iloc[:mid_point]
            second_half = df_published.iloc[mid_point:]
            
            avg_views_first = first_half['view_count'].mean()
            avg_views_second = second_half['view_count'].mean()
            
            if avg_views_first > 0:
                growth_rate = ((avg_views_second - avg_views_first) / avg_views_first) * 100
                growth_metrics['crescimento_views'] = growth_rate
                growth_metrics['tendencia_views'] = 'Crescendo' if growth_rate > 0 else 'Declinando'
            
            # Crescimento de engajamento
            avg_engagement_first = first_half['taxa_engajamento'].mean()
            avg_engagement_second = second_half['taxa_engajamento'].mean()
            
            if avg_engagement_first > 0:
                engagement_growth = ((avg_engagement_second - avg_engagement_first) / avg_engagement_first) * 100
                growth_metrics['crescimento_engajamento'] = engagement_growth
                growth_metrics['tendencia_engajamento'] = 'Crescendo' if engagement_growth > 0 else 'Declinando'
    
    # Frequência de publicação
    if 'published_at' in df_published.columns:
        df_published['published_date'] = df_published['published_at'].dt.date
        unique_dates = df_published['published_date'].nunique()
        total_days = (df_published['published_at'].max() - df_published['published_at'].min()).days + 1
        
        if total_days > 0:
            frequency = unique_dates / total_days
            growth_metrics['frequencia_publicacao'] = frequency
            growth_metrics['videos_por_semana'] = (unique_dates / total_days) * 7 if total_days > 0 else 0
    
    return growth_metrics

# --- MÓDULO 3: Geração de Gráficos --- #

def generate_charts(df: pd.DataFrame):
    """
    Gera e salva todos os gráficos para o relatório com qualidade profissional.
    """
    if df.empty:
        logging.warning("DataFrame vazio, pulando geração de gráficos.")
        return
    
    # Configurar estilo profissional
    plt.style.use(PLOT_STYLE)
    sns.set_palette("husl")
    
    # 1. Status do Conteúdo (Publicado vs. Pendente) - Melhorado
    plt.figure(figsize=PLOT_FIGSIZE_MEDIUM, dpi=PLOT_DPI)
    status_counts = df['Status'].value_counts()
    colors_pie = [PLOT_COLORS_PROFESSIONAL['success'], PLOT_COLORS_PROFESSIONAL['warning']]
    wedges, texts, autotexts = plt.pie(
        status_counts, 
        labels=status_counts.index, 
        autopct='%1.1f%%', 
        startangle=140, 
        colors=colors_pie,
        textprops={'fontsize': 12, 'weight': 'bold'}
    )
    plt.title('Distribuição do Status do Conteúdo', fontsize=18, fontweight='bold', pad=20)
    plt.tight_layout()
    plt.savefig(GRAPH_DIR / "status_dist.png", dpi=PLOT_DPI, bbox_inches='tight', facecolor='white')
    plt.close()

    # 2. Média de Visualizações por Tipo de Conteúdo - Melhorado
    plt.figure(figsize=PLOT_FIGSIZE_LARGE, dpi=PLOT_DPI)
    avg_views = df.groupby('Tipo')['view_count'].mean().sort_values(ascending=False)
    bars = sns.barplot(
        x=avg_views.index, 
        y=avg_views.values, 
        hue=avg_views.index, 
        palette='viridis', 
        legend=False,
        edgecolor='black',
        linewidth=1.5
    )
    plt.title('Média de Visualizações por Tipo de Conteúdo', fontsize=18, fontweight='bold', pad=20)
    plt.xlabel('Tipo de Conteúdo', fontsize=14, fontweight='bold')
    plt.ylabel('Média de Visualizações', fontsize=14, fontweight='bold')
    plt.xticks(rotation=15, ha='right')
    plt.grid(axis='y', alpha=0.3, linestyle='--')
    
    # Adicionar valores nas barras
    for i, (idx, val) in enumerate(avg_views.items()):
        plt.text(i, val, f'{val:,.0f}', ha='center', va='bottom', fontweight='bold', fontsize=10)
    
    plt.tight_layout()
    plt.savefig(GRAPH_DIR / "avg_views_by_type.png", dpi=PLOT_DPI, bbox_inches='tight', facecolor='white')
    plt.close()

    # 3. Taxa de Engajamento por Tipo de Conteúdo - Melhorado
    plt.figure(figsize=PLOT_FIGSIZE_LARGE, dpi=PLOT_DPI)
    avg_engagement = df.groupby('Tipo')['taxa_engajamento'].mean().sort_values(ascending=False)
    bars = sns.barplot(
        x=avg_engagement.index, 
        y=avg_engagement.values, 
        hue=avg_engagement.index, 
        palette='plasma', 
        legend=False,
        edgecolor='black',
        linewidth=1.5
    )
    plt.title('Taxa de Engajamento Média por Tipo de Conteúdo', fontsize=18, fontweight='bold', pad=20)
    plt.xlabel('Tipo de Conteúdo', fontsize=14, fontweight='bold')
    plt.ylabel('Taxa de Engajamento Média (%)', fontsize=14, fontweight='bold')
    plt.gca().yaxis.set_major_formatter(plt.FuncFormatter(lambda y, _: '{:.2%}'.format(y)))
    plt.xticks(rotation=15, ha='right')
    plt.grid(axis='y', alpha=0.3, linestyle='--')
    
    # Adicionar valores nas barras
    for i, (idx, val) in enumerate(avg_engagement.items()):
        plt.text(i, val, f'{val:.2%}', ha='center', va='bottom', fontweight='bold', fontsize=10)
    
    plt.tight_layout()
    plt.savefig(GRAPH_DIR / "avg_engagement_by_type.png", dpi=PLOT_DPI, bbox_inches='tight', facecolor='white')
    plt.close()
    
    # 4. NOVO: Performance por Idioma
    if 'Lingua' in df.columns:
        plt.figure(figsize=PLOT_FIGSIZE_LARGE, dpi=PLOT_DPI)
        df_published = df[df['Status'] == 'Publicado']
        if not df_published.empty:
            lang_performance = df_published.groupby('Lingua').agg({
                'view_count': 'mean',
                'taxa_engajamento': 'mean'
            }).sort_values('view_count', ascending=False)
            
            x = np.arange(len(lang_performance))
            width = 0.35
            
            fig, ax1 = plt.subplots(figsize=PLOT_FIGSIZE_LARGE, dpi=PLOT_DPI)
            ax2 = ax1.twinx()
            
            bars1 = ax1.bar(x - width/2, lang_performance['view_count'], width, 
                          label='Média de Views', color=PLOT_COLORS_PROFESSIONAL['primary'], 
                          edgecolor='black', linewidth=1.5)
            bars2 = ax2.bar(x + width/2, lang_performance['taxa_engajamento'] * 100, width,
                          label='Taxa de Engajamento (%)', color=PLOT_COLORS_PROFESSIONAL['secondary'],
                          edgecolor='black', linewidth=1.5)
            
            ax1.set_xlabel('Idioma', fontsize=14, fontweight='bold')
            ax1.set_ylabel('Média de Visualizações', fontsize=14, fontweight='bold', color=PLOT_COLORS_PROFESSIONAL['primary'])
            ax2.set_ylabel('Taxa de Engajamento (%)', fontsize=14, fontweight='bold', color=PLOT_COLORS_PROFESSIONAL['secondary'])
            ax1.set_xticks(x)
            ax1.set_xticklabels(lang_performance.index, rotation=15, ha='right')
            ax1.tick_params(axis='y', labelcolor=PLOT_COLORS_PROFESSIONAL['primary'])
            ax2.tick_params(axis='y', labelcolor=PLOT_COLORS_PROFESSIONAL['secondary'])
            
            plt.title('Performance por Idioma', fontsize=18, fontweight='bold', pad=20)
            ax1.legend(loc='upper left')
            ax2.legend(loc='upper right')
            plt.grid(axis='y', alpha=0.3, linestyle='--')
            plt.tight_layout()
            plt.savefig(GRAPH_DIR / "performance_by_language.png", dpi=PLOT_DPI, bbox_inches='tight', facecolor='white')
            plt.close()
    
    # 5. NOVO: Top 10 Vídeos Mais Performáticos
    df_published = df[df['Status'] == 'Publicado']
    if not df_published.empty and 'view_count' in df_published.columns:
        plt.figure(figsize=PLOT_FIGSIZE_LARGE, dpi=PLOT_DPI)
        top_videos = df_published.nlargest(10, 'view_count')[['Tipo', 'view_count', 'taxa_engajamento']]
        top_videos['label'] = top_videos.index.astype(str)
        
        bars = plt.barh(range(len(top_videos)), top_videos['view_count'], 
                       color=PLOT_COLORS_PROFESSIONAL['success'], edgecolor='black', linewidth=1.5)
        plt.yticks(range(len(top_videos)), [f"Vídeo {i+1}" for i in range(len(top_videos))])
        plt.xlabel('Total de Visualizações', fontsize=14, fontweight='bold')
        plt.title('Top 10 Vídeos Mais Performáticos', fontsize=18, fontweight='bold', pad=20)
        plt.grid(axis='x', alpha=0.3, linestyle='--')
        
        # Adicionar valores
        for i, (idx, row) in enumerate(top_videos.iterrows()):
            plt.text(row['view_count'], i, f"{row['view_count']:,.0f}", 
                    va='center', ha='left', fontweight='bold', fontsize=10)
        
        plt.tight_layout()
        plt.savefig(GRAPH_DIR / "top_10_videos.png", dpi=PLOT_DPI, bbox_inches='tight', facecolor='white')
        plt.close()
    
    # 6. NOVO: Gráfico de Tendência de Crescimento
    df_published = df[df['Status'] == 'Publicado']
    if not df_published.empty and 'published_at' in df_published.columns:
        plt.figure(figsize=PLOT_FIGSIZE_LARGE, dpi=PLOT_DPI)
        df_published = df_published.sort_values('published_at')
        df_published['cumulative_views'] = df_published['view_count'].cumsum()
        df_published['cumulative_videos'] = range(1, len(df_published) + 1)
        
        fig, ax1 = plt.subplots(figsize=PLOT_FIGSIZE_LARGE, dpi=PLOT_DPI)
        ax2 = ax1.twinx()
        
        ax1.plot(df_published['published_at'], df_published['cumulative_views'], 
                color=PLOT_COLORS_PROFESSIONAL['primary'], linewidth=2.5, label='Visualizações Acumuladas')
        ax2.plot(df_published['published_at'], df_published['cumulative_videos'], 
                color=PLOT_COLORS_PROFESSIONAL['secondary'], linewidth=2.5, linestyle='--', label='Vídeos Acumulados')
        
        ax1.set_xlabel('Data de Publicação', fontsize=14, fontweight='bold')
        ax1.set_ylabel('Visualizações Acumuladas', fontsize=14, fontweight='bold', color=PLOT_COLORS_PROFESSIONAL['primary'])
        ax2.set_ylabel('Vídeos Acumulados', fontsize=14, fontweight='bold', color=PLOT_COLORS_PROFESSIONAL['secondary'])
        ax1.tick_params(axis='y', labelcolor=PLOT_COLORS_PROFESSIONAL['primary'])
        ax2.tick_params(axis='y', labelcolor=PLOT_COLORS_PROFESSIONAL['secondary'])
        
        plt.title('Tendência de Crescimento do Canal', fontsize=18, fontweight='bold', pad=20)
        ax1.legend(loc='upper left')
        ax2.legend(loc='upper right')
        ax1.grid(alpha=0.3, linestyle='--')
        plt.xticks(rotation=45, ha='right')
        plt.tight_layout()
        plt.savefig(GRAPH_DIR / "growth_trend.png", dpi=PLOT_DPI, bbox_inches='tight', facecolor='white')
        plt.close()
    
    # 7. NOVO: Distribuição de Engajamento
    df_published = df[df['Status'] == 'Publicado']
    if not df_published.empty and 'taxa_engajamento' in df_published.columns:
        plt.figure(figsize=PLOT_FIGSIZE_LARGE, dpi=PLOT_DPI)
        engagement_data = df_published['taxa_engajamento'].dropna() * 100  # Converter para porcentagem
        
        plt.hist(engagement_data, bins=20, color=PLOT_COLORS_PROFESSIONAL['success'], 
                edgecolor='black', linewidth=1.5, alpha=0.7)
        plt.axvline(engagement_data.mean(), color=PLOT_COLORS_PROFESSIONAL['danger'], 
                   linestyle='--', linewidth=2, label=f'Média: {engagement_data.mean():.2f}%')
        plt.axvline(engagement_data.median(), color=PLOT_COLORS_PROFESSIONAL['warning'], 
                   linestyle='--', linewidth=2, label=f'Mediana: {engagement_data.median():.2f}%')
        
        plt.xlabel('Taxa de Engajamento (%)', fontsize=14, fontweight='bold')
        plt.ylabel('Frequência', fontsize=14, fontweight='bold')
        plt.title('Distribuição de Taxa de Engajamento', fontsize=18, fontweight='bold', pad=20)
        plt.legend(fontsize=11)
        plt.grid(axis='y', alpha=0.3, linestyle='--')
        plt.tight_layout()
        plt.savefig(GRAPH_DIR / "engagement_distribution.png", dpi=PLOT_DPI, bbox_inches='tight', facecolor='white')
        plt.close()
    
    logging.info("Gráficos principais gerados e salvos com sucesso.")


def generate_temporal_charts(df: pd.DataFrame):
    """
    Gera e salva os gráficos para a análise temporal com qualidade profissional.
    """
    df_published = df[df['Status'] == 'Publicado'].copy()
    if df_published.empty:
        logging.warning("Nenhum vídeo publicado encontrado, pulando geração de gráficos temporais.")
        return

    plt.style.use(PLOT_STYLE)
    
    # 1. Performance por Dia da Semana - Melhorado
    plt.figure(figsize=PLOT_FIGSIZE_LARGE, dpi=PLOT_DPI)
    dias_ordem = ['Segunda', 'Terça', 'Quarta', 'Quinta', 'Sexta', 'Sábado', 'Domingo']
    if 'dia_semana' in df_published.columns:
        avg_views_weekday = df_published.groupby('dia_semana')['view_count'].mean().reindex(dias_ordem, fill_value=0)
        bars = sns.barplot(
            x=avg_views_weekday.index, 
            y=avg_views_weekday.values, 
            hue=avg_views_weekday.index,
            palette='crest', 
            legend=False,
            edgecolor='black',
            linewidth=1.5
        )
        plt.title('Média de Visualizações por Dia da Semana da Publicação', fontsize=18, fontweight='bold', pad=20)
        plt.xlabel('Dia da Semana', fontsize=14, fontweight='bold')
        plt.ylabel('Média de Visualizações', fontsize=14, fontweight='bold')
        plt.xticks(rotation=15, ha='right')
        plt.grid(axis='y', alpha=0.3, linestyle='--')
        
        # Adicionar valores
        for i, (day, val) in enumerate(avg_views_weekday.items()):
            if val > 0:
                plt.text(i, val, f'{val:,.0f}', ha='center', va='bottom', fontweight='bold', fontsize=10)
        
        plt.tight_layout()
        plt.savefig(GRAPH_DIR / "perf_by_weekday.png", dpi=PLOT_DPI, bbox_inches='tight', facecolor='white')
        plt.close()

    # 2. Performance por Hora do Dia - Melhorado
    plt.figure(figsize=PLOT_FIGSIZE_LARGE, dpi=PLOT_DPI)
    if 'hora_publicacao' in df_published.columns:
        avg_views_hour = df_published.groupby('hora_publicacao')['view_count'].mean().sort_index()
        bars = sns.barplot(
            x=avg_views_hour.index.astype(str), 
            y=avg_views_hour.values, 
            hue=avg_views_hour.index.astype(str),
            palette='flare', 
            legend=False,
            edgecolor='black',
            linewidth=1.5
        )
        plt.title('Média de Visualizações por Hora da Publicação', fontsize=18, fontweight='bold', pad=20)
        plt.xlabel('Hora do Dia', fontsize=14, fontweight='bold')
        plt.ylabel('Média de Visualizações', fontsize=14, fontweight='bold')
        plt.xticks(rotation=45, ha='right')
        plt.grid(axis='y', alpha=0.3, linestyle='--')
        
        # Adicionar valores nas barras principais
        for i, (hour, val) in enumerate(avg_views_hour.items()):
            if val > 0 and i % 2 == 0:  # Mostrar apenas algumas para não poluir
                plt.text(i, val, f'{val:,.0f}', ha='center', va='bottom', fontweight='bold', fontsize=9, rotation=90)
        
        plt.tight_layout()
        plt.savefig(GRAPH_DIR / "perf_by_hour.png", dpi=PLOT_DPI, bbox_inches='tight', facecolor='white')
        plt.close()

    # 3. Idade do Vídeo vs. Visualizações (Conteúdo Evergreen) - Melhorado
    plt.figure(figsize=PLOT_FIGSIZE_LARGE, dpi=PLOT_DPI)
    if all(col in df_published.columns for col in ['idade_conteudo', 'view_count', 'Tipo']):
        sns.scatterplot(
            data=df_published, 
            x='idade_conteudo', 
            y='view_count', 
            alpha=0.7, 
            hue='Tipo', 
            palette='muted',
            s=100,
            edgecolors='black',
            linewidth=0.5
        )
        plt.title('Idade do Vídeo vs. Total de Visualizações (Análise Evergreen)', fontsize=18, fontweight='bold', pad=20)
        plt.xlabel('Idade do Vídeo (dias)', fontsize=14, fontweight='bold')
        plt.ylabel('Total de Visualizações', fontsize=14, fontweight='bold')
        plt.xscale('log')
        plt.yscale('log')
        plt.legend(title='Tipo de Conteúdo', title_fontsize=12, fontsize=10)
        plt.grid(alpha=0.3, linestyle='--')
        plt.tight_layout()
        plt.savefig(GRAPH_DIR / "age_vs_views.png", dpi=PLOT_DPI, bbox_inches='tight', facecolor='white')
        plt.close()
    
    # 4. NOVO: Tendência de Crescimento ao Longo do Tempo
    if 'published_at' in df_published.columns and 'view_count' in df_published.columns:
        plt.figure(figsize=PLOT_FIGSIZE_LARGE, dpi=PLOT_DPI)
        df_published_sorted = df_published.sort_values('published_at')
        df_published_sorted['cumulative_views'] = df_published_sorted['view_count'].cumsum()
        df_published_sorted['video_number'] = range(1, len(df_published_sorted) + 1)
        
        plt.plot(df_published_sorted['video_number'], df_published_sorted['cumulative_views'], 
                linewidth=3, color=PLOT_COLORS_PROFESSIONAL['primary'], marker='o', markersize=4)
        plt.fill_between(df_published_sorted['video_number'], df_published_sorted['cumulative_views'], 
                        alpha=0.3, color=PLOT_COLORS_PROFESSIONAL['primary'])
        plt.title('Crescimento Acumulado de Visualizações', fontsize=18, fontweight='bold', pad=20)
        plt.xlabel('Número do Vídeo (ordem de publicação)', fontsize=14, fontweight='bold')
        plt.ylabel('Visualizações Acumuladas', fontsize=14, fontweight='bold')
        plt.grid(alpha=0.3, linestyle='--')
        plt.tight_layout()
        plt.savefig(GRAPH_DIR / "growth_trend.png", dpi=PLOT_DPI, bbox_inches='tight', facecolor='white')
        plt.close()
    
    # 5. NOVO: Distribuição de Engajamento
    if 'taxa_engajamento' in df_published.columns:
        plt.figure(figsize=PLOT_FIGSIZE_LARGE, dpi=PLOT_DPI)
        engagement_data = df_published['taxa_engajamento'].dropna() * 100
        plt.hist(engagement_data, bins=30, color=PLOT_COLORS_PROFESSIONAL['secondary'], 
                edgecolor='black', linewidth=1.5, alpha=0.7)
        plt.axvline(engagement_data.mean(), color='red', linestyle='--', linewidth=2, 
                   label=f'Média: {engagement_data.mean():.2f}%')
        plt.axvline(engagement_data.median(), color='green', linestyle='--', linewidth=2,
                   label=f'Mediana: {engagement_data.median():.2f}%')
        plt.title('Distribuição da Taxa de Engajamento', fontsize=18, fontweight='bold', pad=20)
        plt.xlabel('Taxa de Engajamento (%)', fontsize=14, fontweight='bold')
        plt.ylabel('Frequência', fontsize=14, fontweight='bold')
        plt.legend(fontsize=12)
        plt.grid(alpha=0.3, linestyle='--', axis='y')
        plt.tight_layout()
        plt.savefig(GRAPH_DIR / "engagement_distribution.png", dpi=PLOT_DPI, bbox_inches='tight', facecolor='white')
        plt.close()

    logging.info("Gráficos de análise temporal gerados e salvos com sucesso.")


# --- MÓDULO 3.5: Análises de Negócio e Estratégias --- #

def generate_business_insights(df: pd.DataFrame, growth_metrics: Dict[str, Any]) -> List[str]:
    """
    Gera insights de negócio baseados nos dados analisados.
    """
    insights = []
    df_published = df[df['Status'] == 'Publicado'].copy()
    
    if df_published.empty:
        return ["⚠️ Dados insuficientes para gerar insights de negócio."]
    
    # 1. Análise de Crescimento
    if growth_metrics:
        if 'crescimento_views' in growth_metrics:
            growth = growth_metrics['crescimento_views']
            if growth > 20:
                insights.append(f"🚀 <b>CRESCIMENTO EXCEPCIONAL:</b> Suas visualizações estão crescendo {growth:.1f}% comparado ao período anterior. Continue com esta estratégia!")
            elif growth > 0:
                insights.append(f"📈 <b>CRESCIMENTO POSITIVO:</b> Suas visualizações estão crescendo {growth:.1f}%. Considere aumentar a frequência de publicação.")
            else:
                insights.append(f"⚠️ <b>ATENÇÃO:</b> Suas visualizações estão declinando {abs(growth):.1f}%. Revise sua estratégia de conteúdo e horários de publicação.")
    
    # 2. Análise de Conteúdo Top Performer
    if 'Tipo' in df_published.columns and 'view_count' in df_published.columns:
        top_type = df_published.groupby('Tipo')['view_count'].mean().idxmax()
        top_avg = df_published.groupby('Tipo')['view_count'].mean().max()
        insights.append(f"⭐ <b>FORMATO TOP:</b> '{top_type}' tem a melhor performance média ({top_avg:,.0f} views). Considere produzir mais conteúdo neste formato.")
    
    # 3. Análise de Idioma
    if 'Lingua' in df_published.columns:
        lang_performance = df_published.groupby('Lingua')['view_count'].mean()
        best_lang = lang_performance.idxmax()
        insights.append(f"🌍 <b>IDIOMA PERFORMÁTICO:</b> Conteúdo em '{best_lang}' tem melhor performance. Considere focar neste mercado.")
    
    # 4. Análise de Horário
    if 'dia_semana' in df_published.columns and 'hora_publicacao' in df_published.columns:
        best_day = df_published.groupby('dia_semana')['view_count'].mean().idxmax()
        best_hour = df_published.groupby('hora_publicacao')['view_count'].mean().idxmax()
        insights.append(f"⏰ <b>HORÁRIO IDEAL:</b> Publique nas <b>{best_day}s</b> por volta das <b>{best_hour}h</b> para maximizar alcance.")
    
    # 5. Análise de Engajamento
    if 'taxa_engajamento' in df_published.columns:
        avg_engagement = df_published['taxa_engajamento'].mean()
        if avg_engagement > 0.05:  # 5%
            insights.append(f"💚 <b>ENGAJAMENTO ALTO:</b> Sua taxa média de engajamento ({avg_engagement:.2%}) está acima da média do YouTube (3-5%). Excelente trabalho!")
        elif avg_engagement > 0.03:
            insights.append(f"✅ <b>ENGAJAMENTO BOM:</b> Sua taxa de engajamento ({avg_engagement:.2%}) está na média. Há espaço para crescimento.")
        else:
            insights.append(f"⚠️ <b>ENGAJAMENTO BAIXO:</b> Sua taxa de engajamento ({avg_engagement:.2%}) está abaixo da média. Considere melhorar CTAs e interação com a audiência.")
    
    # 6. Análise de Conteúdo Evergreen
    if 'idade_conteudo' in df_published.columns and 'view_count' in df_published.columns:
        evergreen = df_published[(df_published['idade_conteudo'] > 90) & 
                                 (df_published['view_count'] > df_published['view_count'].median())]
        if len(evergreen) > 0:
            insights.append(f"🌳 <b>CONTEÚDO EVERGREEN:</b> {len(evergreen)} vídeos continuam performando bem após 90 dias. Identifique padrões nestes vídeos e replique.")
    
    return insights

def generate_seo_tips(df: pd.DataFrame) -> List[str]:
    """
    Gera dicas de SEO e otimização para o algoritmo do YouTube.
    """
    tips = []
    df_published = df[df['Status'] == 'Publicado'].copy()
    
    if df_published.empty:
        return ["⚠️ Dados insuficientes para gerar dicas de SEO."]
    
    # 1. Dica de Títulos
    tips.append("📝 <b>OTIMIZAÇÃO DE TÍTULOS:</b> Use palavras-chave no início do título. Títulos com 50-60 caracteres têm melhor CTR. Inclua números e palavras emocionais.")
    
    # 2. Dica de Thumbnails
    tips.append("🖼️ <b>THUMBNAILS:</b> Crie thumbnails com contraste alto, rostos grandes (se aplicável), e texto legível mesmo em telas pequenas. Teste diferentes estilos.")
    
    # 3. Dica de Descrições
    tips.append("📄 <b>DESCRIÇÕES:</b> Primeiras 2 linhas são cruciais (aparecem nos resultados). Inclua palavras-chave naturalmente. Use timestamps para vídeos longos.")
    
    # 4. Dica de Tags
    tips.append("🏷️ <b>TAGS:</b> Use 5-10 tags relevantes. Combine tags gerais (#shorts) com específicas (#salmo23). Pesquise tags de canais similares.")
    
    # 5. Dica de Frequência
    if 'published_at' in df_published.columns:
        frequency = calculate_growth_metrics(df) if 'published_at' in df_published.columns else {}
        if 'videos_por_semana' in frequency:
            vpw = frequency['videos_por_semana']
            if vpw < 2:
                tips.append(f"📅 <b>FREQUÊNCIA:</b> Você publica {vpw:.1f} vídeos/semana. O algoritmo favorece canais consistentes. Considere aumentar para 3-5 vídeos/semana.")
            elif vpw >= 5:
                tips.append(f"📅 <b>FREQUÊNCIA:</b> Excelente! Você publica {vpw:.1f} vídeos/semana. Mantenha esta consistência para maximizar o alcance.")
    
    # 6. Dica de Engajamento
    if 'taxa_engajamento' in df_published.columns:
        avg_engagement = df_published['taxa_engajamento'].mean()
        tips.append("💬 <b>ENGAJAMENTO:</b> Responda TODOS os comentários nas primeiras 24h. Isso aumenta a retenção e sinaliza ao algoritmo que seu conteúdo é valioso.")
    
    # 7. Dica de Playlists
    tips.append("📚 <b>PLAYLISTS:</b> Organize vídeos em playlists temáticas. Isso aumenta o tempo de visualização e ajuda o algoritmo a recomendar seu conteúdo.")
    
    # 8. Dica de Primeiros Segundos
    tips.append("⏱️ <b>HOOK:</b> Os primeiros 15 segundos são críticos. Capture atenção imediatamente. Use perguntas, estatísticas ou promessas claras.")
    
    # 9. Dica de CTAs
    tips.append("🎯 <b>CALL-TO-ACTION:</b> Peça inscrições, likes e comentários de forma natural. Vídeos com CTAs têm 2-3x mais engajamento.")
    
    # 10. Dica de Análise de Competidores
    tips.append("🔍 <b>ANÁLISE DE COMPETIDORES:</b> Estude canais similares bem-sucedidos. Analise seus títulos, thumbnails, horários de publicação e estrutura de vídeos.")
    
    # 11. Dica de YouTube Shorts
    tips.append("📱 <b>SHORTS:</b> Se você produz Shorts, publique 1-3 por dia. O algoritmo do Shorts favorece frequência alta. Use hashtags #shorts e música trending.")
    
    # 12. Dica de Comunidade
    tips.append("👥 <b>COMUNIDADE:</b> Use a aba 'Comunidade' para criar posts, enquetes e atualizações. Isso mantém sua audiência engajada entre vídeos.")
    
    return tips

def generate_algorithm_tips() -> List[str]:
    """
    Gera dicas específicas sobre como o algoritmo do YouTube funciona.
    """
    tips = [
        "🤖 <b>ALGORITMO DO YOUTUBE:</b> O algoritmo prioriza <b>tempo de visualização</b>, <b>taxa de retenção</b> e <b>engajamento</b>. Foque nestas métricas.",
        "📊 <b>RETENÇÃO:</b> Vídeos com retenção acima de 50% nos primeiros 30 segundos têm muito mais chance de serem recomendados. Crie hooks poderosos.",
        "⏰ <b>CONSISTÊNCIA:</b> O algoritmo recompensa canais que publicam regularmente. Escolha um horário fixo e mantenha-o.",
        "🎯 <b>NICHO:</b> Canais focados em um nicho específico performam melhor. O algoritmo entende melhor seu público e recomenda mais.",
        "📈 <b>CRESCIMENTO ORGÂNICO:</b> O algoritmo testa novos vídeos com uma pequena audiência. Se performarem bem, expande o alcance gradualmente.",
        "🔄 <b>REUTILIZAÇÃO:</b> Vídeos que recebem views consistentes ao longo do tempo (evergreen) são favorecidos pelo algoritmo.",
        "👁️ <b>IMPRESSÕES vs. CLICKS:</b> Um CTR (Click-Through Rate) acima de 3-5% é excelente. Melhore thumbnails e títulos para aumentar CTR.",
        "⏱️ <b>DURAÇÃO:</b> Vídeos mais longos (10+ min) têm mais tempo para gerar engajamento, mas só se mantiverem a atenção. Qualidade > Quantidade.",
        "🔔 <b>NOTIFICAÇÕES:</b> Ative o sino para seus inscritos. Vídeos com muitas notificações ativadas têm melhor performance inicial.",
        "📱 <b>MÚLTIPLAS PLATAFORMAS:</b> Compartilhe vídeos em outras redes sociais. Tráfego externo sinaliza ao algoritmo que seu conteúdo é valioso."
    ]
    return tips

def generate_executive_summary(df: pd.DataFrame, discrepancies: List[Dict], growth_metrics: Dict[str, Any], validation_report: Dict[str, Any]) -> Dict[str, Any]:
    """
    Gera um resumo executivo completo com análises qualitativas, quantitativas, técnicas e executivas.
    """
    df_published = df[df['Status'] == 'Publicado'].copy()
    
    summary = {
        'executivo': [],
        'quantitativo': {},
        'qualitativo': [],
        'tecnico': []
    }
    
    # === RESUMO EXECUTIVO ===
    total_videos = len(df_published)
    total_views = int(df['view_count'].sum()) if 'view_count' in df.columns else 0
    total_pending = len(df[df['Status'] == 'Pendente'])
    
    summary['executivo'].append(f"📊 <b>VISÃO GERAL:</b> O canal possui <b>{total_videos}</b> vídeos publicados com <b>{total_views:,}</b> visualizações totais.")
    
    if total_pending > 0:
        summary['executivo'].append(f"⏳ <b>PENDÊNCIAS:</b> <b>{total_pending}</b> vídeos aguardando publicação ou sincronização.")
    
    if discrepancies:
        summary['executivo'].append(f"⚠️ <b>ATENÇÃO:</b> <b>{len(discrepancies)}</b> envios fantasmas detectados - requer investigação técnica.")
    
    if growth_metrics:
        if 'crescimento_views' in growth_metrics:
            growth = growth_metrics['crescimento_views']
            if growth > 0:
                summary['executivo'].append(f"📈 <b>CRESCIMENTO:</b> Canal em crescimento de <b>{growth:.1f}%</b> em visualizações.")
            else:
                summary['executivo'].append(f"📉 <b>DECLÍNIO:</b> Canal apresentando declínio de <b>{abs(growth):.1f}%</b> - ação necessária.")
    
    # === RESUMO QUANTITATIVO ===
    if not df_published.empty:
        summary['quantitativo'] = {
            'total_videos': total_videos,
            'total_views': total_views,
            'total_likes': int(df_published['like_count'].sum()) if 'like_count' in df_published.columns else 0,
            'total_comments': int(df_published['comment_count'].sum()) if 'comment_count' in df_published.columns else 0,
            'avg_views_per_video': int(df_published['view_count'].mean()) if 'view_count' in df_published.columns else 0,
            'avg_engagement_rate': float(df_published['taxa_engajamento'].mean()) if 'taxa_engajamento' in df_published.columns else 0,
            'videos_by_type': dict(df_published['Tipo'].value_counts()) if 'Tipo' in df_published.columns else {},
            'videos_by_language': dict(df_published['Lingua'].value_counts()) if 'Lingua' in df_published.columns else {},
            'ghost_uploads': len(discrepancies),
            'pending_videos': total_pending
        }
        
        if 'views_por_dia' in df_published.columns:
            summary['quantitativo']['avg_views_per_day'] = float(df_published['views_por_dia'].mean())
        
        if 'idade_conteudo' in df_published.columns:
            summary['quantitativo']['avg_content_age_days'] = float(df_published['idade_conteudo'].mean())
    
    # === RESUMO QUALITATIVO ===
    if not df_published.empty:
        # Análise de Performance
        if 'Tipo' in df_published.columns:
            top_type = df_published.groupby('Tipo')['view_count'].mean().idxmax()
            summary['qualitativo'].append(f"⭐ <b>FORMATO DESTAQUE:</b> '{top_type}' apresenta a melhor performance média, indicando forte ressonância com a audiência.")
        
        # Análise de Engajamento
        if 'taxa_engajamento' in df_published.columns:
            avg_engagement = df_published['taxa_engajamento'].mean()
            if avg_engagement > 0.05:
                summary['qualitativo'].append(f"💚 <b>ENGAJAMENTO EXCEPCIONAL:</b> Taxa média de {avg_engagement:.2%} supera benchmarks da indústria, indicando conteúdo altamente relevante.")
            elif avg_engagement > 0.03:
                summary['qualitativo'].append(f"✅ <b>ENGAJAMENTO SAUDÁVEL:</b> Taxa de {avg_engagement:.2%} está na média do mercado, com potencial de crescimento.")
            else:
                summary['qualitativo'].append(f"⚠️ <b>ENGAJAMENTO BAIXO:</b> Taxa de {avg_engagement:.2%} abaixo da média - necessário revisar estratégia de conteúdo e CTAs.")
        
        # Análise de Conteúdo Evergreen
        if 'idade_conteudo' in df_published.columns and 'view_count' in df_published.columns:
            evergreen = df_published[(df_published['idade_conteudo'] > 90) & 
                                     (df_published['view_count'] > df_published['view_count'].median())]
            if len(evergreen) > 0:
                summary['qualitativo'].append(f"🌳 <b>CONTEÚDO EVERGREEN:</b> {len(evergreen)} vídeos continuam performando após 90 dias, indicando valor duradouro do conteúdo.")
        
        # Análise de Crescimento
        if growth_metrics:
            if 'crescimento_views' in growth_metrics:
                growth = growth_metrics['crescimento_views']
                if growth > 20:
                    summary['qualitativo'].append(f"🚀 <b>CRESCIMENTO ACELERADO:</b> Canal em fase de expansão rápida - momento ideal para investir em mais conteúdo.")
                elif growth > 0:
                    summary['qualitativo'].append(f"📈 <b>CRESCIMENTO POSITIVO:</b> Canal em trajetória ascendente - manter consistência é fundamental.")
                else:
                    summary['qualitativo'].append(f"📉 <b>NECESSIDADE DE AJUSTES:</b> Canal apresentando declínio - revisar estratégia de conteúdo, SEO e horários de publicação.")
    
    # === RESUMO TÉCNICO ===
    # Qualidade dos Dados
    quality_score = validation_report.get('data_quality_score', 0)
    if quality_score >= 80:
        summary['tecnico'].append(f"✅ <b>QUALIDADE DE DADOS:</b> Excelente ({quality_score:.1f}/100) - análises são confiáveis.")
    elif quality_score >= 50:
        summary['tecnico'].append(f"⚠️ <b>QUALIDADE DE DADOS:</b> Moderada ({quality_score:.1f}/100) - algumas análises podem estar incompletas.")
    else:
        summary['tecnico'].append(f"❌ <b>QUALIDADE DE DADOS:</b> Baixa ({quality_score:.1f}/100) - necessário melhorar coleta de dados.")
    
    # V25: Informações sobre Validação Completa
    summary['tecnico'].append(f"✅ <b>VALIDAÇÃO COMPLETA V25:</b> Sistema de validação automática implementado - verifica qualidade de todos os vídeos publicados.")
    
    # Sincronização
    if discrepancies:
        sync_rate = (len(df_published) / (len(df_published) + len(discrepancies)) * 100) if (len(df_published) + len(discrepancies)) > 0 else 0
        summary['tecnico'].append(f"⚠️ <b>TAXA DE SINCRONIZAÇÃO:</b> {sync_rate:.1f}% - {len(discrepancies)} vídeos locais não encontrados no YouTube.")
        summary['tecnico'].append(f"🔧 <b>AÇÃO TÉCNICA:</b> Execute '--sync-db --clean-failed' para sincronizar banco e limpar envios falhos.")
    
    # Merge de Dados
    if 'video_id_youtube' in df.columns:
        merged_by_id = df['video_id_youtube'].notna().sum()
        total_records = len(df)
        if total_records > 0:
            merge_rate = (merged_by_id / total_records * 100)
            summary['tecnico'].append(f"🔗 <b>CORRESPONDÊNCIA DE DADOS:</b> {merge_rate:.1f}% dos registros têm video_id correspondente no YouTube.")
    
    # Status do Sistema
    if validation_report.get('errors'):
        summary['tecnico'].append(f"❌ <b>ERROS CRÍTICOS:</b> {len(validation_report['errors'])} erro(s) detectado(s) - revisar logs.")
    
    if validation_report.get('warnings'):
        summary['tecnico'].append(f"⚠️ <b>AVISOS:</b> {len(validation_report['warnings'])} aviso(s) - monitorar continuamente.")
    
    return summary

def generate_growth_strategies(df: pd.DataFrame, growth_metrics: Dict[str, Any]) -> List[str]:
    """
    Gera estratégias específicas para crescimento do canal.
    """
    strategies = []
    df_published = df[df['Status'] == 'Publicado'].copy()
    
    if df_published.empty:
        return ["⚠️ Dados insuficientes para gerar estratégias."]
    
    # 1. Estratégia baseada em performance
    if 'Tipo' in df_published.columns:
        top_type = df_published.groupby('Tipo')['view_count'].mean().idxmax()
        strategies.append(f"🎯 <b>ESTRATÉGIA DE CONTEÚDO:</b> Foque 60-70% do seu conteúdo em '{top_type}' (seu formato top). Use 30-40% para experimentar novos formatos.")
    
    # 2. Estratégia de frequência
    if 'published_at' in df_published.columns:
        total_videos = len(df_published)
        date_range = (df_published['published_at'].max() - df_published['published_at'].min()).days
        if date_range > 0:
            current_frequency = total_videos / (date_range / 7)  # vídeos por semana
            if current_frequency < 3:
                strategies.append(f"📅 <b>ESTRATÉGIA DE FREQUÊNCIA:</b> Você publica {current_frequency:.1f} vídeos/semana. Aumente para 3-5/semana para acelerar crescimento.")
            else:
                strategies.append(f"✅ <b>FREQUÊNCIA IDEAL:</b> Você mantém {current_frequency:.1f} vídeos/semana. Excelente consistência!")
    
    # 3. Estratégia de horário
    if 'dia_semana' in df_published.columns:
        best_day = df_published.groupby('dia_semana')['view_count'].mean().idxmax()
        strategies.append(f"⏰ <b>ESTRATÉGIA DE TIMING:</b> Publique sempre nas <b>{best_day}s</b> no horário de pico identificado. Crie uma rotina consistente.")
    
    # 4. Estratégia de engajamento
    if 'taxa_engajamento' in df_published.columns:
        avg_engagement = df_published['taxa_engajamento'].mean()
        strategies.append("💬 <b>ESTRATÉGIA DE ENGAJAMENTO:</b> Responda comentários, faça perguntas nos vídeos, crie enquetes na aba Comunidade. Engajamento = mais recomendações.")
    
    # 5. Estratégia de colaboração
    strategies.append("🤝 <b>COLABORAÇÕES:</b> Colabore com canais similares. Isso expõe seu canal a novas audiências e o algoritmo favorece canais que colaboram.")
    
    # 6. Estratégia de análise
    strategies.append("📊 <b>ANÁLISE CONTÍNUA:</b> Revise este relatório mensalmente. Identifique padrões nos vídeos que performam bem e replique.")
    
    # 7. Estratégia de SEO
    strategies.append("🔍 <b>SEO CONTÍNUO:</b> Use ferramentas como TubeBuddy ou VidIQ para otimizar títulos, descrições e tags. Monitore palavras-chave trending.")
    
    # 8. Estratégia de comunidade
    strategies.append("👥 <b>CONSTRUÇÃO DE COMUNIDADE:</b> Crie uma comunidade ativa. Use Stories, Posts da Comunidade, Lives. Quanto mais interação, melhor o algoritmo te recomenda.")
    
    return strategies

# --- MÓDULO 4: Geração do Relatório PDF --- #

def generate_pdf_report(discrepancies: List[Dict], df: pd.DataFrame, output_path: str, youtube_videos: Dict[str, Any] = None, local_videos: Dict[str, Any] = None, youtube_service: Optional[build] = None):
    """
    Gera um relatório de BI completo e profissional em PDF com análises avançadas,
    inteligência de negócio, dicas de SEO e estratégias de crescimento.
    Inclui resumos executivos completos (qualitativo, quantitativo, técnico e executivo).
    """
    if youtube_videos is None:
        youtube_videos = {}
    if local_videos is None:
        local_videos = {}
    
    # Validar dados antes de gerar relatório
    validation_report = validate_data_quality(df, youtube_videos, local_videos)
    
    # V25: Coletar estatísticas de validação completa (usar serviço passado como parâmetro)
    complete_validation_stats = {}
    if youtube_service and youtube_videos:
        try:
            complete_validation_stats = get_complete_validation_stats(youtube_service, youtube_videos)
        except Exception as e:
            logging.warning(f"Erro ao coletar estatísticas de validação completa: {e}")
            complete_validation_stats = {}
    if validation_report['data_quality_score'] < 50:
        logging.warning(f"⚠️ Qualidade dos dados baixa ({validation_report['data_quality_score']:.1f}/100). Algumas análises podem estar incompletas.")
    
    # Calcular métricas avançadas (se DataFrame não estiver vazio)
    if not df.empty:
        try:
            df = calculate_advanced_metrics(df)
            growth_metrics = calculate_growth_metrics(df)
        except Exception as e:
            logging.warning(f"Erro ao calcular métricas avançadas: {e}. Continuando sem elas.")
            growth_metrics = {}
    else:
        growth_metrics = {}
    
    doc = SimpleDocTemplate(output_path, pagesize=landscape(letter))
    styles = getSampleStyleSheet()
    elements = []

    # Estilos customizados melhorados
    title_style = ParagraphStyle(
        name='TitleStyle', 
        parent=styles['Title'], 
        alignment=TA_CENTER, 
        fontSize=28, 
        spaceBottom=30,
        textColor=colors.HexColor('#1a237e'),
        fontName='Helvetica-Bold'
    )
    h2_style = ParagraphStyle(
        name='H2Style', 
        parent=styles['h2'], 
        spaceBefore=18, 
        spaceAfter=12,
        fontSize=18,
        textColor=colors.HexColor('#283593'),
        fontName='Helvetica-Bold'
    )
    h3_style = ParagraphStyle(
        name='H3Style', 
        parent=styles['h3'], 
        spaceBefore=12, 
        spaceAfter=8, 
        alignment=TA_LEFT,
        fontSize=14,
        textColor=colors.HexColor('#3949ab'),
        fontName='Helvetica-Bold'
    )
    body_style = ParagraphStyle(
        name='BodyStyle', 
        parent=styles['Normal'], 
        alignment=TA_JUSTIFY,
        fontSize=10,
        spaceAfter=8
    )
    tip_style = ParagraphStyle(
        name='TipStyle',
        parent=styles['Normal'],
        fontSize=10,
        spaceAfter=6,
        leftIndent=20,
        textColor=colors.HexColor('#2e7d32')
    )

    # Cabeçalho melhorado
    elements.append(Paragraph("📊 Dashboard de Business Intelligence - Blessed Quiz", title_style))
    elements.append(Paragraph(f"<b>Versão 7.7</b> - Relatório Profissional de Análise de Canal",
                             ParagraphStyle(name='Subtitle', parent=styles['Normal'], alignment=TA_CENTER, fontSize=12, spaceBottom=20)))
    elements.append(Paragraph(f"<i>Gerado em: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}</i>", 
                             ParagraphStyle(name='Date', parent=styles['Normal'], alignment=TA_CENTER, fontSize=9, spaceBottom=20)))
    
    # Indicador de qualidade dos dados
    quality_color = colors.HexColor('#4caf50') if validation_report['data_quality_score'] >= 80 else colors.HexColor('#ff9800') if validation_report['data_quality_score'] >= 50 else colors.HexColor('#f44336')
    elements.append(Paragraph(
        f"<b>Qualidade dos Dados:</b> {validation_report['data_quality_score']:.1f}/100",
        ParagraphStyle(name='Quality', parent=styles['Normal'], alignment=TA_CENTER, fontSize=10, textColor=quality_color, spaceBottom=15)
    ))
    
    elements.append(Spacer(1, 10))

    # --- Página 1: Dashboard Principal e KPIs ---
    
    df_published = df[df['Status'] == 'Publicado']
    total_videos = len(df_published)
    total_views = int(df['view_count'].sum()) if 'view_count' in df.columns else 0
    total_likes = int(df_published['like_count'].sum()) if not df_published.empty and 'like_count' in df_published.columns else 0
    total_comments = int(df_published['comment_count'].sum()) if not df_published.empty and 'comment_count' in df_published.columns else 0
    avg_engagement_rate = df_published['taxa_engajamento'].mean() if not df_published.empty and 'taxa_engajamento' in df_published.columns else 0
    avg_views_per_video = total_views / total_videos if total_videos > 0 else 0
    ghost_uploads = len(discrepancies)

    # KPI de Melhor Horário
    best_time_str = "Dados insuficientes"
    if not df_published.empty and 'dia_semana' in df_published.columns and 'hora_publicacao' in df_published.columns:
        if not df_published['dia_semana'].empty and not df_published['hora_publicacao'].empty:
            best_day = df_published.groupby('dia_semana')['view_count'].mean().idxmax()
            best_hour = df_published.groupby('hora_publicacao')['view_count'].mean().idxmax()
            best_time_str = f"{best_day}, aprox. {best_hour}h"

    # KPIs principais (primeira linha)
    kpi_data = [
        ['Total de Vídeos\nPublicados', f'{total_videos:,}'],
        ['Total de\nVisualizações', f'{total_views:,}'],
        ['Taxa Média de\nEngajamento', f'{avg_engagement_rate:.2%}'],
        ['Média de Views\npor Vídeo', f'{avg_views_per_video:,.0f}'],
        ['Melhor Dia/Hora\npara Postar', best_time_str]
    ]
    
    # KPIs secundários (segunda linha)
    kpi_data_secondary = [
        ['Total de Likes', f'{total_likes:,}'],
        ['Total de Comentários', f'{total_comments:,}'],
        ['Envios\nFantasmas', f'{ghost_uploads}'],
        ['Vídeos Pendentes', f'{len(df[df["Status"] == "Pendente"])}'],
        ['Taxa de Sucesso', f'{(total_videos / (total_videos + len(df[df["Status"] == "Pendente"])) * 100):.1f}%' if (total_videos + len(df[df["Status"] == "Pendente"])) > 0 else 'N/A']
    ]
    # Tabela de KPIs principais
    kpi_table = Table(kpi_data, colWidths=[doc.height/5.0]*2, rowHeights=50)
    kpi_table.setStyle(TableStyle([
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'), ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('TEXTCOLOR', (0, 0), (-1, -1), colors.darkblue), ('FONTNAME', (0, 0), (-1, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 16), ('GRID', (0, 0), (-1, -1), 2, colors.darkblue),
        ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor('#E3F2FD')),
    ]))
    elements.append(kpi_table)
    elements.append(Spacer(1, 8))
    
    # Tabela de KPIs secundários
    kpi_table_secondary = Table(kpi_data_secondary, colWidths=[doc.height/5.0]*2, rowHeights=40)
    kpi_table_secondary.setStyle(TableStyle([
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'), ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('TEXTCOLOR', (0, 0), (-1, -1), colors.HexColor('#1565C0')), ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 0), (-1, -1), 12), ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#90CAF9')),
        ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor('#F5F5F5')),
    ]))
    elements.append(kpi_table_secondary)
    elements.append(Spacer(1, 12))

    chart_paths = [GRAPH_DIR / "status_dist.png", GRAPH_DIR / "avg_views_by_type.png"]
    chart_images = [Image(path, width=doc.height/2.3, height=doc.width/2.6) for path in chart_paths if path.exists()]
    if chart_images:
        elements.append(Table([chart_images], colWidths=[doc.height/2.2]*len(chart_images)))
    
    elements.append(PageBreak())

    # --- Página 2: Análise Temporal e Horários de Pico ---
    elements.append(Paragraph("Análise Temporal e Horários de Pico", h2_style))
    
    temporal_insights = []
    if not df_published.empty and 'dia_semana' in df_published.columns and not df_published['dia_semana'].dropna().empty:
        best_day = df_published.groupby('dia_semana')['view_count'].mean().idxmax()
        worst_day = df_published.groupby('dia_semana')['view_count'].mean().idxmin()
        best_hour = df_published.groupby('hora_publicacao')['view_count'].mean().idxmax()
        temporal_insights.append(f"<b>Pico de Performance:</b> Os dados sugerem que <b>{best_day}</b> é o dia com a maior média de visualizações. O horário de pico de performance é por volta das <b>{best_hour}h</b>.")
        temporal_insights.append(f"<b>Oportunidade de Melhoria:</b> O dia com a menor performance média é <b>{worst_day}</b>. Considere testar diferentes horários ou tipos de conteúdo neste dia.")
    else:
        temporal_insights.append("Dados insuficientes para análise temporal.")

    for insight in temporal_insights:
        elements.append(Paragraph(f"• {insight}", body_style))
        elements.append(Spacer(1, 6))

    elements.append(Spacer(1, 12))
    
    temporal_chart_paths = [GRAPH_DIR / "perf_by_weekday.png", GRAPH_DIR / "perf_by_hour.png"]
    temporal_chart_images = [Image(path, width=doc.height/2.3, height=doc.width/2.8) for path in temporal_chart_paths if path.exists()]
    if temporal_chart_images:
        elements.append(Table([temporal_chart_images], colWidths=[doc.height/2.2]*len(temporal_chart_images)))
    
    elements.append(Spacer(1, 12))
    elements.append(Paragraph("Análise de Conteúdo 'Evergreen' (Idade vs. Views)", h3_style))
    elements.append(Paragraph("Este gráfico ajuda a entender o ciclo de vida do seu conteúdo. Uma dispersão para a direita com pontos altos indica conteúdo 'evergreen', que continua a atrair visualizações com o tempo. Uma concentração no canto inferior esquerdo sugere que a maioria das visualizações ocorre logo após a publicação.", body_style))
    
    age_chart_path = GRAPH_DIR / "age_vs_views.png"
    if age_chart_path.exists():
        elements.append(Image(age_chart_path, width=doc.height/1.5, height=doc.width/2.2))

    elements.append(PageBreak())

    # --- Página 3: Insights de Negócio e Análises Profissionais ---
    elements.append(Paragraph("💡 Inteligência de Negócio e Insights Profissionais", h2_style))
    
    # Insights de negócio
    business_insights = generate_business_insights(df, growth_metrics)
    if business_insights:
        elements.append(Paragraph("<b>📊 Análises e Insights Baseados em Dados:</b>", h3_style))
        for insight in business_insights[:8]:  # Limitar a 8 para não sobrecarregar
            elements.append(Paragraph(f"• {insight}", body_style))
            elements.append(Spacer(1, 4))
    
    elements.append(Spacer(1, 12))
    
    # Métricas de crescimento
    if growth_metrics:
        elements.append(Paragraph("<b>📈 Métricas de Crescimento:</b>", h3_style))
        growth_text = []
        if 'crescimento_views' in growth_metrics:
            growth_text.append(f"• Crescimento de Visualizações: {growth_metrics['crescimento_views']:.1f}%")
        if 'crescimento_engajamento' in growth_metrics:
            growth_text.append(f"• Crescimento de Engajamento: {growth_metrics['crescimento_engajamento']:.1f}%")
        if 'frequencia_publicacao' in growth_metrics:
            growth_text.append(f"• Frequência de Publicação: {growth_metrics['frequencia_publicacao']:.2f} vídeos/dia")
        if 'videos_por_semana' in growth_metrics:
            growth_text.append(f"• Vídeos por Semana: {growth_metrics['videos_por_semana']:.1f}")
        
        for text in growth_text:
            elements.append(Paragraph(text, body_style))
            elements.append(Spacer(1, 4))
    
    elements.append(Spacer(1, 12))
    
    # Alertas técnicos
    insights = []
    if ghost_uploads > 0:
        insights.append(f"⚠️ <b>ALERTA TÉCNICO:</b> Encontrados {ghost_uploads} 'Envios Fantasmas'. Isso indica que o script de upload pode estar falhando ou que vídeos foram removidos do YouTube. <b>Ação:</b> Inspecionar os logs do uploader e a pasta 'Sended' para investigar.")
    
    if not df_published.empty:
        top_performing_type = df_published.groupby('Tipo')['view_count'].mean().idxmax()
        insights.append(f"⭐ <b>OPORTUNIDADE DE CONTEÚDO:</b> O formato '<b>{top_performing_type}</b>' possui a maior média de visualizações. <b>Ação:</b> Considere produzir mais conteúdo neste formato para maximizar o alcance.")
        
        old_pending = df[(df['Status'] == 'Pendente') & (df['video_id_youtube'].isna())]
        if not old_pending.empty:
            insights.append(f"⏳ <b>ALERTA DE PROCESSO:</b> Existem {len(old_pending)} conteúdos no banco de dados que estão pendentes de envio. <b>Ação:</b> Garantir que os scripts de geração e envio de vídeo estão rodando como esperado.")

    if insights:
        elements.append(Paragraph("<b>⚠️ Alertas e Ações Imediatas:</b>", h3_style))
        for insight in insights:
            elements.append(Paragraph(f"• {insight}", body_style))
            elements.append(Spacer(1, 6))
    
    elements.append(PageBreak())
    
    # --- Página 4: Dicas de SEO e Otimização para o Algoritmo ---
    elements.append(Paragraph("🔍 Estratégias de SEO e Otimização para o Algoritmo do YouTube", h2_style))
    
    seo_tips = generate_seo_tips(df)
    if seo_tips:
        elements.append(Paragraph("<b>📝 Dicas de Otimização (SEO):</b>", h3_style))
        for tip in seo_tips[:6]:  # Primeiras 6 dicas
            elements.append(Paragraph(f"• {tip}", tip_style))
            elements.append(Spacer(1, 4))
    
    elements.append(Spacer(1, 12))
    
    algorithm_tips = generate_algorithm_tips()
    if algorithm_tips:
        elements.append(Paragraph("<b>🤖 Como o Algoritmo do YouTube Funciona:</b>", h3_style))
        for tip in algorithm_tips[:6]:  # Primeiras 6 dicas
            elements.append(Paragraph(f"• {tip}", tip_style))
            elements.append(Spacer(1, 4))
    
    elements.append(PageBreak())
    
    # --- Página 5: Estratégias de Crescimento e Expansão ---
    elements.append(Paragraph("🚀 Estratégias de Crescimento e Expansão do Canal", h2_style))
    
    growth_strategies = generate_growth_strategies(df, growth_metrics)
    if growth_strategies:
        elements.append(Paragraph("<b>🎯 Estratégias Recomendadas para Crescimento:</b>", h3_style))
        for strategy in growth_strategies:
            elements.append(Paragraph(f"• {strategy}", body_style))
            elements.append(Spacer(1, 6))
    
    elements.append(Spacer(1, 12))
    
    # Próximos passos
    elements.append(Paragraph("<b>📋 Próximos Passos Recomendados:</b>", h3_style))
    next_steps = [
        "1. <b>Imediato (Esta Semana):</b> Execute --sync-db --move-confirmed para sincronizar banco e diretórios com YouTube.",
        "2. <b>Curto Prazo (Este Mês):</b> Aumente frequência de publicação para o horário ideal identificado. Foque no formato top performer.",
        "3. <b>Médio Prazo (Próximos 3 Meses):</b> Implemente estratégias de SEO sugeridas. Crie playlists temáticas. Colabore com canais similares.",
        "4. <b>Longo Prazo (6+ Meses):</b> Analise este relatório mensalmente. Identifique padrões e ajuste estratégia continuamente.",
        "5. <b>Contínuo:</b> Monitore métricas de engajamento. Responda comentários rapidamente. Use a aba Comunidade regularmente."
    ]
    for step in next_steps:
        elements.append(Paragraph(f"• {step}", body_style))
        elements.append(Spacer(1, 4))
    
    elements.append(PageBreak())
    
    # --- Página 6: Validação Completa V25 ---
    elements.append(Paragraph("✅ Validação Completa de Vídeos (V25)", h2_style))
    elements.append(Paragraph("Esta seção apresenta estatísticas da validação completa de vídeos implementada na versão 25 do sistema.", body_style))
    elements.append(Spacer(1, 12))
    
    # Adicionar resumo executivo da validação V25
    if complete_validation_stats:
        exec_summary_validation = []
        total_videos_val = complete_validation_stats.get('total_videos', 0)
        videos_without_captions = complete_validation_stats.get('videos_without_captions', 0)
        videos_private = complete_validation_stats.get('videos_private', 0)
        videos_unlisted = complete_validation_stats.get('videos_unlisted', 0)
        
        if total_videos_val > 0:
            caption_rate = ((total_videos_val - videos_without_captions) / total_videos_val) * 100
            exec_summary_validation.append(f"📊 <b>Total de Vídeos Validados:</b> {total_videos_val}")
            exec_summary_validation.append(f"✅ <b>Taxa de Vídeos com Legendas:</b> {caption_rate:.1f}% ({total_videos_val - videos_without_captions}/{total_videos_val})")
            if videos_without_captions > 0:
                exec_summary_validation.append(f"⚠️ <b>Vídeos sem Legendas:</b> {videos_without_captions} (requer atenção)")
            if videos_private > 0:
                exec_summary_validation.append(f"🔒 <b>Vídeos Privados:</b> {videos_private}")
            if videos_unlisted > 0:
                exec_summary_validation.append(f"🔓 <b>Vídeos Não Listados:</b> {videos_unlisted}")
        
        if exec_summary_validation:
            elements.append(Paragraph("<b>📋 Resumo Executivo da Validação:</b>", h3_style))
            for summary_item in exec_summary_validation:
                elements.append(Paragraph(f"• {summary_item}", body_style))
                elements.append(Spacer(1, 4))
            elements.append(Spacer(1, 12))
    
    # V25: Coletar estatísticas de validação completa (usar serviço já autenticado se disponível)
    complete_validation_stats = {}
    if youtube_videos:
        try:
            # Usar serviço passado como parâmetro ou tentar autenticar se não fornecido
            youtube_service_for_validation = youtube_service if youtube_service else get_authenticated_service()
            if youtube_service_for_validation:
                complete_validation_stats = get_complete_validation_stats(youtube_service_for_validation, youtube_videos)
            else:
                complete_validation_stats = {'info': 'Serviço YouTube não disponível para validação completa'}
        except Exception as e:
            logging.warning(f"Erro ao coletar estatísticas de validação completa: {e}")
            complete_validation_stats = {'error': str(e)}
    
    if complete_validation_stats:
        elements.append(Paragraph("<b>📊 Estatísticas de Validação:</b>", h3_style))
        
        total_videos_val = complete_validation_stats.get('total_videos', 0)
        videos_without_captions = complete_validation_stats.get('videos_without_captions', 0)
        videos_private = complete_validation_stats.get('videos_private', 0)
        videos_unlisted = complete_validation_stats.get('videos_unlisted', 0)
        videos_with_captions = total_videos_val - videos_without_captions if total_videos_val > 0 else 0
        caption_rate = (videos_with_captions / total_videos_val * 100) if total_videos_val > 0 else 0
        
        validation_data = [
            ['Métrica', 'Valor', 'Percentual'],
            ['Total de Vídeos Validados', f'{total_videos_val:,}', '100%'],
            ['Vídeos com Legendas', f'{videos_with_captions:,}', f'{caption_rate:.1f}%'],
            ['Vídeos sem Legendas', f'{videos_without_captions:,}', f'{(100-caption_rate):.1f}%' if total_videos_val > 0 else '0%'],
            ['Vídeos Privados', f'{videos_private:,}', f'{(videos_private/total_videos_val*100):.1f}%' if total_videos_val > 0 else '0%'],
            ['Vídeos Não Listados', f'{videos_unlisted:,}', f'{(videos_unlisted/total_videos_val*100):.1f}%' if total_videos_val > 0 else '0%'],
        ]
        
        if complete_validation_stats.get('quota_warning'):
            validation_data.append(['⚠️ Aviso', 'Validação parcial devido à quota limitada', '-'])
        
        validation_table = Table(validation_data, colWidths=[doc.width*0.35, doc.width*0.35, doc.width*0.3])
        validation_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#4caf50')), ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'), ('ALIGN', (1, 1), (-1, -1), 'CENTER'), ('ALIGN', (2, 1), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'), ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12), ('TOPPADDING', (0, 0), (-1, 0), 8),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black), ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#F5F5F5')]),
        ]))
        elements.append(validation_table)
        
        elements.append(Spacer(1, 12))
        elements.append(Paragraph("<b>ℹ️ Sobre a Validação Completa V25:</b>", h3_style))
        info_text = [
            "• A validação completa verifica todos os vídeos publicados no canal",
            "• Identifica vídeos defeituosos (sem áudio, sem vídeo, sem legendas, etc.)",
            "• Vídeos defeituosos são automaticamente deletados e marcados para regeneração",
            "• Executa em duas fases: DRY-RUN (validação sem deletar) e COMPLETE (com deleção)",
            "• A validação completa é executada automaticamente no final de cada execução do script principal"
        ]
        for info in info_text:
            elements.append(Paragraph(info, body_style))
            elements.append(Spacer(1, 4))
        
        if complete_validation_stats.get('videos_with_issues'):
            elements.append(Spacer(1, 12))
            elements.append(Paragraph("<b>⚠️ Vídeos com Problemas Identificados:</b>", h3_style))
            issues_count = len(complete_validation_stats['videos_with_issues'])
            elements.append(Paragraph(f"Total de vídeos com problemas: {issues_count}", body_style))
            if issues_count <= 10:  # Mostrar apenas se não for muito grande
                for issue in complete_validation_stats['videos_with_issues'][:10]:
                    elements.append(Paragraph(f"• {issue.get('title', 'Unknown')} - {issue.get('issue', 'Unknown')}", 
                                             ParagraphStyle(name='Issue', parent=body_style, textColor=colors.HexColor('#ff9800'))))
                    elements.append(Spacer(1, 2))
    
    elements.append(PageBreak())
    
    # --- Página 7: Análise Técnica e Discrepâncias ---
    elements.append(Paragraph("🔧 Análise Técnica e Discrepâncias", h2_style))
        
    # Validação de dados
    if validation_report['errors']:
        elements.append(Paragraph("<b>❌ Erros Críticos Encontrados:</b>", h3_style))
        for error in validation_report['errors']:
            elements.append(Paragraph(f"• {error}", ParagraphStyle(name='Error', parent=body_style, textColor=colors.red)))
            elements.append(Spacer(1, 4))
    
    if validation_report['warnings']:
        elements.append(Paragraph("<b>⚠️ Avisos:</b>", h3_style))
        for warning in validation_report['warnings'][:5]:  # Limitar a 5
            elements.append(Paragraph(f"• {warning}", ParagraphStyle(name='Warning', parent=body_style, textColor=colors.HexColor('#ff9800'))))
            elements.append(Spacer(1, 4))
    
    if validation_report['info']:
        elements.append(Paragraph("<b>✅ Informações:</b>", h3_style))
        for info in validation_report['info']:
            elements.append(Paragraph(f"• {info}", ParagraphStyle(name='Info', parent=body_style, textColor=colors.HexColor('#4caf50'))))
            elements.append(Spacer(1, 4))
    
    elements.append(Spacer(1, 12))
    
    elements.append(Paragraph("Relatório de Envios Fantasmas", h2_style))
    if discrepancies:
        discrepancy_data = [['Tipo', 'Língua', 'Título Esperado', 'Caminho Local']]
        for d in discrepancies:
            discrepancy_data.append([d['type'], d['lang'], Paragraph(d['title'], styles['Normal']), Paragraph(d['path'], styles['Normal'])])
        
        discrepancy_table = Table(discrepancy_data, colWidths=[doc.width*0.1, doc.width*0.1, doc.width*0.4, doc.width*0.4])
        discrepancy_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.darkred), ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'), ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12), ('BACKGROUND', (0, 1), (-1, -1), colors.HexColor("#FFD2D2")),
            ('GRID', (0, 0), (-1, -1), 1, colors.black), ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ]))
        elements.append(discrepancy_table)
    else:
        elements.append(Paragraph("✅ Nenhum 'Envio Fantasma' encontrado.", styles['Normal']))

    elements.append(PageBreak())
    
    # --- Página 8: Dados Detalhados e Métricas Avançadas ---
    elements.append(Paragraph("📊 Tabela de Dados Detalhados", h2_style))
    elements.append(Paragraph("Esta tabela apresenta informações detalhadas de todos os vídeos do canal.", body_style))
    elements.append(Spacer(1, 12))
    
    if not df.empty:
        # Selecionar apenas colunas mais relevantes para a tabela
        cols_to_show = ['Tipo', 'ID_Conteudo', 'Lingua', 'Status', 'view_count', 'like_count', 'taxa_engajamento', 'views_por_dia', 'idade_conteudo']
        available_cols = [col for col in cols_to_show if col in df.columns]
        df_display = df[available_cols].copy()
        
        # Renomear colunas para melhor legibilidade
        rename_map = {
            'view_count': 'Views', 
            'like_count': 'Likes', 
            'taxa_engajamento': 'Engajamento', 
            'views_por_dia': 'Views/Dia', 
            'idade_conteudo': 'Idade (dias)'
        }
        df_display.rename(columns=rename_map, inplace=True)
        
        # Converter colunas numéricas para string antes de preencher com '-'
        if 'Engajamento' in df_display.columns:
            df_display['Engajamento'] = df_display['Engajamento'].apply(lambda x: f'{x:.2%}' if pd.notna(x) else '-')
        if 'Views/Dia' in df_display.columns:
            df_display['Views/Dia'] = df_display['Views/Dia'].apply(lambda x: f'{x:.1f}' if pd.notna(x) else '-')
        # Preencher apenas colunas que já são string ou object
        for col in df_display.columns:
            if df_display[col].dtype in ['float64', 'int64', 'Int64']:
                df_display[col] = df_display[col].astype(str).replace('nan', '-').replace('<NA>', '-')
            else:
                df_display[col] = df_display[col].fillna('-')
        
        # Limitar a 50 linhas para não sobrecarregar o PDF
        df_display_limited = df_display.head(50)
        table_data = [df_display_limited.columns.tolist()] + df_display_limited.values.tolist()
        
        # Calcular larguras das colunas proporcionalmente
        num_cols = len(df_display_limited.columns)
        col_widths = [doc.width / num_cols] * num_cols
        
        detailed_table = Table(table_data, colWidths=col_widths, repeatRows=1)
        detailed_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1976D2')), ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'), ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10), ('FONTSIZE', (0, 1), (-1, -1), 8),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12), ('TOPPADDING', (0, 0), (-1, 0), 8),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black), ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#F5F5F5')]),
        ]))
        elements.append(detailed_table)
        
        if len(df_display) > 50:
            elements.append(Spacer(1, 12))
            elements.append(Paragraph(f"<i>Nota: Mostrando apenas os primeiros 50 de {len(df_display)} registros. Use --export-csv para ver todos os dados.</i>", 
                                     ParagraphStyle(name='Note', parent=body_style, fontSize=9, textColor=colors.grey)))

    # Adicionar gráficos adicionais se disponíveis
    additional_charts = [
        (GRAPH_DIR / "performance_by_language.png", "Performance por Idioma"),
        (GRAPH_DIR / "top_10_videos.png", "Top 10 Vídeos Mais Performáticos"),
        (GRAPH_DIR / "growth_trend.png", "Tendência de Crescimento"),
        (GRAPH_DIR / "engagement_distribution.png", "Distribuição de Engajamento"),
        (GRAPH_DIR / "avg_engagement_by_type.png", "Taxa de Engajamento por Tipo")
    ]
    
    # Adicionar todos os gráficos disponíveis (não apenas o primeiro)
    charts_found = []
    for chart_path, chart_title in additional_charts:
        if chart_path.exists():
            charts_found.append((chart_path, chart_title))
    
    if charts_found:
        # Dividir em grupos de 2 para melhor layout
        for i in range(0, len(charts_found), 2):
            elements.append(PageBreak())
            chart_group = charts_found[i:i+2]
            
            if len(chart_group) == 2:
                # Dois gráficos lado a lado
                elements.append(Paragraph(f"📈 {chart_group[0][1]}", h2_style))
                elements.append(Spacer(1, 6))
                chart_images = [
                    Image(chart_group[0][0], width=doc.height/2.3, height=doc.width/2.8),
                    Image(chart_group[1][0], width=doc.height/2.3, height=doc.width/2.8)
                ]
                elements.append(Table([chart_images], colWidths=[doc.height/2.2]*2))
                
                if i + 2 < len(charts_found):
                    elements.append(Spacer(1, 12))
                    elements.append(Paragraph(f"📈 {chart_group[1][1]}", h2_style))
            else:
                # Um gráfico único
                elements.append(Paragraph(f"📈 {chart_group[0][1]}", h2_style))
                elements.append(Image(chart_group[0][0], width=doc.height/1.2, height=doc.width/2.5))
    
    # --- Página Final: Resumo Executivo Completo ---
    elements.append(PageBreak())
    elements.append(Paragraph("📋 Resumo Executivo Completo", h2_style))
    elements.append(Spacer(1, 12))
    
    # Gerar resumo executivo
    exec_summary = generate_executive_summary(df, discrepancies, growth_metrics, validation_report)
    
    # Resumo Executivo
    if exec_summary.get('executivo'):
        elements.append(Paragraph("<b>🎯 Resumo Executivo:</b>", h3_style))
        for item in exec_summary['executivo']:
            elements.append(Paragraph(f"• {item}", body_style))
            elements.append(Spacer(1, 4))
        elements.append(Spacer(1, 12))
    
    # Resumo Quantitativo
    if exec_summary.get('quantitativo'):
        elements.append(Paragraph("<b>📊 Resumo Quantitativo:</b>", h3_style))
        quant_data = exec_summary['quantitativo']
        quant_table_data = [
            ['Métrica', 'Valor'],
            ['Total de Vídeos Publicados', f"{quant_data.get('total_videos', 0):,}"],
            ['Total de Visualizações', f"{quant_data.get('total_views', 0):,}"],
            ['Total de Likes', f"{quant_data.get('total_likes', 0):,}"],
            ['Total de Comentários', f"{quant_data.get('total_comments', 0):,}"],
            ['Média de Views por Vídeo', f"{quant_data.get('avg_views_per_video', 0):,.0f}"],
            ['Taxa Média de Engajamento', f"{quant_data.get('avg_engagement_rate', 0):.2%}"],
            ['Vídeos Pendentes', f"{quant_data.get('pending_videos', 0):,}"],
            ['Envios Fantasmas', f"{quant_data.get('ghost_uploads', 0):,}"],
        ]
        if quant_data.get('avg_views_per_day'):
            quant_table_data.append(['Média de Views por Dia', f"{quant_data['avg_views_per_day']:.1f}"])
        
        quant_table = Table(quant_table_data, colWidths=[doc.width*0.5, doc.width*0.5])
        quant_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1976D2')), ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'), ('ALIGN', (1, 1), (-1, -1), 'RIGHT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'), ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12), ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black), ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#F5F5F5')]),
        ]))
        elements.append(quant_table)
        elements.append(Spacer(1, 12))
    
    # Resumo Qualitativo
    if exec_summary.get('qualitativo'):
        elements.append(Paragraph("<b>💡 Análise Qualitativa:</b>", h3_style))
        for item in exec_summary['qualitativo']:
            elements.append(Paragraph(f"• {item}", body_style))
            elements.append(Spacer(1, 4))
        elements.append(Spacer(1, 12))
    
    # Resumo Técnico
    if exec_summary.get('tecnico'):
        elements.append(Paragraph("<b>🔧 Resumo Técnico:</b>", h3_style))
        for item in exec_summary['tecnico']:
            elements.append(Paragraph(f"• {item}", body_style))
            elements.append(Spacer(1, 4))
    
    doc.build(elements)
    logging.info(f"Relatório de BI v7.6 gerado em: {output_path}")


# --- MÓDULO 5: Função Principal --- #

def main():
    """Função principal para orquestrar todo o fluxo de análise, sincronização e relatório."""
    
    # --- Configuração de Argumentos de Linha de Comando ---
    parser = argparse.ArgumentParser(
        description='Script de BI e Sincronização para Blessed Quiz v7.5',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Exemplos de uso:
  # Apenas gerar relatório (modo padrão)
  python report_generator.py
  
  # Simular todas as ações sem executá-las
  python report_generator.py --dry-run
  
  # Limpar envios falhos e sincronizar banco de dados
  python report_generator.py --clean-failed --sync-db
  
  # Limpar envios bem-sucedidos (preservando .mp3)
  python report_generator.py --clean-success
  
  # Executar todas as ações
  python report_generator.py --clean-failed --clean-success --sync-db --move-confirmed
  
  # Mover vídeos confirmados no YouTube para "Sended"
  python report_generator.py --move-confirmed
  
  # Sincronização completa (recomendado)
  python report_generator.py --sync-db --move-confirmed --clean-failed
  
  # Forçar atualização do cache do YouTube
  python report_generator.py --force-refresh
        """
    )
    parser.add_argument('--dry-run', action='store_true',
                       help='Simula todas as ações sem executá-las')
    parser.add_argument('--clean-failed', action='store_true',
                       help='Remove pastas de envios falhos e reverte registros no banco de dados')
    parser.add_argument('--clean-success', action='store_true',
                       help='Limpa pastas de envios bem-sucedidos (preserva arquivos .mp3)')
    parser.add_argument('--sync-db', action='store_true',
                       help='Sincroniza o banco de dados com dados do YouTube')
    parser.add_argument('--move-confirmed', action='store_true',
                       help='Move vídeos confirmados no YouTube da pasta de geração para "Sended"')
    parser.add_argument('--force-refresh', action='store_true',
                       help='Força atualização do cache do YouTube')
    parser.add_argument('--export-csv', action='store_true',
                       help='Exporta dados para arquivo CSV')
    parser.add_argument('--no-report', action='store_true',
                       help='Não gera o relatório PDF (apenas executa ações de sincronização)')
    
    args = parser.parse_args()
    
    if args.dry_run:
        print("\n" + "="*80)
        print("MODO DRY-RUN ATIVADO: Nenhuma ação será executada, apenas simulada.")
        print("="*80 + "\n")
    
    # --- Etapa 1: Coleta de Dados ---
    youtube_service = get_authenticated_service()
    if not youtube_service:
        print("ERRO: Falha na autenticação com o YouTube. Abortando.")
        sys.exit(1)

    youtube_videos = get_all_channel_videos_with_stats(youtube_service, force_refresh=args.force_refresh)
    
    # Verificar se conseguiu dados do YouTube (pode estar vazio se quota excedida)
    if not youtube_videos and not args.no_report:
        logging.warning("Nenhum dado do YouTube disponível (quota pode estar excedida). Continuando com dados locais apenas.")
        if CACHE_FILE.exists():
            logging.info("Cache disponível será usado para análise parcial.")
    
    local_videos = get_local_sended_videos()

    # --- Etapa 2: Análise e Processamento ---
    discrepancies = analyze_discrepancies(local_videos, youtube_videos)
    
    # --- Etapa 3: Ações de Sincronização e Limpeza ---
    if args.clean_failed:
        pastas_removidas, registros_revertidos = clean_failed_uploads(discrepancies, dry_run=args.dry_run)
        print(f"\n{'[DRY RUN] ' if args.dry_run else ''}Limpeza de envios falhos: {pastas_removidas} pastas removidas, {registros_revertidos} registros revertidos.")
    
    if args.clean_success:
        pastas_processadas = clean_successful_uploads(local_videos, youtube_videos, dry_run=args.dry_run)
        print(f"\n{'[DRY RUN] ' if args.dry_run else ''}Limpeza de envios bem-sucedidos: {pastas_processadas} pastas processadas.")
    
    if args.move_confirmed:
        videos_movidos = move_confirmed_videos_to_sended(local_videos, youtube_videos, dry_run=args.dry_run)
        print(f"\n{'[DRY RUN] ' if args.dry_run else ''}Vídeos confirmados movidos: {videos_movidos} vídeos movidos para 'Sended'.")
    
    # Conectar ao banco de dados (modo leitura/escrita se necessário)
    conn = None
    full_df = pd.DataFrame()
    try:
        if args.sync_db:
            # Modo leitura/escrita para sincronização
            conn = sqlite3.connect(str(DB_PATH))
            sync_database_from_youtube(conn, youtube_videos, dry_run=args.dry_run)
        else:
            # Modo somente leitura para análise
            db_uri = DB_PATH.as_uri() + "?mode=ro"
            conn = sqlite3.connect(db_uri, uri=True)
        
        full_df = get_full_content_dataframe(conn, youtube_videos)
        
        # Exportar CSV se solicitado
        if args.export_csv:
            export_to_csv(full_df)
            
    except Exception as e:
        logging.critical(f"Erro fatal durante a leitura do banco de dados: {e}", exc_info=True)
        print(f"ERRO FATAL: {e}")
        return
    finally:
        if conn: 
            conn.close()

    # --- Etapa 4: Geração de Ativos Visuais e Relatório ---
    if not args.no_report:
        try:
            generate_charts(full_df)
            generate_temporal_charts(full_df)
            
            output_path = "Relatorio_BI_Blessed_Quiz.pdf"
            generate_pdf_report(discrepancies, full_df, output_path, youtube_videos, local_videos, youtube_service)
            # Saída melhorada e profissional
            print(f"\n{'='*80}")
            print(f"{'RELATORIO DE BUSINESS INTELLIGENCE v7.7':^80}")
            print(f"{'='*80}")
            print(f"[OK] Relatorio gerado com sucesso: {output_path}")
            print(f"\n{'-'*80}")
            print(f"{'RESUMO EXECUTIVO':^80}")
            print(f"{'-'*80}")
            
            df_published = full_df[full_df['Status'] == 'Publicado']
            total_videos = len(df_published)
            total_views = int(full_df['view_count'].sum())
            avg_engagement = df_published['taxa_engajamento'].mean() if not df_published.empty else 0
            
            print(f"  • Total de Vídeos Publicados: {total_videos:,}")
            print(f"  • Total de Visualizações: {total_views:,}")
            if not df_published.empty:
                print(f"  • Taxa Média de Engajamento: {avg_engagement:.2%}")
                if 'Tipo' in df_published.columns:
                    top_type = df_published.groupby('Tipo')['view_count'].mean().idxmax()
                    print(f"  • Formato Top Performer: {top_type}")
            
            if discrepancies:
                print(f"\n  [AVISO] ATENCAO: {len(discrepancies)} envios fantasmas encontrados")
                if not args.clean_failed:
                    print(f"     [DICA] Execute '--clean-failed' para limpar automaticamente")
            
            # Validação de dados
            try:
                validation_report = validate_data_quality(full_df, youtube_videos, local_videos)
                quality_score = validation_report['data_quality_score']
                quality_icon = "[OK]" if quality_score >= 80 else "[AVISO]" if quality_score >= 50 else "[ERRO]"
                print(f"\n  {quality_icon} Qualidade dos Dados: {quality_score:.1f}/100")
                
                if validation_report['warnings']:
                    print(f"  [AVISO] Avisos: {len(validation_report['warnings'])} encontrados")
            except Exception as e:
                logging.warning(f"Erro ao validar dados: {e}")
            
            # Próximos passos
            print(f"\n{'-'*80}")
            print(f"{'PROXIMOS PASSOS RECOMENDADOS':^80}")
            print(f"{'-'*80}")
            print(f"  1. Revise o relatório PDF completo para análises detalhadas")
            print(f"  2. Execute '--sync-db --move-confirmed' para sincronização completa")
            print(f"  3. Implemente as estratégias de SEO e crescimento sugeridas")
            print(f"  4. Monitore métricas mensalmente para otimização contínua")
            
            print(f"\n{'='*80}\n")
        except Exception as e:
            logging.error(f"Erro ao gerar o relatório PDF: {e}", exc_info=True)
            error_str = str(e).lower()
            # Não sair com erro se quota estiver excedida (isso é esperado)
            if "quota" in error_str or "quotaexceeded" in error_str:
                logging.warning("Quota excedida detectada. Continuando sem gerar relatório completo.")
                print("AVISO: Quota excedida. Relatório parcial pode estar disponível.")
            else:
            print(f"ERRO: Falha ao gerar o relatório PDF: {e}")
                sys.exit(1)
    else:
        print("\nGeração de relatório PDF desabilitada (--no-report).")

if __name__ == "__main__":
    try:
    main()
    except KeyboardInterrupt:
        print("\n\nOperação cancelada pelo usuário.")
        sys.exit(130)
    except HttpError as e:
        # Verificar se é erro de quota excedida
        if _is_quota_exceeded_error(e):
            logging.warning("Quota excedida detectada no nível principal. Checkpoint salvo para continuar na próxima execução.")
            print("AVISO: Quota do YouTube excedida. Checkpoint salvo. A execução continuará de onde parou na próxima vez.")
            sys.exit(0)  # Sair com código 0 (sucesso) quando quota está excedida
        else:
            logging.critical(f"Erro HTTP não tratado: {e}", exc_info=True)
            print(f"ERRO FATAL: {e}")
            sys.exit(1)
    except Exception as e:
        error_str = str(e).lower()
        # Verificar se é erro relacionado a quota (mesmo que não seja HttpError)
        if "quota" in error_str and ("exceeded" in error_str or "excedida" in error_str):
            logging.warning("Quota excedida detectada no nível principal. Checkpoint salvo para continuar na próxima execução.")
            print("AVISO: Quota do YouTube excedida. Checkpoint salvo. A execução continuará de onde parou na próxima vez.")
            sys.exit(0)  # Sair com código 0 (sucesso) quando quota está excedida
        else:
            logging.critical(f"Erro fatal não tratado: {e}", exc_info=True)
            print(f"ERRO FATAL: {e}")
            sys.exit(1)
