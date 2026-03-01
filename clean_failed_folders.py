# -*- coding: utf-8 -*-
"""
Script para limpar pastas 'Failed' de todos os tipos de vídeo e idiomas.
Remove vídeos, thumbnails e legendas das pastas Failed para permitir nova tentativa de upload.
"""

import logging
import shutil
from pathlib import Path
from typing import Dict, Any

# Importar configurações do script principal
try:
    from BlessedQuizz_Short_youtube_sender_Choicer_V25 import VIDEO_TYPES, FAILED_FOLDER_NAME, ALLOWED_VIDEO_EXTENSIONS, ALLOWED_THUMBNAIL_EXTENSIONS, ALLOWED_SUBTITLE_EXTENSION
except ImportError as e:
    print(f"Erro ao importar configurações: {e}")
    print("Certifique-se de que o script principal está no mesmo diretório.")
    exit(1)

# Configurar logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("clean_failed.log", encoding='utf-8'),
        logging.StreamHandler()
    ]
)

def clean_failed_folder(failed_path: Path, video_type: str, lang_code: str) -> Dict[str, int]:
    """
    Limpa uma pasta Failed específica, movendo arquivos de volta para a pasta source.
    
    Returns:
        Dict com estatísticas: {'videos_moved': int, 'thumbnails_moved': int, 'subtitles_moved': int, 'folders_cleaned': int}
    """
    stats = {
        'videos_moved': 0,
        'thumbnails_moved': 0,
        'subtitles_moved': 0,
        'folders_cleaned': 0,
        'errors': 0
    }
    
    if not failed_path.exists() or not failed_path.is_dir():
        logging.info(f"Pasta Failed não existe: {failed_path}")
        return stats
    
    # Encontrar pasta source correspondente
    source_path = failed_path.parent
    if not source_path.exists():
        logging.warning(f"Pasta source não encontrada: {source_path}")
        return stats
    
    logging.info(f"Limpando pasta Failed: {failed_path}")
    
    # Processar cada subpasta na pasta Failed
    for folder in failed_path.iterdir():
        if not folder.is_dir():
            continue
        
        folder_name = folder.name
        target_folder = source_path / folder_name
        
        # Criar pasta de destino se não existir
        if not target_folder.exists():
            try:
                target_folder.mkdir(parents=True, exist_ok=True)
                logging.info(f"Criada pasta de destino: {target_folder}")
            except Exception as e:
                logging.error(f"Erro ao criar pasta {target_folder}: {e}")
                stats['errors'] += 1
                continue
        
        # Mover vídeos
        for ext in ALLOWED_VIDEO_EXTENSIONS:
            for video_file in folder.glob(f'*{ext}'):
                try:
                    target_file = target_folder / video_file.name
                    if target_file.exists():
                        logging.warning(f"Arquivo já existe em destino, pulando: {target_file.name}")
                        continue
                    shutil.move(str(video_file), str(target_file))
                    stats['videos_moved'] += 1
                    logging.info(f"Movido vídeo: {video_file.name} -> {target_folder}")
                except Exception as e:
                    logging.error(f"Erro ao mover vídeo {video_file.name}: {e}")
                    stats['errors'] += 1
        
        # Mover thumbnails
        for ext in ALLOWED_THUMBNAIL_EXTENSIONS:
            for thumb_file in folder.glob(f'*{ext}'):
                try:
                    target_file = target_folder / thumb_file.name
                    if target_file.exists():
                        logging.warning(f"Thumbnail já existe em destino, pulando: {thumb_file.name}")
                        continue
                    shutil.move(str(thumb_file), str(target_file))
                    stats['thumbnails_moved'] += 1
                    logging.info(f"Movido thumbnail: {thumb_file.name} -> {target_folder}")
                except Exception as e:
                    logging.error(f"Erro ao mover thumbnail {thumb_file.name}: {e}")
                    stats['errors'] += 1
        
        # Mover legendas
        for srt_file in folder.glob(f'*{ALLOWED_SUBTITLE_EXTENSION}'):
            try:
                target_file = target_folder / srt_file.name
                if target_file.exists():
                    logging.warning(f"Legenda já existe em destino, pulando: {srt_file.name}")
                    continue
                shutil.move(str(srt_file), str(target_file))
                stats['subtitles_moved'] += 1
                logging.info(f"Movida legenda: {srt_file.name} -> {target_folder}")
            except Exception as e:
                logging.error(f"Erro ao mover legenda {srt_file.name}: {e}")
                stats['errors'] += 1
        
        # Se a pasta ficou vazia, removê-la
        try:
            if folder.exists() and not any(folder.iterdir()):
                folder.rmdir()
                stats['folders_cleaned'] += 1
                logging.info(f"Removida pasta vazia: {folder.name}")
        except Exception as e:
            logging.warning(f"Erro ao remover pasta vazia {folder.name}: {e}")
    
    # Se a pasta Failed ficou vazia, removê-la
    try:
        if failed_path.exists() and not any(failed_path.iterdir()):
            failed_path.rmdir()
            logging.info(f"Removida pasta Failed vazia: {failed_path}")
    except Exception as e:
        logging.warning(f"Erro ao remover pasta Failed vazia: {e}")
    
    return stats

def main():
    """Função principal para limpar todas as pastas Failed."""
    print("=" * 80)
    print("LIMPEZA DE PASTAS FAILED")
    print("=" * 80)
    print()
    
    total_stats = {
        'videos_moved': 0,
        'thumbnails_moved': 0,
        'subtitles_moved': 0,
        'folders_cleaned': 0,
        'errors': 0
    }
    
    # Processar cada tipo de vídeo
    for video_type_key, video_type_config in VIDEO_TYPES.items():
        if not video_type_config.get("enabled", True):
            logging.info(f"Tipo de vídeo desabilitado, pulando: {video_type_key}")
            continue
        
        print(f"\nProcessando tipo: {video_type_key}")
        logging.info(f"--- Processando tipo de vídeo: {video_type_key} ---")
        
        # Processar cada idioma
        for lang_code, lang_config in video_type_config.get("languages", {}).items():
            source_path = lang_config.get("source_path")
            if not source_path:
                continue
            
            failed_path = source_path / FAILED_FOLDER_NAME
            
            print(f"  Idioma: {lang_code} - Pasta: {failed_path}")
            
            stats = clean_failed_folder(failed_path, video_type_key, lang_code)
            
            # Acumular estatísticas
            for key in total_stats:
                total_stats[key] += stats[key]
            
            if any(stats.values()):
                print(f"    ✓ Vídeos: {stats['videos_moved']}, Thumbnails: {stats['thumbnails_moved']}, "
                      f"Legendas: {stats['subtitles_moved']}, Pastas limpas: {stats['folders_cleaned']}")
    
    # Resumo final
    print("\n" + "=" * 80)
    print("RESUMO DA LIMPEZA")
    print("=" * 80)
    print(f"Vídeos movidos: {total_stats['videos_moved']}")
    print(f"Thumbnails movidos: {total_stats['thumbnails_moved']}")
    print(f"Legendas movidas: {total_stats['subtitles_moved']}")
    print(f"Pastas limpas: {total_stats['folders_cleaned']}")
    print(f"Erros: {total_stats['errors']}")
    print("=" * 80)
    
    logging.info("Limpeza de pastas Failed concluída.")
    logging.info(f"Total: {total_stats['videos_moved']} vídeos, {total_stats['thumbnails_moved']} thumbnails, "
                 f"{total_stats['subtitles_moved']} legendas, {total_stats['folders_cleaned']} pastas limpas")

if __name__ == "__main__":
    main()

