import sqlite3
import re
from datetime import datetime

# --- Configuration ---
LOG_FILE_PATH = r"g:\Outros computadores\DELL ALIENWARE\python\Blessed_Quiz\ENVIADOR DE VIDEOS\youtube_uploader.log"
DB_PATH = r"G:\Outros computadores\DELL ALIENWARE\python\Blessed_Quiz\GERA SALMOS\Blessed_Quiz.db"

# !!! IMPORTANT: Update these with the actual column names from your database !!!
PSALM_COLUMN_NAME = "psalm_number"  # Updated to match database schema
VERSE_COLUMN_NAME = "verse_number"  # Updated to match database schema


# List of the 13 videos identified from the log that were uploaded successfully
# but failed the database 'mark_as_sent' step due to "database is locked".
# Each entry contains:
#   'table': The database table ('Quizzes' or 'Psalms')
#   'folder': The folder name (e.g., '77_14')
#   'date_str': The date string from the "Attempting to mark..." log (DD/MM/YYYY)
#   'time_str': The time string from the "Attempting to mark..." log (HH:MM:SS)
VIDEOS_TO_UPDATE = [
    {'table': 'Quizzes', 'folder': '77_14', 'date_str': '03/06/2025', 'time_str': '13:43:14'},
    {'table': 'Psalms',  'folder': '7_7',   'date_str': '03/06/2025', 'time_str': '13:43:53'},
    {'table': 'Quizzes', 'folder': '107_1', 'date_str': '03/06/2025', 'time_str': '13:44:29'},
    {'table': 'Psalms',  'folder': '3_3',   'date_str': '03/06/2025', 'time_str': '13:45:06'},
    {'table': 'Quizzes', 'folder': '62_5',  'date_str': '03/06/2025', 'time_str': '13:45:45'},
    {'table': 'Psalms',  'folder': '1_2',   'date_str': '03/06/2025', 'time_str': '13:46:21'},
    {'table': 'Quizzes', 'folder': '29_4',  'date_str': '03/06/2025', 'time_str': '13:46:57'},
    {'table': 'Psalms',  'folder': '3_2',   'date_str': '03/06/2025', 'time_str': '13:47:32'},
    {'table': 'Quizzes', 'folder': '119_56','date_str': '03/06/2025', 'time_str': '13:48:07'},
    {'table': 'Psalms',  'folder': '7_4',   'date_str': '03/06/2025', 'time_str': '13:48:45'},
    {'table': 'Quizzes', 'folder': '83_11', 'date_str': '03/06/2025', 'time_str': '13:49:23'},
    {'table': 'Psalms',  'folder': '7_1',   'date_str': '03/06/2025', 'time_str': '13:49:58'},
    {'table': 'Quizzes', 'folder': '101_7', 'date_str': '03/06/2025', 'time_str': '13:50:35'},
]

def parse_folder_to_psalm_verse(folder_name):
    """Parses folder name like 'Psalm_Verse' into (psalm_num, verse_num)."""
    parts = folder_name.split('_')
    if len(parts) == 2:
        try:
            return int(parts[0]), int(parts[1])
        except ValueError:
            print(f"Warning: Could not parse psalm/verse from folder '{folder_name}'")
            return None, None
    print(f"Warning: Folder name '{folder_name}' not in expected format 'Psalm_Verse'")
    return None, None

def update_database_entry(db_conn, table_name, psalm_num, verse_num, dt_envio_str, hr_envio_str):
    """Updates a single entry in the specified table."""
    cursor = db_conn.cursor()

    try:
        # Validate the date format DD/MM/YYYY
        dt_obj = datetime.strptime(dt_envio_str, "%d/%m/%Y")
        # dt_envio_iso = dt_obj.strftime("%Y-%m-%d") # No longer converting to ISO for storage
    except ValueError:
        print(f"Error: Invalid date format '{dt_envio_str}' for {table_name} Psalm {psalm_num}, Verse {verse_num}. Skipping.")
        return False

    # Ensure table name is safe (though it's from a controlled list here)
    if table_name not in ['Quizzes', 'Psalms']:
        print(f"Error: Invalid table name '{table_name}'. Skipping.")
        return False

    # For this specific fix, we also want to update if the date is in the old YYYY-MM-DD format.
    # All 'date_str' in VIDEOS_TO_UPDATE are '03/06/2025', which corresponds to '2025-06-03'.
    old_date_format_to_correct = '2025-06-03'

    query = f"""
        UPDATE {table_name}
        SET dt_envio_youtube = ?, hr_envio_youtube = ?
        WHERE {PSALM_COLUMN_NAME} = ? AND {VERSE_COLUMN_NAME} = ? AND (dt_envio_youtube IS NULL OR dt_envio_youtube = '' OR dt_envio_youtube = ?)
    """ # Use configured column names
    try:
        cursor.execute(query, (dt_envio_str, hr_envio_str, psalm_num, verse_num, old_date_format_to_correct)) # Store date as DD/MM/YYYY
        if cursor.rowcount > 0:
            print(f"  SUCCESS: Updated {table_name} for Psalm {psalm_num}, Verse {verse_num} to {dt_envio_str} {hr_envio_str}")
            return True
        else:
            print(f"  INFO: No update needed or no matching row for {table_name} Psalm {psalm_num}, Verse {verse_num} "
                  f"(date: {dt_envio_str}, time: {hr_envio_str}). Might be already set or psalm/verse mismatch.")
            return False
    except sqlite3.Error as e:
        print(f"  ERROR: SQLite error updating {table_name} for Psalm {psalm_num}, Verse {verse_num}: {e}")
        return False

def run_db_update():
    """Parses the log and updates the database for the identified entries."""
    print(f"Connecting to database: {DB_PATH}")
    conn = None
    successful_updates = 0
    attempted_updates = 0

    try:
        conn = sqlite3.connect(DB_PATH, timeout=10) # Increased timeout as a general precaution

        print(f"\nProcessing {len(VIDEOS_TO_UPDATE)} pre-identified videos for database update...")

        for video_info in VIDEOS_TO_UPDATE:
            table = video_info['table']
            folder = video_info['folder']
            date_str = video_info['date_str']
            time_str = video_info['time_str']
            
            print(f"\nAttempting to update entry from folder '{folder}', table '{table}':")
            
            psalm_num, verse_num = parse_folder_to_psalm_verse(folder)

            if psalm_num is not None and verse_num is not None:
                attempted_updates += 1
                if update_database_entry(conn, table, psalm_num, verse_num, date_str, time_str):
                    successful_updates += 1
            else:
                print(f"  Skipping folder '{folder}' due to parsing error.")
        
        if attempted_updates > 0:
            conn.commit()
            print("\nDatabase commit successful.")
        else:
            print("\nNo updates were attempted.")

    except sqlite3.Error as e:
        print(f"A database error occurred: {e}")
        if conn:
            conn.rollback()
            print("Database rollback performed.")
    finally:
        if conn:
            conn.close()
            print("Database connection closed.")
    
    print(f"\n--- Summary ---")
    print(f"Total entries identified for update: {len(VIDEOS_TO_UPDATE)}")
    print(f"Total updates attempted: {attempted_updates}")
    print(f"Total successful database updates: {successful_updates}")

if __name__ == "__main__":
    run_db_update()
