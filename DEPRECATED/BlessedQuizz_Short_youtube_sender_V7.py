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
from datetime import datetime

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
# --- MODIFICADO: description_template para usar {subtitle_text} no lugar de Referencia/Pasta ---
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
        # "tags": ["blessed quiz", "shorts", "quiz", "brain teaser", "fun quiz", "english", "usa"],
        # "tags": ["blessed quiz", "shorts", "quiz", "challenge", "fun", "english", "portugues", "brasil", "portugal", "europa", "eua", "usa", "bible quiz", "biblical questions", "bible challenge", "christian quiz", "bible thought", "biblical reflection", "bible word of the day", "verse of the day", "daily gospel", "christianity", "christian faith", "bible teachings", "bible study", "bible stories", "Jesus Christ", "Bible", "prayer", "christian life", "devotional", "interactive quiz", "bible test", "learn the bible", "bible knowledge", "short bible video", "shorts format", "bible message", "christian inspiration", "christians", "evangelicals", "religion", "spirituality", "youtube shorts bible", "christian shorts", "short bible videos", "shorts videos", "bible trivia", "bible fun", "psalm", "verse", "bible verse", "bible quiz challenge", "bible trivia challenge", "bible fun quiz", "bible knowledge quiz"],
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
        # "tags": ["blessed quiz", "shorts", "quiz", "desafio", "diversão", "portugues", "brasil"],
        # "tags": ["blessed quiz", "shorts", "quiz", "desafio", "diversão", "inglês", "portugues", "brasil", "portugal", "europa", "eua", "quiz bíblico", "perguntas bíblicas", "desafio bíblico", "quiz cristão", "pensamento bíblico", "reflexão bíblica", "palavra do dia bíblica", "versículo do dia", "evangelho diário", "cristianismo", "fé cristã", "ensinamentos bíblicos", "estudo bíblico", "histórias bíblicas", "Jesus Cristo", "Bíblia", "oração", "vida cristã", "devocional", "quiz interativo", "teste bíblico", "aprenda a bíblia", "conhecimento bíblico", "vídeo curto bíblico", "formato shorts", "mensagem bíblica", "inspiração cristã", "cristãos", "evangélicos", "religião", "espiritualidade", "youtube shorts bíblia", "shorts cristão", "vídeos curtos bíblicos", "vídeos shorts", "trivia bíblica", "diversão bíblica", "salmo", "versículo", "versículo bíblico", "desafio de quiz bíblico", "desafio de trivia bíblica", "quiz divertido bíblico", "quiz de conhecimento bíblico"],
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
VIDEO_PRIVACY_STATUS = 'private'

# Scheduling Configuration
ENABLE_SCHEDULING = False
SCHEDULE_DATETIME_ISO = "2024-12-31T20:00:00-03:00"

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
            return None

        chosen_video = random.choice(video_files)
        logging.info(f"Randomly selected video file: {chosen_video.name}")

        return chosen_video, chosen_folder.name

    except IndexError:
         logging.error("IndexError during random selection.")
         return None
    except Exception as e:
        logging.error(f"An error occurred during video selection: {e}", exc_info=True)
        return None

