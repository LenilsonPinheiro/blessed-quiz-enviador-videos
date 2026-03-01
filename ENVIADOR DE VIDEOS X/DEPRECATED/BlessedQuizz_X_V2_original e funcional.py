# -*- coding: utf-8 -*-

import os
import random
import sys
import time
import logging
import re
import sqlite3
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
DB_KEY_COLUMN_PSALM = 'psalm_number'
DB_KEY_COLUMN_VERSE = 'verse_number'

# --- Video File Selection ---
ALLOWED_VIDEO_EXTENSIONS = ('.mp4',) # Twitter has specific format/size limits, .mp4 is safest

# --- Language Specific Configuration for X ---
LANGUAGES_X: Dict[str, Dict[str, Any]] = {
    "PT-BR": {
        "source_path": Path(r"C:\Medias Blessed Quiz\Shorts\PT-BR\Sended"),
        "tweet_template": "Confira nosso novo vídeo Blessed Quiz! {psalm_label} {psalm_num}, {verse_label} {verse_num}. Uma bênção para o seu dia! 🙏📖\n\n{hashtags_generated}\n\nSe você acredita no que faço, compartilha, apoia, comenta!",
        "base_hashtags": ["#BlessedQuiz", "#Biblia", "#QuizBiblico", "#PalavraDeDeus", "#VersiculoDoDia", "#ShortsCristaos"],
        "psalm_label": "Salmo",
        "verse_label": "Versículo",
    },
    "EN-US": {
        "source_path": Path(r"C:\Medias Blessed Quiz\Shorts\EN-US\Sended"),
        "tweet_template": "Check out our new Blessed Quiz video! {psalm_label} {psalm_num}, {verse_label} {verse_num}. A blessing for your day! 🙏📖\n\n{hashtags_generated}\n\nIf you believe in what I do, share, support, comment!",
        "base_hashtags": ["#BlessedQuiz", "#Bible", "#BibleQuiz", "#WordOfGod", "#VerseOfTheDay", "#ChristianShorts"],
        "psalm_label": "Psalm",
        "verse_label": "Verse",
    }
}

# --- Scheduling Configuration for X ---
ENABLE_SCHEDULING_X = True
NUM_DAYS_TO_SCHEDULE_X = 1  # How many days ahead to schedule posts for (set to 1 for the 3-batch daily schedule)
# Defines the specific times (HH:MM:SS in UTC or with offset) for daily posts.
# For 3 videos per day with 8-hour difference, e.g., 7 AM, 3 PM, 11 PM.
# IMPORTANT: These times should ideally be in UTC or include a timezone offset
# that matches the `SCHEDULE_BASE_DATETIME_ISO_X`'s offset for consistency.
SCHEDULE_TIMES_X_HHMMSS = ["10:00:00", "14:10:00", "02:00:00"] # Target times for the 3 batches


# Defines the BASE DATE and TIMEZONE for the *first* scheduled post of the day.
# The date part of this might be overridden by START_SCHEDULING_AFTER_LAST_UPLOADED_X logic.
# The TIME part is used if SCHEDULE_TIMES_X_HHMMSS is empty or for the first post if not specified.
# The OFFSET is crucial for interpreting SCHEDULE_TIMES_X_HHMMSS correctly if they are local times.
SCHEDULE_BASE_DATETIME_ISO_X = "2024-04-27T07:00:00-03:00" # Example: Start at 7 AM BRT

# If True, attempts to find the latest X post from DB and schedules from the next slot.
# If False, or no posts found, starts based on SCHEDULE_BASE_DATETIME_ISO_X and current time.
START_SCHEDULING_AFTER_LAST_POST_X = True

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
    logging.info(f"Initializing database for X: Checking for '{DB_COLUMN_SENT_X}' column in '{DB_TABLE_QUIZZES}' table.")
    try:
        cursor = conn.cursor()
        cursor.execute(f"SELECT name FROM sqlite_master WHERE type='table' AND name='{DB_TABLE_QUIZZES}';")
        if not cursor.fetchone():
            logging.error(f"Database table '{DB_TABLE_QUIZZES}' not found. Cannot proceed.")
            return

        cursor.execute(f"PRAGMA table_info({DB_TABLE_QUIZZES});")
        columns = [info[1] for info in cursor.fetchall()]

        if DB_COLUMN_SENT_X not in columns:
            logging.warning(f"Column '{DB_COLUMN_SENT_X}' not found in table '{DB_TABLE_QUIZZES}'. Creating it.")
            cursor.execute(f"ALTER TABLE {DB_TABLE_QUIZZES} ADD COLUMN {DB_COLUMN_SENT_X} TEXT;")
            conn.commit()
            logging.info(f"Column '{DB_COLUMN_SENT_X}' created successfully.")
        else:
            logging.info(f"Column '{DB_COLUMN_SENT_X}' already exists.")
    except sqlite3.Error as e:
        logging.error(f"Database initialization for X failed: {e}", exc_info=True)

