import os
import random
import sys
import time
import logging
import shutil
from pathlib import Path
from typing import Optional, Tuple, List

# Google API Libraries
import google.oauth2.credentials # type: ignore
import google_auth_oauthlib.flow # type: ignore
from googleapiclient.discovery import build # type: ignore
from googleapiclient.errors import HttpError # type: ignore
from googleapiclient.http import MediaFileUpload # type: ignore
from google.auth.transport.requests import Request # type: ignore

# --- Configuration ---

# Paths
# Use raw strings (r"...") or double backslashes (\) for Windows paths
SOURCE_FOLDER_PATH = r'C:\Medias Blessed Quiz\Shorts\EN-US'
SENDED_FOLDER_PATH = r'C:\Medias Blessed Quiz\Shorts\EN-US\Sended'
CLIENT_SECRETS_FILE = 'client_secret_Enviador_BlessedQUIZ.json' # Assumes it's in the same dir
TOKEN_PICKLE_FILE = 'token.json' # Stores user's access and refresh tokens

# YouTube API Settings
API_SERVICE_NAME = 'youtube'
API_VERSION = 'v3'
# Scopes dictate what permissions the script asks for.
# youtube.upload is required to upload videos.
SCOPES = ['https://www.googleapis.com/auth/youtube.upload']

# Video Selection
# Add any other video extensions you might have
ALLOWED_VIDEO_EXTENSIONS = ('.mp4', '.mov', '.avi', '.wmv', '.mkv', '.flv')

# --- CONFIGURABLE VIDEO DETAILS ---
# You can use placeholders like {filename}, {foldername} which will be replaced
# dynamically based on the selected video.

# Example: "My Awesome Short - {filename}"
VIDEO_TITLE_TEMPLATE = "Your Amazing Video Title - {filename_no_ext}"

# Example: "Check out this cool short about {foldername}!\n#shorts #coolvideos #{foldername}"
VIDEO_DESCRIPTION_TEMPLATE = """
Uploaded using Python! 🐍

This video is from the '{foldername}' collection.

#YourHashtag #AnotherHashtag #{foldername}_tag #PythonUpload
"""

# Comma-separated string or a list/tuple of strings
VIDEO_TAGS = ["python", "upload", "youtube api", "automation", "shorts"]

# Find category IDs here: https://developers.google.com/youtube/v3/docs/videoCategories/list
# Common examples: 22 (People & Blogs), 24 (Entertainment), 27 (Education), 28 (Science & Technology)
VIDEO_CATEGORY_ID = "22" # Example: People & Blogs

# 'public', 'private', or 'unlisted'
VIDEO_PRIVACY_STATUS = 'private'

# --- Logging Configuration ---
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("youtube_uploader.log"), # Log to a file
        logging.StreamHandler() # Also log to console
    ]
)

# --- Helper Functions ---

def get_authenticated_service() -> Optional[build]:
    """
    Authenticates the user using OAuth 2.0 and returns an authorized YouTube service object.

    Handles token loading, refreshing, and the initial authorization flow.

    Returns:
        An authorized YouTube service object (googleapiclient.discovery.Resource)
        or None if authentication fails.
    """
    credentials = None
    # The file token.json stores the user's access and refresh tokens, and is
    # created automatically when the authorization flow completes for the first time.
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

        # If there are no (valid) credentials available, let the user log in.
        if not credentials or not credentials.valid:
            if credentials and credentials.expired and credentials.refresh_token:
                logging.info("Credentials expired, attempting to refresh...")
                try:
                    credentials.refresh(Request())
                except Exception as e:
                    logging.warning(f"Could not refresh token: {e}. Need re-authentication.")
                    # If refresh fails, force re-authentication by deleting token
                    try:
                        token_path.unlink()
                        logging.info(f"Removed invalid token file: {token_path}")
                    except OSError as unlink_err:
                        logging.error(f"Error removing token file {token_path}: {unlink_err}")
                    credentials = None # Ensure we trigger the flow below
            else:
                 logging.info("No valid credentials found, starting authentication flow...")
                 flow = google_auth_oauthlib.flow.InstalledAppFlow.from_client_secrets_file(
                     str(secrets_path), SCOPES)
                 # Run local server to handle OAuth redirect
                 credentials = flow.run_local_server(port=0)

            # Save the credentials for the next run
            if credentials:
                logging.info(f"Saving credentials to: {token_path}")
                with token_path.open('w') as token_file:
                    token_file.write(credentials.to_json())
            else:
                logging.error("Failed to obtain credentials.")
                return None

        # Build the YouTube service object
        logging.info("Building YouTube service...")
        youtube = build(API_SERVICE_NAME, API_VERSION, credentials=credentials)
        logging.info("YouTube service built successfully.")
        return youtube

    except FileNotFoundError:
        logging.error(f"Client secrets file not found at {CLIENT_SECRETS_FILE}")
        return None
    except Exception as e:
        logging.error(f"An unexpected error occurred during authentication: {e}", exc_info=True)
        # Attempt to clean up potentially corrupted token file if auth failed badly
        if token_path.exists():
             try:
                 token_path.unlink()
                 logging.info(f"Removed potentially corrupt token file: {token_path}")
             except OSError as unlink_err:
                 logging.error(f"Error removing token file {token_path} after error: {unlink_err}")
        return None