def find_subtitle_for_video(video_path: Path) -> Optional[Path]:
    """
    Looks for a subtitle file (.srt) in the same directory that CONTAINS
    the video's base name. Returns the first match found.

    Args:
        video_path: Path object of the video file.

    Returns:
        Path object of the found subtitle file, or None if not found.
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

    Args:
        srt_path: Path object of the .srt file.

    Returns:
        The content of the file as a string, or None if reading fails.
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

# --- NEW FUNCTION: Parse SRT to extract only text ---
def parse_srt_to_text(srt_content: str) -> str:
    """
    Parses raw SRT content and extracts only the subtitle text lines.
    Removes sequence numbers, timestamps, and blank lines between entries.

    Args:
        srt_content: The raw string content of the SRT file.

    Returns:
        A string containing only the subtitle text, joined by newlines.
    """
    logging.debug("Parsing SRT content to extract text for description.")
    lines = srt_content.strip().splitlines()
    text_lines = []
    # Regex to match timestamp lines (e.g., 00:00:00,000 --> 00:00:05,000)
    timestamp_pattern = re.compile(r"^\d{2}:\d{2}:\d{2},\d{3}\s*-->\s*\d{2}:\d{2}:\d{2},\d{3}")
    # Regex to match sequence number lines (just digits)
    sequence_pattern = re.compile(r"^\d+$")

    for line in lines:
        line = line.strip()
        if not line:
            continue # Skip empty lines
        if sequence_pattern.match(line):
            continue # Skip sequence number lines
        if timestamp_pattern.match(line):
            continue # Skip timestamp lines
        # If it's none of the above, assume it's subtitle text
        text_lines.append(line)

    parsed_text = "\n\n".join(text_lines)
    logging.debug(f"Parsed SRT text (first 100 chars): {parsed_text[:100]}...")
    return parsed_text
# --- END NEW FUNCTION ---

# --- MODIFIED: format_metadata to use parsed SRT text for description ---
def format_metadata(video_path: Path, folder_name: str, lang_config: Dict[str, Any], subtitle_content: Optional[str] = None, srt_path: Optional[Path] = None) -> Tuple[str, str, List[str]]:
    """
    Formats title, description, and tags using language-specific templates,
    including Psalm/Verse information (if applicable) and *parsed* subtitle content.

    Args:
        video_path: Path object of the selected video.
        folder_name: Name of the folder the video came from.
        lang_config: Dictionary with language-specific settings.
        subtitle_content: Optional string containing the *raw* content of the SRT file.

    Returns:
        A tuple containing the formatted (title, description, tags_list).
    """
    filename = video_path.name
    filename_no_ext = video_path.stem
    foldername_tag = re.sub(r'\W+', '_', folder_name).lower()

    # --- Extract Psalm and Verse (Optional, based on folder name) ---
    psalm_num = None
    verse_num = None
    psalm_verse_text = "" # Not used in the new description template, but kept for tags
    psalm_label = lang_config.get("psalm_label", "Psalm")
    verse_label = lang_config.get("verse_label", "Verse")
    try:
        # Example: Assumes folder name is like "119_9"
        parts = folder_name.split('_')
        if len(parts) == 2 and parts[0].isdigit() and parts[1].isdigit():
            psalm_num = parts[0]
            verse_num = parts[1]
            psalm_verse_text = f"{psalm_label} {psalm_num}, {verse_label} {verse_num}" # Still useful for logging/tags
            logging.info(f"Extracted reference from folder '{folder_name}': {psalm_verse_text}")
        else:
            # Log only if the pattern seems intended but failed
            if '_' in folder_name and any(c.isdigit() for c in folder_name):
                 logging.debug(f"Folder name '{folder_name}' does not match 'Psalm_Verse' pattern.")
            else:
                 logging.debug(f"Folder name '{folder_name}' not in 'Psalm_Verse' format, skipping reference extraction.")
    except Exception as e:
        logging.warning(f"Error parsing folder name '{folder_name}' for Psalm/Verse: {e}")
    # --- End Extract Psalm and Verse ---

    # --- Calcular a parte do nome do arquivo SRT (EXTRAIR HHMMSS DO FINAL) ---
    srt_name_part = "" # Valor padrão caso não haja srt ou o padrão não seja encontrado
    if srt_path and srt_path.is_file():
        try:
            stem = srt_path.stem # Pega o nome do arquivo SEM a extensão (ex: "Shorts_YouTube_18_47-22_04_2025_17_54_19")
            # Regex para encontrar HH_MM_SS no final do nome do arquivo (antes da extensão)
            # \d{2} = dois dígitos
            # _ = literal underscore
            # $ = final da string
            # () = grupos de captura
            match = re.search(r'(\d{2})_(\d{2})_(\d{2})$', stem)
            if match:
                # Junta os grupos capturados (HH, MM, SS) sem o underscore
                srt_name_part = "".join(match.groups()) # Deve resultar em "175419" no seu exemplo
                logging.debug(f"Calculado srt_name_part (HHMMSS): '{srt_name_part}' de '{srt_path.name}'")
            else:
                # Se o padrão não for encontrado, loga um aviso
                logging.warning(f"Não foi possível encontrar o padrão HH_MM_SS no final do nome do arquivo SRT: '{srt_path.name}'. Usando string vazia para srt_name_part.")
                # Tenta a lógica antiga como fallback? (Opcional)
                # srt_name_part = srt_path.name[-8:].replace('_', '').replace('.srt', '') # Fallback simples
                # logging.debug(f"Fallback srt_name_part: '{srt_name_part}'")

        except Exception as e:
            logging.warning(f"Erro ao processar nome do arquivo SRT '{srt_path.name}' para extrair HHMMSS: {e}")
    else:
        logging.debug("Nenhum srt_path válido fornecido para formatação do título.")
    # --- Fim do cálculo ---

    # --- Prepare Subtitle Text for Description ---
    subtitle_text_for_desc = SUBTITLE_DESCRIPTION_PLACEHOLDER
    if APPEND_SUBTITLES_TO_DESCRIPTION and subtitle_content:
        # --- MODIFICATION: Parse the raw content ---
        parsed_subtitle_text = parse_srt_to_text(subtitle_content)
        if parsed_subtitle_text:
            subtitle_text_for_desc = parsed_subtitle_text
            logging.debug("Using parsed subtitle text for description.")
        else:
            logging.warning("Parsing SRT content yielded empty result. Using placeholder.")
        # --- END MODIFICATION ---
    elif APPEND_SUBTITLES_TO_DESCRIPTION:
        logging.debug("Subtitle appending enabled, but no content provided/read. Using placeholder.")
    else:
         logging.debug("Subtitle appending disabled. Using placeholder.")
         # If appending is disabled, make sure placeholder is empty if you don't want it shown
         # subtitle_text_for_desc = ""

    # --- Prepare Replacements ---
    replacements = {
        "filename": filename,
        "filename_no_ext": filename_no_ext,
        "foldername": folder_name, # Still available if needed elsewhere
        "foldername_tag": foldername_tag,
        "psalm_verse_info": psalm_verse_text, # Still available if needed elsewhere
        "subtitle_text": subtitle_text_for_desc, # The main content for the description now (parsed)

        # --- ADICIONE ESTAS LINHAS ---
        "psalm_label": psalm_label,
        # Use uma string vazia se psalm_num for None para evitar erros no format()
        "psalm_num": psalm_num if psalm_num is not None else "",
        "verse_label": verse_label,
        # Use uma string vazia se verse_num for None para evitar erros no format()
        "verse_num": verse_num if verse_num is not None else "",
        "srt_name_part": srt_name_part 
        # --- FIM DAS LINHAS ADICIONADAS ---
    }

    title_template = lang_config.get("title_template", "{filename_no_ext}")
    description_template = lang_config.get("description_template", "{subtitle_text}") # Default uses subtitle
    base_tags = lang_config.get("tags", [])

    # --- Format Title ---
    try:
        title = title_template.format(**replacements)
    except KeyError as e:
        logging.warning(f"Placeholder {e} in title_template not found. Using default.")
        title = filename_no_ext

    # --- Format Description (Using the new template with parsed text) ---
    try:
        description = description_template.format(**replacements)
        # Limit description length (YouTube limit is 5000 bytes, be generous but safe)
        max_desc_len = 4800
        if len(description.encode('utf-8')) > max_desc_len:
             logging.warning(f"Formatted description exceeds {max_desc_len} bytes, truncating.")
             # Truncate based on bytes, ensuring valid UTF-8
             description = description.encode('utf-8')[:max_desc_len].decode('utf-8', 'ignore')
             # Add ellipsis or note if desired
             description += "\n[... Description truncated ...]"

    except KeyError as e:
        logging.warning(f"Placeholder {e} in description_template not found. Using default.")
        # Fallback uses the parsed text or placeholder
        description = subtitle_text_for_desc
    except Exception as e:
         logging.error(f"Unexpected error formatting description: {e}", exc_info=True)
         description = SUBTITLE_DESCRIPTION_PLACEHOLDER # Safer fallback

    # --- Format Tags ---
    tags_list = list(base_tags)
    tags_list.append(foldername_tag)
    if psalm_num:
        tags_list.append(f"{psalm_label.lower().replace(' ','')}{psalm_num}")
    if verse_num:
         tags_list.append(f"{verse_label.lower().replace(' ','')}{verse_num}")
    tags_list = list(set(filter(None, tags_list))) # Ensure unique and non-empty

    logging.debug(f"Formatted Title: {title}")
    logging.debug(f"Formatted Description (start): {description[:150]}...")
    logging.debug(f"Formatted Tags: {tags_list}")

    return title, description, tags_list

def upload_video(youtube: build, video_path: Path, title: str, description: str, tags: List[str], category_id: str, privacy_status: str, lang_config: Dict[str, Any]) -> Optional[str]:
    """
    Uploads the video file to YouTube with specified settings.
    """
    try:
        logging.info(f"Starting video upload for: {video_path.name}")
        if not video_path.is_file():
             logging.error(f"Video file not found: {video_path}")
             return None

        lang_code_iso = lang_config.get('lang_code_iso', 'en')
        location_desc = lang_config.get('location_description')
        location_lat = lang_config.get('location_lat')
        location_lon = lang_config.get('location_lon')
        today_date_iso = datetime.now().strftime('%Y-%m-%d')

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
                'description': description, # Description now contains PARSED subtitle text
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
            },
            'recordingDetails': recording_details
        }

        is_scheduled = False
        effective_privacy_status = privacy_status
        if ENABLE_SCHEDULING and SCHEDULE_DATETIME_ISO:
            iso_pattern = r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(\.\d+)?(Z|[+-]\d{2}:\d{2})$"
            if re.match(iso_pattern, SCHEDULE_DATETIME_ISO):
                logging.info(f"Scheduling video to be published at: {SCHEDULE_DATETIME_ISO}")
                body['status']['privacyStatus'] = 'private'
                body['status']['publishAt'] = SCHEDULE_DATETIME_ISO
                is_scheduled = True
                effective_privacy_status = 'private (scheduled)'
            else:
                logging.warning(f"Invalid SCHEDULE_DATETIME_ISO format: '{SCHEDULE_DATETIME_ISO}'. Using default privacy.")
                body['status']['privacyStatus'] = privacy_status
        else:
            body['status']['privacyStatus'] = privacy_status
            logging.info(f"Uploading with privacy status: {privacy_status}")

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
                    if is_scheduled:
                        upload_message += f" - Scheduled for {SCHEDULE_DATETIME_ISO}"
                    logging.info(upload_message)
                    return response['id']
            except HttpError as e:
                if e.resp.status == 400 and 'uploadLimitExceeded' in str(e.content):
                     logging.error(f"Upload failed: YouTube daily upload limit exceeded. Reason: {e.content.decode('utf-8')}")
                     return None
                elif e.resp.status in [500, 502, 503, 504]:
                    logging.warning(f"HTTP Error {e.resp.status}, retrying ({retry_count+1}/{max_retries})...")
                    retry_count += 1
                    if retry_count >= max_retries:
                        logging.error(f"Max retries reached. Upload failed.")
                        raise e
                    time.sleep((2 ** retry_count) + random.random())
                else:
                    # --- Log details for non-retryable errors ---
                    logging.error(f"Non-retryable HTTP error during upload: {e}", exc_info=False) # Set exc_info=False to avoid duplicate traceback
                    try:
                        error_details = e.content.decode('utf-8')
                        logging.error(f"Error details: {error_details}")
                    except Exception:
                        logging.error("Could not decode error details.")
                    # --- End logging details ---
                    return None # Return None for non-retryable errors
            except Exception as e:
                 logging.error(f"Unexpected error during upload chunk: {e}", exc_info=True)
                 return None

    except HttpError as e:
        if e.resp.status == 400 and 'uploadLimitExceeded' in str(e.content):
             logging.error(f"Upload failed: YouTube daily upload limit exceeded during initiation. Reason: {e.content.decode('utf-8')}")
        else:
            logging.error(f"HTTP error during upload initiation: {e}", exc_info=False) # Set exc_info=False
            try:
                error_details = e.content.decode('utf-8')
                logging.error(f"Error details: {error_details}")
            except Exception:
                logging.error("Could not decode error details.")
        return None
    except Exception as e:
        logging.error(f"Unexpected error during upload: {e}", exc_info=True)
        return None

    return None # Should not be reached if successful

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
        return found_id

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
        target_folder.mkdir(parents=True, exist_ok=True)

        shutil.move(str(video_path), str(target_video_path))
        logging.info(f"Successfully moved video '{video_path.name}'")
        video_move_success = True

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

        return video_move_success

    except FileNotFoundError:
        logging.error(f"Error moving video: Source file not found at {video_path}.")
        return False
    except PermissionError:
        logging.error(f"Error moving video: Permission denied for source/target.")
        return False
    except OSError as e:
        logging.error(f"Error moving video file '{video_path.name}': {e}", exc_info=True)
        return False
    except Exception as e:
        logging.error(f"Unexpected error during file move: {e}", exc_info=True)
        return False


# --- Main Execution ---
def main():
    """
    Main function to orchestrate the video upload process, attempting to upload
    one video for each configured language sequentially. Includes location,
    thumbnail, playlist, and subtitle handling with flexible subtitle finding
    and parsed subtitle text for description.
    """
    logging.info("--- Starting Multi-Language YouTube Upload Script (Sequential - V7.1 Flexible Subtitles - Parsed Desc) ---") # Updated name

    # 1. Authenticate
    youtube_service = get_authenticated_service()
    if not youtube_service:
        logging.critical("Authentication failed. Exiting.")
        sys.exit(1)

    # 2. Pre-fetch/Create Playlists
    logging.info("--- Starting Playlist ID Fetch/Create Phase ---")
    for lang_code, config in LANGUAGES.items():
        playlist_name = config["playlist_name"]
        logging.info(f"Processing playlist for [{lang_code}]: '{playlist_name}'")
        playlist_id = get_or_create_playlist(youtube_service, playlist_name)
        if playlist_id:
            LANGUAGES[lang_code]["playlist_id"] = playlist_id
            logging.info(f"Successfully obtained/stored Playlist ID for [{lang_code}]: {playlist_id}")
        else:
            logging.error(f"FAILED to obtain Playlist ID for [{lang_code}] ('{playlist_name}'). Videos for this language will NOT be added to playlist.")
    logging.info("--- Finished Playlist ID Fetch/Create Phase ---")
    logging.debug(f"Current state of LANGUAGES dictionary after playlist fetch: {LANGUAGES}")

    # --- Accessibility Feature Note ---
    logging.info("Accessibility Note: This script uploads subtitles (.srt files). "
                 "Direct API control for automatic dubbing or descriptive audio tracks is currently unavailable. "
                 "Uploaded subtitles enhance accessibility through user-enabled captions and potential future YouTube features.")
    # ---

    # 3. Loop through each configured language
    successful_uploads = 0
    for lang_code, lang_config in LANGUAGES.items():
        logging.info(f"--- Processing Language: {lang_code} ---")

        # 3.1 Find eligible folders
        source_dir = lang_config["source_path"]
        sended_dir = lang_config["sended_path"]
        sended_folder_name = sended_dir.name
        eligible_folders = find_eligible_folders(source_dir, sended_folder_name)

        if not eligible_folders:
            logging.warning(f"No videos found to upload in '{source_dir}' [{lang_code}]. Skipping.")
            continue

        # 3.2 Select a random video
        selection = select_random_video(eligible_folders)
        if not selection:
            logging.error(f"Failed to select a video for language {lang_code}. Skipping.")
            continue

        video_to_upload, origin_folder = selection
        logging.info(f"Selected video '{video_to_upload.name}' from folder '{origin_folder}' [{lang_code}]")

        # 3.3 Find associated files (Thumbnail and Subtitle - using flexible find)
        thumbnail_to_upload = None
        if ENABLE_CUSTOM_THUMBNAIL:
            thumbnail_to_upload = find_thumbnail_for_video(video_to_upload)

        subtitle_to_upload = None
        subtitle_content = None # Raw subtitle content for parsing
        if ENABLE_SUBTITLE_UPLOAD or APPEND_SUBTITLES_TO_DESCRIPTION: # Need content if appending to desc OR uploading
            subtitle_to_upload = find_subtitle_for_video(video_to_upload) # Uses the modified function
            if subtitle_to_upload:
                subtitle_content = read_srt_content(subtitle_to_upload)
                if subtitle_content is None:
                     logging.warning(f"Found subtitle file '{subtitle_to_upload.name}' but failed to read its content. Will not append to description or upload.")
                     subtitle_to_upload = None # Prevent upload attempt if read failed
            else:
                logging.debug(f"No subtitle file found for video {video_to_upload.name}")

        # 3.4 Format Metadata (Pass RAW subtitle content for parsing inside the function)
        # --- MODIFICADO para incluir srt_path ---
        title, description, tags = format_metadata(
            video_path=video_to_upload,
            folder_name=origin_folder,
            lang_config=lang_config,
            subtitle_content=subtitle_content,
            srt_path=subtitle_to_upload # <-- ADICIONE ESTA LINHA AQUI
        )
        # --- FIM DA MODIFICAÇÃO ---
        
        # 3.5 Upload Video
        category_id = lang_config.get("category_id", "24")
        uploaded_video_id = upload_video(
            youtube=youtube_service,
            video_path=video_to_upload,
            title=title,
            description=description, # Description now contains PARSED text
            tags=tags,
            category_id=category_id,
            privacy_status=VIDEO_PRIVACY_STATUS,
            lang_config=lang_config
        )

        # 3.6 Post-Upload Steps
        if uploaded_video_id:
            successful_uploads += 1
            logging.info(f"Watch URL [{lang_code}]: https://www.youtube.com/watch?v={uploaded_video_id}")

            # 3.6.1 Set Custom Thumbnail
            if thumbnail_to_upload:
                logging.info("Waiting briefly before setting thumbnail...")
                time.sleep(3)
                thumb_success = set_thumbnail(youtube_service, uploaded_video_id, thumbnail_to_upload)
                if not thumb_success:
                     logging.warning(f"Failed to set custom thumbnail for video {uploaded_video_id} [{lang_code}].")

            # 3.6.2 Upload Subtitle (Only if enabled AND file was found/read)
            if ENABLE_SUBTITLE_UPLOAD and subtitle_to_upload and subtitle_content is not None:
                logging.info("Waiting briefly before uploading subtitle...")
                time.sleep(5)
                sub_lang_code = lang_config.get('lang_code_iso', 'en')
                sub_track_name = lang_config.get('subtitle_track_name', 'Subtitles')
                sub_success = upload_subtitle(youtube_service, uploaded_video_id, subtitle_to_upload, sub_lang_code, sub_track_name)
                if not sub_success:
                    logging.warning(f"Failed to upload subtitle file '{subtitle_to_upload.name}' for video {uploaded_video_id} [{lang_code}].")
            elif ENABLE_SUBTITLE_UPLOAD and not subtitle_to_upload:
                 logging.debug(f"Subtitle upload enabled, but no valid subtitle file found/read for video {uploaded_video_id}.")


            # 3.6.3 Add to Playlist
            target_playlist_id = lang_config.get("playlist_id")
            logging.info(f"Checking playlist assignment for video {uploaded_video_id} [{lang_code}]...")
            if target_playlist_id:
                logging.info(f"Target Playlist ID for [{lang_code}] is '{target_playlist_id}'. Waiting before attempting add...")
                time.sleep(8)
                playlist_add_success = add_video_to_playlist(youtube_service, uploaded_video_id, target_playlist_id)
                if playlist_add_success:
                    logging.info(f"API call to add video {uploaded_video_id} to playlist {target_playlist_id} SUCCEEDED.")
                else:
                    logging.warning(f"API call to add video {uploaded_video_id} to playlist {target_playlist_id} FAILED. Check previous logs.")
            else:
                logging.warning(f"No valid Playlist ID found stored for language {lang_code} ('{lang_config['playlist_name']}'). Skipping playlist addition for video {uploaded_video_id}.")

            # 3.6.4 Move Video and Associated Files
            move_success = move_video_to_sended(
                video_path=video_to_upload,
                thumbnail_path=thumbnail_to_upload,
                subtitle_path=subtitle_to_upload, # Pass the subtitle path to be moved
                sended_base_dir=sended_dir,
                origin_folder_name=origin_folder
            )
            if not move_success:
                logging.error(f"Upload successful (ID: {uploaded_video_id}), but FAILED to move video file "
                              f"'{video_to_upload}' [{lang_code}]. Please move files manually.")
        else:
            logging.error(f"Upload failed for video: {video_to_upload} [{lang_code}]. Files NOT moved. Continuing.")

        logging.info(f"--- Finished Processing Language: {lang_code} ---")
        # time.sleep(10) # Optional delay between languages

    # 4. Final summary message
    if successful_uploads > 0:
        logging.info(f"--- YouTube Upload Script Finished: Successfully uploaded {successful_uploads} video(s). ---")
    else:
         logging.warning("--- YouTube Upload Script Finished, but no videos were successfully uploaded in this run (check for upload limits or other errors). ---")


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        logging.critical(f"An unexpected critical error occurred in main execution: {e}", exc_info=True)
        sys.exit(1)
