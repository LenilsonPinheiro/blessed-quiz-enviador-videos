# -*- coding: utf-8 -*-
"""
⚠️ AVISO OBRIGATÓRIO PARA IAs E DESENVOLVEDORES ⚠️

ANTES DE QUALQUER MODIFICAÇÃO NESTE ARQUIVO, VOCÊ DEVE LER:
- AVISOS_OBRIGATORIOS_IA.md (obrigatório)

Este arquivo faz parte do sistema integrado Blessed Quiz.
Qualquer modificação deve considerar impacto em outros componentes.
"""

import os
import random
import sys
import time
import logging
import re
import sqlite3
import shutil
from pathlib import Path
from typing import Optional, Tuple, List, Dict, Any
from datetime import datetime, timedelta, date, timezone

import tweepy

# --- X (Twitter) API Configuration ---
CONSUMER_KEY = "DpitJkLcqtVZFd2mxSrJxiHjq"
CONSUMER_SECRET = "K1hwBEBbpYwoSOmfEOBVlspPcTivCebjoccY3hw6q0VVCDIiIH"
ACCESS_TOKEN = "1927063380268916738-j40ImGlCQiYkFOnSXVgvHEWhbQ6Wjn"
ACCESS_TOKEN_SECRET = "4HI95BJZL9SvDHTwHiB2HfZg66S0pQJIj08V3roqQetA1"
BEARER_TOKEN = "AAAAAAAAAAAAAAAAAAAAAKi%2FsQEAAAAA7Yf%2BXc7nQZ8E2F0YAbAdqGpFAlY%3DDRsYk1gQzRzOEPlTOkPzV2Lkt3aIMprE2F2YQkZ1Vq0g2YkZ0Q" # If using API v2 client extensively

# --- Database Configuration ---
DB_PATH = Path(r'G:\Outros computadores\DELL ALIENWARE\python\Blessed_Quiz\GERA SALMOS\Blessed_Quiz.db')
DB_TABLE_QUIZZES = 'Quizzes'
DB_COLUMN_SENT_X = 'dt_envio_X' # New column for X send date
DB_COLUMN_HOUR_SENT_X = 'hr_envio_X'  # New column for X send hour
DB_COLUMN_SENT_YOUTUBE = 'dt_envio_youtube' # Column for YouTube send date
DB_KEY_COLUMN_PSALM = 'psalm_number'
DB_KEY_COLUMN_VERSE = 'verse_number'

# --- Video File Selection ---
ALLOWED_VIDEO_EXTENSIONS = ('.mp4',) # Twitter has specific format/size limits, .mp4 is safest

# --- Language Specific Configuration for X ---
LANGUAGES_X: Dict[str, Dict[str, Any]] = {
    "PT-BR": {
        "source_path": Path(r"D:\Medias Blessed Quiz\Shorts\PT-BR\Sended"),
        "tweet_template": "Confira nosso novo vídeo Blessed Quiz! {psalm_label} {psalm_num}, {verse_label} {verse_num}. Uma bênção para o seu dia! 🙏📖\n\n{hashtags_generated}\n\nSe você acredita no que faço, compartilha, apoia, comenta!",
        "base_hashtags": ["#BlessedQuiz", "#Biblia", "#QuizBiblico", "#PalavraDeDeus", "#VersiculoDoDia", "#ShortsCristaos"],
        "psalm_label": "Salmo",
        "verse_label": "Versículo",
    },
    "EN-US": {
        "source_path": Path(r"D:\Medias Blessed Quiz\Shorts\EN-US\Sended"),
        "tweet_template": "Check out our new Blessed Quiz video! {psalm_label} {psalm_num}, {verse_label} {verse_num}. A blessing for your day! 🙏📖\n\n{hashtags_generated}\n\nIf you believe in what I do, share, support, comment!",
        "base_hashtags": ["#BlessedQuiz", "#Bible", "#BibleQuiz", "#WordOfGod", "#VerseOfTheDay", "#ChristianShorts"],
        "psalm_label": "Psalm",
        "verse_label": "Verse",
    }
}

# ------------------------------------------------------------------------------------------- Scheduling Configuration for X ------------------------------------------------------------------------------------------- 
ENABLE_SCHEDULING_X = False # If True, uses SCHEDULE_TIMES_X_HHMMSS to schedule posts. if False, uses SEND_NOW_X.
SEND_NOW_X = True # If True, ignores SCHEDULE_TIMES_X_HHMMSS and posts immediately.
SCHEDULE_TIMES_X_HHMMSS = ["10:00:00", "18:00:00", "02:00:00"] # Target times for the 3 batches
SCHEDULE_BASE_DATETIME_ISO_X = "2024-04-27T07:00:00-03:00" # Example: Start at 7 AM BRT
START_SCHEDULING_AFTER_LAST_POST_X = True

# Maximum number of videos to post to X in a single script run.
# This will now dictate the target number of posts, adjusted to be even.
# MAX_POSTS_PER_RUN_X = 18 # Set to 0 for no limit, or a positive integer. Remember the daily limit is 15 posts per day.
MAX_POSTS_PER_RUN_X = 18
# ----------------------------------------------------------------------------------------- END of Scheduling Configuration for X ------------------------------------------------------------------------------------------- 
# --- Logging Configuration ---
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s [%(funcName)s:%(lineno)d] - %(message)s',
    handlers=[
        logging.FileHandler("twitter_uploader.log", encoding='utf-8'),
        logging.StreamHandler()
    ]
)