def get_unsent_quizzes_for_x(conn: sqlite3.Connection) -> List[Dict[str, Any]]:
    """Fetches quizzes not yet sent to X."""
    unsent = []
    logging.info(f"Fetching quizzes not yet sent to X (where {DB_COLUMN_SENT_X} is NULL).")
    try:
        cursor = conn.cursor()
        # Ensure key columns exist
        cursor.execute(f"PRAGMA table_info({DB_TABLE_QUIZZES});")
        columns_in_db = [info[1] for info in cursor.fetchall()]
        if DB_KEY_COLUMN_PSALM not in columns_in_db or DB_KEY_COLUMN_VERSE not in columns_in_db:
            logging.error(f"Required key columns ({DB_KEY_COLUMN_PSALM}, {DB_KEY_COLUMN_VERSE}) not in {DB_TABLE_QUIZZES}.")
            return []

        query = f"""
            SELECT {DB_KEY_COLUMN_PSALM}, {DB_KEY_COLUMN_VERSE}
            FROM {DB_TABLE_QUIZZES}
            WHERE {DB_COLUMN_SENT_X} IS NULL OR {DB_COLUMN_SENT_X} = ''
        """
        cursor.execute(query)
        rows = cursor.fetchall()
        for row in rows:
            unsent.append(dict(row))
        logging.info(f"Found {len(unsent)} quizzes not yet sent to X.")
    except sqlite3.Error as e:
        logging.error(f"Error fetching unsent quizzes for X: {e}", exc_info=True)
    return unsent

def mark_quiz_as_sent_to_x(conn: sqlite3.Connection, psalm_num: str, verse_num: str, send_datetime_iso: str):
    # send_datetime_iso is the actual full ISO timestamp when the post was made.
    # We need to convert it to DD/MM/AAAA for storage.
    try:
        dt_object = datetime.fromisoformat(send_datetime_iso)
        send_date_ddmmyyyy = dt_object.strftime("%d/%m/%Y")
    except ValueError:
        logging.error(f"Could not parse ISO datetime string '{send_datetime_iso}' to format for DB. Storing as is (fallback).")
        send_date_ddmmyyyy = send_datetime_iso # Fallback, though not ideal

    logging.info(f"Marking quiz Psalm {psalm_num}, Verse {verse_num} as sent to X on {send_date_ddmmyyyy} (stored as DD/MM/AAAA).")
    try:
        cursor = conn.cursor()
        query = f"""
            UPDATE {DB_TABLE_QUIZZES}
            SET {DB_COLUMN_SENT_X} = ?
            WHERE {DB_KEY_COLUMN_PSALM} = ? AND {DB_KEY_COLUMN_VERSE} = ?
        """
        cursor.execute(query, (send_date_ddmmyyyy, psalm_num, verse_num))
        conn.commit()
        if cursor.rowcount > 0:
            logging.info(f"Successfully marked Psalm {psalm_num}, Verse {verse_num} as sent to X.")
        else:
            logging.warning(f"No quiz found for Psalm {psalm_num}, Verse {verse_num} to mark as sent to X.")
    except sqlite3.Error as e:
        logging.error(f"SQLite error marking quiz Psalm {psalm_num}, Verse {verse_num} as sent to X: {e}", exc_info=True)
        conn.rollback()