def find_eligible_folders(source_dir: Path) -> List[Path]:
    """
    Scans the source directory for subfolders containing valid video files.

    Args:
        source_dir: The Path object representing the main source directory.

    Returns:
        A list of Path objects for subfolders that contain at least one video file.
        Returns an empty list if no eligible folders are found or if source_dir
        doesn't exist/isn't a directory.
    """
    eligible_folders = []
    if not source_dir.is_dir():
        logging.error(f"Source directory not found or is not a directory: {source_dir}")
        return []

    logging.info(f"Scanning for non-empty video folders in: {source_dir}")
    for item in source_dir.iterdir():
        if item.is_dir() and item.name.lower() != 'sended': # Check if it's a directory and not the 'Sended' folder itself
            has_videos = False
            try:
                for extension in ALLOWED_VIDEO_EXTENSIONS:
                    # Check if any file with the allowed extension exists
                    if any(item.glob(f'*{extension}')):
                        has_videos = True
                        break # No need to check other extensions for this folder
            except PermissionError:
                 logging.warning(f"Permission denied while scanning folder: {item}")
                 continue # Skip this folder
            except Exception as e:
                 logging.error(f"Error scanning folder {item}: {e}", exc_info=True)
                 continue # Skip this folder

            if has_videos:
                logging.debug(f"Found eligible folder: {item.name}")
                eligible_folders.append(item)
            else:
                logging.debug(f"Skipping empty or non-video folder: {item.name}")

    if not eligible_folders:
        logging.warning(f"No folders containing videos found in {source_dir}")

    return eligible_folders


def select_random_video(eligible_folders: List[Path]) -> Optional[Tuple[Path, str]]:
    """
    Selects a random folder from the eligible list and then a random video from it.

    Args:
        eligible_folders: A list of Path objects for folders known to contain videos.

    Returns:
        A tuple containing:
            - The Path object of the selected video file.
            - The name of the folder the video came from.
        Returns None if the input list is empty or if an error occurs.
    """
    if not eligible_folders:
        logging.error("Cannot select video: No eligible folders provided.")
        return None

    try:
        # Choose a random folder
        chosen_folder = random.choice(eligible_folders)
        logging.info(f"Randomly selected folder: {chosen_folder.name}")

        # Find all video files in the chosen folder
        video_files = []
        for extension in ALLOWED_VIDEO_EXTENSIONS:
            video_files.extend(list(chosen_folder.glob(f'*{extension}')))

        if not video_files:
            # This should ideally not happen if eligible_folders is generated correctly,
            # but it's a good safeguard.
            logging.error(f"No video files found in the selected folder: {chosen_folder}, "
                          f"though it was marked as eligible. Check folder contents/permissions.")
            return None

        # Choose a random video file
        chosen_video = random.choice(video_files)
        logging.info(f"Randomly selected video file: {chosen_video.name}")

        return chosen_video, chosen_folder.name

    except IndexError:
         logging.error("IndexError during random selection. This might indicate an empty list unexpectedly.")
         return None
    except Exception as e:
        logging.error(f"An error occurred during video selection: {e}", exc_info=True)
        return None


