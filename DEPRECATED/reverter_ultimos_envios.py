# -*- coding: utf-8 -*-
"""
Script de Sincronização e Reversão Inteligente para o YouTube Uploader

Autor: Gemini (como um programador Python Sênior)
Versão: 2.0

Funcionalidade:
1.  Conecta-se à API do YouTube para obter uma lista real de vídeos no canal.
2.  Verifica todas as pastas "Sended" definidas na configuração.
3.  Compara os vídeos em "Sended" com os vídeos existentes no canal.
4.  Se um vídeo existe localmente em "Sended", mas não no YouTube, ele é considerado um "envio fantasma".
5.  Para cada "fantasma", o script reverte a operação:
    a. Move os arquivos (vídeo, legenda, etc.) de volta para a pasta de origem.
    b. Limpa o status de "enviado" no banco de dados SQLite.
6.  Gera logs detalhados e saídas no console para auditoria completa.
"""

import sqlite3
import shutil
from pathlib import Path
import logging
import re
import time
from typing import Dict, Any, List, Tuple, Set, Optional

# --- Importações da API do Google ---
import google.oauth2.credentials
import google_auth_oauthlib.flow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from google.auth.transport.requests import Request

# --- CONFIGURAÇÃO CENTRAL ---
# Esta seção deve ser uma cópia exata da configuração do seu script principal para consistência.

# Autenticação e API
CLIENT_SECRETS_FILE = 'client_secret_Enviador_BlessedQUIZ.json'
TOKEN_PICKLE_FILE = 'token.json'
API_SERVICE_NAME = 'youtube'
API_VERSION = 'v3'
SCOPES = ['https://www.googleapis.com/auth/youtube.readonly'] # Apenas leitura é suficiente para este script

# Banco de Dados
DB_PATH = Path(r'G:\Outros computadores\DELL ALIENWARE\python\Blessed_Quiz\GERA SALMOS\Blessed_Quiz.db')

# Estrutura de Tipos de Vídeo (essencial para encontrar as pastas)
VIDEO_TYPES: Dict[str, Dict[str, Any]] = {
    "Quizzes": {
        "db_table": "Quizzes", "db_key_column_psalm": "psalm_number", "db_key_column_verse": "verse_number",
        "languages": {
            "EN-US": {"source_path": Path(r'C:\Medias Blessed Quiz\Shorts\EN-US'), "sended_path": Path(r'C:\Medias Blessed Quiz\Shorts\EN-US\Sended'), "title_template": "#Blessed #Quiz #{psalm_label} {psalm_num} #{verse_label} {verse_num} #Shorts {srt_name_part}", "psalm_label": "Psalm", "verse_label": "Verse"},
            "PT-BR": {"source_path": Path(r'C:\Medias Blessed Quiz\Shorts\PT-BR'), "sended_path": Path(r'C:\Medias Blessed Quiz\Shorts\PT-BR\Sended'), "title_template": "#Blessed #Quiz #{psalm_label} {psalm_num} #{verse_label} {verse_num} #Shorts {srt_name_part}", "psalm_label": "Salmo", "verse_label": "Versículo"},
            "ES-ES": {"source_path": Path(r'C:\Medias Blessed Quiz\Shorts\ES-ES'), "sended_path": Path(r'C:\Medias Blessed Quiz\Shorts\ES-ES\Sended'), "title_template": "#Blessed #Quiz #{psalm_label} {psalm_num} #{verse_label} {verse_num} #Shorts {srt_name_part}", "psalm_label": "Salmo", "verse_label": "Versículo"},
        }
    },
    "Shorts_Salmos": {
        "db_table": "Psalms", "db_key_column_psalm": "psalm_number", "db_key_column_verse": "verse_number",
        "languages": {
            "EN-US": {"source_path": Path(r'C:\Medias Blessed Quiz\Shorts Salmos\Portrait\EN-US'), "sended_path": Path(r'C:\Medias Blessed Quiz\Shorts Salmos\Portrait\EN-US\Sended'), "title_template": "#Blessed #ShortsPSalms #{psalm_label} {psalm_num} #{verse_label} {verse_num} #Shorts {srt_name_part}", "psalm_label": "Psalm", "verse_label": "Verse"},
            "PT-BR": {"source_path": Path(r'C:\Medias Blessed Quiz\Shorts Salmos\Portrait\PT-BR'), "sended_path": Path(r'C:\Medias Blessed Quiz\Shorts Salmos\Portrait\PT-BR\Sended'), "title_template": "#Blessed #ShortsSalmos #{psalm_label} {psalm_num} #{verse_label} {verse_num} #Shorts {srt_name_part}", "psalm_label": "Salmo", "verse_label": "Versículo"},
            "ES-ES": {"source_path": Path(r'C:\Medias Blessed Quiz\Shorts Salmos\Portrait\ES-ES'), "sended_path": Path(r'C:\Medias Blessed Quiz\Shorts Salmos\Portrait\ES-ES\Sended'), "title_template": "#Blessed #ShortsSalmos #{psalm_label} {psalm_num} #{verse_label} {verse_num} #Shorts {srt_name_part}", "psalm_label": "Salmo", "verse_label": "Versículo"},
        }
    },
    "Long_Psalms": {
        "db_table": "Psalms_Long", "db_key_column_psalm": "psalm_number", "db_key_column_verse": None,
        "languages": {
            "EN-US": {"source_path": Path(r'C:\Medias Blessed Quiz\Shorts Salmos\Landscape\EN-US'), "sended_path": Path(r'C:\Medias Blessed Quiz\Shorts Salmos\Landscape\EN-US\Sended'), "title_template": "Psalm {psalm_num} - Complete Psalm with Narration | Word of God", "psalm_label": "Psalm"},
            "PT-BR": {"source_path": Path(r'C:\Medias Blessed Quiz\Shorts Salmos\Landscape\PT-BR'), "sended_path": Path(r'C:\Medias Blessed Quiz\Shorts Salmos\Landscape\PT-BR\Sended'), "title_template": "Salmo {psalm_num} - Salmo Completo com Narração | Palavra de Deus", "psalm_label": "Salmo"},
            "ES-ES": {"source_path": Path(r'C:\Medias Blessed Quiz\Shorts Salmos\Landscape\ES-ES'), "sended_path": Path(r'C:\Medias Blessed Quiz\Shorts Salmos\Landscape\ES-ES\Sended'), "title_template": "Salmo {psalm_num} - Salmo Completo con Narración | Palabra de Dios", "psalm_label": "Salmo"},
        }
    }
}