def get_latest_post_time_x_from_db(conn: sqlite3.Connection) -> Optional[datetime]:
    """
    Gets the latest send date from dt_envio_X (stored as DD/MM/AAAA),
    parses it, and returns a datetime object representing the START of that day in UTC.
    """
    logging.info(f"Fetching latest post time for X from database column '{DB_COLUMN_SENT_X}' (expected format DD/MM/AAAA).")
    latest_date_obj: Optional[date] = None
    try:
        cursor = conn.cursor()
        # Fetch all distinct non-empty/non-NULL dates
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
                # Parse DD/MM/AAAA
                parsed_date = datetime.strptime(date_str, "%d/%m/%Y").date()
                parsed_dates.append(parsed_date)
            except ValueError:
                logging.warning(f"Could not parse date string '{date_str}' from DB (expected DD/MM/AAAA). Skipping this entry.")
        
        if not parsed_dates:
            logging.info("No validly formatted post dates found in DB for X after parsing.")
            return None
            
        latest_date_obj = max(parsed_dates)
        logging.info(f"Latest parsed post date from DB for X: {latest_date_obj.strftime('%d/%m/%Y')}")
        
        # Convert this date to a datetime object representing the start of that day in UTC.
        # This ensures that any slot *on* this latest_date_obj but at a later time will be considered "after"
        # the start of the day for scheduling purposes.
        return datetime.combine(latest_date_obj, datetime.min.time(), tzinfo=timezone.utc)

    except sqlite3.Error as e:
        logging.error(f"Error fetching latest post time for X from DB: {e}", exc_info=True)
        return None
    except Exception as e: # Catch other potential errors
        logging.error(f"Unexpected error in get_latest_post_time_x_from_db: {e}", exc_info=True)
        return None

# --- X (Twitter) Helper Functions ---

def authenticate_twitter_v1() -> Optional[tweepy.API]:
    """Authenticates with Twitter API v1.1 for media uploads."""
    try:
        logging.info("Authenticating with Twitter API v1.1 (OAuth 1.0a)...")
        auth = tweepy.OAuth1UserHandler(CONSUMER_KEY, CONSUMER_SECRET, ACCESS_TOKEN, ACCESS_TOKEN_SECRET)
        api_v1 = tweepy.API(auth, wait_on_rate_limit=True)
        api_v1.verify_credentials()
        logging.info("Twitter API v1.1 authentication successful.")
        return api_v1
    except tweepy.TweepyException as e:
        logging.error(f"Twitter API v1.1 authentication failed: {e}", exc_info=True)
        return None

def authenticate_twitter_v2() -> Optional[tweepy.Client]:
    """Authenticates with Twitter API v2 for creating tweets."""
    try:
        logging.info("Authenticating with Twitter API v2...")
        client_v2 = tweepy.Client(
            bearer_token=BEARER_TOKEN, # Using Bearer Token for v2 client simplicity if only posting
            consumer_key=CONSUMER_KEY,
            consumer_secret=CONSUMER_SECRET,
            access_token=ACCESS_TOKEN,
            access_token_secret=ACCESS_TOKEN_SECRET,
            wait_on_rate_limit=True
        )
        # Test authentication (e.g., by getting own user ID)
        me = client_v2.get_me()
        if me.data:
            logging.info(f"Twitter API v2 authentication successful (User ID: {me.data.id}).")
            return client_v2
        else:
            logging.error(f"Twitter API v2 authentication test failed: {me.errors}")
            return None
    except tweepy.TweepyException as e:
        logging.error(f"Twitter API v2 authentication failed: {e}", exc_info=True)
        return None
    except Exception as e:
        logging.error(f"Unexpected error during Twitter API v2 authentication: {e}", exc_info=True)
        return None