def format_metadata(video_path: Path, folder_name: str) -> Tuple[str, str, List[str]]:
    """
    Formats the video title, description, and tags using templates and video info.

    Args:
        video_path: Path object of the selected video.
        folder_name: Name of the folder the video came from.

    Returns:
        A tuple containing the formatted (title, description, tags_list).
    """
    filename = video_path.name
    filename_no_ext = video_path.stem # Filename without extension

    # Prepare replacements
    replacements = {
        "filename": filename,
        "filename_no_ext": filename_no_ext,
        "foldername": folder_name,
        "foldername_tag": folder_name.replace(" ", "_").lower() # Basic tag generation
    }

    # Format title
    try:
        title = VIDEO_TITLE_TEMPLATE.format(**replacements)
    except KeyError as e:
        logging.warning(f"Placeholder {e} in VIDEO_TITLE_TEMPLATE not found in replacements. Using default.")
        title = filename_no_ext # Fallback title

    # Format description
    try:
        description = VIDEO_DESCRIPTION_TEMPLATE.format(**replacements)
    except KeyError as e:
        logging.warning(f"Placeholder {e} in VIDEO_DESCRIPTION_TEMPLATE not found in replacements. Using default.")
        description = f"Video from folder: {folder_name}" # Fallback description

    # Format tags
    tags_list = []
    if isinstance(VIDEO_TAGS, (list, tuple)):
        tags_list.extend(VIDEO_TAGS)
    elif isinstance(VIDEO_TAGS, str):
        tags_list.extend([tag.strip() for tag in VIDEO_TAGS.split(',')])

    # Add dynamic tags if desired (optional)
    tags_list.append(replacements["foldername_tag"]) # Add folder name as a tag
    # Remove potential duplicates
    tags_list = list(set(filter(None, tags_list))) # Filter out empty strings and ensure uniqueness

    logging.debug(f"Formatted Title: {title}")
    logging.debug(f"Formatted Description: {description[:100]}...") # Log snippet
    logging.debug(f"Formatted Tags: {tags_list}")

    return title, description, tags_list


def upload_video(youtube: build, video_path: Path, title: str, description: str, tags: List[str], category_id: str, privacy_status: str) -> Optional[str]:
    """
    Uploads the specified video file to YouTube.

    Args:
        youtube: Authorized YouTube service object.
        video_path: Path to the video file to upload.
        title: Video title.
        description: Video description.
        tags: List of video tags.
        category_id: YouTube video category ID.
        privacy_status: 'public', 'private', or 'unlisted'.

    Returns:
        The ID of the uploaded video if successful, None otherwise.
    """
    try:
        logging.info(f"Starting upload for: {video_path.name}")
        if not video_path.is_file():
             logging.error(f"Video file not found: {video_path}")
             return None

        body = {
            'snippet': {
                'title': title,
                'description': description,
                'tags': tags,
                'categoryId': category_id
            },
            'status': {
                'privacyStatus': privacy_status,
                'selfDeclaredMadeForKids': False # Adjust if needed
            }
        }

        # Use MediaFileUpload for resumable uploads
        media = MediaFileUpload(str(video_path), chunksize=-1, resumable=True)

        logging.info("Calling YouTube API videos.insert...")
        request = youtube.videos().insert(
            part=",".join(body.keys()),
            body=body,
            media_body=media
        )

        # Implement resumable upload logic with exponential backoff
        response = None
        retry_count = 0
        max_retries = 5 # Number of retries for transient errors
        while response is None:
            try:
                status, response = request.next_chunk()
                if status:
                    percent_complete = int(status.progress() * 100)
                    logging.info(f"Upload progress: {percent_complete}%")
                if response:
                    logging.info(f"Upload successful! Video ID: {response['id']}")
                    return response['id']
            except HttpError as e:
                if e.resp.status in [500, 502, 503, 504]:
                    logging.warning(f"HTTP Error {e.resp.status} (server error), retrying ({retry_count+1}/{max_retries})...")
                    retry_count += 1
                    if retry_count >= max_retries:
                        logging.error(f"Max retries reached for server error. Upload failed.")
                        raise e # Re-raise the exception after max retries
                    sleep_time = (2 ** retry_count) + random.random() # Exponential backoff
                    logging.info(f"Sleeping for {sleep_time:.2f} seconds before retry.")
                    time.sleep(sleep_time)
                else:
                    # Not a retryable error (e.g., 4xx client error)
                    logging.error(f"An non-retryable HTTP error occurred: {e}", exc_info=True)
                    logging.error(f"Error details: {e.content.decode('utf-8')}")
                    return None # Indicate failure
            except Exception as e:
                 # Catch other potential network errors during next_chunk
                 logging.error(f"An unexpected error occurred during upload chunk: {e}", exc_info=True)
                 # You might want to implement retries here too depending on the error
                 return None # Indicate failure

    except HttpError as e:
        # Catch errors during the initial request setup
        logging.error(f"An HTTP error occurred during upload initiation: {e}", exc_info=True)
        try:
            logging.error(f"Error details: {e.content.decode('utf-8')}")
        except Exception:
            pass # Ignore if content cannot be decoded
        return None
    except Exception as e:
        logging.error(f"An unexpected error occurred during upload: {e}", exc_info=True)
        return None

    return None # Should not be reached if upload is successful


