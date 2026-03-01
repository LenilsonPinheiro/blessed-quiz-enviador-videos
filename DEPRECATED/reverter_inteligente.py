# -*- coding: utf-8 -*-
"""
Script Principal de Sincronização e Reversão Inteligente (v3.0)

Orquestra a auditoria de vídeos, comparando o estado local (pastas 'Sended')
com o estado real do canal do YouTube. Oferece um modo de simulação (`--dry-run`)
para segurança operacional.
"""

import sqlite3
import shutil
import logging
import re
import argparse
from typing import Dict, Any

# --- Importações de Módulos Locais ---
# Código refatorado para máxima clareza e manutenibilidade.
try:
    from config_reversao import DB_PATH, VIDEO_TYPES
    from youtube_utils import get_authenticated_service, get_all_channel_video_titles
except ImportError as e:
    print(f"ERRO CRÍTICO: Não foi possível importar módulos necessários (config_reversao.py, youtube_utils.py). {e}")
    print("Certifique-se de que todos os arquivos do script (v3.0) estão no mesmo diretório.")
    exit(1)

# --- CONFIGURAÇÃO DE LOGGING --- #
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - [%(funcName)s:%(lineno)d] - %(message)s',
    handlers=[
        logging.FileHandler("reversao_inteligente.log", mode='w', encoding='utf-8'),
        logging.StreamHandler()
    ]
)

# --- LÓGICA DE NEGÓCIO --- #

def reconstruct_title(folder_name: str, lang_config: Dict[str, Any]) -> str:
    """Reconstrói o título do vídeo com base no nome da pasta para comparação."""
    psalm_num, verse_num = None, None
    
    parts = folder_name.split('_')
    if len(parts) == 2 and parts[0].isdigit() and parts[1].isdigit():
        psalm_num, verse_num = parts[0], parts[1]
    else:
        match = re.match(r"VideoLongo_(\d+)", folder_name, re.IGNORECASE)
        if match:
            psalm_num = match.group(1)

    if not psalm_num:
        return ""

    replacements = {
        "psalm_label": lang_config.get("psalm_label", ""), "psalm_num": psalm_num,
        "verse_label": lang_config.get("verse_label", ""), "verse_num": verse_num if verse_num is not None else "",
    }
    
    title_template = lang_config.get("title_template", "")
    # Remove a parte do {srt_name_part} que não podemos adivinhar e espaços extras
    title_template = re.sub(r'\{srt_name_part\}', '', title_template).strip()
    
    try:
        title = title_template.format(**replacements)
        return title[:100] # Trunca para 100 caracteres para corresponder ao comportamento do uploader
    except KeyError as e:
        logging.warning(f"Placeholder '{e}' não encontrado no template de título para a pasta '{folder_name}'.")
        return ""

def reverse_upload(conn: sqlite3.Connection, video_type: str, lang: str, folder_name: str, dry_run: bool = False):
    """Executa a reversão para um item fantasma, com suporte a dry-run."""
    log_header = f"REVERTENDO: Tipo={video_type}, Idioma={lang}, Pasta={folder_name}"
    if dry_run:
        logging.info(f"[DRY RUN] {log_header}")
        print(f"[DRY RUN] Reversão planejada para a pasta: {folder_name}")
        return

    logging.info(log_header)
    print(f"Executando reversão para: {folder_name}")

    try:
        type_config = VIDEO_TYPES[video_type]
        lang_config = type_config["languages"][lang]
        source_path_base = lang_config['source_path']
        sended_path_base = lang_config['sended_path']
        sent_folder = sended_path_base / folder_name
        original_folder = source_path_base / folder_name

        if not sent_folder.is_dir():
            logging.warning(f"AVISO: Pasta de enviados '{sent_folder}' não encontrada. Pulando.")
            return

        # Mover arquivos
        original_folder.mkdir(parents=True, exist_ok=True)
        files_to_move = list(sent_folder.iterdir())
        if not files_to_move:
            logging.warning(f"Pasta '{sent_folder}' está vazia. Removendo-a.")
        else:
            for f in files_to_move:
                shutil.move(str(f), str(original_folder / f.name))
                logging.info(f"  -> Arquivo '{f.name}' movido.")
        shutil.rmtree(str(sent_folder))
        logging.info(f"Pasta de enviados '{sent_folder}' removida.")

        # Limpar DB
        psalm_num, verse_num = None, None
        parts = folder_name.split('_')
        if len(parts) == 2 and parts[0].isdigit() and parts[1].isdigit(): psalm_num, verse_num = parts[0], parts[1]
        else:
            match = re.match(r"VideoLongo_(\d+)", folder_name, re.IGNORECASE)
            if match: psalm_num = match.group(1)

        if not psalm_num: return

        cursor = conn.cursor()
        table_name, psalm_col, verse_col = type_config['db_table'], type_config['db_key_column_psalm'], type_config.get('db_key_column_verse')

        if verse_col:
            query, params = f"UPDATE {table_name} SET dt_envio_youtube = NULL, hr_envio_youtube = NULL WHERE {psalm_col} = ? AND {verse_col} = ?", (psalm_num, verse_num)
        else:
            query, params = f"UPDATE {table_name} SET dt_envio_youtube = NULL, hr_envio_youtube = NULL, video_id_youtube = NULL WHERE {psalm_col} = ? AND language_code = ?", (psalm_num, lang)
        
        cursor.execute(query, params)
        conn.commit()
        if cursor.rowcount > 0: logging.info(f"SUCESSO: Registro no DB para '{folder_name}' foi limpo.")
        else: logging.warning(f"AVISO: Nenhum registro no DB para '{folder_name}' foi atualizado.")

    except Exception as e:
        logging.critical(f"ERRO CRÍTICO durante a reversão para '{folder_name}': {e}", exc_info=True)