def find_eligible_video_for_x(lang_config: Dict[str, Any], unsent_quizzes: List[Dict[str, Any]]) -> Optional[Tuple[Path, str, str, str]]:
    """
    Finds an eligible video file from a subfolder that hasn't been sent to X.
    Returns (video_path, quiz_subfolder_name, psalm_num, verse_num) or None.
    """
    source_path = lang_config["source_path"] # e.g., C:\Medias Blessed Quiz\Shorts\PT-BR\Sended
    logging.info(f"Scanning for eligible videos in {source_path} for language {lang_config.get('psalm_label', 'N/A')}")

    eligible_videos_found = []

    for quiz_info in unsent_quizzes:
        psalm_num = str(quiz_info[DB_KEY_COLUMN_PSALM])
        verse_num = str(quiz_info[DB_KEY_COLUMN_VERSE])
        # nome_pasta in DB is like "Salmo 001 Verso 01" or "1_1" depending on generation.
        # We need to find the actual subfolder on disk which is typically "psalm_verse", e.g., "1_1"
        
        # Try to find a matching subfolder. This part might need adjustment
        # based on how `nome_pasta` relates to the actual disk folder names.
        # Assuming disk folder name is "psalm_verse" like "1_1", "119_105"
        quiz_subfolder_name_candidate = f"{psalm_num}_{verse_num}"
        
        # More robustly, iterate through subfolders and match psalm/verse
        # This is safer if `nome_pasta` isn't directly the disk folder name.
        
        # Let's assume for now that we can derive the disk subfolder name.
        # A better approach would be to store the relative disk path in the DB.
        # For now, we iterate all subfolders in source_path and check if they match an unsent quiz.

    # Iterate through subfolders in the source_path
    if not source_path.is_dir():
        logging.error(f"Source path {source_path} does not exist or is not a directory.")
        return None

    disk_subfolders = [d for d in source_path.iterdir() if d.is_dir()]
    
    # Create a set of unsent "psalm_verse" strings for quick lookup
    unsent_psalm_verse_set = {f"{quiz[DB_KEY_COLUMN_PSALM]}_{quiz[DB_KEY_COLUMN_VERSE]}" for quiz in unsent_quizzes}

    for subfolder_path in disk_subfolders:
        quiz_subfolder_name = subfolder_path.name # e.g., "78_4"
        try:
            parts = quiz_subfolder_name.split('_')
            if len(parts) == 2 and parts[0].isdigit() and parts[1].isdigit():
                current_psalm = parts[0]
                current_verse = parts[1]
                
                if f"{current_psalm}_{current_verse}" in unsent_psalm_verse_set:
                    # This subfolder corresponds to an unsent quiz
                    for ext in ALLOWED_VIDEO_EXTENSIONS:
                        videos_in_subfolder = list(subfolder_path.glob(f'*{ext}'))
                        if videos_in_subfolder:
                            # Found an unsent quiz subfolder with videos
                            eligible_videos_found.append(
                                (random.choice(videos_in_subfolder), quiz_subfolder_name, current_psalm, current_verse)
                            )
                            # Take the first one found for this subfolder
                            break 
            else:
                logging.debug(f"Subfolder {quiz_subfolder_name} does not match psalm_verse pattern.")
        except Exception as e:
            logging.warning(f"Could not parse subfolder name {quiz_subfolder_name}: {e}")
            continue
            
    if not eligible_videos_found:
        logging.info(f"No eligible, unsent videos found in {source_path} matching DB records.")
        return None

    # Select one randomly from all eligible videos found across different subfolders
    return random.choice(eligible_videos_found)


def format_tweet_text_for_x(template: str, psalm_label: str, psalm_num: str, verse_label: str, verse_num: str, base_hashtags: List[str]) -> str:
    """Formats the tweet text."""
    
    # Generate specific hashtags
    specific_hashtags = [
        f"#{psalm_label.replace(' ', '')}{psalm_num}",
        f"#{verse_label.replace(' ', '')}{verse_num}"
    ]
    all_hashtags = list(set(base_hashtags + specific_hashtags)) # Unique hashtags
    hashtags_generated = " ".join(all_hashtags)

    replacements = {
        "psalm_label": psalm_label,
        "psalm_num": psalm_num,
        "verse_label": verse_label,
        "verse_num": verse_num,
        "hashtags_generated": hashtags_generated
    }
    
    tweet = template.format(**replacements)
    
    # Twitter character limit (280) - be mindful of media/links taking up space too.
    # This is a rough check, actual available chars for text can be less.
    if len(tweet) > 280:
        logging.warning(f"Generated tweet is > 280 chars ({len(tweet)}). Truncating.")
        # Simple truncation, might need smarter logic
        allowed_len = 280 - len("... ") - len(hashtags_generated) # Reserve space
        tweet = tweet[:allowed_len] + "... " + hashtags_generated
    return tweet

