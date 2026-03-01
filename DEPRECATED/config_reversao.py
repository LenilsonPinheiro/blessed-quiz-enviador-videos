# -*- coding: utf-8 -*-
from pathlib import Path
from typing import Dict, Any

# --- CONFIGURAÇÃO CENTRAL --- #
# Isola a configuração em um arquivo dedicado para clareza e manutenibilidade.

# Caminho para o banco de dados
DB_PATH = Path(r'G:\Outros computadores\DELL ALIENWARE\python\Blessed_Quiz\GERA SALMOS\Blessed_Quiz.db')

# Estrutura de Tipos de Vídeo (essencial para encontrar as pastas e reconstruir títulos)
VIDEO_TYPES: Dict[str, Dict[str, Any]] = {
    "Quizzes": {
        "db_table": "Quizzes", "db_key_column_psalm": "psalm_number", "db_key_column_verse": "verse_number",
        "languages": {
            "EN-US": {"source_path": Path(r'C:\Medias Blessed Quiz\Shorts\EN-US'), "sended_path": Path(r'C:\Medias Blessed Quiz\Shorts\EN-US\Sended'), "title_template": "#Blessed #Quiz #{psalm_label} {psalm_num} #{verse_label} {verse_num} #Shorts {srt_name_part}", "psalm_label": "Psalm", "verse_label": "Verse"},
            "PT-BR": {"source_path": Path(r'C:\Medias Blessed Quiz\Shorts\PT-BR'), "sended_path": Path(r'C:\Medias Blessed Quiz\Shorts\PT-BR\Sended'), "title_template": "#Blessed #Quiz #{psalm_label} {psalm_num} #{verse_label} {verse_num} #Shorts {srt_name_part}", "psalm_label": "Salmo", "verse_label": "Versículo"},
            "ES-ES": {"source_path": Path(r'C:\Medias Blessed Quiz\Shorts\ES-ES'), "sended_path": Path(r'C:\Medias Blessed Quiz\Shorts\ES-ES\Sended'), "title_template": "#Blessed #Quiz #{psalm_label} {psalm_num} #{verse_label} {verse_num} #Shorts {srt_name_part}", "psalm_label": "Salmo", "verse_label": "Versículo"},
        }
    },
    "Shorts_Salmos": {
        "db_table": "Psalms", "db_key_column_psalm": "psalm_number", "db_key_column_verse": "verse_number",
        "languages": {
            "EN-US": {"source_path": Path(r'C:\Medias Blessed Quiz\Shorts Salmos\Portrait\EN-US'), "sended_path": Path(r'C:\Medias Blessed Quiz\Shorts Salmos\Portrait\EN-US\Sended'), "title_template": "#Blessed #ShortsPSalms #{psalm_label} {psalm_num} #{verse_label} {verse_num} #Shorts {srt_name_part}", "psalm_label": "Psalm", "verse_label": "Verse"},
            "PT-BR": {"source_path": Path(r'C:\Medias Blessed Quiz\Shorts Salmos\Portrait\PT-BR'), "sended_path": Path(r'C:\Medias Blessed Quiz\Shorts Salmos\Portrait\PT-BR\Sended'), "title_template": "#Blessed #ShortsSalmos #{psalm_label} {psalm_num} #{verse_label} {verse_num} #Shorts {srt_name_part}", "psalm_label": "Salmo", "verse_label": "Versículo"},
            "ES-ES": {"source_path": Path(r'C:\Medias Blessed Quiz\Shorts Salmos\Portrait\ES-ES'), "sended_path": Path(r'C:\Medias Blessed Quiz\Shorts Salmos\Portrait\ES-ES\Sended'), "title_template": "#Blessed #ShortsSalmos #{psalm_label} {psalm_num} #{verse_label} {verse_num} #Shorts {srt_name_part}", "psalm_label": "Salmo", "verse_label": "Versículo"},
        }
    },
    "Long_Psalms": {
        "db_table": "Psalms_Long", "db_key_column_psalm": "psalm_number", "db_key_column_verse": None,
        "languages": {
            "EN-US": {"source_path": Path(r'C:\Medias Blessed Quiz\Shorts Salmos\Landscape\EN-US'), "sended_path": Path(r'C:\Medias Blessed Quiz\Shorts Salmos\Landscape\EN-US\Sended'), "title_template": "Psalm {psalm_num} - Complete Psalm with Narration | Word of God", "psalm_label": "Psalm"},
            "PT-BR": {"source_path": Path(r'C:\Medias Blessed Quiz\Shorts Salmos\Landscape\PT-BR'), "sended_path": Path(r'C:\Medias Blessed Quiz\Shorts Salmos\Landscape\PT-BR\Sended'), "title_template": "Salmo {psalm_num} - Salmo Completo com Narração | Palavra de Deus", "psalm_label": "Salmo"},
            "ES-ES": {"source_path": Path(r'C:\Medias Blessed Quiz\Shorts Salmos\Landscape\ES-ES'), "sended_path": Path(r'C:\Medias Blessed Quiz\Shorts Salmos\Landscape\ES-ES\Sended'), "title_template": "Salmo {psalm_num} - Salmo Completo con Narración | Palabra de Dios", "psalm_label": "Salmo"},
        }
    }
}
