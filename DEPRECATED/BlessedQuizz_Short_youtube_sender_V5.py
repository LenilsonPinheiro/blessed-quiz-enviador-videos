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
# (Configuration remains the same)
# Common Settings
CLIENT_SECRETS_FILE = 'client_secret_Enviador_BlessedQUIZ.json'
TOKEN_PICKLE_FILE = 'token.json'
API_SERVICE_NAME = 'youtube'
API_VERSION = 'v3'
SCOPES = ['https://www.googleapis.com/auth/youtube'] # Escopo correto

# Video/Thumbnail Selection
ALLOWED_VIDEO_EXTENSIONS = ('.mp4', '.mov', '.avi', '.wmv', '.mkv', '.flv')
ALLOWED_THUMBNAIL_EXTENSIONS = ('.jpg', '.jpeg', '.png')

# --- LANGUAGE SPECIFIC CONFIGURATION ---
# (LANGUAGES dictionary remains the same as V4/V5)
LANGUAGES: Dict[str, Dict[str, Any]] = {
    "EN-US": {
        "source_path": Path(r'C:\Medias Blessed Quiz\Shorts\EN-US'),
        "sended_path": Path(r'C:\Medias Blessed Quiz\Shorts\EN-US\Sended'),
        "title_template": "Blessed Quiz Short! #{foldername_tag} #{filename_no_ext}",
        "description_template": """
Ready for a quick challenge? 🤔 Check out this Blessed Quiz short!

Reference: {psalm_verse_info}
Original folder: {foldername}

#BlessedQuiz #Shorts #Quiz #BrainTeaser #EnglishQuiz #{foldername_tag}
""",
        "tags": ["blessed quiz", "shorts", "quiz", "brain teaser", "fun quiz", "english", "usa"],
        "category_id": "24", # Entertainment
        "playlist_name": "Blessed Quiz EN-US",
        "playlist_id": None,
        "lang_code_iso": "en",
        "location_description": "United States", # Será usado novamente
        "location_lat": 39.8283, # Será usado novamente
        "location_lon": -98.5795, # Será usado novamente
        "psalm_label": "Psalm",
        "verse_label": "Verse"
    },
    "PT-BR": {
        "source_path": Path(r'C:\Medias Blessed Quiz\Shorts\PT-BR'),
        "sended_path": Path(r'C:\Medias Blessed Quiz\Shorts\PT-BR\Sended'),
        "title_template": "Blessed Quiz Short! #{foldername_tag} #{filename_no_ext}",
        "description_template": """
Pronto para um desafio rápido? 🤔 Confira este short do Blessed Quiz!

Referência: {psalm_verse_info}
Pasta original: {foldername}

#BlessedQuiz #Shorts #Quiz #Desafio #QuizBrasil #Portugues #{foldername_tag}
""",
        "tags": ["blessed quiz", "shorts", "quiz", "desafio", "diversão", "portugues", "brasil"],
        "category_id": "24", # Entertainment
        "playlist_name": "Blessed Quiz PT-BR",
        "playlist_id": None,
        "lang_code_iso": "pt-BR",
        "location_description": "United States", # Será usado novamente
        "location_lat": 39.8283, # Será usado novamente
        "location_lon": -98.5795, # Será usado novamente
        "psalm_label": "Salmo",
        "verse_label": "Versículo"
    }
}

# General Video Settings
VIDEO_PRIVACY_STATUS = 'private'

# Scheduling Configuration
ENABLE_SCHEDULING = False
SCHEDULE_DATETIME_ISO = "2024-12-31T20:00:00-03:00"

# Custom Thumbnail Configuration
ENABLE_CUSTOM_THUMBNAIL = True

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
#  format_metadata, find_thumbnail_for_video, set_thumbnail,
#  get_or_create_playlist, add_video_to_playlist, move_video_to_sended
#  remain EXACTLY THE SAME as in V4)

def get_authenticated_service() -> Optional[build]:
    """Authenticates the user and returns an authorized YouTube service object."""
    # ... (Code from V4) ...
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
    # ... (Code from V4) ...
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
    # ... (Code from V4) ...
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