def upload_video_to_x(api_v1: tweepy.API, client_v2: tweepy.Client, video_path: Path, tweet_text: str) -> Optional[str]:
    """Uploads video and posts tweet."""
    if not video_path.is_file():
        logging.error(f"Video file not found for X upload: {video_path}")
        return None

    try:
        logging.info(f"Starting X upload for video: {video_path.name}")
        # 1. Upload media using API v1.1
        logging.info("Uploading media to X (API v1.1)...")
        # Twitter has size limits (e.g., 512MB for most users, up to 15 mins).
        # Ensure videos are pre-processed if necessary.
        media = api_v1.media_upload(filename=str(video_path), media_category='tweet_video', chunked=True)
        media_id = media.media_id_string
        logging.info(f"Media uploaded successfully to X. Media ID: {media_id}")

        # Wait for media processing if necessary (Twitter docs recommend this)
        processing_info = api_v1.get_media_upload_status(media_id)
        while processing_info.processing_info and processing_info.processing_info['state'] == 'pending':
            logging.info(f"Media processing pending... (State: {processing_info.processing_info['state']}, Check after: {processing_info.processing_info.get('check_after_secs')}s)")
            time.sleep(processing_info.processing_info.get('check_after_secs', 5))
            processing_info = api_v1.get_media_upload_status(media_id)

        if processing_info.processing_info and processing_info.processing_info['state'] == 'failed':
            logging.error(f"Media processing failed on X: {processing_info.processing_info.get('error')}")
            return None
        
        logging.info("Media processing complete or in progress (succeeded/None).")

        # 2. Create tweet with media ID using API v2
        logging.info("Creating tweet with media (API v2)...")
        response = client_v2.create_tweet(text=tweet_text, media_ids=[media_id])
        tweet_id = response.data['id']
        logging.info(f"Tweet posted successfully to X! Tweet ID: {tweet_id}")
        # user_info_v1 = api_v1.verify_credentials()
        # tweet_url = f"https://twitter.com/{user_info_v1.screen_name}/status/{tweet_id}"
        # logging.info(f"Tweet URL: {tweet_url}")
        return tweet_id

    except tweepy.TweepyException as e:
        logging.error(f"Tweepy error during X upload/post: {e}", exc_info=True)
        # Attempt to decode more specific error messages if available
        if hasattr(e, 'api_codes') and e.api_codes:
            logging.error(f"API Error Codes: {e.api_codes}")
        if hasattr(e, 'api_messages') and e.api_messages:
            logging.error(f"API Error Messages: {e.api_messages}")
        if hasattr(e, 'response') and e.response is not None:
            try:
                error_detail = e.response.json()
                logging.error(f"Full API error response: {error_detail}")
            except Exception:
                logging.error(f"API error response (text): {e.response.text}")
        return None
    except Exception as e:
        logging.error(f"Unexpected error during X upload/post: {e}", exc_info=True)
        return None

# --- Core Processing Logic ---
def process_single_post_to_x(
    api_v1: tweepy.API,
    client_v2: tweepy.Client,
    db_conn: sqlite3.Connection,
    lang_code: str,
    lang_config: Dict[str, Any],
    actual_post_time_iso_for_db: str, # For DB timestamp
    log_prefix: str = ""
) -> bool:
    logging.info(f"{log_prefix}Processing post for language: {lang_code} at {actual_post_time_iso_for_db}")

    unsent_quizzes = get_unsent_quizzes_for_x(db_conn)
    if not unsent_quizzes:
        logging.warning(f"{log_prefix}No unsent quizzes found in DB for any language. Skipping {lang_code}.")
        return False

    video_details = find_eligible_video_for_x(lang_config, unsent_quizzes)

    if not video_details:
        logging.warning(f"{log_prefix}No eligible video found for {lang_code} at this time.")
        return False

    video_path, quiz_subfolder_name, psalm_num, verse_num = video_details
    logging.info(f"{log_prefix}Selected video '{video_path.name}' from subfolder '{quiz_subfolder_name}' (Psalm {psalm_num}, Verse {verse_num}) for {lang_code}.")

    tweet_text = format_tweet_text_for_x(
        template=lang_config["tweet_template"],
        psalm_label=lang_config["psalm_label"],
        psalm_num=psalm_num,
        verse_label=lang_config["verse_label"],
        verse_num=verse_num,
        base_hashtags=lang_config["base_hashtags"]
    )
    logging.debug(f"{log_prefix}Generated tweet text: {tweet_text}")

    tweet_id = upload_video_to_x(api_v1, client_v2, video_path, tweet_text)

    if tweet_id:
        logging.info(f"{log_prefix}Successfully posted video {video_path.name} to X. Tweet ID: {tweet_id}")
        mark_quiz_as_sent_to_x(db_conn, psalm_num, verse_num, actual_post_time_iso_for_db)
        return True
    else:
        logging.error(f"{log_prefix}Failed to post video {video_path.name} to X.")
        return False

