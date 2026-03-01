# -*- coding: utf-8 -*-

import os
import random
import sys
import time
import logging
import shutil
import re
from pathlib import Path
from typing import Optional, Tuple, List, Dict, Any
# MODIFICADO: Importar timedelta e timezone para cálculo de datas e fusos horários
from datetime import datetime, timedelta, date, timezone

# Google API Libraries
import google.oauth2.credentials # type: ignore
import google_auth_oauthlib.flow # type: ignore
from googleapiclient.discovery import build # type: ignore
from googleapiclient.errors import HttpError # type: ignore
from googleapiclient.http import MediaFileUpload # type: ignore
from google.auth.transport.requests import Request # type: ignore

# --- Configuration ---
# Common Settings
CLIENT_SECRETS_FILE = 'client_secret_Enviador_BlessedQUIZ.json'
TOKEN_PICKLE_FILE = 'token.json'
API_SERVICE_NAME = 'youtube'
API_VERSION = 'v3'

SCOPES = [
    'https://www.googleapis.com/auth/youtube',
    'https://www.googleapis.com/auth/youtube.force-ssl'
]

# Video/Thumbnail/Subtitle Selection
ALLOWED_VIDEO_EXTENSIONS = ('.mp4', '.mov', '.avi', '.wmv', '.mkv', '.flv')
ALLOWED_THUMBNAIL_EXTENSIONS = ('.jpg', '.jpeg', '.png')
ALLOWED_SUBTITLE_EXTENSION = '.srt' # Define subtitle extension

# --- LANGUAGE SPECIFIC CONFIGURATION ---
# (Mantido como no original - omitido para brevidade)
LANGUAGES: Dict[str, Dict[str, Any]] = {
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
        "playlist_id": None,
        "lang_code_iso": "en",
        "location_description": "United States",
        "location_lat": 39.8283,
        "location_lon": -98.5795,
        "psalm_label": "Psalm",
        "verse_label": "Verse",
        "subtitle_track_name": "English Subtitles" # Name for the caption track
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
        "playlist_id": None,
        "lang_code_iso": "pt-BR",
        "location_description": "United States",
        "location_lat": 39.8283,
        "location_lon": -98.5795,
        "psalm_label": "Salmo",
        "verse_label": "Versículo",
        "subtitle_track_name": "Legendas em Português" # Name for the caption track
    }
}

# General Video Settings
VIDEO_PRIVACY_STATUS = 'public' # 'private', 'public', 'unlisted'

# Scheduling Configuration
ENABLE_SCHEDULING = True # MODIFICADO: Habilitar por padrão para testar a nova funcionalidade
# --- NOVA CONFIGURAÇÃO ---
# Se True, tenta encontrar o último vídeo agendado e começa a agendar a partir do dia seguinte.
# Se False, ou se nenhum vídeo agendado for encontrado, começa a partir de hoje (ou da data em SCHEDULE_BASE_DATETIME_ISO).
START_SCHEDULING_AFTER_LAST_UPLOADED = True
# Define quantos dias *consecutivos* a partir de hoje serão agendados.
# Se ENABLE_SCHEDULING = False, esta variável é ignorada.
# Se ENABLE_SCHEDULING = True e NUM_DAYS_TO_SCHEDULE = 1, agenda para hoje (ou data em SCHEDULE_DATETIME_ISO).
# Se ENABLE_SCHEDULING = True e NUM_DAYS_TO_SCHEDULE > 1, agenda para hoje, amanhã, etc.
NUM_DAYS_TO_SCHEDULE = 7 # Exemplo: Agendará para hoje, amanhã e depois de amanhã.

# Define a HORA e o FUSO HORÁRIO base para o agendamento diário.
# A data será calculada dinamicamente. O formato DEVE ser ISO 8601.
# Exemplo: "2024-12-31T20:00:00-03:00" - Usaremos T20:00:00-03:00 deste exemplo.
# Se esta string for inválida, usará um padrão (20:00:00 UTC).
SCHEDULE_BASE_DATETIME_ISO = "2024-04-27T20:00:00-03:00" # MANTIDO: Usado para extrair HORA e FUSO.

# --- FIM NOVA CONFIGURAÇÃO ---

# Custom Thumbnail Configuration
ENABLE_CUSTOM_THUMBNAIL = True

# Subtitle Configuration
ENABLE_SUBTITLE_UPLOAD = True
APPEND_SUBTITLES_TO_DESCRIPTION = True
SUBTITLE_DESCRIPTION_PLACEHOLDER = "Legendas não disponíveis para descrição." # Text if no SRT found or read fails

# --- Logging Configuration ---
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s [%(funcName)s:%(lineno)d] - %(message)s',
    handlers=[
        logging.FileHandler("youtube_uploader.log", encoding='utf-8'),
        logging.StreamHandler()
    ]
)

# --- Helper Functions ---