def format_metadata(video_path: Path, folder_name: str, lang_config: Dict[str, Any]) -> Tuple[str, str, List[str]]:
    """
    Formats title, description, and tags using language-specific templates,
    including Psalm/Verse information extracted from the folder name.
    """
    # ... (Code from V4) ...
    filename = video_path.name
    filename_no_ext = video_path.stem
    foldername_tag = re.sub(r'\W+', '_', folder_name).lower()

    # --- Extract Psalm and Verse ---
    psalm_num = None
    verse_num = None
    psalm_verse_text = "" # Default to empty string
    psalm_label = lang_config.get("psalm_label", "Psalm") # Default labels
    verse_label = lang_config.get("verse_label", "Verse")

    try:
        parts = folder_name.split('_')
        if len(parts) == 2 and parts[0].isdigit() and parts[1].isdigit():
            psalm_num = parts[0]
            verse_num = parts[1]
            # Format the text only if parsing was successful
            psalm_verse_text = f"{psalm_label} {psalm_num}, {verse_label} {verse_num}"
            logging.info(f"Extracted reference from folder '{folder_name}': {psalm_verse_text}")
        else:
            logging.warning(f"Folder name '{folder_name}' does not match expected 'Psalm_Verse' pattern. Skipping reference text.")
    except Exception as e:
        logging.warning(f"Error parsing folder name '{folder_name}' for Psalm/Verse: {e}")
    # --- End Extract Psalm and Verse ---

    replacements = {
        "filename": filename,
        "filename_no_ext": filename_no_ext,
        "foldername": folder_name,
        "foldername_tag": foldername_tag,
        "psalm_verse_info": psalm_verse_text # Add the formatted text or empty string
    }

    title_template = lang_config.get("title_template", "{filename_no_ext}")
    description_template = lang_config.get("description_template", "Video from {foldername}")
    base_tags = lang_config.get("tags", [])

    try:
        title = title_template.format(**replacements)
    except KeyError as e:
        logging.warning(f"Placeholder {e} in title_template not found. Using default.")
        title = filename_no_ext

    try:
        # Use the replacements dictionary which now includes psalm_verse_info
        description = description_template.format(**replacements)
    except KeyError as e:
        logging.warning(f"Placeholder {e} in description_template not found. Using default.")
        description = f"Video from folder: {folder_name}" # Fallback if formatting fails

    tags_list = list(base_tags)
    tags_list.append(foldername_tag)
    # Optionally add psalm/verse numbers as tags if extracted
    if psalm_num:
        tags_list.append(f"{psalm_label.lower().replace(' ','')}{psalm_num}") # e.g., psalm119
    if verse_num:
         tags_list.append(f"{verse_label.lower().replace(' ','')}{verse_num}") # e.g., verse90

    tags_list = list(set(filter(None, tags_list))) # Ensure uniqueness and remove empty

    logging.debug(f"Formatted Title: {title}")
    logging.debug(f"Formatted Description: {description[:150]}...") # Log slightly more
    logging.debug(f"Formatted Tags: {tags_list}")

    return title, description, tags_list

