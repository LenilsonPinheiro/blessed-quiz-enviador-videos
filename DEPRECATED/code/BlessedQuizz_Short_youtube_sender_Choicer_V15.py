# -*- coding: utf-8 -*-

# DEBUG: Added print to check if script starts processing
print("DEBUG: Script file is being processed.")

import os
import random
import sys
import time
import logging
import json # Added for parsing API error responses
import shutil
import subprocess # Added to run external scripts
import re
import sqlite3
from pathlib import Path
from typing import Optional, Tuple, List, Dict, Any
from datetime import datetime, timedelta, date, timezone

# Google API Libraries
# DEBUG: Added print to check if imports start
print("DEBUG: Starting Google API imports.")
import google.oauth2.credentials # type: ignore
import google_auth_oauthlib.flow # type: ignore
from googleapiclient.discovery import build # type: ignore
from googleapiclient.errors import HttpError # type: ignore
from googleapiclient.http import MediaFileUpload # type: ignore
from google.auth.transport.requests import Request # type: ignore
# DEBUG: Added print to check if imports finish
print("DEBUG: Finished Google API imports.")


# --- Configuration Section ---
# DEBUG: Added print to check if configuration starts
print("DEBUG: Starting Configuration Section.")
# Centralized configuration variables for easy modification.

# Common Settings
CLIENT_SECRETS_FILE = 'client_secret_Enviador_BlessedQUIZ.json'
TOKEN_PICKLE_FILE = 'token.json'
API_SERVICE_NAME = 'youtube'
API_VERSION = 'v3'

SCOPES = [
    'https://www.googleapis.com/auth/youtube',
    'https://www.googleapis.com/auth/youtube.force-ssl'
]

# Database Configuration
DB_PATH = Path(r'G:\Outros computadores\DELL ALIENWARE\python\Blessed_Quiz\GERA SALMOS\Blessed_Quiz.db')
DB_TABLE_QUIZZES = 'Quizzes'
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
                "source_path": Path(r'C:\Medias Blessed Quiz\Shorts\EN-US'),
                "sended_path": Path(r'C:\Medias Blessed Quiz\Shorts\EN-US\Sended'),
                "title_template": "#Blessed #Quiz #{psalm_label} {psalm_num} #{verse_label} {verse_num} #Shorts {srt_name_part}",
                "description_template": """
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
""",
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
                "source_path": Path(r'C:\Medias Blessed Quiz\Shorts\PT-BR'),
                "sended_path": Path(r'C:\Medias Blessed Quiz\Shorts\PT-BR\Sended'),
                "title_template": "#Blessed #Quiz #{psalm_label} {psalm_num} #{verse_label} {verse_num} #Shorts {srt_name_part}",
                "description_template": """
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
""",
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
                "source_path": Path(r'C:\Medias Blessed Quiz\Shorts\ES-ES'),
                "sended_path": Path(r'C:\Medias Blessed Quiz\Shorts\ES-ES\Sended'),
                "title_template": "#Blessed #Quiz #{psalm_label} {psalm_num} #{verse_label} {verse_num} #Shorts {srt_name_part}",
                "description_template": """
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
""",
                "tags": ["blessed quiz", "shorts", "quiz bíblico", "desafío bíblico", "quiz cristiano", "enseñanzas bíblicas", "estudio bíblico", "palabra de dios", "versículo bíblico", "cristianismo", "fe cristiana", "videos cortos bíblicos", "youtube shorts biblia", "trivia bíblica", "curiosidades bíblicas", "español"],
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
                "source_path": Path(r'C:\Medias Blessed Quiz\Shorts Salmos\EN-US'),
                "sended_path": Path(r'C:\Medias Blessed Quiz\Shorts Salmos\EN-US\Sended'),
                "title_template": "#Blessed #ShortsPSalms #{psalm_label} {psalm_num} #{verse_label} {verse_num} #Shorts {srt_name_part}",
                "description_template": """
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
""",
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
                "source_path": Path(r'C:\Medias Blessed Quiz\Shorts Salmos\PT-BR'),
                "sended_path": Path(r'C:\Medias Blessed Quiz\Shorts Salmos\PT-BR\Sended'),
                "title_template": "#Blessed #ShortsSalmos #{psalm_label} {psalm_num} #{verse_label} {verse_num} #Shorts {srt_name_part}",
                "description_template": """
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
""",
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
            }
        }
    }
}
##################################################################################################### General Video Settings #####################################################################################################
##################################################################################################################################################################################################################################
VIDEO_PRIVACY_STATUS = 'public' # 'private', 'public', 'unlisted'

# Scheduling Configuration
ENABLE_SCHEDULING = True
# If True, attempts to find the latest scheduled video and starts scheduling from the next day.
# If False, or if no scheduled videos are found, starts from today (or the date implied by SCHEDULE_BASE_DATETIME_ISO).
START_SCHEDULING_AFTER_LAST_UPLOADED = False
# Defines how many *consecutive* days from the determined start date will be scheduled.
# If ENABLE_SCHEDULING = False, this variable is ignored.
# If ENABLE_SCHEDULING = True and NUM_DAYS_TO_SCHEDULE = 1, schedules for the start date.
# If ENABLE_SCHEDULING = True and NUM_DAYS_TO_SCHEDULE > 1, schedules for the start date, the next day, etc.
NUM_DAYS_TO_SCHEDULE = 2 # Number of days to schedule videos for. Default is 6 days. 6 for portuguese and 6 for english. Se for 1 , gravara 3 videos em cada lingua.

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
TRIPLE_SCHEDULE_TIMES_HHMMSS = ["09:00:00", "12:00:00", "18:00:00"]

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
    ("Quizzes", "EN-US"),        # 2. Quiz em Inglês
    ("Shorts_Salmos", "EN-US"),  # 3. Salmo em Inglês
    ("Quizzes", "PT-BR"),        # 4. Quiz em Português
    ("Quizzes", "ES-ES")         # 5. Quiz em Espanhol
]

# --- X (Twitter) Uploader Integration ---
# If True, the script BlessedQuizz_X_V3_qtde_videos.py will be executed after this script finishes.
EXECUTE_X_UPLOADER_SCRIPT = True
X_UPLOADER_SCRIPT_NAME = "BlessedQuizz_X_V3_qtde_videos.py"
X_UPLOADER_SUBDIR = "ENVIADOR DE VIDEOS X" # Relative to this script's directory

# DEBUG: Added print to check if configuration finishes
print("DEBUG: Finished Configuration Section.")
##################################################################################################################################################################################################################################
##################################################################################################### General Video Settings #####################################################################################################
##################################################################################################################################################################################################################################
# --- Logging Configuration ---
# DEBUG: Added print to check if logging setup starts
print("DEBUG: Setting up logging.")
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s [%(funcName)s:%(lineno)d] - %(message)s',
    handlers=[
        logging.FileHandler("youtube_uploader.log", encoding='utf-8'),
        logging.StreamHandler()
    ]
)
# DEBUG: Added print to check if logging setup finishes
print("DEBUG: Logging setup finished.")

# --- Custom Exceptions ---
class QuotaExceededError(Exception):
    """Custom exception for YouTube API quota exceeded errors."""
    pass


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

def initialize_db(conn: sqlite3.Connection, video_types_config: Dict[str, Dict[str, Any]]):
    """
    Checks if the 'dt_envio_youtube' and 'hr_envio_youtube' columns exist
    in the specified database tables for each video type and creates them if they don't.
    """
    logging.info("Initializing database: Checking/creating required columns for configured video types.")
    try:
        cursor = conn.cursor()
        
        processed_tables = set() # Keep track of tables already checked

        for video_type_key, config in video_types_config.items():
            if not config.get("enabled", True):
                logging.debug(f"Skipping DB initialization check for disabled video type: {video_type_key}")
                continue

            table_name = config.get("db_table")
            if not table_name:
                logging.warning(f"Video type '{video_type_key}' has no 'db_table' configured. Skipping DB check for this type.")
                continue
            if table_name in processed_tables:
                logging.debug(f"Table '{table_name}' already checked for video type '{video_type_key}'. Skipping.")
                continue

            logging.info(f"Checking table '{table_name}' for required columns (for video type '{video_type_key}').")
            
            cursor.execute(f"SELECT name FROM sqlite_master WHERE type='table' AND name='{table_name}';")
            if not cursor.fetchone():
                logging.error(f"Database table '{table_name}' configured for video type '{video_type_key}' not found. Cannot check/create columns.")
                continue

            cursor.execute(f"PRAGMA table_info({table_name});")
            columns = [info[1] for info in cursor.fetchall()]

            for col_name in [DB_COLUMN_SENT_DATE, DB_COLUMN_SENT_TIME]:
                if col_name not in columns:
                    logging.warning(f"Column '{col_name}' not found in table '{table_name}'. Creating it.")
                    cursor.execute(f"ALTER TABLE {table_name} ADD COLUMN {col_name} TEXT;")
                    conn.commit()
                    logging.info(f"Column '{col_name}' created successfully in '{table_name}'.")
                else:
                    logging.info(f"Column '{col_name}' already exists in '{table_name}'.")
            
            processed_tables.add(table_name)

    except sqlite3.Error as e:
        logging.error(f"Database initialization failed: {e}", exc_info=True)
        # Depending on severity, might re-raise or exit
    except Exception as e:
        logging.error(f"An unexpected error occurred during DB initialization: {e}", exc_info=True)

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

        # Check if the identifier column actually exists before querying it
        cursor.execute(f"PRAGMA table_info({DB_TABLE_QUIZZES});")
        columns_in_db = [info[1] for info in cursor.fetchall()]
        if DB_COLUMN_FOLDER_NAME not in columns_in_db:
            logging.warning(f"Cannot fetch unsent quizzes: Column '{DB_COLUMN_FOLDER_NAME}' (defined by DB_COLUMN_FOLDER_NAME) does not exist in table '{DB_TABLE_QUIZZES}'. Returning empty list.")
            return []

        # Select folder names where the sent date column is NULL or an empty string
        query = f"SELECT {DB_COLUMN_FOLDER_NAME} FROM {DB_TABLE_QUIZZES} WHERE {DB_COLUMN_SENT_DATE} IS NULL OR {DB_COLUMN_SENT_DATE} = '';"
        logging.debug(f"Executing SQL for get_unsent_quizzes: {query}")
        cursor.execute(query)
        rows = cursor.fetchall()

        unsent_folders = [row[DB_COLUMN_FOLDER_NAME] for row in rows if row[DB_COLUMN_FOLDER_NAME]] # Ensure folder name is not empty
        logging.info(f"Found {len(unsent_folders)} unsent quizzes (folder names).")
        logging.debug(f"Unsent folders: {unsent_folders}")

    except sqlite3.Error as e:
        logging.error(f"Error fetching unsent quizzes from DB: {e}", exc_info=True)
    except Exception as e:
        logging.error(f"An unexpected error occurred fetching unsent quizzes: {e}", exc_info=True)

    return unsent_folders