# (get_authenticated_service, find_eligible_folders, select_random_video,
#  find_subtitle_for_video, read_srt_content, parse_srt_to_text, format_metadata
#  find_thumbnail_for_video, set_thumbnail, upload_subtitle,
#  get_or_create_playlist, add_video_to_playlist, move_video_to_sended)
# --- NENHUMA ALTERAÇÃO NECESSÁRIA NAS FUNÇÕES ACIMA ---
# --- Elas serão chamadas dentro do novo loop de dias ---
# --- Exceto por uma pequena adaptação em upload_video ---

# --- Funções existentes (sem alterações, omitidas para brevidade) ---
def get_authenticated_service() -> Optional[build]:
    """Authenticates the user and returns an authorized YouTube service object."""
    credentials = None
    token_path = Path(TOKEN_PICKLE_FILE)
    secrets_path = Path(CLIENT_SECRETS_FILE)

    if not secrets_path.is_file():
        logging.error(f"OAuth client secrets file not found at: {CLIENT_SECRETS_FILE}")
        logging.error("Download it from Google Cloud Console > APIs & Services > Credentials")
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
                logging.info(f"Saving credentials to: {token_path}")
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
        logging.error(f"Client secrets file not found at {CLIENT_SECRETS_FILE}")
        return None
    except Exception as e:
        logging.error(f"An unexpected error occurred during authentication: {e}", exc_info=True)
        if token_path.exists():
             try:
                 token_path.unlink(missing_ok=True)
                 logging.info(f"Removed potentially corrupt token file: {token_path}")
             except OSError as unlink_err:
                 logging.error(f"Error removing token file {token_path} after error: {unlink_err}")
        return None

def find_eligible_folders(source_dir: Path, sended_folder_name: str) -> List[Path]:
    """Scans the specific language source directory for eligible subfolders."""
    eligible_folders = []
    if not source_dir.is_dir():
        logging.error(f"Source directory not found or is not a directory: {source_dir}")
        return []

    logging.info(f"Scanning for non-empty video folders in: {source_dir}")
    for item in source_dir.iterdir():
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

def select_random_video(eligible_folders: List[Path]) -> Optional[Tuple[Path, str]]:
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
            # MODIFICADO: Tentar remover a pasta da lista para não selecioná-la novamente neste dia
            try:
                eligible_folders.remove(chosen_folder)
                logging.info(f"Removed folder '{chosen_folder.name}' from eligible list for this run due to no videos found inside.")
            except ValueError:
                pass # Should not happen if it came from the list, but safety first
            return None # Indicate failure for this attempt

        chosen_video = random.choice(video_files)
        logging.info(f"Randomly selected video file: {chosen_video.name}")

        return chosen_video, chosen_folder.name

    except IndexError:
         logging.error("IndexError during random selection (possibly folder became empty?).")
         # Tentar remover a pasta se possível (pode já ter sido removida)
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
    logging.debug(f"Parsed SRT text (first 100 chars): {parsed_text[:100]}...")
    return parsed_text

def format_metadata(video_path: Path, folder_name: str, lang_config: Dict[str, Any], subtitle_content: Optional[str] = None, srt_path: Optional[Path] = None) -> Tuple[str, str, List[str]]:
    """
    Formats title, description, and tags using language-specific templates.
    """
    filename = video_path.name
    filename_no_ext = video_path.stem
    foldername_tag = re.sub(r'\W+', '_', folder_name).lower()

    psalm_num = None
    verse_num = None
    psalm_verse_text = ""
    psalm_label = lang_config.get("psalm_label", "Psalm")
    verse_label = lang_config.get("verse_label", "Verse")
    try:
        parts = folder_name.split('_')
        if len(parts) == 2 and parts[0].isdigit() and parts[1].isdigit():
            psalm_num = parts[0]
            verse_num = parts[1]
            psalm_verse_text = f"{psalm_label} {psalm_num}, {verse_label} {verse_num}"
            logging.info(f"Extracted reference from folder '{folder_name}': {psalm_verse_text}")
        else:
            if '_' in folder_name and any(c.isdigit() for c in folder_name):
                 logging.debug(f"Folder name '{folder_name}' does not match 'Psalm_Verse' pattern.")
            else:
                 logging.debug(f"Folder name '{folder_name}' not in 'Psalm_Verse' format, skipping reference extraction.")
    except Exception as e:
        logging.warning(f"Error parsing folder name '{folder_name}' for Psalm/Verse: {e}")

    srt_name_part = ""
    if srt_path and srt_path.is_file():
        try:
            stem = srt_path.stem
            match = re.search(r'(\d{2})_(\d{2})_(\d{2})$', stem)
            if match:
                srt_name_part = "".join(match.groups())
                logging.debug(f"Calculado srt_name_part (HHMMSS): '{srt_name_part}' de '{srt_path.name}'")
            else:
                logging.warning(f"Não foi possível encontrar o padrão HH_MM_SS no final do nome do arquivo SRT: '{srt_path.name}'. Usando string vazia para srt_name_part.")
        except Exception as e:
            logging.warning(f"Erro ao processar nome do arquivo SRT '{srt_path.name}' para extrair HHMMSS: {e}")
    else:
        logging.debug("Nenhum srt_path válido fornecido para formatação do título.")

    subtitle_text_for_desc = SUBTITLE_DESCRIPTION_PLACEHOLDER
    if APPEND_SUBTITLES_TO_DESCRIPTION and subtitle_content:
        parsed_subtitle_text = parse_srt_to_text(subtitle_content)
        if parsed_subtitle_text:
            subtitle_text_for_desc = parsed_subtitle_text
            logging.debug("Using parsed subtitle text for description.")
        else:
            logging.warning("Parsing SRT content yielded empty result. Using placeholder.")
    elif APPEND_SUBTITLES_TO_DESCRIPTION:
        logging.debug("Subtitle appending enabled, but no content provided/read. Using placeholder.")
    else:
         logging.debug("Subtitle appending disabled. Using placeholder.")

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
    except KeyError as e:
        logging.warning(f"Placeholder {e} in title_template not found. Using default.")
        title = filename_no_ext

    try:
        description = description_template.format(**replacements)
        max_desc_len = 4800
        if len(description.encode('utf-8')) > max_desc_len:
             logging.warning(f"Formatted description exceeds {max_desc_len} bytes, truncating.")
             description = description.encode('utf-8')[:max_desc_len].decode('utf-8', 'ignore')
             description += "\n[... Description truncated ...]"
    except KeyError as e:
        logging.warning(f"Placeholder {e} in description_template not found. Using default.")
        description = subtitle_text_for_desc
    except Exception as e:
         logging.error(f"Unexpected error formatting description: {e}", exc_info=True)
         description = SUBTITLE_DESCRIPTION_PLACEHOLDER

    tags_list = list(base_tags)
    tags_list.append(foldername_tag)
    if psalm_num: tags_list.append(f"{psalm_label.lower().replace(' ','')}{psalm_num}")
    if verse_num: tags_list.append(f"{verse_label.lower().replace(' ','')}{verse_num}")
    tags_list = list(set(filter(None, tags_list)))

    logging.debug(f"Formatted Title: {title}")
    logging.debug(f"Formatted Description (start): {description[:150]}...")
    logging.debug(f"Formatted Tags: {tags_list}")

    return title, description, tags_list