# --- MODIFIED: upload_video to RE-INCLUDE location data ---
def upload_video(youtube: build, video_path: Path, title: str, description: str, tags: List[str], category_id: str, privacy_status: str, lang_config: Dict[str, Any]) -> Optional[str]:
    """
    Uploads the video file to YouTube with specified settings.
    Includes location information in recordingDetails.
    """
    try:
        logging.info(f"Starting upload for: {video_path.name}")
        if not video_path.is_file():
             logging.error(f"Video file not found: {video_path}")
             return None

        # Prepare Language and Recording Details (INCLUDING LOCATION)
        lang_code_iso = lang_config.get('lang_code_iso', 'en')
        location_desc = lang_config.get('location_description') # Get from config
        location_lat = lang_config.get('location_lat')         # Get from config
        location_lon = lang_config.get('location_lon')         # Get from config
        today_date_iso = datetime.now().strftime('%Y-%m-%d')

        logging.info(f"Setting video language: {lang_code_iso}")
        logging.info(f"Setting audience: Made for Kids = True")
        logging.info(f"Setting caption certification: None")
        # --- UPDATED LOGGING FOR LOCATION ---
        log_location_info = f"location: {location_desc}" if location_desc else "no location description"
        if location_lat is not None and location_lon is not None:
            log_location_info += f" (lat: {location_lat}, lon: {location_lon})"
        logging.info(f"Setting recording date: {today_date_iso}, {log_location_info}")
        # ---
        logging.info(f"Setting altered content: No")
        logging.info(f"Setting shorts remixing: Not allowed")

        # --- Build Recording Details (RE-INCLUDING LOCATION) ---
        recording_details = {'recordingDate': today_date_iso}
        if location_desc:
            recording_details['locationDescription'] = location_desc
        # Add coordinates if available - might help UI display
        if location_lat is not None and location_lon is not None:
             recording_details['location'] = {'latitude': location_lat, 'longitude': location_lon}
        # ---

        body = {
            'snippet': {
                'title': title,
                'description': description,
                'tags': tags,
                'categoryId': category_id,
                'defaultLanguage': lang_code_iso,
                'defaultAudioLanguage': lang_code_iso,
                'contentAlteringInfo': { # Already correct
                    'hasContentBeenAltered': False
                }
            },
            'status': {
                'selfDeclaredMadeForKids': True,
                'captionCertification': 'none',
                'allowShortsRemixing': False # Already correct
            },
            'recordingDetails': recording_details # Send date and location again
        }

        # Scheduling Logic (remains the same)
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

        # Resumable upload loop (remains the same)
        response = None
        retry_count = 0
        max_retries = 5
        while response is None:
            try:
                status, response = request.next_chunk()
                if status:
                    logging.info(f"Upload progress: {int(status.progress() * 100)}%")
                if response:
                    upload_message = f"Upload successful! Video ID: {response['id']}"
                    if is_scheduled:
                        upload_message += f" - Scheduled for {SCHEDULE_DATETIME_ISO}"
                    logging.info(upload_message)
                    return response['id']
            except HttpError as e:
                # --- ADDED check for uploadLimitExceeded here too ---
                if e.resp.status == 400 and 'uploadLimitExceeded' in str(e.content):
                     logging.error(f"Upload failed: YouTube daily upload limit exceeded. Reason: {e.content.decode('utf-8')}")
                     return None # Fail gracefully for this specific error
                elif e.resp.status in [500, 502, 503, 504]:
                    logging.warning(f"HTTP Error {e.resp.status}, retrying ({retry_count+1}/{max_retries})...")
                    retry_count += 1
                    if retry_count >= max_retries:
                        logging.error(f"Max retries reached. Upload failed.")
                        raise e # Re-raise after max retries for server errors
                    time.sleep((2 ** retry_count) + random.random())
                else:
                    logging.error(f"Non-retryable HTTP error during upload: {e}", exc_info=True)
                    try: logging.error(f"Error details: {e.content.decode('utf-8')}")
                    except Exception: pass
                    return None
            except Exception as e:
                 logging.error(f"Unexpected error during upload chunk: {e}", exc_info=True)
                 return None

    except HttpError as e:
        # Catch errors during initial request setup
        if e.resp.status == 400 and 'uploadLimitExceeded' in str(e.content):
             logging.error(f"Upload failed: YouTube daily upload limit exceeded during initiation. Reason: {e.content.decode('utf-8')}")
        else:
            logging.error(f"HTTP error during upload initiation: {e}", exc_info=True)
            try: logging.error(f"Error details: {e.content.decode('utf-8')}")
            except Exception: pass
        return None
    except Exception as e:
        logging.error(f"Unexpected error during upload: {e}", exc_info=True)
        return None

    # Should not be reached if successful, but return None otherwise
    return None