# --- CONFIGURAÇÃO DE LOGGING ---
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - [%(funcName)s:%(lineno)d] - %(message)s',
    handlers=[
        logging.FileHandler("reversao_inteligente.log", mode='w', encoding='utf-8'),
        logging.StreamHandler()
    ]
)

# --- FUNÇÕES DA API DO YOUTUBE ---

def get_authenticated_service() -> Optional[build]:
    """Autentica o usuário e retorna um objeto de serviço do YouTube."""
    credentials = None
    token_path = Path(TOKEN_PICKLE_FILE)
    secrets_path = Path(CLIENT_SECRETS_FILE)

    logging.info("Tentando autenticar com a API do YouTube...")
    if not secrets_path.is_file():
        logging.critical(f"Arquivo de segredos do cliente OAuth não encontrado: {CLIENT_SECRETS_FILE}")
        return None

    if token_path.exists():
        logging.info(f"Carregando credenciais do arquivo: {token_path}")
        credentials = google.oauth2.credentials.Credentials.from_authorized_user_file(str(token_path), SCOPES)

    if not credentials or not credentials.valid:
        if credentials and credentials.expired and credentials.refresh_token:
            logging.info("Credenciais expiradas, tentando atualizar...")
            try:
                credentials.refresh(Request())
                logging.info("Credenciais atualizadas com sucesso.")
            except Exception as e:
                logging.warning(f"Não foi possível atualizar o token: {e}. Requer nova autenticação.")
                token_path.unlink(missing_ok=True)
                credentials = None
        
        if not credentials:
            logging.info("Iniciando fluxo de autenticação do zero.")
            flow = google_auth_oauthlib.flow.InstalledAppFlow.from_client_secrets_file(str(secrets_path), SCOPES)
            print("\n*** AÇÃO NECESSÁRIA ***")
            print("Uma janela do navegador será aberta para autenticação.")
            print("Por favor, autorize o aplicativo com a conta CORRETA do YouTube.")
            credentials = flow.run_local_server(port=0)
        
        logging.info(f"Salvando novas credenciais em: {token_path}")
        with token_path.open('w') as token_file:
            token_file.write(credentials.to_json())

    logging.info("Serviço do YouTube autenticado e construído com sucesso.")
    return build(API_SERVICE_NAME, API_VERSION, credentials=credentials)