def mark_video_as_sent(conn: sqlite3.Connection, folder_name: str, send_date: str, send_time: str,
                         db_table: str, db_key_column_psalm: str, db_key_column_verse: str):
    """
    Updates the 'dt_envio_youtube' and 'hr_envio_youtube' columns for a specific video
    in the specified database table.
    The video is identified by parsing 'folder_name' (e.g., "35_23") into psalm and verse numbers.
    send_date should be in 'dd/mm/yyyy' format.
    send_time should be in 'hh:mm:ss' format.
    """
    logging.info(f"Attempting to mark video from folder '{folder_name}' as sent in table '{db_table}' with date '{send_date}' and time '{send_time}'.")

    try:
        parts = folder_name.split('_')
        if len(parts) != 2 or not parts[0].isdigit() or not parts[1].isdigit():
            logging.error(f"Cannot mark video as sent in table '{db_table}': Folder name '{folder_name}' is not in 'psalm_verse' format.")
            return

        psalm_num_from_folder = parts[0]
        verse_num_from_folder = parts[1]
        logging.info(f"Parsed folder '{folder_name}' to Psalm: {psalm_num_from_folder}, Verse: {verse_num_from_folder} for DB update in table '{db_table}'.")

        cursor = conn.cursor()

        cursor.execute(f"PRAGMA table_info({db_table});")
        columns_in_db = [info[1] for info in cursor.fetchall()]
        if db_key_column_psalm not in columns_in_db:
            logging.error(f"Cannot mark video as sent in table '{db_table}': Key column '{db_key_column_psalm}' does not exist. Check configuration.")
            return
        if db_key_column_verse not in columns_in_db:
            logging.error(f"Cannot mark video as sent in table '{db_table}': Key column '{db_key_column_verse}' does not exist. Check configuration.")
            return
        
        query = f"UPDATE {db_table} SET {DB_COLUMN_SENT_DATE} = ?, {DB_COLUMN_SENT_TIME} = ? WHERE {db_key_column_psalm} = ? AND {db_key_column_verse} = ?;"
        logging.debug(f"Executing SQL for mark_video_as_sent on table '{db_table}': {query} with params ('{send_date}', '{send_time}', '{psalm_num_from_folder}', '{verse_num_from_folder}')")
        
        cursor.execute(query, (send_date, send_time, psalm_num_from_folder, verse_num_from_folder))
        conn.commit()
        if cursor.rowcount > 0:
            logging.info(f"Successfully marked video (Psalm: {psalm_num_from_folder}, Verse: {verse_num_from_folder} from folder '{folder_name}') as sent in table '{db_table}' with date {send_date} and time {send_time}.")
        else:
            logging.warning(f"Video from folder '{folder_name}' (Psalm: {psalm_num_from_folder}, Verse: {verse_num_from_folder}) was processed, but no matching row found in table '{db_table}' to mark as sent. Ensure psalm/verse numbers exist and match column types.")
    except sqlite3.Error as e:
        logging.error(f"SQLite error marking video from folder '{folder_name}' as sent in table '{db_table}': {e}", exc_info=True)
        conn.rollback()
    except Exception as e:
        logging.error(f"Unexpected error marking video from folder '{folder_name}' as sent in table '{db_table}': {e}", exc_info=True)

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
        pass # error_message_decoded remains ""

    # Check for 403 quotaExceeded reason (common for general quota)
    if e.resp.status == 403:
        try:
            error_content_json = json.loads(e.content.decode('utf-8')) # Use already decoded content if possible
            if isinstance(error_content_json, dict) and 'errors' in error_content_json:
                for error_detail in error_content_json['errors']:
                    if error_detail.get('reason') == 'quotaExceeded':
                        return True, "Quota Exceeded (403 - reason: quotaExceeded)"
            # Fallback to string check if JSON structure is not as expected or no 'reason'
            if "you have exceeded your quota" in error_message_decoded.lower() or "quotaexceeded" in error_message_decoded.lower():
                return True, "Quota Exceeded (403 - message check)"
        except (json.JSONDecodeError, UnicodeDecodeError, AttributeError): # Catch errors during parsing
            if "you have exceeded your quota" in error_message_decoded.lower() or "quotaexceeded" in error_message_decoded.lower():
                return True, "Quota Exceeded (403 - message check, JSON parse failed)"

    # Check for 400 uploadLimitExceeded (specific to upload operations)
    if e.resp.status == 400 and ('uploadLimitExceeded' in error_message_decoded or 'dailyLimitExceeded' in error_message_decoded) :
        return True, "Upload Limit Exceeded (400 - uploadLimitExceeded/dailyLimitExceeded)"
    return False, ""
# --- YouTube API Helper Functions ---

def get_authenticated_service() -> Optional[build]:
    """Authenticates the user and returns an authorized YouTube service object."""
    credentials: Optional[google.oauth2.credentials.Credentials] = None
    token_path = Path(TOKEN_PICKLE_FILE)
    secrets_path = Path(CLIENT_SECRETS_FILE)

    logging.info("Attempting to authenticate with YouTube API.")

    if not secrets_path.is_file():
        logging.critical(f"OAuth client secrets file not found at: {CLIENT_SECRETS_FILE}")
        logging.critical("Download it from Google Cloud Console > APIs & Services > Credentials")
        return None

    try:
        if token_path.exists():
            logging.info(f"Loading credentials from file: {token_path}")
            credentials = google.oauth2.credentials.Credentials.from_authorized_user_file(str(token_path), SCOPES)

        if not credentials or not credentials.valid:
            if credentials and credentials.expired and credentials.refresh_token:
                logging.info("Credentials expired, attempting to refresh...")
                try:
                    credentials.refresh(Request())
                    logging.info("Credentials refreshed successfully.")
                except Exception as e:
                    logging.warning(f"Could not refresh token: {e}. Need re-authentication.")
                    try:
                        token_path.unlink(missing_ok=True) # Python 3.8+
                        logging.info(f"Removed invalid token file: {token_path}")
                    except OSError as unlink_err:
                        logging.error(f"Error removing token file {token_path}: {unlink_err}")
                    credentials = None
            else:
                 logging.info("No valid credentials found, starting authentication flow...")
                 flow = google_auth_oauthlib.flow.InstalledAppFlow.from_client_secrets_file(
                     str(secrets_path), SCOPES)
                 credentials = flow.run_local_server(port=0)

            if credentials:
                logging.info(f"Saving new credentials to: {token_path}")
                with token_path.open('w') as token_file:
                    token_file.write(credentials.to_json())
            else:
                logging.error("Failed to obtain credentials.")
                return None

        logging.info("Building YouTube service...")
        youtube = build(API_SERVICE_NAME, API_VERSION, credentials=credentials)
        logging.info("YouTube service built successfully.")
        return youtube

    except FileNotFoundError:
        logging.critical(f"Client secrets file not found at {CLIENT_SECRETS_FILE}")
        return None
    except Exception as e:
        logging.critical(f"An unexpected error occurred during authentication: {e}", exc_info=True)
        if token_path.exists():
             try:
                 token_path.unlink(missing_ok=True)
                 logging.info(f"Removed potentially corrupt token file: {token_path}")
             except OSError as unlink_err:
                 logging.error(f"Error removing token file {token_path} after error: {unlink_err}")
        return None