def find_thumbnail_for_video(video_path: Path) -> Optional[Path]:
    """Looks for a thumbnail file matching the video's base name."""
    # ... (Code from V4) ...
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
    # ... (Code from V4) ...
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

def get_or_create_playlist(youtube: build, playlist_name: str) -> Optional[str]:
    """
    Finds a playlist by name or creates it if not found. Includes enhanced logging.
    """
    # ... (Code from V4) ...
    logging.info(f"Attempting to find or create playlist: '{playlist_name}'")
    try:
        # Search for the playlist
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
                    return found_id # Return immediately once found
            # Get next page token, or None if no more pages
            request = youtube.playlists().list_next(request, response)
            if request:
                logging.debug("Fetching next page of playlists...")

        # If loop finishes and found_id is still None, playlist was not found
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
        # This part should technically not be reached if found_id is returned above
        # but included for completeness
        return found_id

    except HttpError as e:
        logging.error(f"HTTP error during find/create playlist '{playlist_name}': {e}", exc_info=True)
        try:
            logging.error(f"Playlist Find/Create Error details: {e.content.decode('utf-8')}")
        except Exception: pass
        return None
    except Exception as e:
        logging.error(f"Unexpected error during find/create playlist '{playlist_name}': {e}", exc_info=True)
        return None

def add_video_to_playlist(youtube: build, video_id: str, playlist_id: str) -> bool:
    """Adds a video to a specified playlist. Includes enhanced logging."""
    # ... (Code from V4) ...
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
            # Add more specific checks based on common errors
            if "videoNotFound" in details:
                 logging.error("Reason: Video ID not found (may need more processing time?).")
            elif "playlistNotFound" in details:
                 logging.error("Reason: Playlist ID not found.")
            elif "forbidden" in details or "insufficientPermissions" in details:
                 logging.error("Reason: Permission denied. Check API key/OAuth scopes.")
            elif "playlistContainsMaximumNumberOfVideos" in details:
                 logging.error("Reason: Playlist is full (max 5000 items).")
            elif "Required" in details: # Often indicates a malformed request
                 logging.error("Reason: API reported a required field might be missing.")

        except Exception as decode_err:
             logging.error(f"Could not decode error details: {decode_err}")
        return False
    except Exception as e:
        logging.error(f"Unexpected error adding video to playlist: {e}", exc_info=True)
        return False

def move_video_to_sended(video_path: Path, thumbnail_path: Optional[Path], sended_base_dir: Path, origin_folder_name: str) -> bool:
    """Moves video and thumbnail to the language-specific 'Sended' directory."""
    # ... (Code from V4) ...
    try:
        target_folder = sended_base_dir / origin_folder_name
        target_video_path = target_folder / video_path.name

        logging.info(f"Attempting to move video '{video_path.name}' to '{target_video_path}'")
        target_folder.mkdir(parents=True, exist_ok=True)

        shutil.move(str(video_path), str(target_video_path))
        logging.info(f"Successfully moved video '{video_path.name}'")

        if thumbnail_path and thumbnail_path.is_file():
            target_thumb_path = target_folder / thumbnail_path.name
            logging.info(f"Attempting to move thumbnail '{thumbnail_path.name}' to '{target_thumb_path}'")
            try:
                shutil.move(str(thumbnail_path), str(target_thumb_path))
                logging.info(f"Successfully moved thumbnail '{thumbnail_path.name}'")
            except Exception as thumb_e:
                logging.error(f"FAILED to move thumbnail '{thumbnail_path.name}': {thumb_e}", exc_info=True)
                logging.error(f"Please move thumbnail '{thumbnail_path}' manually to '{target_folder}'.")

        return True

    except FileNotFoundError:
        logging.error(f"Error moving file: Source file not found at {video_path}.")
        return False
    except PermissionError:
        logging.error(f"Error moving file: Permission denied for source/target.")
        return False
    except OSError as e:
        logging.error(f"Error moving video file '{video_path.name}': {e}", exc_info=True)
        return False
    except Exception as e:
        logging.error(f"Unexpected error during file move: {e}", exc_info=True)
        return False