def get_all_channel_video_titles(youtube: build) -> Set[str]:
    """Busca todos os títulos de vídeos do canal autenticado."""
    logging.info("Buscando todos os vídeos do canal. Isso pode levar alguns minutos...")
    all_titles = set()
    try:
        # Pega o ID do canal autenticado
        request = youtube.channels().list(part="contentDetails", mine=True)
        response = request.execute()
        uploads_playlist_id = response["items"][0]["contentDetails"]["relatedPlaylists"]["uploads"]

        next_page_token = None
        while True:
            request = youtube.playlistItems().list(
                part="snippet",
                playlistId=uploads_playlist_id,
                maxResults=50, # Máximo permitido por página
                pageToken=next_page_token
            )
            response = request.execute()

            for item in response.get("items", []):
                title = item["snippet"]["title"]
                all_titles.add(title)
            
            next_page_token = response.get("nextPageToken")
            logging.info(f"  ... {len(all_titles)} títulos de vídeos encontrados até agora.")
            if not next_page_token:
                break
            time.sleep(0.5) # Cortesia com a API

    except HttpError as e:
        logging.error(f"Erro HTTP ao buscar vídeos do canal: {e}")
        return set()
    except Exception as e:
        logging.error(f"Erro inesperado ao buscar vídeos do canal: {e}", exc_info=True)
        return set()

    logging.info(f"Busca concluída. Total de {len(all_titles)} títulos de vídeos únicos encontrados no canal.")
    return all_titles

# --- FUNÇÕES DE LÓGICA DE REVERSÃO ---

def reconstruct_title(folder_name: str, lang_config: Dict[str, Any]) -> str:
    """Reconstrói o título do vídeo com base no nome da pasta."""
    psalm_num, verse_num = None, None
    
    # Lógica para Shorts e Quizzes (ex: '27_10')
    parts = folder_name.split('_')
    if len(parts) == 2 and parts[0].isdigit() and parts[1].isdigit():
        psalm_num = parts[0]
        verse_num = parts[1]
    
    # Lógica para Long_Psalms (ex: 'VideoLongo_119')
    match = re.match(r"VideoLongo_(\d+)", folder_name, re.IGNORECASE)
    if match:
        psalm_num = match.group(1)

    if not psalm_num:
        return "" # Não foi possível extrair informações

    replacements = {
        "psalm_label": lang_config.get("psalm_label", ""),
        "psalm_num": psalm_num,
        "verse_label": lang_config.get("verse_label", ""),
        "verse_num": verse_num if verse_num is not None else "",
        "srt_name_part": "" # Ignorado para a verificação
    }
    
    title_template = lang_config.get("title_template", "")
    # Remove a parte do {srt_name_part} que não podemos adivinhar
    title_template = title_template.replace("{srt_name_part}", "").strip()
    
    try:
        title = title_template.format(**replacements)
        # Trunca o título para 100 caracteres, como o uploader faz
        return title[:100]
    except KeyError:
        return ""

def reverse_upload(conn: sqlite3.Connection, video_type: str, lang: str, folder_name: str):
    """Executa a reversão para um item fantasma identificado."""
    logging.info(f"--- REVERTENDO: Tipo={video_type}, Idioma={lang}, Pasta={folder_name} ---")

    try:
        type_config = VIDEO_TYPES[video_type]
        lang_config = type_config["languages"][lang]

        source_path_base = lang_config['source_path']
        sended_path_base = lang_config['sended_path']

        sent_folder = sended_path_base / folder_name
        original_folder = source_path_base / folder_name

        if not sent_folder.is_dir():
            logging.warning(f"AVISO: Pasta de enviados '{sent_folder}' não encontrada. Pode já ter sido revertida. Pulando.")
            return

        # 1. Mover arquivos de volta
        logging.info(f"Movendo arquivos de '{sent_folder}' para '{original_folder}'")
        original_folder.mkdir(parents=True, exist_ok=True)
        files_in_folder = list(sent_folder.iterdir())
        if not files_in_folder:
            logging.warning(f"Pasta '{sent_folder}' está vazia. Removendo-a.")
        else:
            for f in files_in_folder:
                shutil.move(str(f), str(original_folder / f.name))
                logging.info(f"  -> Arquivo '{f.name}' movido com sucesso.")
        
        # 2. Remover pasta de enviados vazia
        shutil.rmtree(str(sent_folder))
        logging.info(f"Pasta de enviados '{sent_folder}' removida com sucesso.")

        # 3. Limpar o banco de dados
        psalm_num, verse_num = None, None
        parts = folder_name.split('_')
        if len(parts) == 2 and parts[0].isdigit() and parts[1].isdigit():
            psalm_num, verse_num = parts[0], parts[1]
        match = re.match(r"VideoLongo_(\d+)", folder_name, re.IGNORECASE)
        if match:
            psalm_num = match.group(1)

        if not psalm_num:
            logging.error(f"Não foi possível extrair Salmo/Verso da pasta '{folder_name}' para limpar o DB.")
            return

        cursor = conn.cursor()
        table_name = type_config['db_table']
        psalm_col = type_config['db_key_column_psalm']
        verse_col = type_config.get('db_key_column_verse')

        if verse_col:
            query = f"UPDATE {table_name} SET dt_envio_youtube = NULL, hr_envio_youtube = NULL WHERE {psalm_col} = ? AND {verse_col} = ?"
            params = (psalm_num, verse_num)
        else: # Long_Psalms
            query = f"UPDATE {table_name} SET dt_envio_youtube = NULL, hr_envio_youtube = NULL, video_id_youtube = NULL WHERE {psalm_col} = ? AND language_code = ?"
            params = (psalm_num, lang) 
        
        cursor.execute(query, params)
        conn.commit()
        if cursor.rowcount > 0:
            logging.info(f"SUCESSO: Registro no DB para '{folder_name}' foi limpo.")
        else:
            logging.warning(f"AVISO: Nenhum registro encontrado no DB para '{folder_name}' para limpar. Pode já ter sido limpo.")

    except Exception as e:
        logging.critical(f"ERRO CRÍTICO durante a reversão para '{folder_name}': {e}", exc_info=True)

