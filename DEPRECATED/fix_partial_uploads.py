# -*- coding: utf-8 -*-
"""
Script utilitário para corrigir uploads parciais.
Adiciona vídeos que foram enviados ao YouTube mas não foram adicionados à playlist devido a quota excedida.

Uso:
    python fix_partial_uploads.py [--video-id VIDEO_ID] [--playlist-id PLAYLIST_ID] [--all]
    
    --video-id: ID específico do vídeo a corrigir
    --playlist-id: ID da playlist (se não fornecido, será buscado automaticamente)
    --all: Processa todos os vídeos com operações pendentes do último log
"""

import sys
import logging
import argparse
from pathlib import Path
from typing import Optional, List, Dict, Any

# Adicionar o diretório atual ao path para importar módulos
sys.path.insert(0, str(Path(__file__).parent))

# Importar funções do script principal
from BlessedQuizz_Short_youtube_sender_Choicer_V24 import (
    get_authenticated_service, add_video_to_playlist, 
    VIDEO_TYPES, initialize_summary_data, record_quota_usage
)

# Configurar logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s [%(funcName)s:%(lineno)d] - %(message)s',
    handlers=[
        logging.FileHandler("fix_partial_uploads.log", encoding='utf-8'),
        logging.StreamHandler()
    ]
)

def find_playlist_id_for_video(video_id: str, video_type: str, lang_code: str) -> Optional[str]:
    """Encontra o ID da playlist apropriada para um vídeo baseado no tipo e idioma."""
    video_type_config = VIDEO_TYPES.get(video_type)
    if not video_type_config:
        logging.warning(f"Video type '{video_type}' not found in VIDEO_TYPES")
        return None
    
    lang_config = video_type_config.get("languages", {}).get(lang_code)
    if not lang_config:
        logging.warning(f"Language '{lang_code}' not found for video type '{video_type}'")
        return None
    
    playlist_id = lang_config.get("playlist_id")
    if not playlist_id:
        logging.warning(f"No playlist_id configured for {video_type}/{lang_code}")
        return None
    
    return playlist_id

def fix_single_video(youtube_service, video_id: str, playlist_id: Optional[str] = None, 
                     video_type: Optional[str] = None, lang_code: Optional[str] = None) -> bool:
    """Adiciona um vídeo específico à playlist."""
    summary_data = initialize_summary_data()
    
    # Se playlist_id não foi fornecido, tentar encontrar
    if not playlist_id:
        if video_type and lang_code:
            playlist_id = find_playlist_id_for_video(video_id, video_type, lang_code)
        else:
            logging.error(f"Cannot determine playlist for video {video_id}. Please provide --playlist-id or --video-type and --lang-code")
            return False
    
    if not playlist_id:
        logging.error(f"Could not find playlist for video {video_id}")
        return False
    
    logging.info(f"Attempting to add video {video_id} to playlist {playlist_id}")
    
    try:
        success = add_video_to_playlist(youtube_service, video_id, playlist_id, summary_data)
        if success:
            logging.info(f"✓ Successfully added video {video_id} to playlist {playlist_id}")
            return True
        else:
            logging.error(f"✗ Failed to add video {video_id} to playlist {playlist_id}")
            return False
    except Exception as e:
        logging.error(f"✗ Error adding video {video_id} to playlist: {e}", exc_info=True)
        return False

def fix_video_ji4yk9bf4bm(youtube_service) -> bool:
    """Corrige especificamente o vídeo JI4yk9Bf4BM (Salmo 112:4 PT-BR)."""
    video_id = "JI4yk9Bf4BM"
    playlist_id = "PL83uT5agsTmhWVLzxETHjpgTg5XVePW95"  # Blessed Shorts Salmos PT-BR
    
    logging.info("=" * 60)
    logging.info("Fixing video JI4yk9Bf4BM (Salmo 112:4 PT-BR)")
    logging.info("=" * 60)
    
    return fix_single_video(youtube_service, video_id, playlist_id)

def main():
    parser = argparse.ArgumentParser(
        description="Fix partial uploads - Add videos to playlists that failed due to quota"
    )
    parser.add_argument("--video-id", type=str, help="Specific video ID to fix")
    parser.add_argument("--playlist-id", type=str, help="Playlist ID (auto-detected if not provided)")
    parser.add_argument("--video-type", type=str, help="Video type (e.g., 'Shorts_Salmos')")
    parser.add_argument("--lang-code", type=str, help="Language code (e.g., 'PT-BR')")
    parser.add_argument("--all", action="store_true", help="Fix all known partial uploads")
    parser.add_argument("--fix-ji4yk9bf4bm", action="store_true", help="Fix the specific video JI4yk9Bf4BM")
    
    args = parser.parse_args()
    
    logging.info("=" * 60)
    logging.info("Fix Partial Uploads Script")
    logging.info("=" * 60)
    
    # Autenticar com YouTube
    summary_data = initialize_summary_data()
    youtube_service = get_authenticated_service(summary_data)
    
    if not youtube_service:
        logging.critical("Failed to authenticate with YouTube. Exiting.")
        sys.exit(1)
    
    success_count = 0
    failure_count = 0
    
    # Caso especial: corrigir JI4yk9Bf4BM
    if args.fix_ji4yk9bf4bm:
        if fix_video_ji4yk9bf4bm(youtube_service):
            success_count += 1
        else:
            failure_count += 1
    
    # Caso: vídeo específico
    elif args.video_id:
        if fix_single_video(youtube_service, args.video_id, args.playlist_id, args.video_type, args.lang_code):
            success_count += 1
        else:
            failure_count += 1
    
    # Caso: todos os vídeos conhecidos
    elif args.all:
        # Lista de vídeos conhecidos com operações pendentes
        known_partial_uploads = [
            {
                "video_id": "JI4yk9Bf4BM",
                "playlist_id": "PL83uT5agsTmhWVLzxETHjpgTg5XVePW95",
                "description": "Salmo 112:4 PT-BR"
            }
        ]
        
        logging.info(f"Processing {len(known_partial_uploads)} known partial uploads...")
        
        for video_info in known_partial_uploads:
            video_id = video_info["video_id"]
            playlist_id = video_info["playlist_id"]
            description = video_info.get("description", video_id)
            
            logging.info(f"\nProcessing: {description} ({video_id})")
            if fix_single_video(youtube_service, video_id, playlist_id):
                success_count += 1
            else:
                failure_count += 1
    
    else:
        # Modo padrão: corrigir apenas JI4yk9Bf4BM
        logging.info("No arguments provided. Fixing default video JI4yk9Bf4BM...")
        if fix_video_ji4yk9bf4bm(youtube_service):
            success_count += 1
        else:
            failure_count += 1
    
    # Resumo
    logging.info("=" * 60)
    logging.info("SUMMARY")
    logging.info("=" * 60)
    logging.info(f"Successfully fixed: {success_count}")
    logging.info(f"Failed: {failure_count}")
    logging.info("=" * 60)
    
    sys.exit(0 if failure_count == 0 else 1)

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        logging.warning("Script interrupted by user (Ctrl+C).")
        sys.exit(1)
    except Exception as e:
        logging.critical(f"Unexpected error: {e}", exc_info=True)
        sys.exit(1)