def move_video_to_sended(video_path: Path, sended_base_dir: Path, origin_folder_name: str) -> bool:
    """
    Moves the successfully uploaded video to the 'Sended' directory structure.

    Creates the necessary subdirectories within 'Sended' if they don't exist.

    Args:
        video_path: Path object of the video file that was uploaded.
        sended_base_dir: Path object of the main 'Sended' directory.
        origin_folder_name: The name of the folder the video originally came from.

    Returns:
        True if the move was successful, False otherwise.
    """
    try:
        target_folder = sended_base_dir / origin_folder_name
        target_path = target_folder / video_path.name

        logging.info(f"Attempting to move '{video_path.name}' to '{target_path}'")

        # Create the target directory (and parent 'Sended' if needed)
        # exist_ok=True prevents an error if the directory already exists
        target_folder.mkdir(parents=True, exist_ok=True)
        logging.debug(f"Ensured target directory exists: {target_folder}")

        # Move the file
        shutil.move(str(video_path), str(target_path)) # Use shutil.move for cross-filesystem compatibility

        logging.info(f"Successfully moved '{video_path.name}' to '{target_path}'")
        return True

    except FileNotFoundError:
        logging.error(f"Error moving file: Source file not found at {video_path}. "
                      f"Was it moved or deleted unexpectedly?")
        return False
    except PermissionError:
        logging.error(f"Error moving file: Permission denied. Check permissions for "
                      f"'{video_path}' and '{target_folder}'.")
        return False
    except OSError as e:
        # Catch other OS errors like disk full, invalid path components, etc.
        logging.error(f"Error moving file '{video_path.name}': {e}", exc_info=True)
        return False
    except Exception as e:
        logging.error(f"An unexpected error occurred during file move: {e}", exc_info=True)
        return False

# --- Main Execution ---

def main():
    """Main function to orchestrate the video upload process."""
    logging.info("--- Starting YouTube Upload Script ---")

    # 1. Authenticate
    youtube_service = get_authenticated_service()
    if not youtube_service:
        logging.critical("Authentication failed. Exiting.")
        sys.exit(1) # Exit with a non-zero code to indicate failure

    # 2. Find eligible folders
    source_dir = Path(SOURCE_FOLDER_PATH)
    eligible_folders = find_eligible_folders(source_dir)

    if not eligible_folders:
        logging.info("No videos found to upload in the specified structure. Exiting.")
        sys.exit(0) # Exit normally, nothing to do

    # 3. Select a random video
    selection = select_random_video(eligible_folders)
    if not selection:
        logging.error("Failed to select a video. Exiting.")
        sys.exit(1)

    video_to_upload, origin_folder = selection
    logging.info(f"Selected video '{video_to_upload.name}' from folder '{origin_folder}' for upload.")

    # 4. Format Metadata
    title, description, tags = format_metadata(video_to_upload, origin_folder)

    # 5. Upload Video
    uploaded_video_id = upload_video(
        youtube=youtube_service,
        video_path=video_to_upload,
        title=title,
        description=description,
        tags=tags,
        category_id=VIDEO_CATEGORY_ID,
        privacy_status=VIDEO_PRIVACY_STATUS
    )

    # 6. Move to Sended if Upload Successful
    if uploaded_video_id:
        logging.info(f"Video uploaded successfully! YouTube Video ID: {uploaded_video_id}")
        logging.info(f"Watch URL: https://www.youtube.com/watch?v={uploaded_video_id}")

        sended_dir = Path(SENDED_FOLDER_PATH)
        move_success = move_video_to_sended(video_to_upload, sended_dir, origin_folder)
        if move_success:
            logging.info("Video successfully moved to the 'Sended' directory.")
        else:
            logging.error(f"Upload was successful (ID: {uploaded_video_id}), but FAILED to move the video file "
                          f"'{video_to_upload}'. Please move it manually to avoid re-upload.")
            # Consider exiting with an error code even if upload worked, as the state is inconsistent
            # sys.exit(1)
    else:
        logging.error(f"Upload failed for video: {video_to_upload}. File will NOT be moved.")
        sys.exit(1) # Exit with error code if upload failed

    logging.info("--- YouTube Upload Script Finished ---")

if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        # Catch-all for any unexpected errors in main execution flow
        logging.critical(f"An unexpected critical error occurred: {e}", exc_info=True)
        sys.exit(1) # Exit with error