def format_duration_minutes_seconds(total_seconds: float) -> str:
    """Formats a duration in seconds into a string with minutes and seconds."""
    if total_seconds < 0:
        total_seconds = 0
    minutes = int(total_seconds // 60)
    seconds = total_seconds % 60
    return f"{minutes} minute(s) and {seconds:.2f} seconds"


# --- Database Helper Functions ---
def connect_db(db_path: Path) -> Optional[sqlite3.Connection]:
    logging.info(f"Attempting to connect to database: {db_path}")
    if not db_path.is_file():
        logging.error(f"Database file not found at: {db_path}")
        return None
    try:
        conn = sqlite3.connect(db_path)
        conn.row_factory = sqlite3.Row
        logging.info("Database connection successful.")
        return conn
    except sqlite3.Error as e:
        logging.error(f"Database connection failed: {e}", exc_info=True)
        return None

def initialize_db_x(conn: sqlite3.Connection):
    """Initializes the database for X, ensuring required columns exist."""
    logging.info(f"Initializing database for X: Checking for required columns in '{DB_TABLE_QUIZZES}' table.")
    try:
        cursor = conn.cursor()
        cursor.execute(f"SELECT name FROM sqlite_master WHERE type='table' AND name='{DB_TABLE_QUIZZES}';")
        if not cursor.fetchone():
            logging.error(f"Database table '{DB_TABLE_QUIZZES}' not found. Cannot proceed.")
            return

        cursor.execute(f"PRAGMA table_info({DB_TABLE_QUIZZES});")
        columns = [info[1] for info in cursor.fetchall()]
        
        columns_to_ensure = {
            DB_COLUMN_SENT_X: "TEXT",
            DB_COLUMN_HOUR_SENT_X: "TEXT",
            "dt_falha_X": "TEXT"  # Nova coluna para rastrear falhas
        }

        for col_name, col_type in columns_to_ensure.items():
            if col_name not in columns:
                logging.warning(f"Column '{col_name}' not found in table '{DB_TABLE_QUIZZES}'. Creating it.")
                cursor.execute(f"ALTER TABLE {DB_TABLE_QUIZZES} ADD COLUMN {col_name} {col_type};")
                logging.info(f"Column '{col_name}' created successfully.")
            else:
                logging.info(f"Column '{col_name}' already exists.")
        
        conn.commit()
    except sqlite3.Error as e:
        logging.error(f"Database initialization for X failed: {e}", exc_info=True)


def get_unsent_quizzes_for_x(conn: sqlite3.Connection) -> List[Dict[str, Any]]:
    """Fetches quizzes not yet sent to X (and not failed) and already sent to YouTube."""
    unsent = []
    logging.info(f"Fetching quizzes for X (not sent, not failed, and sent to YouTube).")
    try:
        cursor = conn.cursor()
        
        # Check for required columns
        cursor.execute(f"PRAGMA table_info({DB_TABLE_QUIZZES});")
        columns_in_db = [info[1] for info in cursor.fetchall()]
        required_cols = [DB_KEY_COLUMN_PSALM, DB_KEY_COLUMN_VERSE, DB_COLUMN_SENT_YOUTUBE, DB_COLUMN_SENT_X, "dt_falha_X"]
        if not all(col in columns_in_db for col in required_cols):
            logging.error(f"One or more required columns not found in '{DB_TABLE_QUIZZES}'. Cannot fetch quizzes for X.")
            return []

        # Build the robust query
        query = f"""
            SELECT "{DB_KEY_COLUMN_PSALM}", "{DB_KEY_COLUMN_VERSE}"
            FROM {DB_TABLE_QUIZZES}
            WHERE 
                ("{DB_COLUMN_SENT_X}" IS NULL OR "{DB_COLUMN_SENT_X}" = '')
                AND ("dt_falha_X" IS NULL OR "dt_falha_X" = '')
                AND ("{DB_COLUMN_SENT_YOUTUBE}" IS NOT NULL AND "{DB_COLUMN_SENT_YOUTUBE}" != '')
        """
        cursor.execute(query)
        rows = cursor.fetchall()
        for row in rows:
            unsent.append(dict(row))
        logging.info(f"Found {len(unsent)} quizzes meeting criteria for X.")
    except sqlite3.Error as e:
        logging.error(f"Error fetching unsent quizzes for X: {e}", exc_info=True)
    return unsent

def mark_quiz_as_sent_to_x(conn: sqlite3.Connection, psalm_num: str, verse_num: str, send_datetime_iso: str):
    send_date_ddmmyyyy: str
    send_time_hhmmss: str
    try:
        dt_object = datetime.fromisoformat(send_datetime_iso)
        send_date_ddmmyyyy = dt_object.strftime("%d/%m/%Y")
        send_time_hhmmss = dt_object.strftime("%H:%M:%S")
    except ValueError:
        logging.error(f"Could not parse ISO datetime string '{send_datetime_iso}' for DB. Storing date as is, time will be empty/fallback.")
        send_date_ddmmyyyy = send_datetime_iso
        send_time_hhmmss = ""

    logging.info(f"Marking quiz Psalm {psalm_num}, Verse {verse_num} as sent to X on {send_date_ddmmyyyy} at {send_time_hhmmss}.")
    try:
        cursor = conn.cursor()
        query = f"""
            UPDATE {DB_TABLE_QUIZZES}
            SET 
                "{DB_COLUMN_SENT_X}" = ?,
                "{DB_COLUMN_HOUR_SENT_X}" = ?
            WHERE 
                "{DB_KEY_COLUMN_PSALM}" = ? AND "{DB_KEY_COLUMN_VERSE}" = ?
        """
        cursor.execute(query, (send_date_ddmmyyyy, send_time_hhmmss, psalm_num, verse_num))
        conn.commit()
        if cursor.rowcount > 0:
            logging.info(f"Successfully marked Psalm {psalm_num}, Verse {verse_num} as sent to X (date and hour).")
        else:
            logging.warning(f"No quiz found for Psalm {psalm_num}, Verse {verse_num} to mark as sent to X.")
    except sqlite3.Error as e:
        logging.error(f"SQLite error marking quiz Psalm {psalm_num}, Verse {verse_num} as sent to X: {e}", exc_info=True)
        conn.rollback()

def mark_quiz_as_failed_on_x(conn: sqlite3.Connection, psalm_num: str, verse_num: str):
    """Marks a quiz as failed for X upload to prevent retries."""
    failure_date = datetime.now().strftime("%d/%m/%Y")
    logging.warning(f"Marking quiz Psalm {psalm_num}, Verse {verse_num} as FAILED for X on {failure_date}.")
    try:
        cursor = conn.cursor()
        query = f"""
            UPDATE {DB_TABLE_QUIZZES}
            SET dt_falha_X = ?
            WHERE 
                "{DB_KEY_COLUMN_PSALM}" = ? AND "{DB_KEY_COLUMN_VERSE}" = ?
        """
        cursor.execute(query, (failure_date, psalm_num, verse_num))
        conn.commit()
        if cursor.rowcount > 0:
            logging.info(f"Successfully marked Psalm {psalm_num}, Verse {verse_num} as FAILED for X.")
        else:
            logging.warning(f"No quiz found for Psalm {psalm_num}, Verse {verse_num} to mark as FAILED for X.")
    except sqlite3.Error as e:
        logging.error(f"SQLite error marking quiz Psalm {psalm_num}, Verse {verse_num} as FAILED for X: {e}", exc_info=True)
        conn.rollback()

def get_latest_post_time_x_from_db(conn: sqlite3.Connection) -> Optional[datetime]:
    logging.info(f"Fetching latest post time for X from database column '{DB_COLUMN_SENT_X}' (expected format DD/MM/AAAA).")
    latest_date_obj: Optional[date] = None
    try:
        cursor = conn.cursor()
        query = f"SELECT DISTINCT {DB_COLUMN_SENT_X} FROM {DB_TABLE_QUIZZES} WHERE {DB_COLUMN_SENT_X} IS NOT NULL AND {DB_COLUMN_SENT_X} != '';"
        cursor.execute(query)
        results = cursor.fetchall()
        
        if not results:
            logging.info("No previous post times found in DB for X.")
            return None

        parsed_dates = []
        for row in results:
            date_str = row[0]
            try:
                parsed_date = datetime.strptime(date_str, "%d/%m/%Y").date()
                parsed_dates.append(parsed_date)
            except ValueError:
                logging.warning(f"Could not parse date string '{date_str}' from DB (expected DD/MM/AAAA). Skipping this entry.")
        
        if not parsed_dates:
            logging.info("No validly formatted post dates found in DB for X after parsing.")
            return None
            
        latest_date_obj = max(parsed_dates)
        logging.info(f"Latest parsed post date from DB for X: {latest_date_obj.strftime('%d/%m/%Y')}")
        return datetime.combine(latest_date_obj, datetime.min.time(), tzinfo=timezone.utc)
    except sqlite3.Error as e:
        logging.error(f"Error fetching latest post time for X from DB: {e}", exc_info=True)
        return None
    except Exception as e:
        logging.error(f"Unexpected error in get_latest_post_time_x_from_db: {e}", exc_info=True)
        return None

# --- Network and Retry Utilities ---
def check_network_connectivity(host: str = "api.twitter.com", port: int = 443, timeout: int = 5) -> bool:
    """
    Verifica conectividade com um host específico.
    Retorna True se conseguir conectar, False caso contrário.
    """
    try:
        import socket
        socket.create_connection((host, port), timeout=timeout)
        logging.debug(f"Network connectivity check passed for {host}:{port}")
        return True
    except OSError as e:
        logging.warning(f"Network connectivity check failed for {host}:{port}: {e}")
        return False
    except Exception as e:
        logging.warning(f"Unexpected error during connectivity check: {e}")
        return False

def retry_with_backoff(max_retries: int = 3, base_delay: float = 1.0, max_delay: float = 60.0, 
                       retryable_exceptions: tuple = (ConnectionError, TimeoutError, tweepy.TweepyException)):
    """
    Decorator para retry com backoff exponencial.
    """
    def decorator(func):
        from functools import wraps
        @wraps(func)
        def wrapper(*args, **kwargs):
            last_exception = None
            for attempt in range(max_retries):
                try:
                    return func(*args, **kwargs)
                except retryable_exceptions as e:
                    last_exception = e
                    if attempt == max_retries - 1:
                        # Última tentativa, re-raise
                        raise
                    
                    # Calcular delay com backoff exponencial
                    delay = min(base_delay * (2 ** attempt), max_delay)
                    error_type = type(e).__name__
                    logging.warning(
                        f"Erro de conexão/rede (tentativa {attempt+1}/{max_retries}) em {func.__name__}: "
                        f"{error_type}: {e}. Aguardando {delay:.2f}s antes de retentar..."
                    )
                    time.sleep(delay)
                except Exception as e:
                    # Erros não relacionados a rede, re-raise imediatamente
                    raise
            # Não deveria chegar aqui, mas por segurança
            if last_exception:
                raise last_exception
        return wrapper
    return decorator

# --- X (Twitter) Helper Functions ---
@retry_with_backoff(max_retries=3, base_delay=2.0, max_delay=30.0)
def authenticate_twitter_v1() -> Optional[tweepy.API]:
    try:
        logging.info("Authenticating with Twitter API v1.1 (OAuth 1.0a)...")
        auth = tweepy.OAuth1UserHandler(CONSUMER_KEY, CONSUMER_SECRET, ACCESS_TOKEN, ACCESS_TOKEN_SECRET)
        api_v1 = tweepy.API(auth, wait_on_rate_limit=True)

        # Set a browser-like User-Agent to avoid being blocked by Cloudflare
        api_v1.session.headers['User-Agent'] = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/99.0.4844.88 Safari/537.36'

        api_v1.verify_credentials()
        logging.info("Twitter API v1.1 authentication successful.")
        return api_v1
    except tweepy.TweepyException as e:
        logging.error(f"Twitter API v1.1 authentication failed: {e}", exc_info=True)
        return None

@retry_with_backoff(max_retries=3, base_delay=2.0, max_delay=30.0)
def authenticate_twitter_v2() -> Optional[tweepy.Client]:
    try:
        logging.info("Authenticating with Twitter API v2...")
        client_v2 = tweepy.Client(
            bearer_token=BEARER_TOKEN,
            consumer_key=CONSUMER_KEY,
            consumer_secret=CONSUMER_SECRET,
            access_token=ACCESS_TOKEN,
            access_token_secret=ACCESS_TOKEN_SECRET,
            wait_on_rate_limit=True
        )
        me = client_v2.get_me()
        if me.data:
            logging.info(f"Twitter API v2 authentication successful (User ID: {me.data.id}).")
            return client_v2
        else:
            logging.error(f"Twitter API v2 authentication test failed: {me.errors}")
            return None
    except (ConnectionError, TimeoutError) as e:
        logging.error(f"Network error during Twitter API v2 authentication: {e}")
        raise  # Re-raise para ser tratado pelo decorator
    except tweepy.TweepyException as e:
        # Verificar se é erro de rede
        if hasattr(e, 'response') and e.response is not None:
            if isinstance(e.response, Exception):
                if isinstance(e.response, (ConnectionError, TimeoutError)):
                    raise  # Re-raise para ser tratado pelo decorator
        logging.error(f"Twitter API v2 authentication failed: {e}", exc_info=True)
        return None
    except Exception as e:
        logging.error(f"Unexpected error during Twitter API v2 authentication: {e}", exc_info=True)
        return None

def find_eligible_video_for_x(lang_config: Dict[str, Any], unsent_quizzes: List[Dict[str, Any]]) -> Optional[Tuple[Path, str, str, str]]:
    source_path = lang_config["source_path"]
    logging.info(f"Scanning for eligible videos in {source_path} for language {lang_config.get('psalm_label', 'N/A')}")
    eligible_videos_found = []
    if not source_path.is_dir():
        logging.error(f"Source path {source_path} does not exist or is not a directory.")
        return None

    disk_subfolders = [d for d in source_path.iterdir() if d.is_dir()]
    unsent_psalm_verse_set = {f"{quiz[DB_KEY_COLUMN_PSALM]}_{quiz[DB_KEY_COLUMN_VERSE]}" for quiz in unsent_quizzes}

    for subfolder_path in disk_subfolders:
        quiz_subfolder_name = subfolder_path.name
        try:
            parts = quiz_subfolder_name.split('_')
            if len(parts) == 2 and parts[0].isdigit() and parts[1].isdigit():
                current_psalm, current_verse = parts[0], parts[1]
                if f"{current_psalm}_{current_verse}" in unsent_psalm_verse_set:
                    for ext in ALLOWED_VIDEO_EXTENSIONS:
                        videos_in_subfolder = list(subfolder_path.glob(f'*{ext}'))
                        if videos_in_subfolder:
                            eligible_videos_found.append(
                                (random.choice(videos_in_subfolder), quiz_subfolder_name, current_psalm, current_verse)
                            )
                            break 
            else:
                logging.debug(f"Subfolder {quiz_subfolder_name} does not match psalm_verse pattern.")
        except Exception as e:
            logging.warning(f"Could not parse subfolder name {quiz_subfolder_name}: {e}")
            
    if not eligible_videos_found:
        logging.info(f"No eligible, unsent videos found in {source_path} matching DB records.")
        return None
    return random.choice(eligible_videos_found)

def format_tweet_text_for_x(
    template: str,
    psalm_label: str, psalm_num: str,
    verse_label: str, verse_num: str, base_hashtags: List[str]
) -> str:
    specific_hashtags = [
        f"#{psalm_label.replace(' ', '')}{psalm_num}",
        f"#{verse_label.replace(' ', '')}{verse_num}"
    ]
    all_hashtags = list(set(base_hashtags + specific_hashtags))
    hashtags_generated = " ".join(all_hashtags)
    replacements = {
        "psalm_label": psalm_label, "psalm_num": psalm_num,
        "verse_label": verse_label, "verse_num": verse_num,
        "hashtags_generated": hashtags_generated
    }
    tweet = template.format(**replacements)
    if len(tweet) > 280:
        logging.warning(f"Generated tweet is > 280 chars ({len(tweet)}). Truncating.")
        allowed_len = 280 - len("... ") - len(hashtags_generated)
        tweet = tweet[:allowed_len] + "... " + hashtags_generated
    return tweet

def validate_video_for_x(video_path: Path) -> Tuple[bool, str]:
    """
    Valida vídeo antes do upload para X/Twitter.
    Retorna (is_valid, error_message)
    """
    # 1. Verificar existência
    if not video_path.exists():
        return False, "Arquivo não encontrado"
    
    if not video_path.is_file():
        return False, "Caminho não é um arquivo"
    
    # 2. Verificar tamanho (X tem limite de 512MB para vídeos)
    file_size = video_path.stat().st_size
    max_size_bytes = 512 * 1024 * 1024  # 512MB
    if file_size > max_size_bytes:
        size_mb = file_size / (1024 * 1024)
        return False, f"Arquivo excede 512MB (tamanho: {size_mb:.2f}MB)"
    
    # 3. Verificar extensão
    if video_path.suffix.lower() not in ['.mp4', '.mov']:
        return False, f"Formato não suportado pelo X: {video_path.suffix}. Use .mp4 ou .mov"
    
    # 4. Verificar se arquivo não está vazio
    if file_size == 0:
        return False, "Arquivo está vazio (0 bytes)"
    
    # 5. Tentar validar com ffprobe se disponível (validação opcional mas recomendada)
    try:
        import subprocess
        result = subprocess.run(
            ['ffprobe', '-v', 'error', '-select_streams', 'v:0',
             '-show_entries', 'stream=codec_name,codec_type,width,height,duration',
             '-of', 'json', str(video_path)],
            capture_output=True, text=True, timeout=10
        )
        if result.returncode == 0:
            import json
            probe_data = json.loads(result.stdout)
            streams = probe_data.get('streams', [])
            if not streams:
                return False, "Vídeo não contém stream de vídeo válido"
            
            video_stream = streams[0]
            codec_name = video_stream.get('codec_name', '').lower()
            
            # Verificar codec (X recomenda H.264)
            if codec_name not in ['h264', 'libx264', 'x264']:
                logging.warning(f"Codec detectado: {codec_name}. X recomenda H.264. O vídeo pode falhar no processamento.")
            
            # Verificar dimensões (X tem limites)
            width = video_stream.get('width', 0)
            height = video_stream.get('height', 0)
            if width > 0 and height > 0:
                if width > 4096 or height > 4096:
                    return False, f"Dimensões muito grandes: {width}x{height}. X suporta até 4096x4096"
            
            logging.info(f"Validação ffprobe bem-sucedida: codec={codec_name}, dimensões={width}x{height}")
        else:
            logging.warning(f"ffprobe não conseguiu validar vídeo (retorno {result.returncode}). Continuando sem validação avançada.")
            if result.stderr:
                logging.debug(f"ffprobe stderr: {result.stderr}")
    except FileNotFoundError:
        logging.warning("ffprobe não encontrado no PATH. Validação limitada a formato e tamanho.")
    except subprocess.TimeoutExpired:
        logging.warning("ffprobe timeout. Continuando sem validação avançada.")
    except json.JSONDecodeError as e:
        logging.warning(f"Erro ao decodificar JSON do ffprobe: {e}. Continuando sem validação avançada.")
    except Exception as e:
        logging.warning(f"Erro ao executar ffprobe: {e}. Continuando sem validação avançada.")
    
    return True, ""

@retry_with_backoff(max_retries=2, base_delay=3.0, max_delay=60.0)
def upload_video_to_x(api_v1: tweepy.API, client_v2: tweepy.Client, video_path: Path, tweet_text: str) -> Tuple[Optional[str], float, str]:
    """Uploads video and posts tweet. Returns (tweet_id, duration_seconds, error_code) or (None, 0, error_code)."""
    start_upload_time = time.time()
    
    # Validar vídeo antes de tentar upload
    is_valid, validation_error = validate_video_for_x(video_path)
    if not is_valid:
        logging.error(f"Validação de vídeo falhou para {video_path.name}: {validation_error}")
        return None, 0, f"VALIDATION_ERROR: {validation_error}"
    
    if not video_path.is_file():
        logging.error(f"Video file not found for X upload: {video_path}")
        return None, 0, "FILE_NOT_FOUND"
    
    # Verificar conectividade antes de tentar upload
    if not check_network_connectivity():
        logging.error("Network connectivity check failed. Cannot proceed with upload.")
        return None, 0, "NETWORK_ERROR: No connectivity to api.twitter.com"
    
    try:
        logging.info(f"Starting X upload for video: {video_path.name}")
        media = api_v1.media_upload(filename=str(video_path), media_category='tweet_video', chunked=True)
        media_id = media.media_id_string
        logging.info(f"Media uploaded successfully to X. Media ID: {media_id}")

        # Wait for media processing
        processing_info = api_v1.get_media_upload_status(media_id)
        while processing_info.processing_info and processing_info.processing_info['state'] == 'pending':
            wait_time = processing_info.processing_info.get('check_after_secs', 5)
            logging.info(f"Media processing pending... (State: {processing_info.processing_info['state']}, Check after: {wait_time}s)")
            time.sleep(wait_time)
            processing_info = api_v1.get_media_upload_status(media_id)

        if processing_info.processing_info and processing_info.processing_info['state'] == 'failed':
            error_info = processing_info.processing_info.get('error', {})
            error_name = error_info.get('name', 'Unknown')
            logging.error(f"Media processing failed on X: {error_info}")
            return None, time.time() - start_upload_time, error_name # Return specific error name

        logging.info("Media processing complete. Posting tweet.")
        response = client_v2.create_tweet(text=tweet_text, media_ids=[media_id])
        tweet_id = response.data['id']
        upload_duration = time.time() - start_upload_time
        logging.info(f"Tweet posted successfully to X! Tweet ID: {tweet_id}. Upload and post took {format_duration_minutes_seconds(upload_duration)}.")
        return tweet_id, upload_duration, "SUCCESS"
        
    except (ConnectionError, TimeoutError) as e:
        # Erros de rede devem ser re-levantados para serem tratados pelo decorator de retry
        logging.error(f"Network error during X upload/post: {e}")
        raise
    except tweepy.TweepyException as e:
        # Verificar se é erro de rede dentro do TweepyException
        if hasattr(e, 'response') and e.response is not None:
            # Verificar se a resposta contém erro de conexão
            if isinstance(e.response, (ConnectionError, TimeoutError)):
                raise  # Re-raise para retry
            try: 
                error_data = e.response.json() if hasattr(e.response, 'json') else None
                logging.error(f"Tweepy API error during X upload/post: {e}")
                if error_data:
                    logging.error(f"Full API error response: {error_data}")
            except Exception: 
                if hasattr(e.response, 'text'):
                    logging.error(f"API error response (text): {e.response.text}")
        else:
            logging.error(f"Tweepy error during X upload/post: {e}", exc_info=True)
        return None, time.time() - start_upload_time, "TWEEPY_ERROR"
    except Exception as e:
        # Outros erros não relacionados a rede não devem ser retentados
        logging.error(f"Unexpected error during X upload/post: {e}", exc_info=True)
        return None, time.time() - start_upload_time, "UNEXPECTED_ERROR"

# --- Core Processing Logic ---
def process_single_post_to_x(
    api_v1: tweepy.API, client_v2: tweepy.Client, db_conn: sqlite3.Connection,
    lang_code: str, lang_config: Dict[str, Any],
    actual_post_time_iso_for_db: str, log_prefix: str = ""
) -> Tuple[bool, float]:
    """
    Processes a single post to X.
    Returns (success_status, upload_duration_seconds).
    """
    logging.info(f"{log_prefix}Processing post for language: {lang_code} at {actual_post_time_iso_for_db}")
    unsent_quizzes = get_unsent_quizzes_for_x(db_conn)
    if not unsent_quizzes:
        logging.warning(f"{log_prefix}No unsent quizzes found in DB meeting criteria. Skipping {lang_code}.")
        return False, 0

    video_details = find_eligible_video_for_x(lang_config, unsent_quizzes)
    if not video_details:
        logging.warning(f"{log_prefix}No eligible video found for {lang_code} at this time.")
        return False, 0

    video_path, quiz_subfolder_name, psalm_num, verse_num = video_details
    logging.info(f"{log_prefix}Selected video '{video_path.name}' from subfolder '{quiz_subfolder_name}' (Psalm {psalm_num}, Verse {verse_num}) for {lang_code}.")
    
    tweet_text = format_tweet_text_for_x(
        template=lang_config["tweet_template"],
        psalm_label=lang_config["psalm_label"], psalm_num=psalm_num,
        verse_label=lang_config["verse_label"], verse_num=verse_num,
        base_hashtags=lang_config["base_hashtags"]
    )
    logging.debug(f"{log_prefix}Generated tweet text: {tweet_text}")
    
    tweet_id, upload_duration, error_code = upload_video_to_x(api_v1, client_v2, video_path, tweet_text)
    
    if tweet_id:
        logging.info(f"{log_prefix}Successfully posted video {video_path.name} to X. Tweet ID: {tweet_id}")
        logging.info(f"{log_prefix}Time taken for this video upload and post: {format_duration_minutes_seconds(upload_duration)}.")
        mark_quiz_as_sent_to_x(db_conn, psalm_num, verse_num, actual_post_time_iso_for_db)
        return True, upload_duration
    else:
        logging.error(f"{log_prefix}Failed to post video {video_path.name} to X. Error code: {error_code}")
        
        # Quarentenar arquivo se for erro de mídia inválida ou validação
        should_quarantine = False
        quarantine_reason = ""
        
        if error_code == "InvalidMedia":
            should_quarantine = True
            quarantine_reason = "InvalidMedia - X rejeitou o arquivo"
        elif error_code.startswith("VALIDATION_ERROR"):
            should_quarantine = True
            quarantine_reason = error_code
        
        if should_quarantine:
            logging.warning(f"'{error_code}' detected for {video_path.name}. Marking as failed in DB and quarantining file.")
            mark_quiz_as_failed_on_x(db_conn, psalm_num, verse_num)
            
            # Quarentenar o arquivo em subpasta organizada por tipo de erro
            try:
                failed_dir = video_path.parent.parent / "Failed_X"
                failed_dir.mkdir(exist_ok=True)
                
                # Criar subpasta por tipo de erro para melhor organização
                if "VALIDATION_ERROR" in error_code:
                    error_subdir = failed_dir / "ValidationErrors"
                elif "InvalidMedia" in error_code:
                    error_subdir = failed_dir / "InvalidMedia"
                else:
                    error_subdir = failed_dir / "OtherErrors"
                
                error_subdir.mkdir(exist_ok=True)
                target_path = error_subdir / video_path.name
                
                # Se arquivo já existe, adicionar timestamp
                if target_path.exists():
                    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                    stem = target_path.stem
                    suffix = target_path.suffix
                    target_path = error_subdir / f"{stem}_{timestamp}{suffix}"
                
                logging.info(f"Moving failed video from {video_path} to {target_path} (Reason: {quarantine_reason})")
                shutil.move(str(video_path), str(target_path))
                
                # Criar arquivo de log com detalhes do erro
                log_file = target_path.with_suffix('.error_log.txt')
                with open(log_file, 'w', encoding='utf-8') as f:
                    f.write(f"Erro ao processar vídeo para X\n")
                    f.write(f"Data/Hora: {datetime.now().isoformat()}\n")
                    f.write(f"Arquivo: {video_path.name}\n")
                    f.write(f"Erro: {error_code}\n")
                    f.write(f"Motivo: {quarantine_reason}\n")
                    f.write(f"Salmo: {psalm_num}, Versículo: {verse_num}\n")
                    f.write(f"Idioma: {lang_code}\n")
                
                logging.info(f"Error log saved to: {log_file}")
            except Exception as e:
                logging.error(f"Could not move failed video {video_path.name} to quarantine folder: {e}", exc_info=True)

        return False, upload_duration

# --- Main Execution ---
def main():
    start_time_script = time.time()
    logging.info("--- Starting X (Twitter) Video Uploader Script ---")

    db_conn = connect_db(DB_PATH)
    if not db_conn:
        logging.critical("Database connection failed. Exiting.")
        sys.exit(1)
    initialize_db_x(db_conn)

    # Verificar conectividade de rede antes de tentar autenticação
    logging.info("Verificando conectividade com api.twitter.com...")
    if not check_network_connectivity():
        logging.critical("Não foi possível conectar a api.twitter.com. Verifique sua conexão de internet.")
        logging.critical("O script tentará novamente, mas a autenticação pode falhar.")
        # Não sair imediatamente, deixar o retry tentar

    api_v1 = authenticate_twitter_v1()
    client_v2 = authenticate_twitter_v2()
    if not api_v1 or not client_v2:
        logging.critical("Twitter authentication failed. Exiting.")
        if db_conn: db_conn.close()
        sys.exit(1)

    logging.info("X (Twitter) Playlists: Direct media playlist creation is not supported by the API. Using hashtags for content grouping.")

    schedule_slots_to_process: List[Tuple[datetime, str, Dict[str, Any], str]] = []
    
    try:
        base_iso_dt_for_tz = datetime.fromisoformat(SCHEDULE_BASE_DATETIME_ISO_X)
        schedule_timezone_offset = base_iso_dt_for_tz.tzinfo
        if schedule_timezone_offset is None:
            logging.warning(f"SCHEDULE_BASE_DATETIME_ISO_X ('{SCHEDULE_BASE_DATETIME_ISO_X}') has no timezone. Assuming system's local timezone.")
            schedule_timezone_offset = datetime.now().astimezone().tzinfo
    except ValueError:
        logging.error(f"Invalid SCHEDULE_BASE_DATETIME_ISO_X: '{SCHEDULE_BASE_DATETIME_ISO_X}'. Using system's local timezone.")
        schedule_timezone_offset = datetime.now().astimezone().tzinfo
        base_iso_dt_for_tz = datetime.now(schedule_timezone_offset) # Fallback for schedule_day_local logic later

    # --- Determine target number of posts based on MAX_POSTS_PER_RUN_X ---
    target_total_posts = MAX_POSTS_PER_RUN_X
    num_languages = len(LANGUAGES_X)

    if num_languages == 0:
        logging.error("No languages configured in LANGUAGES_X. Cannot schedule posts. Exiting.")
        if db_conn: db_conn.close()
        sys.exit(1)

    if target_total_posts <= 0:
        default_posts = 2 * num_languages if num_languages > 0 else 2 # Ensure at least 2 posts if num_languages=1, or 2 per lang if more
        logging.warning(
            f"MAX_POSTS_PER_RUN_X is {MAX_POSTS_PER_RUN_X}. It must be a positive even number. "
            f"Defaulting to {default_posts} posts."
        )
        target_total_posts = default_posts

    if target_total_posts % 2 != 0:
        original_max_posts = target_total_posts
        target_total_posts -= 1
        logging.warning(
            f"MAX_POSTS_PER_RUN_X was {original_max_posts} (odd). Adjusted to {target_total_posts} (even) "
            "to ensure better distribution per language (aiming for half per language if 2 languages)."
        )
    
    if target_total_posts <= 0: 
        logging.error(
            f"After adjustment, target_total_posts is {target_total_posts}. "
            "Cannot proceed with 0 posts. Exiting."
        )
        if db_conn: db_conn.close()
        sys.exit(1)

    posts_to_make_per_language = target_total_posts // num_languages if num_languages > 0 else 0
    actual_total_posts_planned = posts_to_make_per_language * num_languages

    if actual_total_posts_planned == 0 and target_total_posts > 0 :
        logging.warning(
            f"Planned posts per language is 0 (MAX_POSTS_PER_RUN_X={MAX_POSTS_PER_RUN_X} might be too small for {num_languages} languages, "
            f"resulting in adjusted target_total_posts={target_total_posts}). No posts will be attempted."
        )
        if db_conn: db_conn.close()
        sys.exit(1) # Exit if no posts can be planned
    
    logging.info(f"Planning to make {posts_to_make_per_language} posts per language, for a total of {actual_total_posts_planned} posts this run.")

    # --- Logic to populate schedule_slots_to_process ---
    now_utc = datetime.now(timezone.utc)
    now_local_iso_for_db = datetime.now(schedule_timezone_offset).isoformat() # For DB timestamping immediate posts
    latest_db_post_time_utc_for_filtering = None
    if START_SCHEDULING_AFTER_LAST_POST_X:
        latest_db_post_time_utc_for_filtering = get_latest_post_time_x_from_db(db_conn)

    if SEND_NOW_X or not ENABLE_SCHEDULING_X:
        log_reason = "SEND_NOW_X is True" if SEND_NOW_X else "ENABLE_SCHEDULING_X is False"
        logging.info(f"Preparing for immediate posts ({log_reason}).")
        
        if actual_total_posts_planned > 0:
            for lang_code, lang_config in LANGUAGES_X.items():
                can_process_lang_batch = False
                if latest_db_post_time_utc_for_filtering:
                    if now_utc > latest_db_post_time_utc_for_filtering:
                        can_process_lang_batch = True
                    else:
                        logging.info(f"Skipping immediate posts for {lang_code}: Current time {now_utc.isoformat()} is not after the last DB post time {latest_db_post_time_utc_for_filtering.isoformat()} (UTC).")
                else: 
                    can_process_lang_batch = True
                
                if can_process_lang_batch:
                    for _ in range(posts_to_make_per_language):
                        if len(schedule_slots_to_process) < actual_total_posts_planned:
                            schedule_slots_to_process.append((now_utc, lang_code, lang_config, now_local_iso_for_db))
        
        if not schedule_slots_to_process and (SEND_NOW_X or not ENABLE_SCHEDULING_X):
             logging.info("No immediate posts to process based on START_SCHEDULING_AFTER_LAST_POST_X, no languages, or posts_to_make_per_language is 0.")

    elif ENABLE_SCHEDULING_X: # Implies SEND_NOW_X is False
        logging.info(f"Scheduling enabled. Attempting to schedule {posts_to_make_per_language} posts per language using defined slots.")
        
        schedule_day_local = datetime.now(schedule_timezone_offset).date()
        if base_iso_dt_for_tz.date() > schedule_day_local: # type: ignore
            schedule_day_local = base_iso_dt_for_tz.date() # type: ignore
        logging.info(f"Scheduling posts for date: {schedule_day_local.isoformat()} (in {schedule_timezone_offset} timezone)")

        if actual_total_posts_planned > 0:
            valid_future_raw_slots: List[Dict[str, Any]] = []
            target_date_for_slot = schedule_day_local
            for time_hhmmss in SCHEDULE_TIMES_X_HHMMSS:
                try:
                    time_parts = [int(p) for p in time_hhmmss.split(':')]
                    slot_dt_local = datetime(target_date_for_slot.year, target_date_for_slot.month, target_date_for_slot.day,
                                             time_parts[0], time_parts[1], time_parts[2],
                                             tzinfo=schedule_timezone_offset)
                    slot_dt_utc = slot_dt_local.astimezone(timezone.utc)
                    is_valid_slot = False
                    if slot_dt_utc > now_utc: 
                        if latest_db_post_time_utc_for_filtering:
                            if slot_dt_utc > latest_db_post_time_utc_for_filtering:
                                is_valid_slot = True
                            else:
                                logging.debug(f"Skipping raw slot {slot_dt_local.isoformat()}: Not after last DB post {latest_db_post_time_utc_for_filtering.isoformat()} (UTC).")
                        else:
                            is_valid_slot = True
                    else:
                        logging.debug(f"Skipping raw slot {slot_dt_local.isoformat()}: In the past.")
                    if is_valid_slot:
                        if not any(s['utc'] == slot_dt_utc for s in valid_future_raw_slots):
                            valid_future_raw_slots.append({'utc': slot_dt_utc, 'local_iso': slot_dt_local.isoformat()})
                except ValueError as e:
                    logging.error(f"Invalid time format in SCHEDULE_TIMES_X_HHMMSS: '{time_hhmmss}'. Error: {e}")
                except Exception as e:
                    logging.error(f"Error processing schedule slot {target_date_for_slot}T{time_hhmmss}: {e}")
            
            valid_future_raw_slots.sort(key=lambda s: s['utc'])

            if not valid_future_raw_slots:
                logging.info("No valid future schedule times available for today.")
            else:
                for lang_code, lang_config in LANGUAGES_X.items():
                    for i in range(posts_to_make_per_language):
                        if not valid_future_raw_slots:
                            logging.warning(f"Ran out of slots for {lang_code}. Scheduled {i}.")
                            break
                        if len(schedule_slots_to_process) < actual_total_posts_planned:
                            chosen_raw_slot = valid_future_raw_slots[i % len(valid_future_raw_slots)]
                            schedule_slots_to_process.append(
                                (chosen_raw_slot['utc'], lang_code, lang_config, chosen_raw_slot['local_iso'])
                            )
        if not schedule_slots_to_process:
            logging.info("No future schedule slots to process based on current configuration and time.")
    else: 
        logging.info("Configuration indicates no posts: SEND_NOW_X is False and ENABLE_SCHEDULING_X is False.")

    schedule_slots_to_process.sort(key=lambda x: (x[0], x[1]))

    # --- Process Scheduled/Immediate Posts ---
    total_successful_posts = 0
    total_upload_duration_seconds = 0.0
    consecutive_failures = 0
    max_consecutive_failures = 5  # Sair após 5 falhas consecutivas sem encontrar vídeos
    max_total_attempts = len(schedule_slots_to_process) + 10  # Proteção: limite máximo de tentativas
    
    if not schedule_slots_to_process:
        logging.info("No posts to process for X at this time (no slots generated or conditions not met).")
    else:
        logging.info(f"Attempting to make {len(schedule_slots_to_process)} posts. (Planned up to {actual_total_posts_planned} based on MAX_POSTS_PER_RUN_X={MAX_POSTS_PER_RUN_X}).")
        
        # Verificação prévia: verificar se há vídeos disponíveis antes de começar o processamento
        unsent_quizzes_precheck = get_unsent_quizzes_for_x(db_conn)
        if not unsent_quizzes_precheck:
            logging.warning("Nenhum quiz não enviado encontrado no banco de dados. Não há vídeos disponíveis para processar. Encerrando.")
            if db_conn: db_conn.close()
            logging.info("--- X (Twitter) Video Uploader Script Finished (No videos available) ---")
            return
        
        # Verificar se há pelo menos um vídeo elegível em algum idioma
        has_eligible_video = False
        for lang_code, lang_config in LANGUAGES_X.items():
            video_check = find_eligible_video_for_x(lang_config, unsent_quizzes_precheck)
            if video_check:
                has_eligible_video = True
                logging.info(f"Verificação prévia: Encontrado pelo menos um vídeo elegível para {lang_code}.")
                break
        
        if not has_eligible_video:
            logging.warning("Verificação prévia: Nenhum vídeo elegível encontrado em nenhum idioma. Não há vídeos disponíveis para processar. Encerrando.")
            if db_conn: db_conn.close()
            logging.info("--- X (Twitter) Video Uploader Script Finished (No eligible videos found) ---")
            return

    attempt_count = 0
    for slot_dt_utc, lang_code, lang_config, slot_target_local_iso in schedule_slots_to_process:
        attempt_count += 1
        
        # Proteção contra loops infinitos
        if attempt_count > max_total_attempts:
            logging.warning(f"Limite máximo de tentativas ({max_total_attempts}) atingido. Encerrando para evitar loop infinito.")
            break
        
        # Verificar se há muitas falhas consecutivas
        if consecutive_failures >= max_consecutive_failures:
            logging.warning(f"{max_consecutive_failures} falhas consecutivas detectadas. Não há vídeos disponíveis. Encerrando processamento.")
            break
        
        log_prefix = f"[Target: {slot_target_local_iso} | Lang: {lang_code}] "
        current_time_utc = datetime.now(timezone.utc)
        wait_seconds = (slot_dt_utc - current_time_utc).total_seconds()

        if wait_seconds > 0:
            logging.info(f"{log_prefix}Waiting for {format_duration_minutes_seconds(wait_seconds)} until scheduled time.")
            try:
                time.sleep(wait_seconds)
            except KeyboardInterrupt:
                logging.warning(f"{log_prefix}Sleep interrupted. Exiting slot processing.")
                break 
        
        current_time_for_db_mark = datetime.now(schedule_timezone_offset).isoformat()
        logging.info(f"{log_prefix}Processing now (actual time for DB mark: {current_time_for_db_mark})...")
        success, individual_upload_duration = process_single_post_to_x(
            api_v1, client_v2, db_conn, lang_code, lang_config, 
            current_time_for_db_mark, log_prefix
        )
        if success:
            total_successful_posts += 1
            total_upload_duration_seconds += individual_upload_duration
            consecutive_failures = 0  # Reset contador de falhas quando há sucesso
        else:
            consecutive_failures += 1
            logging.warning(f"{log_prefix}Falha ao processar post. Falhas consecutivas: {consecutive_failures}/{max_consecutive_failures}")
        
        time.sleep(10) 

    if db_conn: db_conn.close()
    logging.info("Database connection closed.")

    end_time_script = time.time()
    duration_script = end_time_script - start_time_script
    logging.info(f"--- X (Twitter) Video Uploader Script Finished ---")
    logging.info(f"Total successful posts to X in this run: {total_successful_posts}")
    logging.info(f"Total time spent on successful uploads: {format_duration_minutes_seconds(total_upload_duration_seconds)}")
    logging.info(f"Total script execution time: {format_duration_minutes_seconds(duration_script)}")
    if total_successful_posts == 0 and schedule_slots_to_process :
         logging.warning("No videos were successfully posted to X in this run despite having planned slots. Check logs for errors.")

if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        logging.warning("Script execution interrupted by user (Ctrl+C).")
        sys.exit(0)
    except Exception as e:
        logging.critical(f"An unexpected critical error occurred in main execution: {e}", exc_info=True)
        sys.exit(1)