# --- MODIFICADO: Adicionado parâmetro schedule_iso ---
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
        # MODIFICADO: Usar date.today() para consistência com cálculo de offset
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
                # privacyStatus e publishAt serão definidos abaixo
            },
            'recordingDetails': recording_details
        }

        is_scheduled = False
        effective_privacy_status = privacy_status # Status base

        # --- MODIFIED SCHEDULING LOGIC ---
        if ENABLE_SCHEDULING and schedule_iso: # Verifica flag global E se uma data foi passada
            iso_pattern = r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(\.\d+)?(Z|[+-]\d{2}:\d{2})$"
            if re.match(iso_pattern, schedule_iso):
                logging.info(f"Scheduling video to be published at: {schedule_iso}")
                body['status']['privacyStatus'] = 'private' # Vídeos agendados DEVEM ser privados inicialmente
                body['status']['publishAt'] = schedule_iso
                is_scheduled = True
                effective_privacy_status = 'private (scheduled)' # Para logging
            else:
                # Data inválida passada, usar status base
                logging.warning(f"Invalid schedule_iso format provided: '{schedule_iso}'. Uploading with base privacy status: {privacy_status}")
                body['status']['privacyStatus'] = privacy_status
        else:
            # Sem agendamento (ou flag desligada ou sem data específica)
            body['status']['privacyStatus'] = privacy_status
            log_msg = f"Uploading with privacy status: {privacy_status}"
            if ENABLE_SCHEDULING and not schedule_iso:
                # Isso pode acontecer se NUM_DAYS_TO_SCHEDULE=0 ou erro no cálculo da data
                 log_msg += " (Scheduling enabled but no specific date provided for this upload)"
            elif not ENABLE_SCHEDULING:
                 log_msg += " (Scheduling is disabled)"
            logging.info(log_msg)
        # --- END MODIFIED SCHEDULING LOGIC ---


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
                    # --- MODIFICADO: Mensagem de sucesso inclui data agendada ---
                    upload_message = f"Video upload successful! Video ID: {response['id']}"
                    if is_scheduled: # Usa a flag definida acima
                        upload_message += f" - Scheduled for {schedule_iso}" # Usa a data que foi efetivamente usada
                    logging.info(upload_message)
                    # --- FIM MODIFICAÇÃO ---
                    return response['id']
            except HttpError as e:
                if e.resp.status == 400 and 'uploadLimitExceeded' in str(e.content):
                     logging.error(f"Upload failed: YouTube daily upload limit exceeded. Reason: {e.content.decode('utf-8')}")
                     return None # Limite atingido, não adianta tentar mais hoje
                elif e.resp.status in [500, 502, 503, 504]:
                    logging.warning(f"HTTP Error {e.resp.status}, retrying ({retry_count+1}/{max_retries})...")
                    retry_count += 1
                    if retry_count >= max_retries:
                        logging.error(f"Max retries reached for HTTP {e.resp.status}. Upload failed.")
                        # Re-raise a última exceção para ser capturada abaixo
                        raise e
                    # Backoff exponencial com jitter
                    time.sleep((2 ** retry_count) + random.random())
                else:
                    logging.error(f"Non-retryable HTTP error during upload: {e}", exc_info=False)
                    try:
                        error_details = e.content.decode('utf-8')
                        logging.error(f"Error details: {error_details}")
                    except Exception:
                        logging.error("Could not decode error details.")
                    return None # Erro não recuperável
            except Exception as e:
                 # Captura outras exceções durante o chunk (ex: conexão perdida)
                 logging.error(f"Unexpected error during upload chunk: {e}", exc_info=True)
                 # Tentar retentar pode ser uma opção aqui também, mas por simplicidade, falhamos
                 return None

    except HttpError as e:
        # Captura erros na chamada inicial de insert()
        if e.resp.status == 400 and 'uploadLimitExceeded' in str(e.content):
             logging.error(f"Upload failed: YouTube daily upload limit exceeded during initiation. Reason: {e.content.decode('utf-8')}")
        else:
            logging.error(f"HTTP error during upload initiation: {e}", exc_info=False)
            try:
                error_details = e.content.decode('utf-8')
                logging.error(f"Error details: {error_details}")
            except Exception:
                logging.error("Could not decode error details.")
        return None
    except Exception as e:
        # Captura outros erros inesperados na configuração do upload
        logging.error(f"Unexpected error during upload setup: {e}", exc_info=True)
        return None

    # Se chegou aqui, algo deu errado e não retornou ID ou None explicitamente antes
    logging.error("Upload function finished unexpectedly without returning a video ID.")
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
        max_videos_to_scan = 100 # Scan up to 100 most recent videos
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
                    publish_at_dt = datetime.fromisoformat(publish_at_str).astimezone(timezone.utc)
                    if publish_at_dt > datetime.now(timezone.utc): # Scheduled for the future
                        logging.debug(f"Found future-scheduled video {video['id']} at {publish_at_dt.isoformat()}")
                        if latest_publish_at_utc is None or publish_at_dt > latest_publish_at_utc:
                            latest_publish_at_utc = publish_at_dt
        
        if latest_publish_at_utc:
            logging.info(f"Latest future-scheduled upload time found: {latest_publish_at_utc.isoformat()}")
        else:
            logging.info("No future-scheduled videos found among the scanned recent uploads.")
        return latest_publish_at_utc
    except HttpError as e:
        logging.error(f"YouTube API HttpError while fetching latest scheduled time: {e.resp.status} - {e.content}", exc_info=False)
        return None
    except Exception as e:
        logging.error(f"Unexpected error fetching latest scheduled time: {e}", exc_info=True)
        return None