# --- FUNÇÃO PRINCIPAL --- #

def main():
    parser = argparse.ArgumentParser(description="Script de Sincronização e Reversão Inteligente para o YouTube Uploader.")
    parser.add_argument("--dry-run", action="store_true", help="Executa o script em modo de simulação, sem alterar arquivos ou o banco de dados.")
    parser.add_argument("--force-refresh", action="store_true", help="Força a atualização do cache de vídeos do YouTube, ignorando o arquivo de cache local.")
    args = parser.parse_args()

    logging.info("="*80)
    logging.info("INICIANDO SCRIPT DE SINCRONIZAÇÃO E REVERSÃO INTELIGENTE (v3.0)")
    if args.dry_run: logging.info("MODO DE SIMULAÇÃO (DRY RUN) ATIVADO")
    if args.force_refresh: logging.info("ATUALIZAÇÃO FORÇADA DO CACHE ATIVADA")
    logging.info("="*80)

    youtube_service = get_authenticated_service()
    if not youtube_service: return

    channel_titles = get_all_channel_video_titles(youtube_service, args.force_refresh)
    if not channel_titles: return

    logging.info("\n" + "-"*80)
    logging.info("FASE DE AUDITORIA: Verificando pastas 'Sended'...")
    print("\nFASE DE AUDITORIA: Verificando pastas 'Sended'...")
    ghost_uploads = []
    for video_type, type_config in VIDEO_TYPES.items():
        for lang, lang_config in type_config["languages"].items():
            sended_path = lang_config.get("sended_path")
            if not sended_path or not sended_path.is_dir(): continue
            
            logging.info(f"Analisando: {sended_path}")
            for item in sorted(sended_path.iterdir()): # Sorted para uma ordem previsível
                if not item.is_dir(): continue
                
                reconstructed_title = reconstruct_title(item.name, lang_config)
                if not reconstructed_title: continue

                if reconstructed_title not in channel_titles:
                    logging.warning(f"  -> FANTASMA ENCONTRADO! Pasta: '{item.name}', Título reconstruído: '{reconstructed_title}'")
                    print(f"  [FANTASMA ENCONTRADO] Pasta: {item.name} (Tipo: {video_type}, Idioma: {lang})")
                    ghost_uploads.append((video_type, lang, item.name))
                else:
                    logging.info(f"  - OK: Pasta '{item.name}' corresponde a um vídeo no canal.")

    logging.info("\n" + "-"*80)
    logging.info("FASE DE REVERSÃO: Processando envios fantasmas...")
    print("\nFASE DE REVERSÃO: Processando envios fantasmas...")

    if not ghost_uploads:
        logging.info("Nenhum envio fantasma encontrado. O sistema está sincronizado.")
        print("\nNenhum envio fantasma encontrado. Tudo certo!")
    else:
        summary_action = "seriam revertidos" if args.dry_run else "serão revertidos"
        logging.info(f"Total de {len(ghost_uploads)} envios fantasmas que {summary_action}.")
        print(f"\nTotal de {len(ghost_uploads)} envios fantasmas encontrados que {summary_action}:")
        
        db_conn = None
        try:
            db_conn = sqlite3.connect(DB_PATH)
            for ghost in ghost_uploads:
                reverse_upload(db_conn, *ghost, dry_run=args.dry_run)
        except sqlite3.Error as e:
            logging.critical(f"Falha ao conectar ou operar o banco de dados: {e}")
        finally:
            if db_conn: db_conn.close()

    logging.info("="*80)
    logging.info("SCRIPT DE SINCRONIZAÇÃO E REVERSÃO CONCLUÍDO")
    print("\nScript concluído.")

if __name__ == "__main__":
    main()