def get_or_create_playlist(youtube: build, playlist_name: str) -> Optional[str]:
    """
    Finds a playlist by name or creates it if not found. Includes enhanced logging.
    """
    logging.info(f"Attempting to find or create playlist: '{playlist_name}'")
    try:
        logging.debug(f"Calling playlists.list (mine=True) to find '{playlist_name}'")
        request = youtube.playlists().list(
            part="snippet",
            mine=True,
            maxResults=50
        )
        found_id = None
        while request:
            response = request.execute()
            logging.debug(f"Playlists page received: {len(response.get('items', []))} items.")
            for item in response.get("items", []):
                if item["snippet"]["title"] == playlist_name:
                    found_id = item["id"]
                    logging.info(f"FOUND existing playlist '{playlist_name}' with ID: {found_id}")
                    return found_id
            request = youtube.playlists().list_next(request, response)
            if request:
                logging.debug("Fetching next page of playlists...")

        if found_id is None:
            logging.info(f"Playlist '{playlist_name}' not found. Attempting to create...")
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
            return new_playlist_id
        # This return should not be reached if found_id was None and creation succeeded
        # Kept for logical flow, but the return inside the 'if found_id is None' block handles success
        return found_id # Returns None if creation failed after not finding

    except HttpError as e:
        is_quota, quota_detail_msg = _is_youtube_quota_exceeded_error(e)
        if is_quota:
            logging.error(f"API call failed for playlist '{playlist_name}': {quota_detail_msg}. Full error: {e.content.decode('utf-8', errors='ignore')}")
            raise QuotaExceededError(f"YouTube API Error during playlist operations: {quota_detail_msg}")
        else:
            logging.error(f"HTTP error during find/create playlist '{playlist_name}': {e}", exc_info=True)
            try: logging.error(f"Playlist Find/Create Error details: {e.content.decode('utf-8', errors='ignore')}")
            except Exception: pass
            return None
    except Exception as e:
        logging.error(f"Unexpected error during find/create playlist '{playlist_name}': {e}", exc_info=True)
        return None