# --- Funções existentes (sem alterações, omitidas para brevidade) ---
def find_thumbnail_for_video(video_path: Path) -> Optional[Path]:
    """Looks for a thumbnail file matching the video's base name."""
    base_name = video_path.stem
    folder = video_path.parent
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
        if mimetype == 'image/jpg': mimetype = 'image/jpeg'

        media = MediaFileUpload(str(thumbnail_path), mimetype=mimetype, resumable=False)

        request = youtube.thumbnails().set(
            videoId=video_id,
            media_body=media
        )
        response = request.execute()
        logging.info(f"Successfully set custom thumbnail.")
        return True

    except HttpError as e:
        logging.error(f"HTTP error setting thumbnail: {e}", exc_info=True)
        try:
            details = e.content.decode('utf-8')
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
                'isDraft': False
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
                if e.resp.status in [500, 502, 503, 504] and retry_count < max_retries:
                    logging.warning(f"HTTP Error {e.resp.status} during subtitle upload, retrying ({retry_count+1}/{max_retries})...")
                    retry_count += 1
                    time.sleep((2 ** retry_count) + random.random())
                else:
                    logging.error(f"HTTP error during subtitle upload: {e}", exc_info=True)
                    try: logging.error(f"Subtitle Upload Error details: {e.content.decode('utf-8')}")
                    except Exception: pass
                    return False
            except Exception as e:
                 logging.error(f"Unexpected error during subtitle upload chunk: {e}", exc_info=True)
                 return False

    except HttpError as e:
        logging.error(f"HTTP error initiating subtitle upload: {e}", exc_info=True)
        try: logging.error(f"Subtitle Initiation Error details: {e.content.decode('utf-8')}")
        except Exception: pass
        return False
    except Exception as e:
        logging.error(f"Unexpected error during subtitle upload setup: {e}", exc_info=True)
        return False

    return False # Should not be reached if successful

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
        logging.error(f"HTTP error during find/create playlist '{playlist_name}': {e}", exc_info=True)
        try: logging.error(f"Playlist Find/Create Error details: {e.content.decode('utf-8')}")
        except Exception: pass
        return None
    except Exception as e:
        logging.error(f"Unexpected error during find/create playlist '{playlist_name}': {e}", exc_info=True)
        return None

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
        logging.error(f"FAILED to add video '{video_id}' to playlist '{playlist_id}': {e}", exc_info=True)
        try:
            details = e.content.decode('utf-8')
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

