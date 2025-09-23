 # BlessedQuizz YouTube Shorts Sender

 ## Overview

 This Python script automates the process of uploading YouTube Shorts videos for the "Blessed Quiz" project. It is designed to handle multiple languages, schedule uploads over several days, apply custom metadata (title, description, tags), upload thumbnails and subtitles, add videos to specific playlists, and track sent videos using an SQLite database.

 The script selects videos from designated source folders, uploads them to YouTube, and then moves the processed video and associated files (thumbnail, subtitle) to a "Sended" folder. It uses a database to keep track of which quizzes (identified by their folder name, e.g., "119_105") have already been sent, ensuring that each quiz is uploaded only once.

 ## Features

 *   **Multi-Language Support:** Configurable paths, templates, and settings for different languages.
 *   **Database Tracking:** Uses an SQLite database (`Blessed_Quiz.db`) to track sent videos via a `dt_envio_youtube` column in the `Quizzes` table.
 *   **Dynamic Scheduling:** Can schedule uploads for a specified number of consecutive days. Can optionally start scheduling from the day after the latest existing scheduled video found on the channel.
 *   **Metadata Formatting:** Automatically generates titles, descriptions, and tags based on configurable templates and information extracted from folder/file names.
 *   **Thumbnail Upload:** Uploads a custom thumbnail if a matching file is found.
 *   **Subtitle Upload:** Uploads an SRT subtitle file if a matching file is found.
 *   **Playlist Assignment:** Adds uploaded videos to language-specific playlists (creates the playlist if it doesn't exist).
 *   **File Management:** Moves processed video, thumbnail, and subtitle files to a designated "Sended" folder.
 *   **Robust Logging:** Provides detailed logs for monitoring progress and troubleshooting.

 ## Prerequisites

 1.  **Python 3.7+:** Ensure Python is installed on your system.
 2.  **Required Libraries:** Install the necessary Python packages:
     ```bash
     pip install google-api-python-client google-auth-httplib2 google-auth-oauthlib pathlib
     ```
 3.  **Google Cloud Project & YouTube Data API v3:**
     *   You need a Google Cloud Project.
     *   Enable the "YouTube Data API v3" for your project.
     *   Create OAuth 2.0 credentials (Desktop app type).
     *   Download the client configuration JSON file.
 4.  **OAuth Credentials File:** Rename the downloaded JSON file to `client_secret_Enviador_BlessedQUIZ.json` and place it in the same directory as the script.
 5.  **Database File:** The script expects the SQLite database file `Blessed_Quiz.db` to exist at the path specified in the configuration (`DB_PATH`). This database should contain a table named `Quizzes` with a column (`nome_pasta`) that stores the unique folder name for each quiz (e.g., '119_105'). The script will automatically add the `dt_envio_youtube` column if it's missing.
 6.  **Video Files:** Organize your video files (`.mp4`, etc.), optional thumbnail files (`.jpg`, `.png`), and optional subtitle files (`.srt`) in subfolders within the language-specific source directories defined in the `LANGUAGES` configuration. Each subfolder name should correspond to a quiz identifier (e.g., `C:\Medias Blessed Quiz\Shorts\EN-US\119_105` containing `video.mp4`, `video.jpg`, `video.srt`). The script uses the folder name to identify the quiz in the database.
 7.  **Sended Folders:** Ensure the "Sended" folders defined in the `LANGUAGES` configuration exist or can be created by the script.

 ## Configuration

 All configurable settings are located at the top of the `BlessedQuizz_Short_youtube_sender_V10.py` script under the `# --- Configuration Section ---` comment. Review and modify these variables according to your setup:

 *   **`CLIENT_SECRETS_FILE`**: Name of your Google OAuth client secrets file.
 *   **`TOKEN_PICKLE_FILE`**: Name for the file where authentication tokens will be stored.
 *   **`DB_PATH`**: **Crucially**, set the absolute path to your `Blessed_Quiz.db` file.
 *   **`DB_TABLE_QUIZZES`**: Name of the table containing quiz information (default: `Quizzes`).
 *   **`DB_COLUMN_SENT_DATE`**: Name of the column used to mark videos as sent (default: `dt_envio_youtube`). The script will create this if missing.
 *   **`DB_COLUMN_FOLDER_NAME`**: Name of the column storing the unique folder name for each quiz (default: `nome_pasta`). **This column must exist and contain the folder names.**
 *   **`ALLOWED_VIDEO_EXTENSIONS`**, **`ALLOWED_THUMBNAIL_EXTENSIONS`**, **`ALLOWED_SUBTITLE_EXTENSION`**: File extensions the script looks for.
 *   **`LANGUAGES`**: A dictionary defining settings for each language:
     *   `source_path`: The root directory containing subfolders for videos to be sent.
     *   `sended_path`: The directory where processed video folders will be moved.
     *   `title_template`, `description_template`: Templates for generating video metadata. Use placeholders like `{foldername}`, `{psalm_num}`, `{verse_num}`, `{subtitle_text}`, `{srt_name_part}`.
     *   `tags`: Base list of tags. Folder name and psalm/verse will be added automatically.
     *   `category_id`: YouTube category ID (e.g., "24" for Entertainment).
     *   `playlist_name`: The name of the playlist for this language.
     *   `lang_code_iso`: ISO 639-1 language code (e.g., "en", "pt-BR").
     *   `location_description`, `location_lat`, `location_lon`: Optional location metadata.
     *   `psalm_label`, `verse_label`: Labels used in templates (e.g., "Psalm", "Salmo").
     *   `subtitle_track_name`: Name for the uploaded subtitle track.
 *   **`VIDEO_PRIVACY_STATUS`**: Default privacy status ('public', 'private', 'unlisted'). Used if scheduling is disabled or fails.
 *   **`ENABLE_SCHEDULING`**: Set to `True` to enable scheduling.
 *   **`START_SCHEDULING_AFTER_LAST_UPLOADED`**: If `True` and scheduling is enabled, the script will query YouTube for the latest scheduled video and start scheduling new uploads from the day *after* that date. If `False` or no scheduled videos are found, it starts from today.
 *   **`NUM_DAYS_TO_SCHEDULE`**: The number of consecutive days to schedule uploads for (starting from the determined start date). One video per language per day.
 *   **`SCHEDULE_BASE_DATETIME_ISO`**: An ISO 8601 string (e.g., `"2024-04-27T20:00:00-03:00"`) used to extract the base time and timezone offset for scheduling. The date part is ignored, only the time and offset are used.
 *   **`ENABLE_CUSTOM_THUMBNAIL`**: Set to `True` to attempt uploading a custom thumbnail.
 *   **`ENABLE_SUBTITLE_UPLOAD`**: Set to `True` to attempt uploading the matching SRT file as a caption track.
 *   **`APPEND_SUBTITLES_TO_DESCRIPTION`**: Set to `True` to include the parsed text content of the SRT file in the video description.
 *   **`SUBTITLE_DESCRIPTION_PLACEHOLDER`**: Text used in the description if subtitle appending is enabled but no SRT is found or read.

 ## Database Usage

 The script interacts with the `Blessed_Quiz.db` database as follows:

 1.  **Connection & Initialization:** Connects to the database specified by `DB_PATH`. It checks if the `Quizzes` table exists and if the `dt_envio_youtube` column exists within it. If `dt_envio_youtube` is missing, it will be added automatically as a `TEXT` column.
 2.  **Fetching Unsent Quizzes:** Before starting the daily upload cycle, the script queries the `Quizzes` table to get a list of `nome_pasta` values where `dt_envio_youtube` is `NULL` or an empty string. These are considered the "unsent" quizzes.
 3.  **Video Selection:** The script then looks for physical folders within the language's `source_path` that match the names in the list of unsent quizzes *and* contain video files. It randomly selects one such folder/video per language per day.
 4.  **Marking as Sent:** After a video is successfully uploaded to YouTube and the associated files are moved to the "Sended" folder, the script updates the corresponding row in the `Quizzes` table, setting the `dt_envio_youtube` column to the current date in `dd/mm/yyyy` format.

 **Important:** Ensure the `Quizzes` table exists and contains the `nome_pasta` column populated with the exact names of the video folders (e.g., '119_105').

 ## Usage

 1.  Place the script (`BlessedQuizz_Short_youtube_sender_V10.py`), your `client_secret_Enviador_BlessedQUIZ.json` file, and the `youtube_uploader.log` file (it will be created) in the same directory.
 2.  Ensure your `Blessed_Quiz.db` file is at the path specified in `DB_PATH`.
 3.  Organize your video files and associated media in the source directories as described above.
 4.  Run the script from your terminal:
     ```bash
     python BlessedQuizz_Short_youtube_sender_V10.py
     ```
 5.  The first time you run the script, it will likely open a browser window asking you to authenticate with your Google account and grant permissions. Follow the prompts. Once authorized, the script will save a `token.json` file for future use.
 6.  Monitor the console output and the `youtube_uploader.log` file for progress and any errors.

 ## File Structure

 ```
 /your/script/directory/
 ├── BlessedQuizz_Short_youtube_sender_V10.py
 ├── client_secret_Enviador_BlessedQUIZ.json
 ├── token.json          (created after first successful authentication)
 ├── youtube_uploader.log (created/appended with logs)
 └── ... (other files)

 /path/to/your/database/
 └── Blessed_Quiz.db

 /path/to/your/media/
 ├── Shorts/
 │   ├── EN-US/
 │   │   ├── 119_105/
 │   │   │   ├── 119_105_video.mp4
 │   │   │   ├── 119_105_thumbnail.jpg (Optional)
 │   │   │   └── 119_105_subtitle_HH_MM_SS.srt (Optional)
 │   │   ├── Another_Folder/
 │   │   │   └── ...
 │   │   └── Sended/ (Created/used by script)
 │   │       └── 119_105/
 │   │           ├── 119_105_video.mp4
 │   │           ├── 119_105_thumbnail.jpg
 │   │           └── 119_105_subtitle_HH_MM_SS.srt
 │   └── PT-BR/
 │       ├── 1_1/
 │       │   └── ...
 │       └── Sended/ (Created/used by script)
 │           └── 1_1/
 │               └── ...
 ```

 ## Troubleshooting

 *   **Authentication Errors:** Delete `token.json` and re-run the script to force re-authentication. Ensure `client_secret_Enviador_BlessedQUIZ.json` is correct and in the same directory. Check your Google Cloud project credentials and OAuth consent screen settings.
 *   **File Not Found Errors:** Double-check all paths in the configuration, especially `DB_PATH` and the `source_path`/`sended_path` in the `LANGUAGES` dictionary. Ensure file permissions allow the script to read/write.
 *   **Database Errors:** Ensure `DB_PATH` is correct. Verify the `Blessed_Quiz.db` file exists and is not corrupted. Check that the `Quizzes` table and the `nome_pasta` column exist. The script will add `dt_envio_youtube` if needed.
 *   **YouTube API Errors (e.g., Quota Exceeded):** Check the `youtube_uploader.log` file for specific error messages. Daily API quotas can be exceeded, especially for uploads. You may need to wait 24 hours or request a quota increase from Google.
 *   **Video/Thumbnail/Subtitle Not Found:** Ensure the files are in the correct folder (matching the DB's `nome_pasta`) and have one of the `ALLOWED_..._EXTENSIONS`. The script looks for files whose base name *contains* the folder name (for subtitles) or *matches* the folder name (for video/thumbnail, though the current video selection picks *any* video in the folder). The thumbnail/subtitle search looks for files matching the *video's* base name.
 *   **Video Not Appearing/Processing:** YouTube takes time to process videos. Check your YouTube Studio dashboard. If a video upload failed, the script logs an error and does not move the files or update the DB.
 *   **File Moving Errors:** Check file system permissions for the source and destination folders. Ensure the destination folder (`Sended`) exists or can be created.

 This README provides a comprehensive guide to setting up and using the script with database integration.#   G V  
 