# --- Main Execution ---
def main():
    start_time_script = time.time()
    logging.info("--- Starting X (Twitter) Video Uploader Script ---")

    db_conn = connect_db(DB_PATH)
    if not db_conn:
        logging.critical("Database connection failed. Exiting.")
        sys.exit(1)
    initialize_db_x(db_conn)

    api_v1 = authenticate_twitter_v1()
    client_v2 = authenticate_twitter_v2() # Authenticate v2 client

    if not api_v1 or not client_v2:
        logging.critical("Twitter authentication failed. Exiting.")
        db_conn.close()
        sys.exit(1)

    logging.info("X (Twitter) Playlists: Direct media playlist creation is not supported by the API. Using hashtags for content grouping.")

    # --- Scheduling Logic ---
    schedule_slots_to_process: List[Tuple[datetime, str, Dict[str, Any], str]] = [] # (datetime_utc, lang_code, lang_config, slot_target_local_iso)

    if ENABLE_SCHEDULING_X:
        logging.info(f"Scheduling enabled for X. Preparing {NUM_DAYS_TO_SCHEDULE_X} day(s) according to defined slots.")
        
        # Determine the very first datetime to start scheduling from
        first_schedule_datetime_utc = datetime.now(timezone.utc) # Default to now

        try:
            base_iso_dt = datetime.fromisoformat(SCHEDULE_BASE_DATETIME_ISO_X)
            # Use the offset from the base ISO string for all calculations
            schedule_timezone_offset = base_iso_dt.tzinfo 
            if schedule_timezone_offset is None:
                logging.warning(f"SCHEDULE_BASE_DATETIME_ISO_X ('{SCHEDULE_BASE_DATETIME_ISO_X}') has no timezone. Assuming UTC for schedule times.")
                schedule_timezone_offset = timezone.utc # type: ignore
        except ValueError:
            logging.error(f"Invalid SCHEDULE_BASE_DATETIME_ISO_X: '{SCHEDULE_BASE_DATETIME_ISO_X}'. Using UTC for schedule times.")
            schedule_timezone_offset = timezone.utc
            base_iso_dt = datetime.now(schedule_timezone_offset) # Fallback

        latest_db_post_time_utc_for_filtering = None
        if START_SCHEDULING_AFTER_LAST_POST_X:
            latest_db_post_time_utc_for_filtering = get_latest_post_time_x_from_db(db_conn)
            if latest_db_post_time_utc_for_filtering:
                 logging.info(f"Last X post found in DB at {latest_db_post_time_utc_for_filtering.isoformat()} (UTC). Future slots will be scheduled after this time.")
            else:
                 logging.info("No previous X posts found in DB. Scheduling all configured future slots.")
        else:
            logging.info("START_SCHEDULING_AFTER_LAST_POST_X is false. Scheduling all configured future slots (if they are after current time).")

        # Determine the single day for which we are scheduling
        # This is "today" in the schedule's timezone, or a future date if base_iso_dt is in the future.
        schedule_day_local = datetime.now(schedule_timezone_offset).date()
        if base_iso_dt.date() > schedule_day_local: # If base config date is in future
            schedule_day_local = base_iso_dt.date()
        
        logging.info(f"Scheduling posts for date: {schedule_day_local.isoformat()} (in {schedule_timezone_offset} timezone)")

        for day_offset in range(NUM_DAYS_TO_SCHEDULE_X): # This loop will run once due to NUM_DAYS_TO_SCHEDULE_X = 1
            target_date_for_slot = schedule_day_local + timedelta(days=day_offset) # effectively schedule_day_local
            for time_hhmmss in SCHEDULE_TIMES_X_HHMMSS:
                try:
                    time_parts = [int(p) for p in time_hhmmss.split(':')]
                    slot_dt_local = datetime(target_date_for_slot.year, target_date_for_slot.month, target_date_for_slot.day,
                                             time_parts[0], time_parts[1], time_parts[2],
                                             tzinfo=schedule_timezone_offset)
                    slot_dt_utc = slot_dt_local.astimezone(timezone.utc)

                    can_schedule_slot = False
                    if slot_dt_utc > datetime.now(timezone.utc):
                        if latest_db_post_time_utc_for_filtering:
                            if slot_dt_utc > latest_db_post_time_utc_for_filtering:
                                can_schedule_slot = True
                            else:
                                logging.debug(f"Skipping slot {slot_dt_local.isoformat()}: It's not after the last DB post time {latest_db_post_time_utc_for_filtering.isoformat()} (UTC).")
                        else: # No last post in DB
                            can_schedule_slot = True
                    else:
                        logging.debug(f"Skipping slot {slot_dt_local.isoformat()}: It's in the past relative to current script time.")

                    if can_schedule_slot:
                        for lang_code, lang_config in LANGUAGES_X.items():
                            schedule_slots_to_process.append((slot_dt_utc, lang_code, lang_config, slot_dt_local.isoformat()))
                except ValueError as e:
                    logging.error(f"Invalid time format in SCHEDULE_TIMES_X_HHMMSS: '{time_hhmmss}'. Error: {e}")
                except Exception as e:
                    logging.error(f"Error processing schedule slot {target_date_for_slot}T{time_hhmmss}: {e}")

        # Sort slots by time, then by language (e.g., PT then EN for the same slot time)
        schedule_slots_to_process.sort(key=lambda x: (x[0], x[1]))

        if not schedule_slots_to_process:
            logging.info("No future schedule slots to process based on current configuration and time.")
    else: # Immediate posting (scheduling disabled) - This branch might not be hit with current request
        logging.info("Scheduling for X is disabled. Attempting one immediate post per language if videos are available.")
        now_utc = datetime.now(timezone.utc)
        # Determine a local timezone for DB timestamp, e.g. from one of the language configs or a default
        # Use the schedule_timezone_offset if available (parsed from SCHEDULE_BASE_DATETIME_ISO_X), otherwise default to local system's timezone
        try:
            base_dt_for_tz = datetime.fromisoformat(SCHEDULE_BASE_DATETIME_ISO_X)
            first_lang_tz_offset = base_dt_for_tz.tzinfo if base_dt_for_tz.tzinfo else datetime.now().astimezone().tzinfo
        except ValueError:
            first_lang_tz_offset = datetime.now().astimezone().tzinfo
            
        now_local_iso = datetime.now(first_lang_tz_offset).isoformat()
        for lang_code, lang_config in LANGUAGES_X.items():
            schedule_slots_to_process.append((now_utc, lang_code, lang_config, now_local_iso))

    # --- Process Scheduled/Immediate Posts ---
    total_successful_posts = 0
    if not schedule_slots_to_process:
        logging.info("No posts to process for X at this time.")
    else:
        logging.info(f"Total posts to attempt for X: {len(schedule_slots_to_process)}")

    for slot_dt_utc, lang_code, lang_config, slot_target_local_iso in schedule_slots_to_process:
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
        
        # For DB, use the current time when the post is actually being made
        # Use the same timezone offset as was used for slot_target_local_iso for consistency
        # This timezone is derived from SCHEDULE_BASE_DATETIME_ISO_X
        try:
            # Re-fetch schedule_timezone_offset as it might not be defined if ENABLE_SCHEDULING_X was false
            base_dt_for_tz_mark = datetime.fromisoformat(SCHEDULE_BASE_DATETIME_ISO_X)
            current_time_for_db_mark = datetime.now(base_dt_for_tz_mark.tzinfo if base_dt_for_tz_mark.tzinfo else datetime.now().astimezone().tzinfo).isoformat()
        except (ValueError, NameError): # NameError if schedule_timezone_offset wasn't set
            current_time_for_db_mark = datetime.now().astimezone().isoformat()

        logging.info(f"{log_prefix}Processing now (actual time for DB mark: {current_time_for_db_mark})...")
        success = process_single_post_to_x(
            api_v1, client_v2, db_conn, lang_code, lang_config, 
            current_time_for_db_mark, # This is the timestamp for DB
            log_prefix
        )
        if success:
            total_successful_posts += 1
        
        # Small delay between posts to be nice to the API, especially if multiple posts are for the same slot time.
        time.sleep(10) 

    db_conn.close()
    logging.info("Database connection closed.")

    end_time_script = time.time()
    duration_script = end_time_script - start_time_script
    logging.info(f"--- X (Twitter) Video Uploader Script Finished ---")
    logging.info(f"Total successful posts to X in this run: {total_successful_posts}")
    logging.info(f"Total script execution time: {format_duration_minutes_seconds(duration_script)}")
    if total_successful_posts == 0 and (ENABLE_SCHEDULING_X and schedule_slots_to_process): # only warn if we expected to do something
         logging.warning("No videos were successfully posted to X in this run. Check logs for errors.")

if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        logging.warning("Script execution interrupted by user (Ctrl+C).")
        sys.exit(0) # Graceful exit on interrupt
    except Exception as e:
        logging.critical(f"An unexpected critical error occurred in main execution: {e}", exc_info=True)
        sys.exit(1)