def move_video_to_sended(video_path: Path, thumbnail_path: Optional[Path], subtitle_path: Optional[Path], sended_base_dir: Path, origin_folder_name: str) -> bool:
    """
    Moves video, thumbnail, and subtitle files to the language-specific 'Sended' directory.
    """
    video_move_success = False
    try:
        target_folder = sended_base_dir / origin_folder_name
        target_video_path = target_folder / video_path.name

        logging.info(f"Attempting to move video '{video_path.name}' to '{target_video_path}'")
        target_folder.mkdir(parents=True, exist_ok=True) # Cria pasta de destino se não existir

        # Mover Vídeo
        shutil.move(str(video_path), str(target_video_path))
        logging.info(f"Successfully moved video '{video_path.name}'")
        video_move_success = True # Marcar sucesso principal aqui

        # Mover Thumbnail (se existir)
        if thumbnail_path and thumbnail_path.is_file():
            target_thumb_path = target_folder / thumbnail_path.name
            logging.info(f"Attempting to move thumbnail '{thumbnail_path.name}' to '{target_thumb_path}'")
            try:
                # Verificar se o arquivo ainda existe na origem antes de mover
                if thumbnail_path.is_file():
                    shutil.move(str(thumbnail_path), str(target_thumb_path))
                    logging.info(f"Successfully moved thumbnail '{thumbnail_path.name}'")
                else:
                    logging.warning(f"Thumbnail '{thumbnail_path.name}' no longer found at source, likely already moved or deleted.")
            except Exception as thumb_e:
                logging.error(f"FAILED to move thumbnail '{thumbnail_path.name}': {thumb_e}", exc_info=True)
                logging.error(f"Please move thumbnail '{thumbnail_path}' manually to '{target_folder}'.")

        # Mover Legenda (se existir)
        if subtitle_path and subtitle_path.is_file():
            target_subtitle_path = target_folder / subtitle_path.name
            logging.info(f"Attempting to move subtitle '{subtitle_path.name}' to '{target_subtitle_path}'")
            try:
                 # Verificar se o arquivo ainda existe na origem antes de mover
                if subtitle_path.is_file():
                    shutil.move(str(subtitle_path), str(target_subtitle_path))
                    logging.info(f"Successfully moved subtitle '{subtitle_path.name}'")
                else:
                    logging.warning(f"Subtitle '{subtitle_path.name}' no longer found at source, likely already moved or deleted.")
            except Exception as sub_e:
                logging.error(f"FAILED to move subtitle '{subtitle_path.name}': {sub_e}", exc_info=True)
                logging.error(f"Please move subtitle '{subtitle_path}' manually to '{target_folder}'.")

        return video_move_success # Retorna True se o vídeo foi movido

    except FileNotFoundError:
        # Isso pode acontecer se outro processo mover o arquivo entre a seleção e a movimentação
        logging.error(f"Error moving video: Source file not found at {video_path}. It might have been moved already.")
        # Considerar True se o objetivo é que não esteja mais na origem? Ou False porque a *operação* falhou?
        # Vamos manter False para indicar que *esta* operação falhou.
        return False
    except PermissionError:
        logging.error(f"Error moving video: Permission denied for source '{video_path}' or target '{target_folder}'. Check file/folder permissions.")
        return False
    except OSError as e:
        # Erros gerais do sistema operacional (disco cheio, etc.)
        logging.error(f"OS error moving video file '{video_path.name}': {e}", exc_info=True)
        return False
    except Exception as e:
        # Captura qualquer outra exceção inesperada
        logging.error(f"Unexpected error during file move operation for video '{video_path.name}': {e}", exc_info=True)
        return False