# --- Main Execution ---
# (main function remains the same as V4 - it correctly uses the updated upload_video)
def main():
    """
    Main function to orchestrate the video upload process, attempting to upload
    one video for each configured language sequentially. Includes location setting.
    """
    logging.info("--- Starting Multi-Language YouTube Upload Script (Sequential - V6 With Location) ---") # Updated title

    # 1. Authenticate
    youtube_service = get_authenticated_service()
    if not youtube_service:
        logging.critical("Authentication failed. Exiting.")
        sys.exit(1)

    # Pre-fetch/Create Playlists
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


    # Loop through each configured language
    successful_uploads = 0
    for lang_code, lang_config in LANGUAGES.items():
        logging.info(f"--- Processing Language: {lang_code} ---")

        # 3. Find eligible folders
        source_dir = lang_config["source_path"]
        sended_dir = lang_config["sended_path"]
        sended_folder_name = sended_dir.name
        eligible_folders = find_eligible_folders(source_dir, sended_folder_name)

        if not eligible_folders:
            logging.warning(f"No videos found to upload in '{source_dir}' [{lang_code}]. Skipping.")
            continue

        # 4. Select a random video
        selection = select_random_video(eligible_folders)
        if not selection:
            logging.error(f"Failed to select a video for language {lang_code}. Skipping.")
            continue

        video_to_upload, origin_folder = selection
        logging.info(f"Selected video '{video_to_upload.name}' from folder '{origin_folder}' [{lang_code}]")

        # 5. Format Metadata
        title, description, tags = format_metadata(video_to_upload, origin_folder, lang_config)

        # 6. Upload Video (using the updated upload_video function)
        category_id = lang_config.get("category_id", "24")
        uploaded_video_id = upload_video(
            youtube=youtube_service,
            video_path=video_to_upload,
            title=title,
            description=description,
            tags=tags,
            category_id=category_id,
            privacy_status=VIDEO_PRIVACY_STATUS,
            lang_config=lang_config
        )

        # Post-Upload Steps
        if uploaded_video_id:
            successful_uploads += 1
            logging.info(f"Watch URL [{lang_code}]: https://www.youtube.com/watch?v={uploaded_video_id}")

            # 7. Set Custom Thumbnail
            thumbnail_to_upload = None
            if ENABLE_CUSTOM_THUMBNAIL:
                thumbnail_to_upload = find_thumbnail_for_video(video_to_upload)
                if thumbnail_to_upload:
                    thumb_success = set_thumbnail(youtube_service, uploaded_video_id, thumbnail_to_upload)
                    if not thumb_success:
                         logging.warning(f"Failed to set custom thumbnail for video {uploaded_video_id} [{lang_code}].")

            # 8. Add to Playlist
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


            # 9. Move Video and Thumbnail
            move_success = move_video_to_sended(video_to_upload, thumbnail_to_upload, sended_dir, origin_folder)
            if not move_success:
                logging.error(f"Upload successful (ID: {uploaded_video_id}), but FAILED to move video file "
                              f"'{video_to_upload}' [{lang_code}]. Please move manually.")
        else:
            # Check if failure was due to upload limit
            # (upload_video now returns None for uploadLimitExceeded)
            # We don't need to log again here as upload_video already logged the specific error
            logging.error(f"Upload failed for video: {video_to_upload} [{lang_code}]. File NOT moved. Continuing.")


        logging.info(f"--- Finished Processing Language: {lang_code} ---")
        # time.sleep(10) # Optional delay

    # Final summary message
    if successful_uploads > 0:
        logging.info(f"--- YouTube Upload Script Finished: Successfully uploaded {successful_uploads} video(s). ---")
    else:
         logging.warning("--- YouTube Upload Script Finished, but no videos were successfully uploaded in this run (check for upload limits or other errors). ---") # Updated warning


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        logging.critical(f"An unexpected critical error occurred in main execution: {e}", exc_info=True)
        sys.exit(1)