def get_latest_scheduled_upload_time(youtube: build) -> Optional[datetime]:
    """
    Fetches the latest 'publishAt' time of videos scheduled for future publication
    by the authenticated user.

    Returns:
        A datetime object representing the latest scheduled publish time in UTC,
        or None if no future-scheduled videos are found or an error occurs.
    """
    logging.info("Attempting to find the latest scheduled upload time from YouTube...")
    try:
        # 1. Get channel details to find the 'uploads' playlist ID
        channel_request = youtube.channels().list(
            part="contentDetails",
            mine=True
        )
        channel_response = channel_request.execute()

        if not channel_response.get("items"):
            logging.warning("Could not retrieve channel information to find uploads playlist.")
            return None

        uploads_playlist_id = channel_response["items"][0]["contentDetails"]["relatedPlaylists"]["uploads"]
        logging.debug(f"Found 'uploads' playlist ID: {uploads_playlist_id}")

        # 2. Fetch recent video items from the 'uploads' playlist
        video_ids_to_check = []
        next_page_token = None
        max_videos_to_scan = 1000 # Scan up to 100 most recent videos
        fetched_videos_count = 0

        logging.info(f"Scanning up to {max_videos_to_scan} most recent videos in 'uploads' playlist for scheduling info...")
        while fetched_videos_count < max_videos_to_scan:
            playlist_items_request = youtube.playlistItems().list(
                part="contentDetails", # We only need videoId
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

        # 3. Fetch status for these video IDs in batches
        latest_publish_at_utc = None
        batch_size = 50 # Max IDs per videos().list request

        for i in range(0, len(video_ids_to_check), batch_size):
            batch_ids = video_ids_to_check[i:i + batch_size]
            videos_request = youtube.videos().list(
                part="status,id", # Need 'status.publishAt', 'status.privacyStatus', and 'id' for logging
                id=",".join(batch_ids)
            )
            videos_response = videos_request.execute()

            for video in videos_response.get("items", []):
                video_status = video.get("status", {})
                publish_at_str = video_status.get("publishAt")
                privacy_status = video_status.get("privacyStatus")

                if privacy_status == 'private' and publish_at_str:
                    try:
                        # Parse the ISO 8601 string with timezone info
                        publish_at_dt = datetime.fromisoformat(publish_at_str).astimezone(timezone.utc)
                        if publish_at_dt > datetime.now(timezone.utc): # Scheduled for the future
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
            logging.error(f"API call failed while fetching latest scheduled time: {quota_detail_msg}. Full error: {e.content.decode('utf-8', errors='ignore')}")
            raise QuotaExceededError(f"YouTube API Error fetching scheduled time: {quota_detail_msg}")
        else:
            logging.error(f"YouTube API HttpError while fetching latest scheduled time: {e.resp.status} - {e.content.decode('utf-8', errors='ignore')}", exc_info=False)
            return None
    except Exception as e:
        logging.error(f"Unexpected error fetching latest scheduled time: {e}", exc_info=True)
        return None

def find_eligible_folders(source_dir: Path, sended_folder_name: str) -> List[Path]:
    """
    Scans the specific language source directory for eligible subfolders
    that are not the 'Sended' folder and contain video files.
    """
    eligible_folders = []
    if not source_dir.is_dir():
        logging.error(f"Source directory not found or is not a directory: {source_dir}")
        return []

    logging.info(f"Scanning for non-empty video folders in '{source_dir}'.")

    for item in source_dir.iterdir():
        # Check if it's a directory and not the 'Sended' folder
        if item.is_dir() and item.name.lower() != sended_folder_name.lower():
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
        logging.warning(f"No folders containing videos found in {source_dir}")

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
            # This should ideally not happen if find_eligible_folders worked correctly,
            # but handle defensively.
            logging.error(f"No video files found in the selected folder: {chosen_folder}, "
                          f"though it was marked as eligible. Check folder contents/permissions.")
            # Remove the folder from the list for this run to avoid re-selecting it
            try:
                eligible_folders.remove(chosen_folder)
                logging.info(f"Removed folder '{chosen_folder.name}' from eligible list for this run.")
            except ValueError:
                pass # Should not happen if it came from the list
            return None # Indicate failure for this attempt

        chosen_video = random.choice(video_files)
        logging.info(f"Randomly selected video file: {chosen_video.name}")

        return chosen_video, chosen_folder.name

    except IndexError:
         logging.error("IndexError during random selection (possibly folder became empty just now?).")
         # Attempt to remove the folder if possible
         if 'chosen_folder' in locals():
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
        # Iterate through all .srt files in the folder
        for srt_file in folder.glob(f'*{ALLOWED_SUBTITLE_EXTENSION}'):
            # Check if the video's base name is part of the srt file's name (excluding extension)
            if video_base_name in srt_file.stem:
                logging.info(f"Found matching subtitle file (contains base name): {srt_file.name}")
                return srt_file # Return the first match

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
        # Try reading with UTF-8 first, common for SRT
        with srt_path.open('r', encoding='utf-8') as f:
            content = f.read()
        logging.debug(f"Successfully read SRT content (UTF-8). Length: {len(content)}")
        return content
    except UnicodeDecodeError:
        logging.warning(f"UTF-8 decoding failed for {srt_path.name}. Trying 'utf-8-sig'.")
        try:
            # Try UTF-8 with BOM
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
    try:
        # Attempt to parse folder name like "119_105"
        parts = folder_name.split('_')
        if len(parts) == 2 and parts[0].isdigit() and parts[1].isdigit():
            psalm_num = parts[0]
            verse_num = parts[1]
            psalm_verse_text = f"{psalm_label} {psalm_num}, {verse_label} {verse_num}"
            logging.info(f"Extracted reference from folder '{folder_name}': {psalm_verse_text}")
        else:
            if '_' in folder_name and any(c.isdigit() for c in folder_name):
                 logging.debug(f"Folder name '{folder_name}' does not match 'Psalm_Verse' pattern for reference extraction.")
            else:
                 logging.debug(f"Folder name '{folder_name}' not in 'Psalm_Verse' format, skipping reference extraction.")
    except Exception as e:
        logging.warning(f"Error parsing folder name '{folder_name}' for Psalm/Verse: {e}")

    srt_name_part = ""
    if srt_path and srt_path.is_file():
        try:
            stem = srt_path.stem
            # Look for HH_MM_SS pattern at the end of the stem
            match = re.search(r'(\d{2})_(\d{2})_(\d{2})$', stem)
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
        # Ensure title doesn't exceed YouTube limit (100 characters)
        if len(title) > 100:
            logging.warning(f"Formatted title exceeds 100 characters, truncating: {title}")
            title = title[:100]
            logging.warning(f"Truncated title: {title}")

    except KeyError as e:
        logging.warning(f"Placeholder {e} in title_template not found. Using default filename_no_ext.")
        title = filename_no_ext
    except Exception as e:
        logging.error(f"Unexpected error formatting title: {e}", exc_info=True)
        title = filename_no_ext # Fallback

    try:
        description = description_template.format(**replacements)
        # Ensure description doesn't exceed YouTube limit (5000 bytes, roughly 4800 chars for UTF-8)
        max_desc_bytes = 5000
        description_bytes = description.encode('utf-8')
        if len(description_bytes) > max_desc_bytes:
             logging.warning(f"Formatted description exceeds {max_desc_bytes} bytes, truncating.")
             # Decode back, ignoring errors from truncation mid-character
             description = description_bytes[:max_desc_bytes].decode('utf-8', 'ignore')
             description += "\n[... Description truncated ...]"
             logging.warning(f"Truncated description (start): {description[:150]}...")

    except KeyError as e:
        logging.warning(f"Placeholder {e} in description_template not found. Using default subtitle text.")
        description = subtitle_text_for_desc
    except Exception as e:
         logging.error(f"Unexpected error formatting description: {e}", exc_info=True)
         description = SUBTITLE_DESCRIPTION_PLACEHOLDER # Fallback

    tags_list = list(base_tags)
    # Add folder name as a tag if it's not just numbers
    if not folder_name.replace('_', '').isdigit():
         tags_list.append(foldername_tag)
    # Add psalm/verse tags if extracted
    if psalm_num: tags_list.append(f"{psalm_label.lower().replace(' ','')}{psalm_num}")
    if verse_num: tags_list.append(f"{verse_label.lower().replace(' ','')}{verse_num}")

    # Ensure tags are unique and not empty
    tags_list = list(set(filter(None, tags_list)))
    # Ensure tags don't exceed YouTube limits (max 500 characters total, max 30 tags)
    total_tags_length = sum(len(tag) for tag in tags_list) + len(tags_list) - 1 # Sum of lengths + commas
    if len(tags_list) > 30 or total_tags_length > 500:
        logging.warning(f"Tags exceed YouTube limits (count: {len(tags_list)}, total length: {total_tags_length}). Truncating/filtering.")
        # Simple truncation strategy: keep first 30 tags, then trim total length
        tags_list = tags_list[:30]
        current_length = sum(len(tag) for tag in tags_list) + len(tags_list) - 1
        while current_length > 500 and tags_list:
            tags_list.pop() # Remove last tag
            current_length = sum(len(tag) for tag in tags_list) + len(tags_list) - 1
        logging.warning(f"Adjusted Tags (count: {len(tags_list)}, total length: {current_length}): {tags_list}")


    logging.debug(f"Formatted Title: {title}")
    logging.debug(f"Formatted Description (start): {description[:150]}...")
    logging.debug(f"Formatted Tags: {tags_list}")

    return title, description, tags_list

def upload_video(youtube: build, video_path: Path, title: str, description: str, tags: List[str], category_id: str, privacy_status: str, lang_config: Dict[str, Any], schedule_iso: Optional[str] = None) -> Optional[str]:
    """
    Uploads the video file to YouTube with specified settings.
    Includes optional scheduling based on the provided schedule_iso string.

    Args:
        youtube: Authenticated YouTube service object.
        video_path: Path to the video file.
        title: Video title.
        description: Video description.
        tags: List of video tags.
        category_id: YouTube category ID.
        privacy_status: Base privacy status ('private', 'public', 'unlisted').
        lang_config: Language-specific configuration dictionary.
        schedule_iso: Optional ISO 8601 datetime string for scheduling.
                      If provided and ENABLE_SCHEDULING is True, the video
                      will be scheduled. Otherwise, uses privacy_status.

    Returns:
        The YouTube video ID if successful, otherwise None.
    """
    try:
        logging.info(f"Starting video upload process for: {video_path.name}")
        if not video_path.is_file():
             logging.error(f"Video file not found: {video_path}")
             return None

        lang_code_iso = lang_config.get('lang_code_iso', 'en')
        location_desc = lang_config.get('location_description')
        location_lat = lang_config.get('location_lat')
        location_lon = lang_config.get('location_lon')
        # Use date.today() for consistency with offset calculation base
        today_date_iso = date.today().strftime('%Y-%m-%d')

        logging.info(f"Setting video language: {lang_code_iso}")
        logging.info(f"Setting audience: Made for Kids = False")
        logging.info(f"Setting caption certification: None")
        log_location_info = f"location: {location_desc}" if location_desc else "no location description"
        if location_lat is not None and location_lon is not None:
            log_location_info += f" (lat: {location_lat}, lon: {location_lon})"
        logging.info(f"Setting recording date: {today_date_iso}, {log_location_info}")
        logging.info(f"Setting altered content: No")
        logging.info(f"Setting shorts remixing: Not allowed")

        recording_details = {'recordingDate': today_date_iso}
        if location_desc:
            recording_details['locationDescription'] = location_desc
        if location_lat is not None and location_lon is not None:
             recording_details['location'] = {'latitude': location_lat, 'longitude': location_lon}

        body = {
            'snippet': {
                'title': title,
                'description': description,
                'tags': tags,
                'categoryId': category_id,
                'defaultLanguage': lang_code_iso,
                'defaultAudioLanguage': lang_code_iso,
                'contentAlteringInfo': {'hasContentBeenAltered': False}
            },
            'status': {
                'selfDeclaredMadeForKids': False,
                'captionCertification': 'none',
                'allowShortsRemixing': False
                # privacyStatus and publishAt will be set below
            },
            'recordingDetails': recording_details
        }

        is_scheduled = False
        effective_privacy_status = privacy_status # Base status

        # --- Scheduling Logic ---
        if ENABLE_SCHEDULING and schedule_iso: # Check global flag AND if a date was passed
            iso_pattern = r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(\.\d+)?(Z|[+-]\d{2}:\d{2})$"
            if re.match(iso_pattern, schedule_iso):
                logging.info(f"Scheduling video to be published at: {schedule_iso}")
                body['status']['privacyStatus'] = 'private' # Scheduled videos MUST be private initially
                body['status']['publishAt'] = schedule_iso
                is_scheduled = True
                effective_privacy_status = 'private (scheduled)' # For logging
            else:
                # Invalid date passed, use base status
                logging.warning(f"Invalid schedule_iso format provided: '{schedule_iso}'. Uploading with base privacy status: {privacy_status}")
                body['status']['privacyStatus'] = privacy_status
        else:
            # No scheduling (either flag is off or no specific date provided)
            body['status']['privacyStatus'] = privacy_status
            log_msg = f"Uploading with privacy status: {privacy_status}"
            if ENABLE_SCHEDULING and not schedule_iso:
                # This might happen if NUM_DAYS_TO_SCHEDULE=0 or date calculation error
                 log_msg += " (Scheduling enabled but no specific date provided for this upload)"
            elif not ENABLE_SCHEDULING:
                 log_msg += " (Scheduling is disabled)"
            logging.info(log_msg)
        # --- End Scheduling Logic ---


        media = MediaFileUpload(str(video_path), chunksize=-1, resumable=True)

        parts_to_include = list(body.keys())
        logging.info(f"Calling YouTube API videos.insert with parts: {parts_to_include}")

        request = youtube.videos().insert(
            part=",".join(parts_to_include),
            body=body,
            media_body=media
        )

        response = None
        retry_count = 0
        max_retries = 5
        while response is None:
            try:
                status, response = request.next_chunk()
                if status:
                    logging.info(f"Upload progress: {int(status.progress() * 100)}%")
                if response:
                    upload_message = f"Video upload successful! Video ID: {response['id']}"
                    if is_scheduled: # Use the flag defined above
                        upload_message += f" - Scheduled for {schedule_iso}" # Use the date that was effectively used
                    logging.info(upload_message)
                    return response['id']
            except HttpError as e:
                is_quota, quota_detail_msg = _is_youtube_quota_exceeded_error(e)
                if is_quota:
                    logging.error(f"Upload failed: {quota_detail_msg}. Details: {e.content.decode('utf-8', errors='ignore')}")
                    raise QuotaExceededError(f"YouTube API Quota Exceeded during video upload: {quota_detail_msg}")

                if e.resp.status in [500, 502, 503, 504] and retry_count < max_retries: # Retry for server errors
                    logging.warning(f"HTTP Error {e.resp.status}, retrying ({retry_count+1}/{max_retries})...")
                    retry_count += 1
                    # Exponential backoff with jitter
                    time.sleep((2 ** retry_count) + random.random())
                else:
                    logging.error(f"Non-retryable HTTP error during upload: {e}", exc_info=False)
                    try:
                        error_details = e.content.decode('utf-8', errors='ignore')
                        logging.error(f"Error details: {error_details}")
                    except Exception:
                        logging.error("Could not decode error details.")
                    return None # Non-recoverable error
            except Exception as e:
                 # Catch other exceptions during the chunk (e.g., connection lost)
                 logging.error(f"Unexpected error during upload chunk: {e}", exc_info=True)
                 # Retrying might be an option here too, but for simplicity, we fail
                 return None

    except HttpError as e:
        # Catch errors in the initial insert() call
        is_quota, quota_detail_msg = _is_youtube_quota_exceeded_error(e)
        if is_quota:
            logging.error(f"Upload initiation failed: {quota_detail_msg}. Details: {e.content.decode('utf-8', errors='ignore')}")
            raise QuotaExceededError(f"YouTube API Quota Exceeded during upload initiation: {quota_detail_msg}")
        else: # Other non-quota HttpErrors
            logging.error(f"HTTP error during upload initiation: {e}", exc_info=False)
            try:
                error_details = e.content.decode('utf-8', errors='ignore')
                logging.error(f"Error details: {error_details}")
            except Exception:
                logging.error("Could not decode error details.")
        return None # For non-quota HttpErrors that are not handled by raising QuotaExceededError
    except Exception as e:
        # Catch other unexpected errors during upload setup
        logging.error(f"Unexpected error during upload setup: {e}", exc_info=True)
        return None

    # If reached here, something went wrong and didn't return ID or None explicitly before
    logging.error("Upload function finished unexpectedly without returning a video ID.")
    return None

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

def set_thumbnail(youtube: build, video_id: str, thumbnail_path: Path) -> bool:
    """Uploads and sets a custom thumbnail for the video."""
    logging.info(f"Attempting to set custom thumbnail '{thumbnail_path.name}' for video ID: {video_id}")
    try:
        if not thumbnail_path.is_file():
            logging.error(f"Thumbnail file not found at: {thumbnail_path}")
            return False

        mimetype = f'image/{thumbnail_path.suffix.lower().strip(".")}'
        if mimetype == 'image/jpg': mimetype = 'image/jpeg' # Ensure correct mimetype for .jpg

        media = MediaFileUpload(str(thumbnail_path), mimetype=mimetype, resumable=False)

        request = youtube.thumbnails().set(
            videoId=video_id,
            media_body=media
        )
        response = request.execute()
        logging.info(f"Successfully set custom thumbnail.")
        return True

    except HttpError as e:
        is_quota, quota_detail_msg = _is_youtube_quota_exceeded_error(e)
        if is_quota:
            logging.error(f"Thumbnail setting failed: {quota_detail_msg}. Details: {e.content.decode('utf-8', errors='ignore')}")
            raise QuotaExceededError(f"YouTube API Quota Exceeded while setting thumbnail: {quota_detail_msg}")
        else:
            logging.error(f"HTTP error setting thumbnail: {e}", exc_info=True)
            try:
                details = e.content.decode('utf-8', errors='ignore')
                logging.error(f"Error details: {details}")
                if "tooLarge" in details:
                     logging.error("Thumbnail failed: File size might be over the 2MB limit.")
            except Exception: pass
            return False
    except Exception as e:
        logging.error(f"Unexpected error setting thumbnail: {e}", exc_info=True)
        return False

def upload_subtitle(youtube: build, video_id: str, srt_path: Path, language_code: str, track_name: str) -> bool:
    """
    Uploads an SRT subtitle file to a video using the captions.insert method.
    """
    logging.info(f"Attempting to upload subtitle '{srt_path.name}' for video ID: {video_id}")
    try:
        if not srt_path.is_file():
            logging.error(f"Subtitle file not found at: {srt_path}")
            return False

        body = {
            'snippet': {
                'videoId': video_id,
                'language': language_code,
                'name': track_name,
                'isDraft': False # Set to False to make it active immediately upon processing
            }
        }
        media = MediaFileUpload(str(srt_path), mimetype='application/octet-stream', resumable=True)

        logging.debug(f"Calling captions.insert for video {video_id}, lang {language_code}, name '{track_name}'")
        request = youtube.captions().insert(
            part='snippet',
            body=body,
            media_body=media,
            sync=False # Use sync=False for resumable upload
        )

        response = None
        retry_count = 0
        max_retries = 3
        while response is None:
            try:
                status, response = request.next_chunk()
                if status:
                    logging.info(f"Subtitle upload progress: {int(status.progress() * 100)}%")
                if response:
                    caption_id = response.get('id', 'UNKNOWN')
                    logging.info(f"Successfully uploaded subtitle. Caption ID: {caption_id}")
                    return True
            except HttpError as e:
                is_quota, quota_detail_msg = _is_youtube_quota_exceeded_error(e)
                if is_quota:
                    logging.error(f"Subtitle upload failed: {quota_detail_msg}. Details: {e.content.decode('utf-8', errors='ignore')}")
                    raise QuotaExceededError(f"YouTube API Quota Exceeded during subtitle upload: {quota_detail_msg}")

                if e.resp.status in [500, 502, 503, 504] and retry_count < max_retries: # Retry for server errors
                    logging.warning(f"HTTP Error {e.resp.status} during subtitle upload, retrying ({retry_count+1}/{max_retries})...")
                    retry_count += 1
                    time.sleep((2 ** retry_count) + random.random())
                else:
                    logging.error(f"HTTP error during subtitle upload: {e}", exc_info=True)
                    try: logging.error(f"Subtitle Upload Error details (non-quota): {e.content.decode('utf-8', errors='ignore')}")
                    except Exception: pass
                    return False
            except Exception as e:
                 logging.error(f"Unexpected error during subtitle upload chunk: {e}", exc_info=True)
                 return False
    except HttpError as e:
        is_quota, quota_detail_msg = _is_youtube_quota_exceeded_error(e)
        if is_quota:
            logging.error(f"Subtitle upload initiation failed: {quota_detail_msg}. Details: {e.content.decode('utf-8', errors='ignore')}")
            raise QuotaExceededError(f"YouTube API Quota Exceeded during subtitle initiation: {quota_detail_msg}")
        else:
            logging.error(f"HTTP error initiating subtitle upload: {e}", exc_info=True)
            try: logging.error(f"Subtitle Initiation Error details (non-quota): {e.content.decode('utf-8', errors='ignore')}")
            except Exception: pass
            return False

    except Exception as e:
        logging.error(f"Unexpected error during subtitle upload setup: {e}", exc_info=True)
        return False

    return False # Should not be reached if successful

def add_video_to_playlist(youtube: build, video_id: str, playlist_id: str) -> bool:
    """Adds a video to a specified playlist. Includes enhanced logging."""
    logging.info(f"Attempting to add video ID '{video_id}' to playlist ID '{playlist_id}'")
    if not video_id:
        logging.error("Cannot add to playlist: video_id is missing.")
        return False
    if not playlist_id:
        logging.error(f"Cannot add video '{video_id}' to playlist: playlist_id is missing.")
        return False

    try:
        body = {
            "snippet": {
                "playlistId": playlist_id,
                "resourceId": {"kind": "youtube#video", "videoId": video_id}
            }
        }
        logging.debug(f"Calling playlistItems.insert with videoId={video_id}, playlistId={playlist_id}")
        request = youtube.playlistItems().insert(
            part="snippet",
            body=body
        )
        response = request.execute()
        item_id = response.get('id', 'UNKNOWN')
        logging.info(f"Successfully added video '{video_id}' to playlist '{playlist_id}'. Item ID: {item_id}")
        return True
    except HttpError as e:
        is_quota, quota_detail_msg = _is_youtube_quota_exceeded_error(e)
        if is_quota:
            logging.error(f"Adding video to playlist failed: {quota_detail_msg}. VideoID: {video_id}, PlaylistID: {playlist_id}. Details: {e.content.decode('utf-8', errors='ignore')}")
            raise QuotaExceededError(f"YouTube API Quota Exceeded while adding video to playlist: {quota_detail_msg}")
        else:
            logging.error(f"FAILED to add video '{video_id}' to playlist '{playlist_id}': {e}", exc_info=True)
            try:
                details = e.content.decode('utf-8', errors='ignore')
                logging.error(f"Playlist Add Error details: {details}")
                if "videoNotFound" in details: logging.error("Reason: Video ID not found (may need more processing time?).")
                elif "playlistNotFound" in details: logging.error("Reason: Playlist ID not found.")
                elif "forbidden" in details or "insufficientPermissions" in details: logging.error("Reason: Permission denied. Check API key/OAuth scopes.")
                elif "playlistContainsMaximumNumberOfVideos" in details: logging.error("Reason: Playlist is full (max 5000 items).")
                elif "Required" in details: logging.error("Reason: API reported a required field might be missing.")
            except Exception as decode_err:
                 logging.error(f"Could not decode error details: {decode_err}")
            return False
    except Exception as e:
        logging.error(f"Unexpected error adding video to playlist: {e}", exc_info=True)
        return False

def move_video_and_associated_files(video_path: Path, thumbnail_path: Optional[Path], subtitle_path: Optional[Path], sended_base_dir: Path, origin_folder_name: str) -> bool:
    """
    Moves video, thumbnail, and subtitle files to the language-specific 'Sended' directory.
    """
    video_move_success = False
    try:
        target_folder = sended_base_dir / origin_folder_name
        target_video_path = target_folder / video_path.name

        logging.info(f"Attempting to move video '{video_path.name}' to '{target_video_path}'")
        target_folder.mkdir(parents=True, exist_ok=True) # Create destination folder if it doesn't exist

        # Move Video
        if video_path.is_file():
            shutil.move(str(video_path), str(target_video_path))
            logging.info(f"Successfully moved video '{video_path.name}'")
            video_move_success = True # Mark main success here
        else:
            logging.error(f"Video file not found at source '{video_path}' during move attempt.")
            return False # Cannot proceed if video itself is missing

        # Move Thumbnail (if exists)
        if thumbnail_path and thumbnail_path.is_file():
            target_thumb_path = target_folder / thumbnail_path.name
            logging.info(f"Attempting to move thumbnail '{thumbnail_path.name}' to '{target_thumb_path}'")
            try:
                shutil.move(str(thumbnail_path), str(target_thumb_path))
                logging.info(f"Successfully moved thumbnail '{thumbnail_path.name}'")
            except Exception as thumb_e:
                logging.error(f"FAILED to move thumbnail '{thumbnail_path.name}': {thumb_e}", exc_info=True)
                logging.error(f"Please move thumbnail '{thumbnail_path}' manually to '{target_folder}'.")

        # Move Subtitle (if exists)
        if subtitle_path and subtitle_path.is_file():
            target_subtitle_path = target_folder / subtitle_path.name
            logging.info(f"Attempting to move subtitle '{subtitle_path.name}' to '{target_subtitle_path}'")
            try:
                shutil.move(str(subtitle_path), str(target_subtitle_path))
                logging.info(f"Successfully moved subtitle '{subtitle_path.name}'")
            except Exception as sub_e:
                logging.error(f"FAILED to move subtitle '{subtitle_path.name}': {sub_e}", exc_info=True)
                logging.error(f"Please move subtitle '{subtitle_path}' manually to '{target_folder}'.")

        return video_move_success # Returns True if the video was moved

    except FileNotFoundError:
        # This can happen if another process moves the file between selection and moving
        logging.error(f"Error moving video: Source file not found at {video_path}. It might have been moved already.")
        return False # Indicate that *this* operation failed.
    except PermissionError:
        logging.error(f"Error moving video: Permission denied for source '{video_path}' or target '{target_folder}'. Check file/folder permissions.")
        return False
    except OSError as e:
        # General OS errors (disk full, etc.)
        logging.error(f"OS error moving video file '{video_path.name}': {e}", exc_info=True)
        return False
    except Exception as e:
        # Catch any other unexpected exception
        logging.error(f"Unexpected error during file move operation for video '{video_path.name}': {e}", exc_info=True)
        return False

# --- Core Upload Logic per Language/Day ---
# This function is used when INTERLEAVE_QUIZ_PSALM_SENDING = False
def process_video_type_for_slot(
    youtube_service: build,
    db_conn: sqlite3.Connection,
    video_type_key: str,
    video_type_config: Dict[str, Any],
    schedule_iso: Optional[str],
    day_log_prefix: str # This is the general prefix for the slot
) -> int:
    """
    Processes uploads for ALL enabled languages within a specific video type
    for a given schedule slot. This is used when INTERLEAVE_QUIZ_PSALM_SENDING is False.
    
    Selects a random eligible video for each language, uploads it, performs
    post-upload steps, moves files, and updates the database.

    Returns the number of successful uploads for this video type in this slot.
    """
    logging.info(f"{day_log_prefix}--- Processing Video Type (All Languages): {video_type_key} ---")
    successful_uploads_in_type = 0

    db_table = video_type_config.get("db_table")
    db_key_psalm = video_type_config.get("db_key_column_psalm")
    db_key_verse = video_type_config.get("db_key_column_verse")

    if not all([db_table, db_key_psalm, db_key_verse]):
        logging.error(f"{day_log_prefix}Database configuration (table, key_psalm, key_verse) missing for video type '{video_type_key}'. Skipping.")
        return 0

    languages_for_type = video_type_config.get("languages", {})
    if not languages_for_type:
        logging.warning(f"{day_log_prefix}No languages configured for video type '{video_type_key}'. Skipping.")
        return 0

    for lang_code, lang_config in languages_for_type.items():
        # lang_log_prefix is specific to this language attempt within the video type
        lang_log_prefix = f"{day_log_prefix}[{video_type_key}/{lang_code}] "
        logging.info(f"{lang_log_prefix}--- Processing Language for Video Type '{video_type_key}' ---")

        source_dir = lang_config.get("source_path")
        sended_dir = lang_config.get("sended_path")

        if not source_dir or not sended_dir:
            logging.error(f"{lang_log_prefix}Source or Sended path missing in configuration for language '{lang_code}', video type '{video_type_key}'. Skipping this language.")
            continue # Try next language

        sended_folder_name = sended_dir.name

        eligible_folders = find_eligible_folders(source_dir, sended_folder_name)
        if not eligible_folders:
            logging.warning(f"{lang_log_prefix}No eligible video folders found in '{source_dir}'. Skipping language for this slot.")
            continue # Try next language

        selection = select_random_video_from_folders(list(eligible_folders)) # Pass a copy
        if not selection:
            logging.error(f"{lang_log_prefix}Failed to select a video from available folders. Skipping language for this slot.")
            continue # Try next language

        # --- Start of common upload logic block (similar to process_single_upload_for_type_lang) ---
        video_to_upload, origin_folder = selection
        logging.info(f"{lang_log_prefix}Selected video '{video_to_upload.name}' from folder '{origin_folder}'")

        thumbnail_to_upload = find_thumbnail_for_video(video_to_upload) if ENABLE_CUSTOM_THUMBNAIL else None
        if thumbnail_to_upload: logging.info(f"{lang_log_prefix}Found thumbnail: {thumbnail_to_upload.name}")
        elif ENABLE_CUSTOM_THUMBNAIL: logging.info(f"{lang_log_prefix}No matching thumbnail found.")

        subtitle_to_upload, subtitle_content = None, None
        if ENABLE_SUBTITLE_UPLOAD or APPEND_SUBTITLES_TO_DESCRIPTION:
            subtitle_to_upload = find_subtitle_for_video(video_to_upload)
            if subtitle_to_upload:
                logging.info(f"{lang_log_prefix}Found subtitle file: {subtitle_to_upload.name}")
                subtitle_content = read_srt_content(subtitle_to_upload)
                if subtitle_content is None:
                    logging.warning(f"{lang_log_prefix}Found subtitle file '{subtitle_to_upload.name}' but failed to read content. Will not use.")
                    subtitle_to_upload = None
            else:
                logging.info(f"{lang_log_prefix}No matching subtitle file found for video {video_to_upload.name}")

        logging.info(f"{lang_log_prefix}Formatting metadata...")
        title, description, tags = format_metadata(video_to_upload, origin_folder, lang_config, subtitle_content, subtitle_to_upload)

        logging.info(f"{lang_log_prefix}Initiating video upload...")
        category_id = lang_config.get("category_id", "24")
        uploaded_video_id = upload_video(youtube_service, video_to_upload, title, description, tags, category_id, VIDEO_PRIVACY_STATUS, lang_config, schedule_iso)

        if uploaded_video_id:
            logging.info(f"{lang_log_prefix}Successfully uploaded video. Video ID: {uploaded_video_id}")
            logging.info(f"{lang_log_prefix}Watch URL: https://www.youtube.com/watch?v={uploaded_video_id}")
            time.sleep(5) # Pause for YouTube processing

            if ENABLE_CUSTOM_THUMBNAIL and thumbnail_to_upload:
                if not set_thumbnail(youtube_service, uploaded_video_id, thumbnail_to_upload):
                    logging.warning(f"{lang_log_prefix}Failed to set custom thumbnail for video {uploaded_video_id}.")

            if ENABLE_SUBTITLE_UPLOAD and subtitle_to_upload and subtitle_content is not None:
                time.sleep(5) # Additional pause
                sub_lang_code = lang_config.get('lang_code_iso', 'en')
                sub_track_name = lang_config.get('subtitle_track_name', 'Subtitles')
                if not upload_subtitle(youtube_service, uploaded_video_id, subtitle_to_upload, sub_lang_code, sub_track_name):
                    logging.warning(f"{lang_log_prefix}Failed to upload subtitle for video {uploaded_video_id}.")

            target_playlist_id = lang_config.get("playlist_id")
            if target_playlist_id:
                logging.info(f"{lang_log_prefix}Target Playlist ID is '{target_playlist_id}'. Waiting before attempting add...")
                time.sleep(10) # Additional pause
                if not add_video_to_playlist(youtube_service, uploaded_video_id, target_playlist_id):
                    logging.warning(f"{lang_log_prefix}FAILED to add video {uploaded_video_id} to playlist {target_playlist_id}.")
            else:
                logging.warning(f"{lang_log_prefix}No Playlist ID for language '{lang_code}', video type '{video_type_key}'. Skipping playlist addition.")

            move_success = move_video_and_associated_files(video_to_upload, thumbnail_to_upload, subtitle_to_upload, sended_dir, origin_folder)
            if not move_success:
                logging.error(f"{lang_log_prefix}CRITICAL: Upload successful (ID: {uploaded_video_id}), but FAILED to move files. PLEASE MOVE MANUALLY.")
            
            send_date_str = date.today().strftime('%d/%m/%Y')
            send_time_str = datetime.now().strftime('%H:%M:%S')
            mark_video_as_sent(db_conn, origin_folder, send_date_str, send_time_str, db_table, db_key_psalm, db_key_verse)
            
            successful_uploads_in_type += 1
            logging.info(f"{lang_log_prefix}--- Finished Processing Language for Video Type '{video_type_key}' (Upload Successful) ---")
            # REMOVED THE BREAK HERE to process all languages for this video type.
            time.sleep(10) # Pause between languages of the same type

        else: # uploaded_video_id is None
            logging.error(f"{lang_log_prefix}Upload failed for video from folder: {origin_folder}. Files NOT moved/marked.")
            logging.info(f"{lang_log_prefix}--- Finished Processing Language for Video Type '{video_type_key}' (Upload Failed) ---")
            # Continue to next language if this one failed
        # --- End of common upload logic block ---

    logging.info(f"{day_log_prefix}--- Finished Processing Video Type (All Languages): {video_type_key}. Successful uploads in this type/slot: {successful_uploads_in_type} ---")
    return successful_uploads_in_type

# New function for INTERLEAVE_QUIZ_PSALM_SENDING = True
def process_single_upload_for_type_lang(
    youtube_service: build,
    db_conn: sqlite3.Connection,
    video_type_key: str,
    video_type_config: Dict[str, Any], # Full config for the video_type_key
    target_lang_code: str,
    schedule_iso: Optional[str],
    item_log_prefix: str # Specific log prefix for this item (e.g., includes Day, Slot, Interleave Item info)
) -> bool:
    """
    Attempts to upload ONE video for a specific language within a specific video type.
    Used when INTERLEAVE_QUIZ_PSALM_SENDING is True.

    Returns True if an upload was successful, False otherwise.
    """
    logging.info(f"{item_log_prefix}Attempting single upload for Video Type '{video_type_key}', Language '{target_lang_code}'.")

    db_table = video_type_config.get("db_table")
    db_key_psalm = video_type_config.get("db_key_column_psalm")
    db_key_verse = video_type_config.get("db_key_column_verse")

    if not all([db_table, db_key_psalm, db_key_verse]):
        logging.error(f"{item_log_prefix}Database configuration (table, key_psalm, key_verse) missing for video type '{video_type_key}'. Cannot proceed.")
        return False

    lang_config = video_type_config.get("languages", {}).get(target_lang_code)
    if not lang_config:
        logging.warning(f"{item_log_prefix}Language '{target_lang_code}' not configured for video type '{video_type_key}'. Cannot proceed.")
        return False

    source_dir = lang_config.get("source_path")
    sended_dir = lang_config.get("sended_path")

    if not source_dir or not sended_dir:
        logging.error(f"{item_log_prefix}Source or Sended path missing in configuration for language '{target_lang_code}', video type '{video_type_key}'. Cannot proceed.")
        return False

    sended_folder_name = sended_dir.name
    eligible_folders = find_eligible_folders(source_dir, sended_folder_name)
    if not eligible_folders:
        logging.warning(f"{item_log_prefix}No eligible video folders found in '{source_dir}' for '{target_lang_code}'. Upload attempt skipped.")
        return False

    selection = select_random_video_from_folders(list(eligible_folders)) # Pass a copy
    if not selection:
        logging.error(f"{item_log_prefix}Failed to select a video from available folders for '{target_lang_code}'. Upload attempt skipped.")
        return False

    video_to_upload, origin_folder = selection
    logging.info(f"{item_log_prefix}Selected video '{video_to_upload.name}' from folder '{origin_folder}'")

    # --- Common upload logic block ---
    thumbnail_to_upload = find_thumbnail_for_video(video_to_upload) if ENABLE_CUSTOM_THUMBNAIL else None
    if thumbnail_to_upload: logging.info(f"{item_log_prefix}Found thumbnail: {thumbnail_to_upload.name}")
    elif ENABLE_CUSTOM_THUMBNAIL: logging.info(f"{item_log_prefix}No matching thumbnail found.")

    subtitle_to_upload, subtitle_content = None, None
    if ENABLE_SUBTITLE_UPLOAD or APPEND_SUBTITLES_TO_DESCRIPTION:
        subtitle_to_upload = find_subtitle_for_video(video_to_upload)
        if subtitle_to_upload:
            logging.info(f"{item_log_prefix}Found subtitle file: {subtitle_to_upload.name}")
            subtitle_content = read_srt_content(subtitle_to_upload)
            if subtitle_content is None:
                logging.warning(f"{item_log_prefix}Found subtitle file '{subtitle_to_upload.name}' but failed to read content. Will not use.")
                subtitle_to_upload = None
        else:
            logging.info(f"{item_log_prefix}No matching subtitle file found for video {video_to_upload.name}")

    logging.info(f"{item_log_prefix}Formatting metadata...")
    title, description, tags = format_metadata(video_to_upload, origin_folder, lang_config, subtitle_content, subtitle_to_upload)

    logging.info(f"{item_log_prefix}Initiating video upload...")
    category_id = lang_config.get("category_id", "24")
    uploaded_video_id = upload_video(youtube_service, video_to_upload, title, description, tags, category_id, VIDEO_PRIVACY_STATUS, lang_config, schedule_iso)

    if uploaded_video_id:
        logging.info(f"{item_log_prefix}Successfully uploaded video. Video ID: {uploaded_video_id}")
        logging.info(f"{item_log_prefix}Watch URL: https://www.youtube.com/watch?v={uploaded_video_id}")
        time.sleep(5) 

        if ENABLE_CUSTOM_THUMBNAIL and thumbnail_to_upload:
            if not set_thumbnail(youtube_service, uploaded_video_id, thumbnail_to_upload):
                logging.warning(f"{item_log_prefix}Failed to set custom thumbnail for video {uploaded_video_id}.")

        if ENABLE_SUBTITLE_UPLOAD and subtitle_to_upload and subtitle_content is not None:
            time.sleep(5) 
            sub_lang_code = lang_config.get('lang_code_iso', 'en')
            sub_track_name = lang_config.get('subtitle_track_name', 'Subtitles')
            if not upload_subtitle(youtube_service, uploaded_video_id, subtitle_to_upload, sub_lang_code, sub_track_name):
                logging.warning(f"{item_log_prefix}Failed to upload subtitle for video {uploaded_video_id}.")

        target_playlist_id = lang_config.get("playlist_id")
        if target_playlist_id:
            logging.info(f"{item_log_prefix}Target Playlist ID is '{target_playlist_id}'. Waiting before attempting add...")
            time.sleep(10) 
            if not add_video_to_playlist(youtube_service, uploaded_video_id, target_playlist_id):
                logging.warning(f"{item_log_prefix}FAILED to add video {uploaded_video_id} to playlist {target_playlist_id}.")
        else:
            logging.warning(f"{item_log_prefix}No Playlist ID for language '{target_lang_code}', video type '{video_type_key}'. Skipping playlist addition.")

        move_success = move_video_and_associated_files(video_to_upload, thumbnail_to_upload, subtitle_to_upload, sended_dir, origin_folder)
        if not move_success:
            logging.error(f"{item_log_prefix}CRITICAL: Upload successful (ID: {uploaded_video_id}), but FAILED to move files. PLEASE MOVE MANUALLY.")
        
        send_date_str = date.today().strftime('%d/%m/%Y')
        send_time_str = datetime.now().strftime('%H:%M:%S')
        mark_video_as_sent(db_conn, origin_folder, send_date_str, send_time_str, db_table, db_key_psalm, db_key_verse)
        
        logging.info(f"{item_log_prefix}--- Single Upload Successful ---")
        return True
    else: # uploaded_video_id is None
        logging.error(f"{item_log_prefix}Upload failed for video from folder: {origin_folder}. Files NOT moved/marked.")
        logging.info(f"{item_log_prefix}--- Single Upload Failed ---")
        return False
    # --- End of common upload logic block ---

# --- Main Execution ---
def main():
    """
    Main function to orchestrate the video upload process.
    Connects to DB, authenticates, finds unsent videos, and schedules/uploads them
    for a specified number of days across configured video types and languages.
    """
    start_time = time.time()
    print("DEBUG: Entering main function.")
    logging.info(f"--- Starting Multi-Type/Language YouTube Upload Script ---")
    # ... (logging for scheduling config remains similar) ...

    db_conn = connect_db(DB_PATH)
    if not db_conn:
        logging.critical("Database connection failed. Exiting.")
        sys.exit(1)

    initialize_db(db_conn, VIDEO_TYPES) # Pass VIDEO_TYPES to initialize_db

    youtube_service = get_authenticated_service()
    if not youtube_service:
        logging.critical("YouTube authentication failed. Exiting.")
        db_conn.close()
        sys.exit(1)

    logging.info("--- Starting Playlist ID Fetch/Create Phase ---")
    for video_type_key, video_type_config in VIDEO_TYPES.items():
        if not video_type_config.get("enabled", True):
            logging.info(f"Skipping playlist fetch/create for disabled video type: {video_type_key}")
            continue
        for lang_code, lang_config in video_type_config.get("languages", {}).items():
            playlist_name = lang_config.get("playlist_name")
            if not playlist_name:
                logging.warning(f"No playlist_name configured for Video Type '{video_type_key}', Lang '{lang_code}'. Skipping playlist fetch.")
                continue
            logging.info(f"Processing playlist for Video Type '{video_type_key}' [{lang_code}]: '{playlist_name}'")
            playlist_id = get_or_create_playlist(youtube_service, playlist_name)
            if playlist_id:
                # Store playlist_id back into the config
                VIDEO_TYPES[video_type_key]["languages"][lang_code]["playlist_id"] = playlist_id
                logging.info(f"Successfully obtained/stored Playlist ID for [{lang_code}], Type '{video_type_key}': {playlist_id}")
            else:
                logging.error(f"FAILED to obtain Playlist ID for [{lang_code}], Type '{video_type_key}' ('{playlist_name}').")
    logging.info("--- Finished Playlist ID Fetch/Create Phase ---")
    logging.debug(f"Current state of VIDEO_TYPES dictionary after playlist fetch: {VIDEO_TYPES}")

    # ... (Accessibility Note and Start Date Determination logic remains similar) ...
    start_date_for_scheduling = date.today()
    if ENABLE_SCHEDULING and START_SCHEDULING_AFTER_LAST_UPLOADED:
        latest_scheduled_dt_utc = get_latest_scheduled_upload_time(youtube_service)
        if latest_scheduled_dt_utc:
            start_date_for_scheduling = latest_scheduled_dt_utc.date() + timedelta(days=1)
            logging.info(f"Last scheduled video for {latest_scheduled_dt_utc.date()}. New scheduling starts from {start_date_for_scheduling}.")
        else:
            logging.info(f"No future-scheduled videos found. Scheduling starts from today: {start_date_for_scheduling}.")
    elif ENABLE_SCHEDULING:
        logging.info(f"Scheduling starts from today: {start_date_for_scheduling} (START_SCHEDULING_AFTER_LAST_UPLOADED is False).")

    iterations = NUM_DAYS_TO_SCHEDULE if ENABLE_SCHEDULING and NUM_DAYS_TO_SCHEDULE > 0 else 1
    logging.info(f"Total upload iterations (days) to perform: {iterations}")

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

    total_successful_uploads_overall = 0

    try:
        for day_offset in range(iterations):
            publish_date = start_date_for_scheduling + timedelta(days=day_offset)
            schedule_slots_for_this_day: List[Optional[str]] = []
            day_description_for_log = f"Day {day_offset+1}/{iterations} ({publish_date.strftime('%Y-%m-%d')})"
            successful_uploads_for_this_day_across_all_slots = 0

            if ENABLE_SCHEDULING:
                times_to_schedule = TRIPLE_SCHEDULE_TIMES_HHMMSS if ENABLE_TRIPLE_SCHEDULING else [base_schedule_time_str]
                logging.info(f"[{day_description_for_log}] Preparing {len(times_to_schedule)} schedule slot(s).")
                for time_hhmmss in times_to_schedule:
                    try:
                        slot_iso = f"{publish_date.strftime('%Y-%m-%d')}T{time_hhmmss}{base_schedule_offset_str}"
                        schedule_slots_for_this_day.append(slot_iso)
                    except Exception as e:
                        logging.error(f"[{day_description_for_log}] Error constructing ISO for slot {time_hhmmss}: {e}. Slot skipped.")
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
                
                successful_uploads_this_slot = 0 # Reset for each slot

                if INTERLEAVE_QUIZ_PSALM_SENDING:
                    logging.info(f"{day_log_prefix}Interleaved sending enabled. Processing sequence for this slot...")
                    for item_idx, (video_type_to_process, lang_to_process) in enumerate(INTERLEAVED_UPLOAD_SEQUENCE):
                        # Construct a detailed log prefix for each item in the interleaved sequence
                        item_specific_log_prefix = f"{day_log_prefix}Interleave Item {item_idx+1}/{len(INTERLEAVED_UPLOAD_SEQUENCE)} ({video_type_to_process}/{lang_to_process}): "
                        
                        video_type_config = VIDEO_TYPES.get(video_type_to_process)
                        if not video_type_config or not video_type_config.get("enabled", True):
                            logging.warning(f"{item_specific_log_prefix}Video type '{video_type_to_process}' not found in VIDEO_TYPES or is disabled. Skipping this item in sequence.")
                            continue

                        # Check if the specific language is configured for this video type
                        if lang_to_process not in video_type_config.get("languages", {}):
                            logging.warning(f"{item_specific_log_prefix}Language '{lang_to_process}' not configured for video type '{video_type_to_process}'. Skipping this item in sequence.")
                            continue
                            
                        upload_succeeded = process_single_upload_for_type_lang(
                            youtube_service=youtube_service,
                            db_conn=db_conn,
                            video_type_key=video_type_to_process,
                            video_type_config=video_type_config,
                            target_lang_code=lang_to_process,
                            schedule_iso=current_schedule_iso_for_slot,
                            item_log_prefix=item_specific_log_prefix
                        )
                        if upload_succeeded:
                            successful_uploads_this_slot += 1
                            logging.info(f"{item_specific_log_prefix}Successfully processed. Pausing briefly.")
                            time.sleep(10) # Brief pause after a successful upload in the sequence
                        else:
                            logging.info(f"{item_specific_log_prefix}Processing failed or skipped for this item.")
                    logging.info(f"{day_log_prefix}Finished processing interleaved sequence for this slot.")
                else: # Batch sending (original behavior, but improved to do all langs per type)
                    logging.info(f"{day_log_prefix}Batch sending enabled (by video type, then all its languages).")
                    for video_type_key, video_type_config in VIDEO_TYPES.items():
                        if not video_type_config.get("enabled", True):
                            logging.info(f"{day_log_prefix}Skipping disabled video type: {video_type_key}")
                            continue

                        uploads_in_type_for_slot = process_video_type_for_slot(
                            youtube_service=youtube_service,
                            db_conn=db_conn,
                            video_type_key=video_type_key,
                            video_type_config=video_type_config,
                            schedule_iso=current_schedule_iso_for_slot,
                            day_log_prefix=day_log_prefix # General slot prefix
                        )
                        successful_uploads_this_slot += uploads_in_type_for_slot
                        if uploads_in_type_for_slot > 0:
                            time.sleep(10) # Pause if uploads were made for this type before next type

                successful_uploads_for_this_day_across_all_slots += successful_uploads_this_slot
                total_successful_uploads_overall += successful_uploads_this_slot
                logging.info(f"{day_log_prefix}--- Finished processing slot. Successful uploads in this slot: {successful_uploads_this_slot} ---")

                if ENABLE_SCHEDULING and slot_index < len(schedule_slots_for_this_day) - 1:
                    # Optional: Pause between slots
                    pass

            logging.info(f"--- Finished all processing for {day_description_for_log}. Total successful uploads this day: {successful_uploads_for_this_day_across_all_slots} ---")

            if iterations > 1 and day_offset < iterations - 1:
                # wait_time_seconds = 60
                # logging.info(f"Pausing for {wait_time_seconds} seconds before next day's cycle...")
                # time.sleep(wait_time_seconds)
                pass

    except QuotaExceededError as qe:
        logging.error(f"STOPPING SCRIPT DUE TO YOUTUBE QUOTA: {qe}")
        logging.warning("YouTube API Quota Exceeded. Further uploads for the current run have been cancelled.")
        # The script will naturally proceed to the finally/cleanup block.

    db_conn.close()
    logging.info("Database connection closed.")
    end_time = time.time()
    duration = end_time - start_time
    minutes = int(duration // 60)
    seconds = duration % 60
    logging.info(f"--- YouTube Upload Script Finished ---")
    logging.info(f"Total successful uploads across all days and slots: {total_successful_uploads_overall}")
    logging.info(f"Total execution time: {minutes} minutes and {seconds:.2f} seconds")
    if total_successful_uploads_overall == 0:
        logging.warning("No videos were successfully uploaded. Check logs for errors.")

    # --- Execute X (Twitter) Uploader Script if configured ---
    if EXECUTE_X_UPLOADER_SCRIPT:
        logging.info(f"--- Attempting to execute X (Twitter) uploader script: {X_UPLOADER_SCRIPT_NAME} ---")
        try:
            current_script_dir = Path(__file__).resolve().parent
            path_to_x_script = current_script_dir / X_UPLOADER_SUBDIR / X_UPLOADER_SCRIPT_NAME
            if path_to_x_script.is_file():
                logging.info(f"Executing: {sys.executable} {str(path_to_x_script)}")
                # Using sys.executable to ensure it runs with the same Python interpreter
                result = subprocess.run([sys.executable, str(path_to_x_script)], capture_output=True, text=True, check=False)
                logging.info(f"X Uploader Script STDOUT:\n{result.stdout}")
                if result.stderr:
                    logging.error(f"X Uploader Script STDERR:\n{result.stderr}")
                logging.info(f"X Uploader Script finished with exit code {result.returncode}.")
                if result.returncode != 0:
                    logging.warning(f"The X Uploader script ({X_UPLOADER_SCRIPT_NAME}) finished with a non-zero exit code: {result.returncode}. Check its logs for details.")
            else:
                logging.error(f"X Uploader script not found at: {str(path_to_x_script)}")
        except Exception as e:
            logging.error(f"Failed to execute X (Twitter) uploader script: {e}", exc_info=True)

if __name__ == "__main__":
    print("DEBUG: Entering __main__ block.")
    try:
        main()
    except KeyboardInterrupt:
        logging.warning("Script execution interrupted by user (Ctrl+C).")
        sys.exit(1)
    except Exception as e:
        logging.critical(f"An unexpected critical error occurred in main execution: {e}", exc_info=True)
        sys.exit(1)