# --- Main Execution ---
def main():
    """
    Main function to orchestrate the video upload process.
    Attempts to upload one video for each configured language sequentially.
    If ENABLE_SCHEDULING is True, it will attempt to schedule uploads for
    NUM_DAYS_TO_SCHEDULE consecutive days, starting from today.
    Includes location, thumbnail, playlist, and subtitle handling.
    """
    start_time = time.time()
    logging.info(f"--- Starting Multi-Language YouTube Upload Script (V9 - Dynamic Scheduling Start) ---")
    logging.info(f"Scheduling Enabled: {ENABLE_SCHEDULING}")
    if ENABLE_SCHEDULING:
        logging.info(f"Number of Days to Schedule: {NUM_DAYS_TO_SCHEDULE}")
        logging.info(f"Start Scheduling After Last Uploaded: {START_SCHEDULING_AFTER_LAST_UPLOADED}")
        logging.info(f"Base Schedule Time/Offset Source: {SCHEDULE_BASE_DATETIME_ISO}")

    # 1. Authenticate
    youtube_service = get_authenticated_service()
    if not youtube_service:
        logging.critical("Authentication failed. Exiting.")
        sys.exit(1)

    # 2. Pre-fetch/Create Playlists (Fazemos isso uma vez no início)
    logging.info("--- Starting Playlist ID Fetch/Create Phase ---")
    playlists_ok = True
    for lang_code, config in LANGUAGES.items():
        playlist_name = config["playlist_name"]
        logging.info(f"Processing playlist for [{lang_code}]: '{playlist_name}'")
        playlist_id = get_or_create_playlist(youtube_service, playlist_name)
        if playlist_id:
            LANGUAGES[lang_code]["playlist_id"] = playlist_id
            logging.info(f"Successfully obtained/stored Playlist ID for [{lang_code}]: {playlist_id}")
        else:
            logging.error(f"FAILED to obtain Playlist ID for [{lang_code}] ('{playlist_name}'). Videos for this language will NOT be added to playlist.")
            # Poderia definir playlists_ok = False se for crítico, mas vamos continuar
    logging.info("--- Finished Playlist ID Fetch/Create Phase ---")
    logging.debug(f"Current state of LANGUAGES dictionary after playlist fetch: {LANGUAGES}")

    # --- Accessibility Feature Note ---
    logging.info("Accessibility Note: This script uploads subtitles (.srt files). "
                 "Uploaded subtitles enhance accessibility through user-enabled captions.")
    # ---

    # --- Determine start date for scheduling based on existing scheduled videos ---
    start_date_for_scheduling = date.today() # Default: start scheduling from today

    if ENABLE_SCHEDULING and START_SCHEDULING_AFTER_LAST_UPLOADED:
        logging.info("Attempting to determine scheduling start date based on last uploaded/scheduled video.")
        latest_scheduled_dt_utc = get_latest_scheduled_upload_time(youtube_service)
        if latest_scheduled_dt_utc:
            # latest_scheduled_dt_utc is already in UTC and timezone-aware
            latest_scheduled_date = latest_scheduled_dt_utc.date() # Get the date part
            
            # Start scheduling for the day *after* the latest scheduled date
            start_date_for_scheduling = latest_scheduled_date + timedelta(days=1)
            logging.info(f"Last known future-scheduled video is for {latest_scheduled_date.isoformat()}. "
                         f"New scheduling will aim to start from {start_date_for_scheduling.isoformat()}.")
        else:
            logging.info("No existing future-scheduled videos found or unable to determine. "
                         f"Scheduling will aim to start from today: {start_date_for_scheduling.isoformat()}.")
    elif ENABLE_SCHEDULING:
        logging.info(f"Scheduling will aim to start from today: {start_date_for_scheduling.isoformat()} "
                     f"(START_SCHEDULING_AFTER_LAST_UPLOADED is False or not applicable).")
    # ---

    # --- MODIFICADO: Loop externo para dias de agendamento ---
    # Determina o número de iterações (dias)
    iterations = NUM_DAYS_TO_SCHEDULE if ENABLE_SCHEDULING and NUM_DAYS_TO_SCHEDULE > 0 else 1
    logging.info(f"Total upload iterations (days) to perform: {iterations}")

    # Extrair hora e fuso horário base do ISO string
    base_schedule_time_str = "21:00:00" # Padrão seguro
    base_schedule_offset_str = "+00:00" # Padrão UTC
    iso_pattern_extract = r"T(\d{2}:\d{2}:\d{2})(.*)" # Captura HH:MM:SS e o resto (fuso)
    if ENABLE_SCHEDULING:
        match = re.search(iso_pattern_extract, SCHEDULE_BASE_DATETIME_ISO)
        if match:
            base_schedule_time_str = match.group(1)
            offset_part = match.group(2)
            # Validar se o offset é Z ou +/-HH:MM
            if offset_part == 'Z' or re.match(r"^[+-]\d{2}:\d{2}$", offset_part):
                 base_schedule_offset_str = offset_part
                 logging.info(f"Using schedule time '{base_schedule_time_str}' and offset '{base_schedule_offset_str}' from config.")
            else:
                 logging.warning(f"Offset part '{offset_part}' in SCHEDULE_BASE_DATETIME_ISO is invalid. Using default offset: {base_schedule_offset_str}")
        else:
            logging.warning(f"Could not parse time/offset from SCHEDULE_BASE_DATETIME_ISO ('{SCHEDULE_BASE_DATETIME_ISO}'). Using defaults: {base_schedule_time_str}{base_schedule_offset_str}")


    total_successful_uploads = 0
    # Loop principal pelos dias
    for day_offset in range(iterations):
        current_schedule_iso_for_day = None
        day_log_prefix = ""

        if ENABLE_SCHEDULING:
            try:
                # Calcula a data de publicação para o dia atual do loop
                # MODIFIED: Use start_date_for_scheduling as the base
                publish_date = start_date_for_scheduling + timedelta(days=day_offset)
                date_str = publish_date.strftime('%Y-%m-%d')
                current_schedule_iso_for_day = f"{date_str}T{base_schedule_time_str}{base_schedule_offset_str}"
                day_log_prefix = f"[Day {day_offset+1}/{iterations} - Target: {current_schedule_iso_for_day}] "
                logging.info(f"--- Starting Upload Cycle for Day {day_offset+1}/{iterations} (Scheduled for: {current_schedule_iso_for_day}) ---")
            except Exception as e:
                 logging.error(f"Error calculating schedule date for day offset {day_offset}: {e}. Skipping this day's uploads.", exc_info=True)
                 continue # Pula para o próximo dia
        else:
            # Se não está agendando, executa apenas uma vez (day_offset=0)
            logging.info(f"--- Starting Upload Cycle (Immediate Upload / Scheduling Disabled) ---")
            day_log_prefix = "[Immediate Upload] "

        successful_uploads_this_day = 0
        # Loop interno pelas linguagens (como antes)
        for lang_code, lang_config in LANGUAGES.items():
            logging.info(f"{day_log_prefix}--- Processing Language: {lang_code} ---")

            # 3.1 Find eligible folders
            source_dir = lang_config["source_path"]
            sended_dir = lang_config["sended_path"]
            sended_folder_name = sended_dir.name
            # É importante buscar pastas elegíveis a cada iteração de dia/linguagem
            # pois a pasta selecionada no dia anterior foi movida.
            eligible_folders = find_eligible_folders(source_dir, sended_folder_name)

            if not eligible_folders:
                logging.warning(f"{day_log_prefix}No eligible video folders found in '{source_dir}' for [{lang_code}]. Skipping language for this day.")
                continue # Pula para a próxima linguagem neste dia

            # 3.2 Select a random video
            # Passar uma cópia da lista para select_random_video se a função a modifica
            selection = select_random_video(list(eligible_folders)) # Passa cópia
            if not selection:
                logging.error(f"{day_log_prefix}Failed to select a video for language {lang_code} from available folders. Skipping language for this day.")
                continue # Pula para a próxima linguagem neste dia

            video_to_upload, origin_folder = selection
            logging.info(f"{day_log_prefix}Selected video '{video_to_upload.name}' from folder '{origin_folder}' [{lang_code}]")

            # 3.3 Find associated files (Thumbnail and Subtitle)
            thumbnail_to_upload = None
            if ENABLE_CUSTOM_THUMBNAIL:
                thumbnail_to_upload = find_thumbnail_for_video(video_to_upload)
                if thumbnail_to_upload:
                     logging.info(f"{day_log_prefix}Found thumbnail: {thumbnail_to_upload.name}")
                else:
                     logging.info(f"{day_log_prefix}No matching thumbnail found.")


            subtitle_to_upload = None
            subtitle_content = None # Raw subtitle content for parsing
            if ENABLE_SUBTITLE_UPLOAD or APPEND_SUBTITLES_TO_DESCRIPTION:
                subtitle_to_upload = find_subtitle_for_video(video_to_upload)
                if subtitle_to_upload:
                    logging.info(f"{day_log_prefix}Found subtitle file: {subtitle_to_upload.name}")
                    subtitle_content = read_srt_content(subtitle_to_upload)
                    if subtitle_content is None:
                         logging.warning(f"{day_log_prefix}Found subtitle file '{subtitle_to_upload.name}' but failed to read its content. Will not append to description or upload.")
                         subtitle_to_upload = None # Impede tentativa de upload se leitura falhou
                else:
                    logging.info(f"{day_log_prefix}No matching subtitle file found for video {video_to_upload.name}")

            # 3.4 Format Metadata
            logging.info(f"{day_log_prefix}Formatting metadata...")
            title, description, tags = format_metadata(
                video_path=video_to_upload,
                folder_name=origin_folder,
                lang_config=lang_config,
                subtitle_content=subtitle_content,
                srt_path=subtitle_to_upload
            )

            # 3.5 Upload Video
            logging.info(f"{day_log_prefix}Initiating video upload...")
            category_id = lang_config.get("category_id", "24")
            uploaded_video_id = upload_video(
                youtube=youtube_service,
                video_path=video_to_upload,
                title=title,
                description=description,
                tags=tags,
                category_id=category_id,
                privacy_status=VIDEO_PRIVACY_STATUS, # Status base
                lang_config=lang_config,
                schedule_iso=current_schedule_iso_for_day if ENABLE_SCHEDULING else None # Passa a data calculada
            )

            # 3.6 Post-Upload Steps
            if uploaded_video_id:
                successful_uploads_this_day += 1
                total_successful_uploads += 1
                logging.info(f"{day_log_prefix}Successfully uploaded video [{lang_code}]. Video ID: {uploaded_video_id}")
                logging.info(f"{day_log_prefix}Watch URL [{lang_code}]: https://www.youtube.com/watch?v={uploaded_video_id}")

                # Pequena pausa antes das operações pós-upload
                time.sleep(5)

                # 3.6.1 Set Custom Thumbnail
                if ENABLE_CUSTOM_THUMBNAIL and thumbnail_to_upload:
                    logging.info(f"{day_log_prefix}Attempting to set thumbnail...")
                    thumb_success = set_thumbnail(youtube_service, uploaded_video_id, thumbnail_to_upload)
                    if not thumb_success:
                         logging.warning(f"{day_log_prefix}Failed to set custom thumbnail for video {uploaded_video_id} [{lang_code}].")
                elif ENABLE_CUSTOM_THUMBNAIL:
                     logging.debug(f"{day_log_prefix}Thumbnail upload enabled, but no thumbnail file was found.")


                # 3.6.2 Upload Subtitle
                if ENABLE_SUBTITLE_UPLOAD and subtitle_to_upload and subtitle_content is not None:
                    logging.info(f"{day_log_prefix}Attempting to upload subtitle...")
                    # Pausa adicional antes da legenda pode ser útil
                    time.sleep(5)
                    sub_lang_code = lang_config.get('lang_code_iso', 'en')
                    sub_track_name = lang_config.get('subtitle_track_name', 'Subtitles')
                    sub_success = upload_subtitle(youtube_service, uploaded_video_id, subtitle_to_upload, sub_lang_code, sub_track_name)
                    if not sub_success:
                        logging.warning(f"{day_log_prefix}Failed to upload subtitle file '{subtitle_to_upload.name}' for video {uploaded_video_id} [{lang_code}].")
                elif ENABLE_SUBTITLE_UPLOAD:
                     logging.debug(f"{day_log_prefix}Subtitle upload enabled, but no valid subtitle file found/read for video {uploaded_video_id}.")


                # 3.6.3 Add to Playlist
                target_playlist_id = lang_config.get("playlist_id")
                logging.info(f"{day_log_prefix}Checking playlist assignment for video {uploaded_video_id} [{lang_code}]...")
                if target_playlist_id:
                    logging.info(f"{day_log_prefix}Target Playlist ID for [{lang_code}] is '{target_playlist_id}'. Waiting before attempting add...")
                    # Aumentar espera antes de adicionar à playlist pode ajudar
                    time.sleep(10)
                    playlist_add_success = add_video_to_playlist(youtube_service, uploaded_video_id, target_playlist_id)
                    if playlist_add_success:
                        logging.info(f"{day_log_prefix}Successfully added video {uploaded_video_id} to playlist {target_playlist_id}.")
                    else:
                        logging.warning(f"{day_log_prefix}FAILED to add video {uploaded_video_id} to playlist {target_playlist_id}. Check previous logs.")
                else:
                    logging.warning(f"{day_log_prefix}No valid Playlist ID found stored for language {lang_code} ('{lang_config['playlist_name']}'). Skipping playlist addition for video {uploaded_video_id}.")

                # 3.6.4 Move Video and Associated Files
                logging.info(f"{day_log_prefix}Attempting to move processed files...")
                move_success = move_video_to_sended(
                    video_path=video_to_upload,
                    thumbnail_path=thumbnail_to_upload,
                    subtitle_path=subtitle_to_upload,
                    sended_base_dir=sended_dir,
                    origin_folder_name=origin_folder
                )
                if not move_success:
                    # Log crítico se a movimentação falhar após upload bem-sucedido
                    logging.error(f"{day_log_prefix}CRITICAL: Upload successful (ID: {uploaded_video_id}), but FAILED to move video file "
                                  f"'{video_to_upload.name}' and/or associated files [{lang_code}]. PLEASE MOVE FILES MANUALLY from '{video_to_upload.parent}' to '{sended_dir / origin_folder}'.")
                else:
                    logging.info(f"{day_log_prefix}Successfully moved processed files for video '{video_to_upload.name}'.")

            else: # Se upload_video_id for None
                logging.error(f"{day_log_prefix}Upload failed for video: {video_to_upload.name} [{lang_code}]. Files will NOT be moved. Check logs for errors (e.g., quota exceeded).")
                # Considerar parar o dia se o upload falhar (ex: quota)?
                # Por enquanto, continua para a próxima linguagem/dia.

            logging.info(f"{day_log_prefix}--- Finished Processing Language: {lang_code} ---")
            # Pequena pausa entre linguagens dentro do mesmo dia? (Opcional)
            # time.sleep(5)

        # Fim do loop de linguagens para este dia
        logging.info(f"--- Finished Upload Cycle for Day {day_offset+1}/{iterations}. Successful uploads this cycle: {successful_uploads_this_day} ---")
        # Pausa entre os dias (pode ser útil para evitar limites de API ou dar tempo de processamento)
        if iterations > 1 and day_offset < iterations - 1:
             wait_time_seconds = 60 # Ex: 1 minuto
             logging.info(f"Pausing for {wait_time_seconds} seconds before starting next day's cycle...")
             time.sleep(wait_time_seconds)


    # 4. Final summary message
    end_time = time.time()
    duration = end_time - start_time
    logging.info(f"--- YouTube Upload Script Finished ---")
    logging.info(f"Total successful uploads across all days: {total_successful_uploads}")
    logging.info(f"Total execution time: {duration:.2f} seconds")
    if total_successful_uploads == 0:
         logging.warning("No videos were successfully uploaded in this run. Check logs for errors (e.g., no eligible videos found, API quota exceeded, configuration issues).")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        logging.warning("Script execution interrupted by user (Ctrl+C).")
        sys.exit(1)
    except Exception as e:
        # Captura final para qualquer exceção não tratada no main()
        logging.critical(f"An unexpected critical error occurred in main execution: {e}", exc_info=True)
        sys.exit(1)