# --- FUNÇÃO PRINCIPAL ---

def main():
    """Orquestra o processo de sincronização e reversão."""
    logging.info("="*80)
    logging.info("INICIANDO SCRIPT DE SINCRONIZAÇÃO E REVERSÃO INTELIGENTE (v2.0)")
    logging.info("="*80)

    # 1. Autenticar e obter serviço do YouTube
    youtube_service = get_authenticated_service()
    if not youtube_service:
        logging.critical("Falha na autenticação com o YouTube. O script não pode continuar.")
        return

    # 2. Obter todos os títulos de vídeo do canal
    channel_titles = get_all_channel_video_titles(youtube_service)
    if not channel_titles:
        logging.warning("Nenhum vídeo encontrado no canal ou falha na busca. Não é possível comparar com segurança. Abortando.")
        return

    ghost_uploads = []

    # 3. Auditar pastas "Sended"
    logging.info("\n" + "-"*80)
    logging.info("FASE DE AUDITORIA: Verificando pastas 'Sended' contra os vídeos do canal...")
    print("\nFASE DE AUDITORIA: Verificando pastas 'Sended'...")

    for video_type, type_config in VIDEO_TYPES.items():
        for lang, lang_config in type_config["languages"].items():
            sended_path = lang_config.get("sended_path")
            if not sended_path or not sended_path.is_dir():
                continue
            
            logging.info(f"Analisando: {sended_path}")
            for item in sended_path.iterdir():
                if not item.is_dir():
                    continue
                
                folder_name = item.name
                reconstructed_title = reconstruct_title(folder_name, lang_config)

                if not reconstructed_title:
                    logging.warning(f"  - Não foi possível reconstruir o título para a pasta '{folder_name}'. Pulando.")
                    continue

                # 4. Comparar e identificar fantasmas
                if reconstructed_title not in channel_titles:
                    logging.warning(f"  -> FANTASMA ENCONTRADO! O vídeo para a pasta '{folder_name}' está em 'Sended', mas não no YouTube.")
                    print(f"  [FANTASMA ENCONTRADO] Pasta: {folder_name} (Tipo: {video_type}, Idioma: {lang})")
                    ghost_uploads.append((video_type, lang, folder_name))
                else:
                    logging.info(f"  - OK: O vídeo para a pasta '{folder_name}' existe no YouTube.")

    # 5. Executar reversão
    logging.info("\n" + "-"*80)
    logging.info("FASE DE REVERSÃO: Processando envios fantasmas encontrados...")
    print("\nFASE DE REVERSÃO: Processando envios fantasmas...")

    if not ghost_uploads:
        logging.info("Nenhum envio fantasma encontrado. O sistema está sincronizado.")
        print("Nenhum envio fantasma encontrado. Tudo certo!")
    else:
        logging.info(f"Total de {len(ghost_uploads)} envios fantasmas para reverter.")
        print(f"Total de {len(ghost_uploads)} envios fantasmas para reverter.")
        
        db_conn = None
        try:
            db_conn = sqlite3.connect(DB_PATH)
            for ghost in ghost_uploads:
                reverse_upload(db_conn, *ghost)
                print("-" * 40)
        except sqlite3.Error as e:
            logging.critical(f"Falha ao conectar ou operar o banco de dados: {e}")
        finally:
            if db_conn:
                db_conn.close()
                logging.info("Conexão com o banco de dados fechada.")

    logging.info("="*80)
    logging.info("SCRIPT DE SINCRONIZAÇÃO E REVERSÃO CONCLUÍDO")
    logging.info("="*80)
    print("\nScript concluído.")

if __name__ == "__main__":
    main()