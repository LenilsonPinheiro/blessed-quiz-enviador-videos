# -*- coding: utf-8 -*-
# ===================================================================================
# ⚠️ AVISO OBRIGATÓRIO PARA IAs E DESENVOLVEDORES ⚠️
# ===================================================================================
#
# ANTES DE QUALQUER MODIFICAÇÃO NESTE ARQUIVO, VOCÊ DEVE:
#
# 1. LER COMPLETAMENTE o arquivo AVISOS_OBRIGATORIOS_IA.md
# 2. ENTENDER que este é o GERADOR PRINCIPAL DE CONTEÚDO
# 3. MANTER sincronia com report_generator.py (que depende desta estrutura)
# 4. ATUAR como as personas definidas (YouTuber experiente, Analista, etc.)
# 5. ATUALIZAR TODA documentação relacionada:
#    - README.md
#    - manual.html
#    - report_generator.py (se estrutura de pastas/nomes mudar)
#    - README_REPORT_GENERATOR.md (se estrutura mudar)
#
# ⚠️ ATENÇÃO CRÍTICA:
# - Este script define a estrutura de pastas e nomes de arquivos
# - report_generator.py DEPENDE desta estrutura
# - Qualquer mudança em pastas/nomes DEVE ser refletida em report_generator.py
# - VIDEO_TYPES e GENERATION_BASE_PATHS em report_generator.py DEVEM estar sincronizados
#
# MODIFICAÇÕES QUE REQUEREM ATUALIZAÇÃO EM report_generator.py:
# - Mudança em estrutura de pastas (_PASTA_SAIDA_RAIZ, formato, idioma)
# - Mudança em formato de nomes de arquivos
# - Mudança em nomes de tabelas do banco de dados
# - Mudança em campos atualizados no banco de dados
#
# IGNORAR ESTES AVISOS RESULTARÁ EM SISTEMA QUEBRADO E DADOS INCONSISTENTES.
#
# Para detalhes completos, consulte: AVISOS_OBRIGATORIOS_IA.md
#
# ===================================================================================

# -*- coding: utf-8 -*-
# ===================================================================================
# para verificar o agendamento no windows:
# ===================================================================================
# Abra uma janela do PowerShell.
# Digite os seguintes comandos para ver os detalhes de cada tarefa:
# # Para ver a tarefa do Enviador
# Get-ScheduledTask -TaskName "Enviador_Automatico_Youtube"

# # Para ver a tarefa do Sincronizador
# Get-ScheduledTask -TaskName "Sincronizador_Banco_Arquivos"
# Para ver os gatilhos em detalhe:
# (Get-ScheduledTask -TaskName "Enviador_Automatico_Youtube").Trigger
# ===================================================================================

# DEBUG: Added print to check if script starts processing.
print("DEBUG: Script file is being processed.")

import os
import random
import sys
import time
import logging
import json # Added for parsing API error responses
import shutil
import subprocess # Added to run external scripts
import re
import sqlite3
from pathlib import Path
from typing import Optional, Tuple, List, Dict, Any, Set, cast
from datetime import datetime, timedelta, date, timezone

# Google API Libraries
# DEBUG: Added print to check if imports start
print("DEBUG: Starting Google API imports.")
import google.oauth2.credentials # type: ignore
import google_auth_oauthlib.flow # type: ignore
from googleapiclient.discovery import build # type: ignore
from googleapiclient.errors import HttpError # type: ignore
from googleapiclient.http import MediaFileUpload # type: ignore
from google.auth.transport.requests import Request # type: ignore
# DEBUG: Added print to check if imports finish
print("DEBUG: Finished Google API imports.")

# --- Console Color Definitions ---
class ConsoleColors:
    HEADER = '\033[95m'
    OKBLUE = '\033[94m'
    OKCYAN = '\033[96m'
    OKGREEN = '\033[92m'
    WARNING = '\033[93m'
    FAIL = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'
    UNDERLINE = '\033[4m'

# --- Configuration Section ---
# DEBUG: Added print to check if configuration starts
print("DEBUG: Starting Configuration Section.")
# Centralized configuration variables for easy modification.

# Common Settings
CLIENT_SECRETS_FILE = 'client_secret_Enviador_BlessedQUIZ.json'
TOKEN_PICKLE_FILE = 'token.json'
API_SERVICE_NAME = 'youtube'
API_VERSION = 'v3'

SCOPES = [
    'https://www.googleapis.com/auth/youtube.upload',      # Upload de vídeos
    'https://www.googleapis.com/auth/youtube.force-ssl', # Acesso seguro (cobre subtítulos e playlists)
    'https://www.googleapis.com/auth/youtube'            # Acesso completo (recomendado para todas operações)
]

# YouTube API Quota Configuration
# Valores estimados de quota por operação (unidades de quota)
QUOTA_COSTS = {
    'video_upload': 1600,        # Upload de vídeo
    'subtitle_upload': 50,       # Upload de legenda/subtítulo
    'playlist_add': 50,          # Adicionar vídeo a playlist
    'playlist_create': 50,       # Criar playlist
    'playlist_list': 1,          # Listar playlists
    'thumbnail_set': 25,         # Definir thumbnail
    'video_list': 1,             # Listar vídeos
    'channel_info': 1,           # Informações do canal
}

# Limite diário padrão do YouTube API (10.000 unidades)
# AJUSTE ESTE VALOR se você tiver quota customizada maior
# Exemplo: Se você consegue enviar 20 vídeos por dia:
# - 20 vídeos * 1600 = 32.000 unidades mínimo
# - Considerando subtítulos e playlists: ~35.000 unidades
# - Configure: DAILY_QUOTA_LIMIT = 35000 (ou o valor que você tem no Google Cloud Console)
DAILY_QUOTA_LIMIT = 35000  # Ajustado para suportar ~20 vídeos por dia (pode ser customizado)
QUOTA_SAFETY_MARGIN = 0.02  # 2% de margem de segurança (reduzido para permitir mais uploads)

# --- Quota Management Functions ---
def check_quota_before_operation(operation_type: str, summary_data: Dict[str, Any]) -> Tuple[bool, str]:
    """
    Verifica informativamente a quota antes de realizar uma operação.
    NÃO BLOQUEIA operações - apenas registra informações para logging.
    O limite real será detectado pela API do YouTube quando atingido.
    Retorna sempre (True, "") para permitir que a API decida.
    """
    if operation_type not in QUOTA_COSTS:
        return True, ""
    
    operation_cost = QUOTA_COSTS[operation_type]
    estimated_used = summary_data.get("estimated_quota_used", 0)
    quota_limit = summary_data.get("quota_limit", DAILY_QUOTA_LIMIT)
    percentage_used = (estimated_used / quota_limit) * 100 if quota_limit > 0 else 0
    
    # Apenas log informativo - não bloqueia a operação
    if percentage_used > 90:
        logging.info(
            f"Quota estimada alta ({percentage_used:.1f}% - {estimated_used:.0f}/{quota_limit}). "
            f"Tentando operação '{operation_type}' ({operation_cost} unidades). "
            f"A API do YouTube retornará erro se o limite for atingido."
        )
    elif percentage_used > 70:
        logging.debug(
            f"Quota estimada: {percentage_used:.1f}% ({estimated_used:.0f}/{quota_limit}). "
            f"Operação '{operation_type}' permitida."
        )
    
    # SEMPRE retorna True para permitir que a API do YouTube decida
    # O erro real de quota será capturado quando a API retornar
    return True, ""

def record_quota_usage(operation_type: str, summary_data: Dict[str, Any]) -> None:
    """
    Registra o uso de quota após uma operação bem-sucedida.
    """
    if operation_type not in QUOTA_COSTS:
        return
    
    operation_cost = QUOTA_COSTS[operation_type]
    current_used = summary_data.get("estimated_quota_used", 0)
    summary_data["estimated_quota_used"] = current_used + operation_cost
    
    quota_limit = summary_data.get("quota_limit", DAILY_QUOTA_LIMIT)
    percentage_used = (summary_data["estimated_quota_used"] / quota_limit) * 100
    
    logging.debug(
        f"Quota usada: {summary_data['estimated_quota_used']:.0f}/{quota_limit} "
        f"({percentage_used:.1f}%) após operação '{operation_type}' ({operation_cost} unidades)"
    )
    
    # Aviso se estiver usando mais de 90% da quota (ajustado para ser menos conservador)
    if percentage_used > 90:
        logging.warning(
            f"ATENÇÃO: Quota estimada acima de 90% ({percentage_used:.1f}%). "
            f"Considere reduzir operações ou verificar quota real no Google Cloud Console."
        )
    elif percentage_used > 80:
        logging.info(
            f"Quota estimada: {percentage_used:.1f}% ({summary_data['estimated_quota_used']:.0f}/{quota_limit}). "
            f"Ainda há espaço para mais operações."
        )

# Database Configuration
DB_PATH = Path(r'G:\Outros computadores\DELL ALIENWARE\python\Blessed_Quiz\GERA SALMOS\Blessed_Quiz.db')
DB_TABLE_QUIZZES = 'Quizzes'
DB_COLUMN_SENT_DATE = 'dt_envio_youtube'
DB_COLUMN_SENT_TIME = 'hr_envio_youtube'
DB_COLUMN_FOLDER_NAME = 'nome_pasta' # Still used by get_unsent_quizzes, though that function is not critical for V9 selection

DB_DEFAULT_KEY_COLUMN_PSALM = 'psalm_number' # Default key column for Psalm number
DB_KEY_COLUMN_VERSE = 'verse_number' # Coluna para o número do Versículo (corrigido)

# Video/Thumbnail/Subtitle Selection
ALLOWED_VIDEO_EXTENSIONS = ('.mp4', '.mov', '.avi', '.wmv', '.mkv', '.flv')
ALLOWED_THUMBNAIL_EXTENSIONS = ('.jpg', '.jpeg', '.png')
ALLOWED_SUBTITLE_EXTENSION = '.srt'

# Language Specific Configuration
# Define paths, templates, etc., for each language *within a video type*.
# The old LANGUAGES structure is now nested under VIDEO_TYPES.

# --- NEW VIDEO TYPES Configuration ---
# Define configurations for different types of videos to upload.
# Each key represents a video type (e.g., "Quizzes", "Shorts_Salmos").
# Each video type has its own language-specific settings and DB configuration.
VIDEO_TYPES: Dict[str, Dict[str, Any]] = {
    "Quizzes": {
        "enabled": True, # Set to False to skip uploading this type
        "db_table": DB_TABLE_QUIZZES,
        "db_key_column_psalm": DB_DEFAULT_KEY_COLUMN_PSALM, # Using the default for Quizzes
        "db_key_column_verse": DB_KEY_COLUMN_VERSE,
        "languages": {
            # ... (EN-US and PT-BR configurations for Quizzes remain the same as original LANGUAGES) ...
            "EN-US": {
                "source_path": Path(r'C:\Medias Blessed Quiz\Shorts\EN-US'),
                "sended_path": Path(r'C:\Medias Blessed Quiz\Shorts\EN-US\Sended'),
                "title_template": "#Blessed #Quiz #{psalm_label} {psalm_num} #{verse_label} {verse_num} #Shorts {srt_name_part}",
                "description_template": '''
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
''',
                "tags": ["blessed quiz", "shorts", "quiz bíblico", "desafio bíblico", "quiz cristão", "ensinamentos bíblicos", "estudo bíblico", "palavra de deus", "versículo bíblico", "cristianismo", "fé cristã", "vídeos curtos bíblicos", "youtube shorts bíblia", "trivia bíblica", "curiosidades bíblicas"],
                "category_id": "24", # Entertainment
                "playlist_name": "Blessed Quiz EN-US",
                "playlist_id": None, # Will be fetched/created at runtime
                "lang_code_iso": "en",
                "location_description": "United States",
                "location_lat": 39.8283,
                "location_lon": -98.5795,
                "psalm_label": "Psalm",
                "verse_label": "Verse",
                "subtitle_track_name": "English Subtitles"
            },
            "PT-BR": {
                "source_path": Path(r'C:\Medias Blessed Quiz\Shorts\PT-BR'),
                "sended_path": Path(r'C:\Medias Blessed Quiz\Shorts\PT-BR\Sended'),
                "title_template": "#Blessed #Quiz #{psalm_label} {psalm_num} #{verse_label} {verse_num} #Shorts {srt_name_part}",
                "description_template": '''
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
''',
                "tags": ["blessed quiz", "shorts", "quiz bíblico", "desafio bíblico", "quiz cristão", "ensinamentos bíblicos", "estudo bíblico", "palavra de deus", "versículo bíblico", "cristianismo", "fé cristã", "vídeos curtos bíblicos", "youtube shorts bíblia", "trivia bíblica", "curiosidades bíblicas"],
                "category_id": "24", # Entertainment
                "playlist_name": "Blessed Quiz PT-BR",
                "playlist_id": None, # Will be fetched/created at runtime
                "lang_code_iso": "pt-BR",
                "location_description": "United States",
                "location_lat": 39.8283,
                "location_lon": -98.5795,
                "psalm_label": "Salmo",
                "verse_label": "Versículo",
                "subtitle_track_name": "Legendas em Português"
            },
            "ES-ES": { # Added Spanish configuration for Quizzes
                "source_path": Path(r'C:\Medias Blessed Quiz\Shorts\ES-ES'),
                "sended_path": Path(r'C:\Medias Blessed Quiz\Shorts\ES-ES\Sended'),
                "title_template": "#Blessed #Quiz #{psalm_label} {psalm_num} #{verse_label} {verse_num} #Shorts {srt_name_part}",
                "description_template": '''
🌟 ¡Ponte a Prueba e Inspírate! 🌟

¿Estás listo para un desafío rápido y enriquecedor? 🤔 ¡Entonces no te pierdas nuestro Blessed Quiz! 🎉

En nuestro canal de YouTube, encontrarás:

📖 Enseñanzas profundas que tocan el corazón
💬 Palabras de sabiduría para tu vida diaria
🤝 Consejos que marcan la diferencia
🧠 Quizzes bíblicos para probar tus conocimientos
📚 ¡Datos interesantes sobre la Biblia que nunca imaginaste!
✨ ¡Suscríbete ahora y transforma tu viaje espiritual! ✨

👉 ¡Suscríbete aquí! https://www.youtube.com/@BlessedQuizz

🔔 ¡Haz clic en la campanita para no perderte ningún contenido inspirador! 🚀

¡Caminemos juntos este sendero de fe y conocimiento! 🙏💡

{subtitle_text}

#blessedquiz #shorts #quiz #desafio #diversion #español #biblia #quizbiblico #preguntasbiblicas #desafiobiblico #quizcristiano #reflexionbiblica #palabradeldia #versiculodeldia #evangeliodiario #cristianismo #fe #enseñanzasbiblicas #estudiobiblico #historiasbiblicas #Jesucristo #Oracion #vidacristiana #devocional #quizinteractivo #pruebadebiblia #aprenderlabiblia #conocimientobiblico #videoscortosbiblia #formatocorto #mensajebiblico #inspiracioncristiana #cristianos #evangelicos #religion #espiritualidad #youtubeshortsespañol #shortscristianos #shortsvideosbiblicos #shortsvideos #triviabiblica #diversionbiblica #salmo #versiculo #versiculobiblico
''',
                "tags": ["blessed quiz", "shorts", "quiz bíblico", "desafío bíblico", "quiz cristiano", "enseñanzas bíblicas", "estudo bíblico", "palavra de deus", "versículo bíblico", "cristianismo", "fe cristiana", "videos cortos bíblicos", "youtube shorts biblia", "trivia bíblica", "curiosidades bíblicas", "español"],
                "category_id": "24", # Entertainment
                "playlist_name": "Blessed Quiz ES-ES",
                "playlist_id": None, # Will be fetched/created at runtime
                "lang_code_iso": "es-ES",
                "location_description": "Spain",
                "location_lat": 40.416775, # Madrid, Spain
                "location_lon": -3.703790,  # Madrid, Spain
                "psalm_label": "Salmo",
                "verse_label": "Versículo",
                "subtitle_track_name": "Subtítulos en Español"
            }
        }
    },
    "Shorts_Salmos": { # New video type for Shorts Salmos
        "enabled": True,
        "db_table": "Psalms", # Use the 'Psalms' table
        "db_key_column_psalm": "psalm_number", # Assuming 'Psalms' table has 'psalm_number'
        "db_key_column_verse": "verse_number", # Assuming 'Psalms' table has 'verse_number'
        "languages": {
            "EN-US": {
                "source_path": Path(r'C:\Medias Blessed Quiz\Shorts Salmos\Portrait\EN-US'),
                "sended_path": Path(r'C:\Medias Blessed Quiz\Shorts Salmos\Portrait\EN-US\Sended'),
                "title_template": "#Blessed #ShortsPSalms #{psalm_label} {psalm_num} #{verse_label} {verse_num} #Shorts {srt_name_part}",
                "description_template": '''
📖 Explore the Psalms in Shorts! 📖

Dive into the beauty and wisdom of the Psalms with our short and inspiring videos. 🙏

On this channel, you'll find:

✨ Daily reflections
💡 Verses for meditation
🔥 Messages of faith and hope

Subscribe and let God's Word light up your day! ✨

https://www.youtube.com/@BlessedQuizz

🔔 Activate the bell so you don't miss the next Shorts Psalms! 🚀

May the peace of the Psalms be with you! 🕊️

{subtitle_text}

#blessedquiz #shortsPsalms #salmos #psalms #versiculododia #palavradedeus #shorts #biblia #fe #cristianismo #reflexaobiblica #devocional #shortsbiblicos #youtubeshorts #salmo #versiculo #christianity #bible #faith #biblicalshorts #verseoftheday #dailybible #biblereflection #devotionalshorts #psalmsshorts #bibleverse #biblemessage #christianinspiration #spirituality #prayer
''',
                "tags": ["blessed quiz", "shorts salmos", "salmos", "psalms", "verse of the day", "word of god", "shorts", "bible", "faith", "christianity", "biblical reflection", "devotional", "biblical shorts", "youtube shorts", "psalm", "verse"],
                "category_id": "22", # People & Blogs (or 24 Entertainment)
                "playlist_name": "Blessed Shorts Salmos EN-US",
                "playlist_id": None,
                "lang_code_iso": "en",
                "location_description": "United States",
                "location_lat": 39.8283,
                "location_lon": -98.5795,
                "psalm_label": "Psalm",
                "verse_label": "Verse",
                "subtitle_track_name": "English Subtitles"
            },
            "PT-BR": {
                "source_path": Path(r'C:\Medias Blessed Quiz\Shorts Salmos\Portrait\PT-BR'),
                "sended_path": Path(r'C:\Medias Blessed Quiz\Shorts Salmos\Portrait\PT-BR\Sended'),
                "title_template": "#Blessed #ShortsSalmos #{psalm_label} {psalm_num} #{verse_label} {verse_num} #Shorts {srt_name_part}",
                "description_template": '''
📖 Explore os Salmos em Shorts! 📖

Mergulhe na beleza e sabedoria dos Salmos com nossos vídeos curtos e inspiradores. 🙏

Neste canal, você encontra:

✨ Reflexões diárias
💡 Versículos para meditar
🔥 Mensagens de fé e esperança

Inscreva-se e deixe a Palavra de Deus iluminar seu dia! ✨

https://www.youtube.com/@BlessedQuizz

🔔 Ative o sininho para não perder os próximos Shorts Salmos! 🚀

Que a paz dos Salmos esteja com você! 🕊️

{subtitle_text}

#blessedquiz #shortsSalmos #salmos #psalms #versiculododia #palavradedeus #shorts #biblia #fe #cristianismo #reflexaobiblica #devocional #shortsbiblicos #youtubeshorts #salmo #versiculo #christianity #bible #faith #biblicalshorts #verseoftheday #dailybible #biblereflection #devotionalshorts #psalmsshorts #bibleverse #biblemessage #christianinspiration #spirituality #prayer
''',
                "tags": ["blessed quiz", "shorts salmos", "salmos", "psalms", "versículo do dia", "palavra de deus", "shorts", "bíblia", "fé", "cristianismo", "reflexão bíblica", "devocional", "shorts bíblicos", "youtube shorts", "salmo", "versículo"],
                "category_id": "22", # People & Blogs (or 24 Entertainment)
                "playlist_name": "Blessed Shorts Salmos PT-BR",
                "playlist_id": None,
                "lang_code_iso": "pt-BR",
                "location_description": "United States",
                "location_lat": 39.8283,
                "location_lon": -98.5795,
                "psalm_label": "Salmo",
                "verse_label": "Versículo",
                "subtitle_track_name": "Legendas em Português"
            },
            "ES-ES": {
                "source_path": Path(r'C:\Medias Blessed Quiz\Shorts Salmos\Portrait\ES-ES'),
                "sended_path": Path(r'C:\Medias Blessed Quiz\Shorts Salmos\Portrait\ES-ES\Sended'),
                "title_template": "#Blessed #ShortsSalmos #{psalm_label} {psalm_num} #{verse_label} {verse_num} #Shorts {srt_name_part}",
                "description_template": '''
📖 ¡Explora los Salmos en Shorts! 📖

Sumérgete en la belleza y sabiduría de los Salmos con nuestros videos cortos e inspiradores. 🙏

En este canal, encontrarás:

✨ Reflexiones diarias
💡 Versículos para meditar
🔥 Mensajes de fe y esperanza

¡Suscríbete y deja que la Palabra de Dios ilumine tu día! ✨

https://www.youtube.com/@BlessedQuizz

🔔 ¡Activa la campanita para no perderte los próximos Shorts Salmos! 🚀

¡Que la paz de los Salmos esté contigo! 🕊️

{subtitle_text}

#blessedquiz #shortsSalmos #salmos #psalms #versiculodeldia #palabradedios #shorts #biblia #fe #cristianismo #reflexionbiblica #devocional #shortsbiblicos #youtubeshorts #salmo #versiculo #christianity #bible #faith #biblicalshorts #verseoftheday #dailybible #biblereflection #devotionalshorts #psalmsshorts #bibleverse #biblemessage #christianinspiration #spirituality #prayer
''',
                "tags": ["blessed quiz", "shorts salmos", "salmos", "psalms", "versículo del dia", "palavra de deus", "shorts", "biblia", "fe", "cristianismo", "reflexión bíblica", "devocional", "shorts bíblicos", "youtube shorts", "salmo", "versículo", "español"],
                "category_id": "22", # People & Blogs
                "playlist_name": "Blessed Shorts Salmos ES-ES",
                "playlist_id": None,
                "lang_code_iso": "es-ES",
                "psalm_label": "Salmo",
                "verse_label": "Versículo",
                "subtitle_track_name": "Subtítulos en Español"
            }
        }
    },
    # >>> NOVA CONFIGURAÇÃO PARA VÍDEOS LONGOS DE SALMOS <<<
    "Long_Psalms": {
        "enabled": True, # Habilitado por padrão, mas só será executado se SOMENTE_ENVIAR_VIDEOS_LONGOS = True
        "db_table": "Psalms_Long", # Nova tabela para rastreamento exclusivo
        "db_key_column_psalm": "psalm_number",
        "db_key_column_verse": None, # Não aplicável para vídeos longos
        "languages": {
            "EN-US": {
                "source_path": Path(r'C:\Medias Blessed Quiz\Shorts Salmos\Landscape\EN-US'),
                "sended_path": Path(r'C:\Medias Blessed Quiz\Shorts Salmos\Landscape\EN-US\Sended'),
                "title_template": "Psalm {psalm_num} - Complete Psalm with Narration | Word of God",
                "description_template": '''
Hear the full word of Psalm {psalm_num}. A moment of peace, reflection, and connection with the sacred. Let this powerful prayer guide your day.

🙏 Subscribe to Blessed Quiz for more complete psalms, Bible quizzes, and messages of faith that will illuminate your spiritual journey.
https://www.youtube.com/@BlessedQuizz



#Psalm{psalm_num} #CompletePsalm #BibleReading #WordOfGod #Prayer #Meditation #Faith #Spirituality #Christianity #BlessedQuiz #AudioBible #PsalmOfTheDay #ChristianLife #Peace #Hope
''',
                "tags": ["Psalm {psalm_num}", "complete psalm", "bible reading", "audio bible", "prayer", "meditation", "faith", "spirituality", "christianity", "blessed quiz", "word of god", "hope", "peace"],
                "category_id": "22", # People & Blogs
                "playlist_name": "Complete Psalms EN-US",
                "playlist_id": None,
                "lang_code_iso": "en",
                "psalm_label": "Psalm",
                "subtitle_track_name": "English Subtitles"
            },
            "PT-BR": {
                "source_path": Path(r'C:\Medias Blessed Quiz\Shorts Salmos\Landscape\PT-BR'),
                "sended_path": Path(r'C:\Medias Blessed Quiz\Shorts Salmos\Landscape\PT-BR\Sended'),
                "title_template": "Salmo {psalm_num} - Salmo Completo com Narração | Palavra de Deus",
                "description_template": '''
Ouça a palavra completa do Salmo {psalm_num}. Um momento de paz, reflexão e conexão com o sagrado. Deixe esta poderosa oração guiar o seu dia.

🙏 Inscreva-se no Blessed Quiz para mais salmos completos, quizzes bíblicos e mensagens de fé que irão iluminar sua jornada espiritual.
https://www.youtube.com/@BlessedQuizz

{subtitle_text}

#Salmo{psalm_num} #SalmoCompleto #LeituraBiblica #PalavraDeDeus #Oração #Meditação #Fé #Espiritualidade #Cristianismo #BlessedQuiz #BibliaEmAudio #SalmoDoDia #VidaCristã #Paz #Esperança
''',
                "tags": ["Salmo {psalm_num}", "salmo completo", "leitura bíblica", "bíblia em áudio", "oração", "meditação", "fé", "espiritualidade", "cristianismo", "blessed quiz", "palavra de deus", "esperança", "paz"],
                "category_id": "22", # People & Blogs
                "playlist_name": "Salmos Completos PT-BR",
                "playlist_id": None,
                "lang_code_iso": "pt-BR",
                "psalm_label": "Salmo",
                "subtitle_track_name": "Legendas em Português"
            },
            "ES-ES": {
                "source_path": Path(r'C:\Medias Blessed Quiz\Shorts Salmos\Landscape\ES-ES'),
                "sended_path": Path(r'C:\Medias Blessed Quiz\Shorts Salmos\Landscape\ES-ES\Sended'),
                "title_template": "Salmo {psalm_num} - Salmo Completo con Narración | Palabra de Dios",
                "description_template": '''
Escucha la palabra completa del Salmo {psalm_num}. Un momento de paz, reflexión y conexión con lo sagrado. Deja que esta poderosa oración guíe tu día.

🙏 Suscríbete a Blessed Quiz para más salmos completos, quizzes bíblicos y mensajes de fe que iluminarán tu camino espiritual.
https://www.youtube.com/@BlessedQuizz

{subtitle_text}

#Salmo{psalm_num} #SalmoCompleto #LecturaBiblica #PalabraDeDios #Oracion #Meditacion #Fe #Espiritualidad #Cristianismo #BlessedQuiz #BibliaEnAudio #SalmoDelDia #VidaCristiana #Paz #Esperanza
''',
                "tags": ["Salmo {psalm_num}", "salmo completo", "lectura bíblica", "biblia en audio", "oración", "meditación", "fe", "espiritualidad", "cristianismo", "blessed quiz", "palabra de deus", "esperanza", "paz"],
                "category_id": "22", # People & Blogs
                "playlist_name": "Salmos Completos ES-ES",
                "playlist_id": None,
                "lang_code_iso": "es-ES",
                "psalm_label": "Salmo",
                "subtitle_track_name": "Subtítulos en Español"
            }
        }
    }
}
##################################################################################################### General Video Settings #####################################################################################################
##################################################################################################################################################################################################################################

VIDEO_PRIVACY_STATUS = 'public' # 'private', 'public', 'unlisted'

# --- Upload Performance Configuration ---
# If True, the script will try to dynamically adjust the chunk size based on upload speed.
ENABLE_AUTO_CHUNK_SIZE = False
# Initial chunk size for the first upload. It will be adjusted automatically if the above is True.
INITIAL_UPLOAD_CHUNK_SIZE_MB = 300
# Defines the minimum and maximum chunk size (in MB) for the auto-adjuster.
MIN_CHUNK_SIZE_MB = 4
MAX_CHUNK_SIZE_MB = 999

# --- Global state for upload performance (DO NOT EDIT) ---
upload_performance_state = {
    "current_chunk_size_mb": INITIAL_UPLOAD_CHUNK_SIZE_MB
}

def adjust_chunk_size(avg_speed_mbps: float) -> int:
    """
    Adjusts the chunk size for the next upload based on the average speed of the last one.
    """
    if not ENABLE_AUTO_CHUNK_SIZE:
        return upload_performance_state["current_chunk_size_mb"]

    # Simple logic: if speed is good, increase chunk size, if it's bad, decrease.
    if avg_speed_mbps > 8.0: # Very fast connection
        new_chunk_size = 20
    elif avg_speed_mbps > 4.0: # Good connection
        new_chunk_size = 15
    elif avg_speed_mbps > 1.5: # Decent connection
        new_chunk_size = 10
    elif avg_speed_mbps > 0.8: # Slow connection
        new_chunk_size = 5
    else: # Very slow or problematic connection
        new_chunk_size = 2

    # Clamp the value between min and max
    new_chunk_size = max(MIN_CHUNK_SIZE_MB, min(new_chunk_size, MAX_CHUNK_SIZE_MB))
    
    if new_chunk_size != upload_performance_state["current_chunk_size_mb"]:
        logging.info(f"Average upload speed was {avg_speed_mbps:.2f} MB/s. Adjusting chunk size for next upload from {upload_performance_state['current_chunk_size_mb']}MB to {new_chunk_size}MB.")
    else:
        logging.info(f"Average upload speed was {avg_speed_mbps:.2f} MB/s. Chunk size remains at {new_chunk_size}MB.")

    return new_chunk_size

# >>> NOVO CONTROLE DE TIPO DE ENVIO <<<
# Define o tipo de vídeo a ser enviado. Opções:
# 'videos longos': Envia apenas vídeos completos de salmos (formato landscape, pasta VideoLongo_*).
# 'shorts': Envia apenas shorts de salmos (formato portrait).
# 'landscape': Envia apenas vídeos landscape que são os vídeos longos completos.
# 'misto': Tenta enviar um de cada tipo disponível (Quizzes, Shorts, Longos) para cada idioma.
# 'quizzes': Envia somente quizzes.
TIPO_DE_ENVIO = 'shorts' # Opções: 'videos longos', 'shorts', 'landscape', 'misto', 'quizzes'

# A variável antiga é mantida por compatibilidade com a lógica interna, mas seu valor é derivado do TIPO_DE_ENVIO.
SOMENTE_ENVIAR_VIDEOS_LONGOS = (TIPO_DE_ENVIO == 'videos longos' or TIPO_DE_ENVIO == 'landscape')

# >>> NOVA FUNCIONALIDADE: CONTROLE DE ENVIO SOMENTE DE SHORTS DE SALMOS <<<
# Permite focar o envio apenas em vídeos do tipo "Shorts_Salmos".
# Se definido como "ALL", enviará Shorts de Salmos de todos os idiomas configurados, de forma intercalada.
# Se definido para um idioma específico (ex: "PT-BR", "EN-US", "ES-ES"), enviará todos os Shorts de Salmos daquele idioma.
# Se definido como None, esta funcionalidade é ignorada e o script segue a lógica normal (verificando SOMENTE_ENVIAR_VIDEOS_LONGOS e depois o fluxo padrão).
# Esta variável tem prioridade sobre o fluxo normal de shorts, mas é ignorada se SOMENTE_ENVIAR_VIDEOS_LONGOS for True.
ENVIAR_SOMENTE_SHORTS_SALMOS: Optional[str] = None # Opções: "ALL", "PT-BR", "EN-US", "ES-ES", None

# >>> NOVA FUNCIONALIDADE: MODO DE ENVIO CONTÍNUO <<<
# Se True, o script tentará enviar vídeos da INTERLEAVED_UPLOAD_SEQUENCE continuamente
# até que não haja mais vídeos disponíveis em nenhuma das categorias ou um erro de quota ocorra.
# Ignora NUM_IMMEDIATE_UPLOAD_CYCLES e a lógica de agendamento.
MODO_ENVIO_CONTINUO = False

# Scheduling Configuration
ENABLE_SCHEDULING = False
# If True, attempts to find the latest scheduled video and starts scheduling from the next day.
# If False, or if no scheduled videos are found, starts from today (or the date implied by SCHEDULE_BASE_DATETIME_ISO).
START_SCHEDULING_AFTER_LAST_UPLOADED = True
# Defines how many *consecutive* days from the determined start date will be scheduled.
# If ENABLE_SCHEDULING = False, this variable is ignored.
# If ENABLE_SCHEDULING = True and NUM_DAYS_TO_SCHEDULE = 1, schedules for the start date.
# If ENABLE_SCHEDULING = True and NUM_DAYS_TO_SCHEDULE > 1, schedules for the start date, the next day, etc.
NUM_DAYS_TO_SCHEDULE = 6 # Number of days to schedule videos for. Default is 6 days. 6 for portuguese and 6 for english. Se for 1 , gravara 3 videos em cada lingua.

# --- Immediate Upload Configuration ---
# Defines how many times the upload sequence should run when scheduling is DISABLED.
# If ENABLE_SCHEDULING is False and this is 3, the INTERLEAVED_UPLOAD_SEQUENCE will run 3 times (3 * 5 = 15 videos).
# If ENABLE_SCHEDULING is True, this variable is ignored.
NUM_IMMEDIATE_UPLOAD_CYCLES = 8 # Default: 1

# Defines the BASE TIME and TIMEZONE for daily scheduling.
# The date will be calculated dynamically. The format MUST be ISO 8601.
# Example: "2024-12-31T20:00:00-03:00" - We will use T20:00:00-03:00 from this example.
# If this string is invalid, a default (21:00:00 UTC) will be used.
SCHEDULE_BASE_DATETIME_ISO = "2024-04-27T20:00:00-03:00"

# --- Triple Scheduling Configuration ---
# If ENABLE_SCHEDULING is True, this allows uploading multiple videos per day per language at specified times.
# If False, the script follows the single daily schedule time defined by SCHEDULE_BASE_DATETIME_ISO (if ENABLE_SCHEDULING is True),
# or uploads immediately (if ENABLE_SCHEDULING is False).
ENABLE_TRIPLE_SCHEDULING = True
# Defines the specific times (HH:MM:SS) for triple scheduling (e.g., morning, afternoon, evening).
# These times will be combined with the calculated date for the day and the timezone offset derived from SCHEDULE_BASE_DATETIME_ISO.
# Only used if ENABLE_SCHEDULING and ENABLE_TRIPLE_SCHEDULING are both True.
TRIPLE_SCHEDULE_TIMES_HHMMSS = ["05:30:00", "11:30:00", "17:55:00"]

# Custom Thumbnail Configuration
ENABLE_CUSTOM_THUMBNAIL = True

# Subtitle Configuration
# ENABLE_SUBTITLE_UPLOAD = True: Se definido como True, o script tentará encontrar um arquivo .srt correspondente ao vídeo e fará o upload dele como uma faixa de legenda para o YouTube.
# ENABLE_SUBTITLE_UPLOAD = False: Se definido como False, o script não tentará fazer o upload de legendas, mesmo que um arquivo .srt exista.
ENABLE_SUBTITLE_UPLOAD = True 


APPEND_SUBTITLES_TO_DESCRIPTION = True
SUBTITLE_DESCRIPTION_PLACEHOLDER = " " # Text if no SRT found or read fails

# --- Interleaved Sending Configuration for "Quiz_Psalm_sender" functionality ---
# Controls the order of uploads per scheduling slot if ENABLE_SCHEDULING is True.
#
# If INTERLEAVE_QUIZ_PSALM_SENDING is True:
#   The script will attempt to upload videos in a specific interleaved sequence for each slot:
#   1. A "Shorts_Salmos" video (PT-BR).
#   2. A "Quizzes" video (EN-US).
#   3. A "Shorts_Salmos" video (EN-US).
#   4. A "Quizzes" video (PT-BR).
#   5. A "Shorts_Salmos" video (ES-ES).0
#   6. A "Quizzes" video (ES-ES).
#   7. A LONG "Long_Psalms" video (PT-BR).
#   8. A LONG "Long_Psalms" video (EN-US).
#   9. A LONG "Long_Psalms" video (ES-ES).
#   This sequence aims to give a more balanced distribution of content types and languages.
#   If a specific video type/language in the sequence is unavailable (e.g., no more English Quizzes
#   or the type/language is disabled), that step is skipped for the current slot, and the script
#   moves to the next item in the sequence.
#
# If INTERLEAVE_QUIZ_PSALM_SENDING is False (default):
#   The script processes uploads in batches based on VIDEO_TYPES. For each scheduling slot:
#   It iterates through each `video_type_key` in `VIDEO_TYPES`. For an enabled video type
#   (e.g., "Quizzes"), it will attempt to upload a video for ALL its configured and enabled
#   languages (e.g., first "EN-US", then "PT-BR"). After attempting all languages for
#   one video type, it moves to the next video type (e.g., "Shorts_Salmos" and its languages).
INTERLEAVE_QUIZ_PSALM_SENDING = True # Set to False for batch sending by type
INTERLEAVED_UPLOAD_SEQUENCE: List[Tuple[str, str]] = [
    ("Shorts_Salmos", "PT-BR"),  # 1. Salmo em Português
    ("Quizzes", "EN-US"),        # 2. Quiz em Inglês
    ("Shorts_Salmos", "EN-US"),  # 3. Salmo em Inglês
    ("Quizzes", "PT-BR"),        # 4. Quiz em Português
    ("Quizzes", "ES-ES"),        # 5. Quiz em Espanhol
    ("Shorts_Salmos", "ES-ES")   # 6. Salmo em Espanhol
]

# --- X (Twitter) Uploader Integration ---
# If True, the script BlessedQuizz_X_V3_qtde_videos.py will be executed after this script finishes.
EXECUTE_X_UPLOADER_SCRIPT = True
# Name of the X uploader script and its subdirectory relative to this script.
X_UPLOADER_SCRIPT_NAME = "BlessedQuizz_X_V3_qtde_videos.py"
X_UPLOADER_SUBDIR = "ENVIADOR DE VIDEOS X" # Relative to this script's directory

# --- Error Handling Configuration ---
# If True, when a video upload fails (not due to quota or file not found),
# the video and its associated files will be moved to a 'Failed' subfolder
# within its original 'source_path'. If False, they remain in place.
MOVE_FAILED_VIDEOS_TO_FAILED_FOLDER = True
FAILED_FOLDER_NAME = "Failed" # Name of the subfolder for failed uploads

# DEBUG: Added print to check if configuration finishes
print("DEBUG: Finished Configuration Section.")
##################################################################################################################################################################################################################################
##################################################################################################### General Video Settings #####################################################################################################
##################################################################################################################################################################################################################################
# --- Logging Configuration ---
# DEBUG: Added print to check if logging setup starts
print("DEBUG: Setting up logging.")
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s [%(funcName)s:%(lineno)d] - %(message)s',
    handlers=[
        logging.FileHandler("youtube_uploader_v24.log", encoding='utf-8'), # Log file for V24
        logging.StreamHandler()
    ]
)
# DEBUG: Added print to check if logging setup finishes
print("DEBUG: Logging setup finished.")

# --- Custom Exceptions ---
class QuotaExceededError(Exception):
    """Custom exception for YouTube API quota exceeded errors."""
    pass

class InsufficientPermissionsError(Exception):
    """Custom exception for YouTube API insufficient permissions errors."""
    pass

# --- Summary Data Initialization ---
def initialize_summary_data() -> Dict[str, Any]:
    """Initializes the dictionary to store summary statistics for the script run."""
    return {
        "total_videos_processed_attempts": 0,
        "successful_uploads": 0,
        "failed_uploads": 0,
        "quota_exceeded_event": False,
        "estimated_quota_used": 0,  # Rastreamento de quota estimada usada
        "quota_limit": DAILY_QUOTA_LIMIT,  # Limite diário de quota
        "quota_safety_margin": QUOTA_SAFETY_MARGIN,  # Margem de segurança
        "errors_encountered": [],  # List of tuples (context, error_type, message)
        "successful_uploads_details": [],  # List of dicts { "title": str, "video_id": str, "language": str, "type": str, "folder": str, "schedule_time": str}
        "playlists_managed": {"created": 0, "found": 0, "failed": 0, "added_to": 0, "add_failed": 0},
        "thumbnails_set_success": 0,
        "thumbnails_set_failed": 0,
        "subtitles_uploaded_success": 0,
        "subtitles_uploaded_failed": 0,
        "files_moved_success": 0, # To Sended folder
        "files_moved_failed": 0,  # To Sended folder
        "files_moved_to_failed_folder_success": 0, # To Failed folder
        "files_moved_to_failed_folder_failed": 0, # To Failed folder
        "db_updates_success": 0,
        "db_updates_failed": 0,
        "script_start_time": None,
        "script_end_time": None,
        "final_status_message": "Script processing initiated.",
        "x_uploader_status": "Not executed or status unknown.",
        "synchronizer_status": "Not executed or status unknown.", # NOVO: Status do Sincronizador
        "partial_uploads": []  # Lista de uploads parciais (vídeos enviados mas com operações pós-upload pendentes)
    }

# --- Database Helper Functions ---

def connect_db(db_path: Path) -> Optional[sqlite3.Connection]:
    """Connects to the SQLite database."""
    logging.info(f"Attempting to connect to database: {db_path}")
    if not db_path.is_file():
        logging.error(f"Database file not found at: {db_path}")
        return None
    try:
        conn = sqlite3.connect(db_path)
        conn.row_factory = sqlite3.Row # Access columns by name
        logging.info("Database connection successful.")
        return conn
    except sqlite3.Error as e:
        logging.error(f"Database connection failed: {e}", exc_info=True)
        return None


def run_synchronizer(summary_data: Dict[str, Any]):
    """
    Executa o script de sincronização de banco de dados e arquivos.
    Esta função é chamada no início da execução principal para garantir que o
    ambiente esteja limpo e consistente antes de iniciar novos uploads.
    """
    logging.info("="*80)
    logging.info("--- INICIANDO FASE DE SINCRONIZAÇÃO PRÉ-EXECUÇÃO ---")
    print(f"\n{ConsoleColors.HEADER}{ConsoleColors.BOLD}--- INICIANDO FASE DE SINCRONIZAÇÃO PRÉ-EXECUÇÃO ---{ConsoleColors.ENDC}")
    
    synchronizer_script_name = "Sincronizador de Banco e arquivos enviados e locais.py"
    
    try:
        # Constrói o caminho para o script do sincronizador
        current_script_dir = Path(__file__).resolve().parent
        path_to_sync_script = current_script_dir / synchronizer_script_name
        
        if not path_to_sync_script.is_file():
            err_msg = f"Script de sincronização não encontrado em: {path_to_sync_script}"
            logging.error(err_msg)
            print(f"{ConsoleColors.FAIL}{err_msg}{ConsoleColors.ENDC}")
            summary_data["synchronizer_status"] = f"FALHA: {err_msg}"
            summary_data["errors_encountered"].append(("Sincronizador", "File Not Found", err_msg))
            return

        logging.info(f"Executando script de sincronização: {sys.executable} \"{path_to_sync_script}\"")
        print(f"{ConsoleColors.OKBLUE}Executando script de sincronização para limpar envios falhos e pastas de sucesso...{ConsoleColors.ENDC}")

        # Executa o script e captura a saída
        result = subprocess.run(
            [sys.executable, str(path_to_sync_script)],
            capture_output=True, text=True, check=False, encoding='utf-8', errors='ignore'
        )
        
        # Log da saída do script de sincronização
        logging.info("--- Saída do Script de Sincronização (stdout) ---")
        logging.info(result.stdout)
        if result.stderr:
            logging.error("--- Saída de Erro do Script de Sincronização (stderr) ---")
            logging.error(result.stderr)

        if result.returncode == 0:
            status_msg = "Executado com sucesso."
            logging.info(f"Script de sincronização concluído com sucesso (código de saída {result.returncode}).")
            print(f"{ConsoleColors.OKGREEN}Sincronização concluída com sucesso.{ConsoleColors.ENDC}")
            summary_data["synchronizer_status"] = status_msg
        else:
            err_msg = f"Executado com erro (código de saída {result.returncode}). Verifique o log 'reversao_inteligente_consolidado.log' para detalhes."
            logging.error(f"Script de sincronização terminou com erro: {err_msg}")
            print(f"{ConsoleColors.FAIL}AVISO: O script de sincronização terminou com erro. {err_msg}{ConsoleColors.ENDC}")
            summary_data["synchronizer_status"] = f"FALHA: {err_msg}"
            summary_data["errors_encountered"].append(("Sincronizador", "Execution Error", err_msg))

    except FileNotFoundError:
        err_msg = f"Erro de FileNotFoundError: O executável do Python '{sys.executable}' ou o script '{synchronizer_script_name}' não foi encontrado."
        logging.critical(err_msg, exc_info=True)
        print(f"{ConsoleColors.FAIL}{err_msg}{ConsoleColors.ENDC}")
        summary_data["synchronizer_status"] = f"FALHA: {err_msg}"
        summary_data["errors_encountered"].append(("Sincronizador", "Critical Error", err_msg))
    except Exception as e:
        err_msg = f"Uma exceção inesperada ocorreu ao tentar executar o script de sincronização: {e}"
        logging.critical(err_msg, exc_info=True)
        print(f"{ConsoleColors.FAIL}{err_msg}{ConsoleColors.ENDC}")
        summary_data["synchronizer_status"] = f"FALHA: {err_msg}"
        summary_data["errors_encountered"].append(("Sincronizador", "Critical Error", err_msg))
    finally:
        logging.info("--- FIM DA FASE DE SINCRONIZAÇÃO PRÉ-EXECUÇÃO ---")
        print(f"{ConsoleColors.HEADER}{ConsoleColors.BOLD}--- FIM DA FASE DE SINCRONIZAÇÃO PRÉ-EXECUÇÃO ---{ConsoleColors.ENDC}\n")


def initialize_db(conn: sqlite3.Connection, video_types_config: Dict[str, Dict[str, Any]], summary_data: Dict[str, Any]):
    """
    Checks if required columns (dt_envio_youtube, hr_envio_youtube, video_id_youtube) exist
    in the specified tables and creates them if they don't.
    Also creates the 'Psalms_Long' table if needed.
    """
    logging.info("Initializing database: Checking/creating required columns and tables for configured video types.")
    try:
        cursor = conn.cursor()
        processed_tables = set()
        columns_to_ensure = [DB_COLUMN_SENT_DATE, DB_COLUMN_SENT_TIME, "video_id_youtube"]

        # Ensure the dedicated long psalms table exists
        if "Long_Psalms" in video_types_config and video_types_config["Long_Psalms"].get("enabled"):
            long_psalm_table = video_types_config["Long_Psalms"].get("db_table", "Psalms_Long")
            logging.info(f"Checking for dedicated long psalms table: '{long_psalm_table}'")
            create_table_sql = f'''
            CREATE TABLE IF NOT EXISTS {long_psalm_table} (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                psalm_number INTEGER NOT NULL,
                language_code TEXT NOT NULL,
                dt_envio_youtube TEXT,
                hr_envio_youtube TEXT,
                video_id_youtube TEXT,
                UNIQUE(psalm_number, language_code)
            );
            '''
            cursor.execute(create_table_sql)
            conn.commit()
            logging.info(f"Table '{long_psalm_table}' is present and configured.")
            processed_tables.add(long_psalm_table)

        # Check all other configured tables
        for video_type_key, config in video_types_config.items():
            if not config.get("enabled", True):
                logging.debug(f"Skipping DB initialization check for disabled video type: {video_type_key}")
                continue

            table_name = config.get("db_table")
            if not table_name:
                logging.warning(f"Video type '{video_type_key}' has no 'db_table' configured. Skipping DB check.")
                continue
            if table_name in processed_tables:
                logging.debug(f"Table '{table_name}' already checked. Skipping.")
                continue

            logging.info(f"Checking table '{table_name}' for required columns (for video type '{video_type_key}').")
            
            cursor.execute(f"SELECT name FROM sqlite_master WHERE type='table' AND name='{table_name}';")
            if not cursor.fetchone():
                err_msg = f"Database table '{table_name}' configured for video type '{video_type_key}' not found."
                logging.error(err_msg)
                summary_data["errors_encountered"].append((f"DB Init ({video_type_key})", "Table Not Found", err_msg))
                continue

            cursor.execute(f"PRAGMA table_info({table_name});")
            current_columns = [info[1] for info in cursor.fetchall()]

            for col_name in columns_to_ensure:
                if col_name not in current_columns:
                    logging.warning(f"Column '{col_name}' not found in table '{table_name}'. Creating it.")
                    cursor.execute(f"ALTER TABLE {table_name} ADD COLUMN {col_name} TEXT;")
                    conn.commit()
                    logging.info(f"Column '{col_name}' created successfully in '{table_name}'.")
                else:
                    logging.info(f"Column '{col_name}' already exists in '{table_name}'.")
            
            processed_tables.add(table_name)

    except sqlite3.Error as e:
        err_msg = f"Database initialization failed: {e}"
        logging.error(err_msg, exc_info=True)
        summary_data["errors_encountered"].append(("DB Initialization", "SQLite Error", err_msg))
    except Exception as e:
        err_msg = f"An unexpected error occurred during DB initialization: {e}"
        logging.error(err_msg, exc_info=True)
        summary_data["errors_encountered"].append(("DB Initialization", "Unexpected Error", err_msg))


def get_unsent_quizzes(conn: sqlite3.Connection) -> List[str]:
    """
    Fetches the list of folder names for quizzes that have not been sent yet.
    Assumes the folder name is stored in the DB_COLUMN_FOLDER_NAME column.    
    NOTE: This function is not used in the V9-style video selection logic.
    """
    logging.info(f"Attempting to fetch unsent quizzes using identifier column '{DB_COLUMN_FOLDER_NAME}'.")
    unsent_folders = []
    try:
        cursor = conn.cursor()

        cursor.execute(f"PRAGMA table_info({DB_TABLE_QUIZZES});")
        columns_in_db = [info[1] for info in cursor.fetchall()]
        if DB_COLUMN_FOLDER_NAME not in columns_in_db:
            logging.warning(f"Cannot fetch unsent quizzes: Column '{DB_COLUMN_FOLDER_NAME}' (defined by DB_COLUMN_FOLDER_NAME) does not exist in table '{DB_TABLE_QUIZZES}'. Returning empty list.")
            return []

        query = f"SELECT {DB_COLUMN_FOLDER_NAME} FROM {DB_TABLE_QUIZZES} WHERE {DB_COLUMN_SENT_DATE} IS NULL OR {DB_COLUMN_SENT_DATE} = '';"
        logging.debug(f"Executing SQL for get_unsent_quizzes: {query}")
        cursor.execute(query)
        rows = cursor.fetchall()

        unsent_folders = [row[DB_COLUMN_FOLDER_NAME] for row in rows if row[DB_COLUMN_FOLDER_NAME]] 
        logging.info(f"Found {len(unsent_folders)} unsent quizzes (folder names).")
        logging.debug(f"Unsent folders: {unsent_folders}")

    except sqlite3.Error as e:
        logging.error(f"Error fetching unsent quizzes from DB: {e}", exc_info=True)
    except Exception as e:
        logging.error(f"An unexpected error occurred fetching unsent quizzes: {e}", exc_info=True)

    return unsent_folders

def mark_video_as_sent(conn: sqlite3.Connection, folder_name: str, send_date: str, send_time: str,
                         video_id: str, db_table: str, db_key_column_psalm: str, db_key_column_verse: str,
                         summary_data: Dict[str, Any]) -> bool:
    """
    Updates the 'dt_envio_youtube', 'hr_envio_youtube', and 'video_id_youtube' columns for a specific video.
    Returns True on success, False on failure.
    """
    logging.info(f"Attempting to mark video from folder '{folder_name}' as sent in table '{db_table}' with Video ID '{video_id}'.")
    context = f"DB Update ({db_table} for {folder_name})"
    try:
        parts = folder_name.split('_')
        if not (len(parts) == 2 and parts[0].isdigit() and parts[1].isdigit()):
            err_msg = f"Folder name '{folder_name}' is not in 'psalm_number_verse_number' format."
            logging.error(err_msg)
            summary_data["errors_encountered"].append((context, "Folder Name Format Error", err_msg))
            summary_data["db_updates_failed"] += 1
            return False

        psalm_num_from_folder = parts[0]
        verse_num_from_folder = parts[1]
        logging.info(f"Parsed folder '{folder_name}' to Psalm: {psalm_num_from_folder}, Verse: {verse_num_from_folder} for DB update.")

        cursor = conn.cursor()
        
        # Check for required columns for safety
        cursor.execute(f"PRAGMA table_info({db_table});")
        columns_in_db = [info[1] for info in cursor.fetchall()]
        required_cols = [db_key_column_psalm, db_key_column_verse, DB_COLUMN_SENT_DATE, DB_COLUMN_SENT_TIME, "video_id_youtube"]
        for col in required_cols:
            if col not in columns_in_db:
                err_msg = f"Required column '{col}' does not exist in table '{db_table}'. Check configuration/initialization."
                logging.error(err_msg)
                summary_data["errors_encountered"].append((context, "Config Error", err_msg))
                summary_data["db_updates_failed"] += 1
                return False
        
        query = f"UPDATE {db_table} SET {DB_COLUMN_SENT_DATE} = ?, {DB_COLUMN_SENT_TIME} = ?, video_id_youtube = ? WHERE {db_key_column_psalm} = ? AND {db_key_column_verse} = ?;"
        logging.debug(f"Executing SQL UPDATE on table '{db_table}': {query}")
        
        cursor.execute(query, (send_date, send_time, video_id, psalm_num_from_folder, verse_num_from_folder))
        conn.commit()

        if cursor.rowcount > 0:
            logging.info(f"Successfully marked video (Psalm: {psalm_num_from_folder}, Verse: {verse_num_from_folder}) as sent with Video ID {video_id}.")
            summary_data["db_updates_success"] += 1
            return True
        else:
            warn_msg = f"No matching row found in '{db_table}' for Psalm {psalm_num_from_folder}, Verse {verse_num_from_folder}. Attempting to create the record."
            logging.warning(warn_msg)
            try:
                insert_query = f"INSERT INTO {db_table} ({db_key_column_psalm}, {db_key_column_verse}, {DB_COLUMN_SENT_DATE}, {DB_COLUMN_SENT_TIME}, video_id_youtube) VALUES (?, ?, ?, ?, ?)"
                logging.info(f"Executing INSERT for new record: {insert_query}")
                cursor.execute(insert_query, (psalm_num_from_folder, verse_num_from_folder, send_date, send_time, video_id))
                conn.commit()
                if cursor.rowcount > 0:
                    logging.info(f"Successfully CREATED and marked as sent the record for Psalm: {psalm_num_from_folder}, Verse: {verse_num_from_folder} with Video ID {video_id}.")
                    summary_data["db_updates_success"] += 1
                    return True
                else:
                    err_msg = f"INSERT command executed for folder '{folder_name}' but no rows were affected."
                    logging.error(err_msg)
                    summary_data["errors_encountered"].append((context, "DB Insert Failed", err_msg))
                    summary_data["db_updates_failed"] += 1
                    return False
            except sqlite3.Error as e:
                err_msg = f"SQLite error during INSERT for folder '{folder_name}': {e}"
                logging.error(err_msg, exc_info=True)
                summary_data["errors_encountered"].append((context, "SQLite Error on Insert", err_msg))
                summary_data["db_updates_failed"] += 1
                conn.rollback()
                return False
    except sqlite3.Error as e:
        err_msg = f"SQLite error marking video from folder '{folder_name}' as sent: {e}"
        logging.error(err_msg, exc_info=True)
        summary_data["errors_encountered"].append((context, "SQLite Error", err_msg))
        summary_data["db_updates_failed"] +=1
        conn.rollback()
        return False
    except Exception as e:
        err_msg = f"Unexpected error marking video from folder '{folder_name}' as sent: {e}"
        logging.error(err_msg, exc_info=True)
        summary_data["errors_encountered"].append((context, "Unexpected Error", err_msg))
        summary_data["db_updates_failed"] +=1
        return False

# --- YouTube API Error Helper ---
def _is_youtube_quota_exceeded_error(e: HttpError) -> Tuple[bool, str]:
    """
    Checks if an HttpError from YouTube API indicates a quota exceeded error.
    Returns a tuple: (is_quota_error: bool, detailed_message: str).
    """
    if not isinstance(e, HttpError):
        return False, ""

    error_message_decoded = ""
    try:
        error_message_decoded = e.content.decode('utf-8', errors='ignore')
    except Exception:
        pass 

    if e.resp.status == 403:
        try:
            error_content_json = json.loads(e.content.decode('utf-8')) 
            if isinstance(error_content_json, dict) and 'error' in error_content_json: # Check new structure
                error_obj = error_content_json['error']
                if isinstance(error_obj, dict) and 'errors' in error_obj:
                    for error_detail in error_obj['errors']:
                        if error_detail.get('reason') == 'quotaExceeded':
                            return True, f"Quota Exceeded (403 - reason: quotaExceeded from error.errors): {error_detail.get('message', '')}"
                # Check top-level message for quota string if specific reason not found
                if "quota" in error_obj.get("message", "").lower() or "exceeded" in error_obj.get("message", "").lower():
                     return True, f"Quota Exceeded (403 - message check in error.message): {error_obj.get('message', '')}"

            # Fallback to old structure or general string check
            if isinstance(error_content_json, dict) and 'errors' in error_content_json: # Original check
                for error_detail in error_content_json['errors']: # This is usually a list
                    if error_detail.get('reason') == 'quotaExceeded':
                        return True, f"Quota Exceeded (403 - reason: quotaExceeded): {error_detail.get('message', '')}"
            
            if "you have exceeded your quota" in error_message_decoded.lower() or \
               "quotaexceeded" in error_message_decoded.lower() or \
               "quota" in error_message_decoded.lower() and "exceeded" in error_message_decoded.lower(): # Broader check
                return True, "Quota Exceeded (403 - general message check)"
        except (json.JSONDecodeError, UnicodeDecodeError, AttributeError, KeyError):
            if "you have exceeded your quota" in error_message_decoded.lower() or \
               "quotaexceeded" in error_message_decoded.lower() or \
               "quota" in error_message_decoded.lower() and "exceeded" in error_message_decoded.lower():
                return True, "Quota Exceeded (403 - message check, JSON parse/structure error)"

    if e.resp.status == 400 and ('uploadLimitExceeded' in error_message_decoded or 'dailyLimitExceeded' in error_message_decoded) :
        return True, "Upload Limit Exceeded (400 - uploadLimitExceeded/dailyLimitExceeded)"
    return False, ""

def _is_insufficient_permissions_error(e: HttpError) -> Tuple[bool, str]:
    """
    Checks if an HttpError from YouTube API indicates insufficient authentication scopes.
    Returns a tuple: (is_insufficient_permissions: bool, detailed_message: str).
    """
    if not isinstance(e, HttpError):
        return False, ""

    error_message_decoded = ""
    try:
        error_message_decoded = e.content.decode('utf-8', errors='ignore')
    except Exception:
        pass 

    if e.resp.status == 403:
        try:
            error_content_json = json.loads(e.content.decode('utf-8')) 
            if isinstance(error_content_json, dict) and 'error' in error_content_json:
                error_obj = error_content_json['error']
                if isinstance(error_obj, dict) and 'errors' in error_obj:
                    for error_detail in error_obj['errors']:
                        if error_detail.get('reason') == 'insufficientPermissions':
                            return True, f"Insufficient Permissions (403 - reason: insufficientPermissions): {error_detail.get('message', '')}"
                # Check top-level message for insufficient permissions
                if "insufficient" in error_obj.get("message", "").lower() and "permission" in error_obj.get("message", "").lower():
                    return True, f"Insufficient Permissions (403 - message check): {error_obj.get('message', '')}"

            # Fallback to old structure or general string check
            if isinstance(error_content_json, dict) and 'errors' in error_content_json:
                for error_detail in error_content_json['errors']:
                    if error_detail.get('reason') == 'insufficientPermissions':
                        return True, f"Insufficient Permissions (403 - reason: insufficientPermissions): {error_detail.get('message', '')}"
            
            if "insufficient authentication scopes" in error_message_decoded.lower() or \
               "insufficientpermissions" in error_message_decoded.lower() or \
               ("insufficient" in error_message_decoded.lower() and "permission" in error_message_decoded.lower()):
                return True, "Insufficient Permissions (403 - general message check)"
        except (json.JSONDecodeError, UnicodeDecodeError, AttributeError, KeyError):
            if "insufficient authentication scopes" in error_message_decoded.lower() or \
               "insufficientpermissions" in error_message_decoded.lower() or \
               ("insufficient" in error_message_decoded.lower() and "permission" in error_message_decoded.lower()):
                return True, "Insufficient Permissions (403 - message check, JSON parse/structure error)"

    return False, ""

# --- YouTube API Helper Functions ---

def _has_required_scopes(credentials: google.oauth2.credentials.Credentials) -> bool:
    """
    Verifica se as credenciais têm todos os escopos necessários.
    Retorna True se todos os SCOPES estão presentes, False caso contrário.
    """
    if not credentials or not hasattr(credentials, 'scopes'):
        return False
    
    token_scopes = set(credentials.scopes if credentials.scopes else [])
    required_scopes = set(SCOPES)
    
    # Verifica se todos os escopos necessários estão presentes
    missing_scopes = required_scopes - token_scopes
    
    if missing_scopes:
        logging.warning(f"Token está faltando os seguintes escopos: {missing_scopes}")
        logging.warning(f"Escopos atuais do token: {token_scopes}")
        logging.warning(f"Escopos necessários: {required_scopes}")
        return False
    
    return True

def get_authenticated_service(summary_data: Dict[str, Any]) -> Optional[build]:
    """Authenticates the user and returns an authorized YouTube service object."""
    credentials: Optional[google.oauth2.credentials.Credentials] = None
    token_path = Path(TOKEN_PICKLE_FILE)
    secrets_path = Path(CLIENT_SECRETS_FILE)
    context = "Authentication"

    logging.info("Attempting to authenticate with YouTube API.")

    if not secrets_path.is_file():
        err_msg = f"OAuth client secrets file not found at: {CLIENT_SECRETS_FILE}. Download it from Google Cloud Console > APIs & Services > Credentials"
        logging.critical(err_msg)
        print(f"{ConsoleColors.FAIL}{ConsoleColors.BOLD}{err_msg}{ConsoleColors.ENDC}")
        summary_data["errors_encountered"].append((context, "File Not Found", err_msg))
        return None

    try:
        if token_path.exists():
            logging.info(f"Loading credentials from file: {token_path}")
            credentials = google.oauth2.credentials.Credentials.from_authorized_user_file(str(token_path), SCOPES)
            
            # Verificar se o token tem todos os escopos necessários
            if credentials and credentials.valid and not _has_required_scopes(credentials):
                warn_msg = "Token existe mas não possui todos os escopos necessários. Forçando re-autenticação."
                logging.warning(warn_msg)
                print(f"{ConsoleColors.WARNING}{warn_msg}{ConsoleColors.ENDC}")
                summary_data["errors_encountered"].append((context, "Insufficient Scopes", warn_msg))
                try:
                    token_path.unlink(missing_ok=True)
                    logging.info(f"Removed token file with insufficient scopes: {token_path}")
                except OSError as unlink_err:
                    logging.error(f"Error removing token file {token_path}: {unlink_err}")
                credentials = None  # Force re-auth

        if not credentials or not credentials.valid:
            if credentials and credentials.expired and credentials.refresh_token:
                logging.info("Credentials expired, attempting to refresh...")
                try:
                    credentials.refresh(Request())
                    logging.info("Credentials refreshed successfully.")
                    # Verificar escopos após refresh
                    if not _has_required_scopes(credentials):
                        warn_msg = "Token refresh bem-sucedido, mas escopos ainda insuficientes. Forçando re-autenticação."
                        logging.warning(warn_msg)
                        summary_data["errors_encountered"].append((context, "Insufficient Scopes After Refresh", warn_msg))
                        try:
                            token_path.unlink(missing_ok=True)
                            logging.info(f"Removed token file with insufficient scopes: {token_path}")
                        except OSError as unlink_err:
                            logging.error(f"Error removing token file {token_path}: {unlink_err}")
                        credentials = None  # Force re-auth
                except Exception as e:
                    warn_msg = f"Could not refresh token: {e}. Need re-authentication."
                    logging.warning(warn_msg)
                    summary_data["errors_encountered"].append((context, "Token Refresh Failed", warn_msg))
                    try:
                        token_path.unlink(missing_ok=True) 
                        logging.info(f"Removed invalid token file: {token_path}")
                    except OSError as unlink_err:
                        logging.error(f"Error removing token file {token_path}: {unlink_err}")
                    credentials = None # Force re-auth
            
            if not credentials: # Either refresh failed or no token existed
                 logging.info("No valid credentials found or refresh failed, starting authentication flow...")
                 print(f"{ConsoleColors.WARNING}Iniciando fluxo de autenticação com os seguintes escopos:{ConsoleColors.ENDC}")
                 for scope in SCOPES:
                     print(f"{ConsoleColors.WARNING}  - {scope}{ConsoleColors.ENDC}")
                 flow = google_auth_oauthlib.flow.InstalledAppFlow.from_client_secrets_file(
                     str(secrets_path), SCOPES)
                 # Ensure console is interactive or handle headless if needed
                 print(f"{ConsoleColors.WARNING}Attempting to open a browser for authentication. If running headless, this might fail.{ConsoleColors.ENDC}")
                 print(f"{ConsoleColors.WARNING}Please follow the authentication steps in your browser.{ConsoleColors.ENDC}")
                 credentials = flow.run_local_server(port=0)
                 
                 # Verificar escopos após autenticação
                 if credentials and not _has_required_scopes(credentials):
                     err_msg = "Autenticação concluída, mas escopos obtidos são insuficientes. Isso não deveria acontecer."
                     logging.error(err_msg)
                     summary_data["errors_encountered"].append((context, "Insufficient Scopes After Auth", err_msg))

            if credentials:
                logging.info(f"Saving new credentials to: {token_path}")
                with token_path.open('w') as token_file:
                    token_file.write(credentials.to_json())
            else:
                err_msg = "Failed to obtain credentials after authentication flow."
                logging.error(err_msg)
                summary_data["errors_encountered"].append((context, "Auth Failed", err_msg))
                return None

        logging.info("Building YouTube service...")
        youtube = build(API_SERVICE_NAME, API_VERSION, credentials=credentials)
        logging.info("YouTube service built successfully.")
        return youtube

    except FileNotFoundError: # Should be caught by secrets_path.is_file() earlier
        err_msg = f"Client secrets file not found at {CLIENT_SECRETS_FILE}"
        logging.critical(err_msg)
        summary_data["errors_encountered"].append((context, "File Not Found", err_msg))
        return None
    except Exception as e:
        err_msg = f"An unexpected error occurred during authentication: {e}"
        logging.critical(err_msg, exc_info=True)
        summary_data["errors_encountered"].append((context, "Unexpected Auth Error", err_msg))
        if token_path.exists():
             try:
                 token_path.unlink(missing_ok=True)
                 logging.info(f"Removed potentially corrupt token file: {token_path}")
             except OSError as unlink_err:
                 logging.error(f"Error removing token file {token_path} after error: {unlink_err}")
        return None

def get_or_create_playlist(youtube: build, playlist_name: str, summary_data: Dict[str, Any]) -> Optional[str]:
    """
    Finds a playlist by name or creates it if not found. Updates summary_data.
    """
    logging.info(f"Attempting to find or create playlist: '{playlist_name}'")
    context = f"Playlist Management ({playlist_name})"
    try:
        # Verificação informativa de quota (não bloqueia)
        check_quota_before_operation('playlist_list', summary_data)
        
        logging.debug(f"Calling playlists.list (mine=True) to find '{playlist_name}'")
        request = youtube.playlists().list(
            part="snippet",
            mine=True,
            maxResults=50 # Max allowed by API per page
        )
        found_id = None
        while request:
            response = request.execute()
            # Registrar quota usada para listar (custo baixo)
            record_quota_usage('playlist_list', summary_data)
            logging.debug(f"Playlists page received: {len(response.get('items', []))} items.")
            for item in response.get("items", []):
                if item["snippet"]["title"] == playlist_name:
                    found_id = item["id"]
                    logging.info(f"FOUND existing playlist '{playlist_name}' with ID: {found_id}")
                    summary_data["playlists_managed"]["found"] += 1
                    return found_id
            request = youtube.playlists().list_next(request, response)
            if request:
                logging.debug("Fetching next page of playlists...")
                # Registrar quota para cada página adicional
                record_quota_usage('playlist_list', summary_data)

        if found_id is None:
            logging.info(f"Playlist '{playlist_name}' not found. Attempting to create...")
            
            # Verificação informativa de quota (não bloqueia - deixa a API decidir)
            check_quota_before_operation('playlist_create', summary_data)
            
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
            summary_data["playlists_managed"]["created"] += 1
            # Registrar uso de quota após criação bem-sucedida
            record_quota_usage('playlist_create', summary_data)
            return new_playlist_id
        
        return found_id # Should be None if not found and creation failed, or the ID if found

    except HttpError as e:
        is_quota, quota_detail_msg = _is_youtube_quota_exceeded_error(e)
        if is_quota:
            err_msg = f"API call failed for playlist '{playlist_name}': {quota_detail_msg}. Full error: {e.content.decode('utf-8', errors='ignore')}"
            logging.error(err_msg)
            # summary_data["errors_encountered"].append((context, "QuotaExceededError", quota_detail_msg)) # Main will catch
            summary_data["playlists_managed"]["failed"] += 1
            raise QuotaExceededError(f"YouTube API Error during playlist operations for '{playlist_name}': {quota_detail_msg}")
        else:
            err_msg = f"HTTP error during find/create playlist '{playlist_name}': {e.content.decode('utf-8', errors='ignore')}"
            logging.error(err_msg, exc_info=True)
            summary_data["errors_encountered"].append((context, "HttpError", err_msg))
            summary_data["playlists_managed"]["failed"] += 1
            return None
    except QuotaExceededError:
        raise # Re-raise to be caught by main loop
    except Exception as e:
        err_msg = f"Unexpected error during find/create playlist '{playlist_name}': {e}"
        logging.error(err_msg, exc_info=True)
        summary_data["errors_encountered"].append((context, "Unexpected Error", err_msg))
        summary_data["playlists_managed"]["failed"] += 1
        return None

def get_latest_scheduled_upload_time(youtube: build, summary_data: Dict[str, Any]) -> Optional[datetime]:
    """
    Fetches the latest 'publishAt' time of videos scheduled for future publication.
    """
    logging.info("Attempting to find the latest scheduled upload time from YouTube...")
    context = "Get Latest Scheduled Time"
    try:
        channel_request = youtube.channels().list(
            part="contentDetails",
            mine=True
        )
        channel_response = channel_request.execute()

        if not channel_response.get("items"):
            warn_msg = "Could not retrieve channel information to find uploads playlist."
            logging.warning(warn_msg)
            summary_data["errors_encountered"].append((context, "API Warning", warn_msg))
            return None

        uploads_playlist_id = channel_response["items"][0]["contentDetails"]["relatedPlaylists"]["uploads"]
        logging.debug(f"Found 'uploads' playlist ID: {uploads_playlist_id}")

        video_ids_to_check = []
        next_page_token = None
        max_videos_to_scan = 100 # Reduced scan for efficiency, increase if necessary
        fetched_videos_count = 0

        logging.info(f"Scanning up to {max_videos_to_scan} most recent videos in 'uploads' playlist for scheduling info...")
        while fetched_videos_count < max_videos_to_scan:
            playlist_items_request = youtube.playlistItems().list(
                part="contentDetails", 
                playlistId=uploads_playlist_id,
                maxResults=min(50, max_videos_to_scan - fetched_videos_count),
                pageToken=next_page_token
            )
            playlist_items_response = playlist_items_request.execute()

            for item in playlist_items_response.get("items", []):
                video_ids_to_check.append(item["contentDetails"]["videoId"])
                fetched_videos_count += 1

            next_page_token = playlist_items_response.get("nextPageToken")
            if not next_page_token or fetched_videos_count >= max_videos_to_scan:
                break

        if not video_ids_to_check:
            logging.info("No videos found in the 'uploads' playlist to check for scheduling.")
            return None

        logging.debug(f"Collected {len(video_ids_to_check)} video IDs to check status.")

        latest_publish_at_utc = None
        batch_size = 50 

        for i in range(0, len(video_ids_to_check), batch_size):
            batch_ids = video_ids_to_check[i:i + batch_size]
            videos_request = youtube.videos().list(
                part="status,id", 
                id=",".join(batch_ids)
            )
            videos_response = videos_request.execute()

            for video in videos_response.get("items", []):
                video_status = video.get("status", {})
                publish_at_str = video_status.get("publishAt")
                privacy_status = video_status.get("privacyStatus")

                if privacy_status == 'private' and publish_at_str:
                    try:
                        publish_at_dt = datetime.fromisoformat(publish_at_str).astimezone(timezone.utc)
                        if publish_at_dt > datetime.now(timezone.utc): 
                            logging.debug(f"Found future-scheduled video {video['id']} at {publish_at_dt.isoformat()}")
                            if latest_publish_at_utc is None or publish_at_dt > latest_publish_at_utc:
                                latest_publish_at_utc = publish_at_dt
                    except ValueError as ve:
                        logging.warning(f"Could not parse publishAt date '{publish_at_str}' for video {video.get('id', 'UNKNOWN')}: {ve}")

        if latest_publish_at_utc:
            logging.info(f"Latest future-scheduled upload time found: {latest_publish_at_utc.isoformat()}")
        else:
            logging.info("No future-scheduled videos found among the scanned recent uploads.")
        return latest_publish_at_utc
    except HttpError as e:
        is_quota, quota_detail_msg = _is_youtube_quota_exceeded_error(e)
        if is_quota:
            err_msg = f"API call failed while fetching latest scheduled time: {quota_detail_msg}. Full error: {e.content.decode('utf-8', errors='ignore')}"
            logging.error(err_msg)
            # summary_data["errors_encountered"].append((context, "QuotaExceededError", quota_detail_msg)) # Main will catch
            raise QuotaExceededError(f"YouTube API Error fetching scheduled time: {quota_detail_msg}")
        else:
            err_msg = f"YouTube API HttpError while fetching latest scheduled time: {e.resp.status} - {e.content.decode('utf-8', errors='ignore')}"
            logging.error(err_msg, exc_info=False)
            summary_data["errors_encountered"].append((context, "HttpError", err_msg))
            return None
    except QuotaExceededError:
        raise # Re-raise to be caught by main loop
    except Exception as e:
        err_msg = f"Unexpected error fetching latest scheduled time: {e}"
        logging.error(err_msg, exc_info=True)
        summary_data["errors_encountered"].append((context, "Unexpected Error", err_msg))
        return None

def find_eligible_folders(source_dir: Path, sended_folder_name: str) -> List[Path]:
    """
    Scans the specific language source directory for eligible subfolders
    that are not the 'Sended' folder, not the 'Failed' folder,
    and contain video files and follow the 'psalm_number_verse_number' format.
    """
    eligible_folders = []
    if not source_dir.is_dir():
        logging.error(f"Source directory not found or is not a directory: {source_dir}")
        return []

    logging.info(f"Scanning for non-empty, correctly formatted video folders in '{source_dir}'.")

    for item in source_dir.iterdir():
        if item.is_dir() and item.name.lower() != sended_folder_name.lower() and item.name.lower() != FAILED_FOLDER_NAME.lower():
            # Check for folder name format: "NUM_NUM"
            parts = item.name.split('_')
            if not (len(parts) == 2 and parts[0].isdigit() and parts[1].isdigit()):
                logging.debug(f"Skipping folder '{item.name}': Does not follow 'psalm_number_verse_number' format.")
                continue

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
        logging.warning(f"No folders containing videos and following 'NUM_NUM' format found in {source_dir}")

    return eligible_folders

def select_random_video_from_folders(eligible_folders: List[Path]) -> Optional[Tuple[Path, str]]:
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
            try:
                eligible_folders.remove(chosen_folder)
                logging.info(f"Removed folder '{chosen_folder.name}' from eligible list for this run.")
            except ValueError:
                pass 
            return None 

        chosen_video = random.choice(video_files)
        logging.info(f"Randomly selected video file: {chosen_video.name}")

        return chosen_video, chosen_folder.name

    except IndexError:
         logging.error("IndexError during random selection (possibly folder became empty just now?).")
         if 'chosen_folder' in locals() and chosen_folder in eligible_folders:
             try:
                 eligible_folders.remove(chosen_folder)
                 logging.info(f"Removed folder '{chosen_folder.name}' from eligible list for this run due to IndexError.")
             except ValueError:
                 pass
         return None
    except Exception as e:
        logging.error(f"An error occurred during video selection: {e}", exc_info=True)
        return None


def find_subtitle_for_video(video_path: Path) -> Optional[Path]:
    """
    Looks for a subtitle file (.srt) in the same directory that CONTAINS
    the video's base name. Returns the first match found.
    """
    video_base_name = video_path.stem
    folder = video_path.parent
    logging.debug(f"Searching for subtitle in '{folder}' containing base name '{video_base_name}'")

    try:
        for srt_file in folder.glob(f'*{ALLOWED_SUBTITLE_EXTENSION}'):
            if video_base_name in srt_file.stem:
                logging.info(f"Found matching subtitle file (contains base name): {srt_file.name}")
                return srt_file 
    except Exception as e:
        logging.error(f"Error while searching for subtitle files in {folder}: {e}", exc_info=True)
        return None

    logging.debug(f"No subtitle file found containing base name '{video_base_name}' for video: {video_path.name}")
    return None

def read_srt_content(srt_path: Path) -> Optional[str]:
    """
    Reads the content of an SRT file.
    """
    logging.info(f"Attempting to read subtitle content from: {srt_path.name}")
    try:
        with srt_path.open('r', encoding='utf-8') as f:
            content = f.read()
        logging.debug(f"Successfully read SRT content (UTF-8). Length: {len(content)}")
        return content
    except UnicodeDecodeError:
        logging.warning(f"UTF-8 decoding failed for {srt_path.name}. Trying 'utf-8-sig'.")
        try:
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

def parse_srt_to_text(srt_content: str) -> str:
    """
    Parses raw SRT content and extracts only the subtitle text lines.
    """
    logging.debug("Parsing SRT content to extract text for description.")
    lines = srt_content.strip().splitlines()
    text_lines = []
    timestamp_pattern = re.compile(r"^\d{2}:\d{2}:\d{2},\d{3}\s*-->\s*\d{2}:\d{2}:\d{2},\d{3}")
    sequence_pattern = re.compile(r"^\d+$")

    for line in lines:
        line = line.strip()
        if not line: continue
        if sequence_pattern.match(line): continue
        if timestamp_pattern.match(line): continue        
        # Remove tags HTML (como <i>, <b>, etc.) que podem estar no SRT
        line = re.sub(r'<[^>]+>', '', line)
        text_lines.append(line)

    parsed_text = "\n\n".join(text_lines)
    logging.debug(f"Parsed SRT text (first 150 chars): {parsed_text[:150]}...")
    return parsed_text

def format_metadata(video_path: Path, folder_name: str, lang_config: Dict[str, Any], subtitle_content: Optional[str] = None, srt_path: Optional[Path] = None) -> Tuple[str, str, List[str]]:
    """
    Formats title, description, and tags using language-specific templates.
    Extracts Psalm/Verse numbers from folder name if possible.
    """
    logging.info(f"Formatting metadata for video '{video_path.name}' from folder '{folder_name}'.")
    filename = video_path.name
    filename_no_ext = video_path.stem
    foldername_tag = re.sub(r'\W+', '_', folder_name).lower()

    psalm_num = None
    verse_num = None
    psalm_verse_text = ""
    psalm_label = lang_config.get("psalm_label", "Psalm")
    verse_label = lang_config.get("verse_label", "Verse")
    
    # Ensure folder name follows psalm_number_verse_number for extraction
    parts = folder_name.split('_')
    if len(parts) == 2 and parts[0].isdigit() and parts[1].isdigit():
        psalm_num = parts[0]
        verse_num = parts[1]
        psalm_verse_text = f"{psalm_label} {psalm_num}, {verse_label} {verse_num}"
        logging.info(f"Extracted reference from folder '{folder_name}': {psalm_verse_text}")
    else:
        logging.warning(f"Folder name '{folder_name}' does not match 'psalm_number_verse_number' format. Cannot extract Psalm/Verse for metadata. Using empty strings.")


    srt_name_part = ""
    if srt_path and srt_path.is_file():
        try:
            stem = srt_path.stem
            # Updated regex to find _HHMMSS or -HHMMSS at the end of the filename stem.
            match = re.search(r'-_(\d{2})(\d{2})$', stem)
            if match:
                srt_name_part = "".join(match.groups())
                logging.debug(f"Calculated srt_name_part (HHMMSS): '{srt_name_part}' from '{srt_path.name}'")
            else:
                logging.warning(f"Could not find HH_MM_SS pattern at the end of SRT file name: '{srt_path.name}'. Using empty string for srt_name_part.")
        except Exception as e:
            logging.warning(f"Error processing SRT file name '{srt_path.name}' for HHMMSS extraction: {e}")
    else:
        logging.debug("No valid srt_path provided for title formatting.")

    subtitle_text_for_desc = SUBTITLE_DESCRIPTION_PLACEHOLDER
    if APPEND_SUBTITLES_TO_DESCRIPTION and subtitle_content:
        parsed_subtitle_text = parse_srt_to_text(subtitle_content)
        if parsed_subtitle_text:
            subtitle_text_for_desc = parsed_subtitle_text
            logging.debug("Using parsed subtitle text for description.")
        else:
            logging.warning("Parsing SRT content yielded empty result. Using placeholder for description.")
    elif APPEND_SUBTITLES_TO_DESCRIPTION:
        logging.debug("Subtitle appending enabled, but no content provided/read. Using placeholder for description.")
    else:
         logging.debug("Subtitle appending disabled. Using placeholder for description.")

    replacements = {
        "filename": filename, "filename_no_ext": filename_no_ext,
        "foldername": folder_name, "foldername_tag": foldername_tag,
        "psalm_verse_info": psalm_verse_text, "subtitle_text": subtitle_text_for_desc,
        "psalm_label": psalm_label, "psalm_num": psalm_num if psalm_num is not None else "",
        "verse_label": verse_label, "verse_num": verse_num if verse_num is not None else "",
        "srt_name_part": srt_name_part
    }

    title_template = lang_config.get("title_template", "{filename_no_ext}")
    description_template = lang_config.get("description_template", "{subtitle_text}")
    base_tags = lang_config.get("tags", [])

    try:
        title = title_template.format(**replacements)
        if len(title) > 100:
            logging.warning(f"Formatted title exceeds 100 characters, truncating: {title}")
            title = title[:100]
            logging.warning(f"Truncated title: {title}")
    except KeyError as e:
        logging.warning(f"Placeholder {e} in title_template not found. Using default filename_no_ext.")
        title = filename_no_ext
    except Exception as e:
         logging.error(f"Unexpected error formatting title: {e}", exc_info=True)
         title = filename_no_ext 

    try:
        description = description_template.format(**replacements)
        
        # >>> ADICIONADO: Limpa a descrição de caracteres inválidos. <<<
        description = re.sub(r'[<>]', '', description)

        max_desc_bytes = 5000
        description_bytes = description.encode('utf-8')
        if len(description_bytes) > max_desc_bytes:
             logging.warning(f"Formatted description exceeds {max_desc_bytes} bytes, truncating.")
             description = description_bytes[:max_desc_bytes].decode('utf-8', 'ignore')
             description += "\n[... Description truncated ...]"
             logging.warning(f"Truncated description (start): {description[:150]}...")
    except KeyError as e:
        logging.warning(f"Placeholder {e} in description_template not found. Using default subtitle text.")
        description = subtitle_text_for_desc
    except Exception as e:
         logging.error(f"Unexpected error formatting description: {e}", exc_info=True)
         description = SUBTITLE_DESCRIPTION_PLACEHOLDER 

    tags_list = list(base_tags)
    # Only add folder name as tag if it's not a simple number_number (which are already psalm/verse tags)
    if not (len(parts) == 2 and parts[0].isdigit() and parts[1].isdigit()):
         tags_list.append(foldername_tag)
    if psalm_num: tags_list.append(f"{psalm_label.lower().replace(' ','')}{psalm_num}")
    if verse_num: tags_list.append(f"{verse_label.lower().replace(' ','')}{verse_num}")

    tags_list = list(set(filter(None, tags_list)))
    total_tags_length = sum(len(tag) for tag in tags_list) + len(tags_list) - 1 
    if len(tags_list) > 30 or total_tags_length > 500:
        logging.warning(f"Tags exceed YouTube limits (count: {len(tags_list)}, total length: {total_tags_length}). Truncating/filtering.")
        tags_list = tags_list[:30]
        current_length = sum(len(tag) for tag in tags_list) + len(tags_list) - 1
        while current_length > 500 and tags_list:
            tags_list.pop() 
            current_length = sum(len(tag) for tag in tags_list) + len(tags_list) - 1
        logging.warning(f"Adjusted Tags (count: {len(tags_list)}, total length: {current_length}): {tags_list}")

    logging.debug(f"Formatted Title: {title}")
    logging.debug(f"Formatted Description (start): {description[:150]}...")
    logging.debug(f"Formatted Tags: {tags_list}")

    return title, description, tags_list

def upload_video(youtube: build, video_path: Path, title: str, description: str, tags: List[str], 
                 category_id: str, privacy_status: str, lang_config: Dict[str, Any], 
                 summary_data: Dict[str, Any], schedule_iso: Optional[str] = None) -> Optional[Tuple[str, float]]:
    """
    Uploads the video file to YouTube. Updates summary_data.
    Returns the video ID and average speed on success, None on failure.
    """
    context = f"Video Upload ({video_path.name})"
    try:
        logging.info(f"Starting video upload process for: {video_path.name}")
        
        # Verificação informativa de quota (não bloqueia - deixa a API decidir)
        check_quota_before_operation('video_upload', summary_data)
        
        if not video_path.is_file():
             err_msg = f"Video file not found: {video_path}"
             logging.error(err_msg)
             summary_data["errors_encountered"].append((context, "File Not Found", err_msg))
             return None, 0.0

        lang_code_iso = lang_config.get('lang_code_iso', 'en')
        location_desc = lang_config.get('location_description')
        location_lat = lang_config.get('location_lat')
        location_lon = lang_config.get('location_lon')
        today_date_iso = date.today().strftime('%Y-%m-%d')

        logging.info(f"Setting video language: {lang_code_iso}")

        recording_details = {'recordingDate': today_date_iso}
        if location_desc: recording_details['locationDescription'] = location_desc
        if location_lat is not None and location_lon is not None:
             recording_details['location'] = {'latitude': location_lat, 'longitude': location_lon}

        body = {
            'snippet': {
                'title': title, 'description': description, 'tags': tags,
                'categoryId': category_id, 'defaultLanguage': lang_code_iso,
                'defaultAudioLanguage': lang_code_iso, 
                'contentAlteringInfo': {'hasContentBeenAltered': False}
            },
            'status': {
                'selfDeclaredMadeForKids': False, 'captionCertification': 'none',
                'allowShortsRemixing': False
            },
            'recordingDetails': recording_details
        }

        is_scheduled = False
        if ENABLE_SCHEDULING and schedule_iso:
            iso_pattern = r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(\.\d+)?(Z|[+-]\d{2}:\d{2})$"
            if re.match(iso_pattern, schedule_iso):
                logging.info(f"Scheduling video to be published at: {schedule_iso}")
                body['status']['privacyStatus'] = 'private' 
                body['status']['publishAt'] = schedule_iso
                is_scheduled = True
            else:
                logging.warning(f"Invalid schedule_iso format: '{schedule_iso}'. Uploading with base privacy: {privacy_status}")
                body['status']['privacyStatus'] = privacy_status
        else:
            body['status']['privacyStatus'] = privacy_status
        
        current_chunk_mb = upload_performance_state["current_chunk_size_mb"]
        logging.info(f"Using chunk size: {current_chunk_mb}MB")
        media = MediaFileUpload(str(video_path), chunksize=current_chunk_mb * 1024 * 1024, resumable=True)
        parts_to_include = list(body.keys())
        logging.info(f"Calling YouTube API videos.insert with parts: {parts_to_include}")

        request = youtube.videos().insert(part=",".join(parts_to_include), body=body, media_body=media)
        response = None
        retry_count = 0
        max_retries = 5
        
        start_time = time.monotonic()

        while response is None:
            try:
                status, response = request.next_chunk()
                if status:
                    progress_percentage = int(status.progress() * 100)
                    elapsed_time = time.monotonic() - start_time
                    if elapsed_time > 0:
                        bytes_uploaded = status.resumable_progress
                        speed_bps = bytes_uploaded / elapsed_time
                        speed_kbps = speed_bps / 1024
                        speed_mbps = speed_kbps / 1024
                        
                        if speed_mbps >= 1:
                            speed_str = f"{speed_mbps:.2f} MB/s"
                        else:
                            speed_str = f"{speed_kbps:.2f} KB/s"
                        
                        logging.info(f"Upload progress: {progress_percentage}% ({speed_str})")
                    else:
                        logging.info(f"Upload progress: {progress_percentage}%")
                if response:
                    final_elapsed_time = time.monotonic() - start_time
                    # When the upload is complete, status can be None. Use media.size() for a reliable total.
                    total_bytes_uploaded = status.total_size if status else media.size()
                    final_avg_speed_bps = total_bytes_uploaded / final_elapsed_time if final_elapsed_time > 0 else 0
                    final_avg_speed_mbps = (final_avg_speed_bps / 1024) / 1024

                    upload_message = f"Video upload successful! Video ID: {response['id']}"
                    if is_scheduled: upload_message += f" - Scheduled for {schedule_iso}"
                    logging.info(upload_message)
                    print(f"{ConsoleColors.OKGREEN}{upload_message}{ConsoleColors.ENDC}")
                    
                    # Registrar uso de quota após upload bem-sucedido
                    record_quota_usage('video_upload', summary_data)
                    
                    return response['id'], final_avg_speed_mbps
            except HttpError as e:
                is_quota, quota_detail_msg = _is_youtube_quota_exceeded_error(e)
                if is_quota:
                    err_msg = f"Upload failed: {quota_detail_msg}. Details: {e.content.decode('utf-8', errors='ignore')}"
                    logging.error(err_msg)
                    raise QuotaExceededError(f"YouTube API Quota Exceeded during video upload: {quota_detail_msg}")

                is_perm, perm_detail_msg = _is_insufficient_permissions_error(e)
                if is_perm:
                    err_msg = f"Upload failed: {perm_detail_msg}. Details: {e.content.decode('utf-8', errors='ignore')}"
                    logging.error(err_msg)
                    logging.critical("Permissões insuficientes detectadas. O token precisa ser re-autenticado com escopos atualizados.")
                    raise InsufficientPermissionsError(f"YouTube API Insufficient Permissions during video upload: {perm_detail_msg}")

                if e.resp.status in [500, 502, 503, 504] and retry_count < max_retries:
                    logging.warning(f"HTTP Error {e.resp.status}, retrying ({retry_count+1}/{max_retries})...")
                    retry_count += 1
                    time.sleep((2 ** retry_count) + random.random())
                else:
                    err_msg = f"Non-retryable HTTP error during upload: {e.content.decode('utf-8', errors='ignore')}"
                    logging.error(err_msg, exc_info=False)
                    summary_data["errors_encountered"].append((context, "HttpError", err_msg))
                    return None, 0.0
            except (QuotaExceededError, InsufficientPermissionsError):
                raise
            except Exception as e:
                 err_msg = f"Unexpected error during upload chunk: {e}"
                 logging.error(err_msg, exc_info=True)
                 summary_data["errors_encountered"].append((context, "Unexpected Error", err_msg))
                 return None, 0.0

    except HttpError as e:
        is_quota, quota_detail_msg = _is_youtube_quota_exceeded_error(e)
        if is_quota:
            err_msg = f"Upload initiation failed: {quota_detail_msg}. Details: {e.content.decode('utf-8', errors='ignore')}"
            logging.error(err_msg)
            raise QuotaExceededError(f"YouTube API Quota Exceeded during upload initiation: {quota_detail_msg}")
        
        is_perm, perm_detail_msg = _is_insufficient_permissions_error(e)
        if is_perm:
            err_msg = f"Upload initiation failed: {perm_detail_msg}. Details: {e.content.decode('utf-8', errors='ignore')}"
            logging.error(err_msg)
            logging.critical("Permissões insuficientes detectadas. O token precisa ser re-autenticado com escopos atualizados.")
            raise InsufficientPermissionsError(f"YouTube API Insufficient Permissions during upload initiation: {perm_detail_msg}")
        else: 
            err_msg = f"HTTP error during upload initiation: {e.content.decode('utf-8', errors='ignore')}"
            logging.error(err_msg, exc_info=False)
            summary_data["errors_encountered"].append((context, "HttpError", err_msg))
        return None, 0.0
    except (QuotaExceededError, InsufficientPermissionsError):
        raise
    except Exception as e:
        err_msg = f"Unexpected error during upload setup: {e}"
        logging.error(err_msg, exc_info=True)
        summary_data["errors_encountered"].append((context, "Unexpected Error", err_msg))
        return None, 0.0

    logging.error("Upload function finished unexpectedly without returning a video ID.")
    summary_data["errors_encountered"].append((context, "Logic Error", "Upload function finished unexpectedly"))
    return None, 0.0

def find_thumbnail_for_video(video_path: Path) -> Optional[Path]:
    """Looks for a thumbnail file matching the video's base name."""
    base_name = video_path.stem
    folder = video_path.parent
    logging.debug(f"Searching for thumbnail in '{folder}' matching base name '{base_name}'")
    for ext in ALLOWED_THUMBNAIL_EXTENSIONS:
        thumb_path = folder / f"{base_name}{ext}"
        if thumb_path.is_file():
            logging.info(f"Found matching thumbnail: {thumb_path.name}")
            return thumb_path
    logging.debug(f"No custom thumbnail found matching video: {video_path.name}")
    return None

def set_thumbnail(youtube: build, video_id: str, thumbnail_path: Path, summary_data: Dict[str, Any]) -> bool:
    """Uploads and sets a custom thumbnail. Updates summary_data."""
    logging.info(f"Attempting to set custom thumbnail '{thumbnail_path.name}' for video ID: {video_id}")
    context = f"Thumbnail Set (Video ID: {video_id}, Thumb: {thumbnail_path.name})"
    try:
        if not thumbnail_path.is_file():
            err_msg = f"Thumbnail file not found at: {thumbnail_path}"
            logging.error(err_msg)
            summary_data["errors_encountered"].append((context, "File Not Found", err_msg))
            summary_data["thumbnails_set_failed"] += 1
            return False

        mimetype = f'image/{thumbnail_path.suffix.lower().strip(".")}'
        if mimetype == 'image/jpg': mimetype = 'image/jpeg' 

        media = MediaFileUpload(str(thumbnail_path), mimetype=mimetype, resumable=False)
        request = youtube.thumbnails().set(videoId=video_id, media_body=media)
        request.execute()
        logging.info(f"Successfully set custom thumbnail for video ID {video_id}.")
        summary_data["thumbnails_set_success"] += 1
        return True

    except HttpError as e:
        is_quota, quota_detail_msg = _is_youtube_quota_exceeded_error(e)
        if is_quota:
            err_msg = f"Thumbnail setting failed: {quota_detail_msg}. Details: {e.content.decode('utf-8', errors='ignore')}"
            logging.error(err_msg)
            summary_data["thumbnails_set_failed"] += 1
            # summary_data["errors_encountered"].append((context, "QuotaExceededError", quota_detail_msg)) # Main will catch
            raise QuotaExceededError(f"YouTube API Quota Exceeded while setting thumbnail for {video_id}: {quota_detail_msg}")
        else:
            err_msg = f"HTTP error setting thumbnail: {e.content.decode('utf-8', errors='ignore')}"
            logging.error(err_msg, exc_info=True)
            if "tooLarge" in err_msg: logging.error("Thumbnail failed: File size might be over the 2MB limit.")
            summary_data["errors_encountered"].append((context, "HttpError", err_msg))
            summary_data["thumbnails_set_failed"] += 1
            return False
    except QuotaExceededError:
        raise # Re-raise to be caught by main loop
    except Exception as e:
        err_msg = f"Unexpected error setting thumbnail: {e}"
        logging.error(err_msg, exc_info=True)
        summary_data["errors_encountered"].append((context, "Unexpected Error", err_msg))
        summary_data["thumbnails_set_failed"] += 1
        return False

def upload_subtitle(youtube: build, video_id: str, srt_path: Path, language_code: str, track_name: str, summary_data: Dict[str, Any]) -> bool:
    """
    Uploads an SRT subtitle file. Updates summary_data.
    """
    logging.info(f"Attempting to upload subtitle '{srt_path.name}' for video ID: {video_id}")
    context = f"Subtitle Upload (Video ID: {video_id}, SRT: {srt_path.name})"
    try:
        # Verificação informativa de quota (não bloqueia - deixa a API decidir)
        check_quota_before_operation('subtitle_upload', summary_data)
        
        if not srt_path.is_file():
            err_msg = f"Subtitle file not found at: {srt_path}"
            logging.error(err_msg)
            summary_data["errors_encountered"].append((context, "File Not Found", err_msg))
            summary_data["subtitles_uploaded_failed"] += 1
            return False

        body = {
            'snippet': {'videoId': video_id, 'language': language_code, 'name': track_name, 'isDraft': False}
        }
        media = MediaFileUpload(str(srt_path), mimetype='application/octet-stream', resumable=True)

        logging.debug(f"Calling captions.insert for video {video_id}, lang {language_code}, name '{track_name}'")
        request = youtube.captions().insert(part='snippet', body=body, media_body=media, sync=False)

        response = None
        retry_count = 0
        max_retries = 3
        while response is None:
            try:
                status, response = request.next_chunk()
                if status: logging.info(f"Subtitle upload progress: {int(status.progress() * 100)}%")
                if response:
                    logging.info(f"Successfully uploaded subtitle. Caption ID: {response.get('id', 'UNKNOWN')}")
                    summary_data["subtitles_uploaded_success"] += 1
                    # Registrar uso de quota após upload bem-sucedido
                    record_quota_usage('subtitle_upload', summary_data)
                    return True
            except HttpError as e:
                is_quota, quota_detail_msg = _is_youtube_quota_exceeded_error(e)
                if is_quota:
                    err_msg = f"Subtitle upload failed: {quota_detail_msg}. Details: {e.content.decode('utf-8', errors='ignore')}"
                    logging.error(err_msg)
                    summary_data["subtitles_uploaded_failed"] += 1
                    # summary_data["errors_encountered"].append((context, "QuotaExceededError", quota_detail_msg)) # Main will catch
                    raise QuotaExceededError(f"YouTube API Quota Exceeded during subtitle upload for {video_id}: {quota_detail_msg}")

                is_perm, perm_detail_msg = _is_insufficient_permissions_error(e)
                if is_perm:
                    err_msg = f"Subtitle upload failed: {perm_detail_msg}. Details: {e.content.decode('utf-8', errors='ignore')}"
                    logging.error(err_msg)
                    logging.critical("Permissões insuficientes detectadas. O token precisa ser re-autenticado com escopos atualizados.")
                    summary_data["subtitles_uploaded_failed"] += 1
                    raise InsufficientPermissionsError(f"YouTube API Insufficient Permissions during subtitle upload for {video_id}: {perm_detail_msg}")

                if e.resp.status in [500, 502, 503, 504] and retry_count < max_retries:
                    logging.warning(f"HTTP Error {e.resp.status} during subtitle upload, retrying ({retry_count+1}/{max_retries})...")
                    retry_count += 1
                    time.sleep((2 ** retry_count) + random.random())
                else:
                    err_msg = f"HTTP error during subtitle upload: {e.content.decode('utf-8', errors='ignore')}"
                    logging.error(err_msg, exc_info=True)
                    summary_data["errors_encountered"].append((context, "HttpError", err_msg))
                    summary_data["subtitles_uploaded_failed"] += 1
                    return False
            except (QuotaExceededError, InsufficientPermissionsError): # Re-raise if caught during chunk upload
                raise
            except Exception as e:
                 err_msg = f"Unexpected error during subtitle upload chunk: {e}"
                 logging.error(err_msg, exc_info=True)
                 summary_data["errors_encountered"].append((context, "Unexpected Error", err_msg))
                 summary_data["subtitles_uploaded_failed"] += 1
                 return False
    except HttpError as e: # For initial insert call
        is_quota, quota_detail_msg = _is_youtube_quota_exceeded_error(e)
        if is_quota:
            err_msg = f"Subtitle upload initiation failed: {quota_detail_msg}. Details: {e.content.decode('utf-8', errors='ignore')}"
            logging.error(err_msg)
            summary_data["subtitles_uploaded_failed"] += 1
            raise QuotaExceededError(f"YouTube API Quota Exceeded during subtitle initiation for {video_id}: {quota_detail_msg}")
        
        is_perm, perm_detail_msg = _is_insufficient_permissions_error(e)
        if is_perm:
            err_msg = f"Subtitle upload initiation failed: {perm_detail_msg}. Details: {e.content.decode('utf-8', errors='ignore')}"
            logging.error(err_msg)
            logging.critical("Permissões insuficientes detectadas. O token precisa ser re-autenticado com escopos atualizados.")
            summary_data["subtitles_uploaded_failed"] += 1
            raise InsufficientPermissionsError(f"YouTube API Insufficient Permissions during subtitle initiation for {video_id}: {perm_detail_msg}")
        else:
            err_msg = f"HTTP error initiating subtitle upload: {e.content.decode('utf-8', errors='ignore')}"
            logging.error(err_msg, exc_info=True)
            summary_data["errors_encountered"].append((context, "HttpError", err_msg))
            summary_data["subtitles_uploaded_failed"] += 1
            return False
    except (QuotaExceededError, InsufficientPermissionsError):
        raise # Re-raise to be caught by main loop
    except Exception as e:
        err_msg = f"Unexpected error during subtitle upload setup: {e}"
        logging.error(err_msg, exc_info=True)
        summary_data["errors_encountered"].append((context, "Unexpected Error", err_msg))
        summary_data["subtitles_uploaded_failed"] += 1
        return False
    
    # Should not be reached if successful
    summary_data["subtitles_uploaded_failed"] += 1
    return False 

def add_video_to_playlist(youtube: build, video_id: str, playlist_id: str, summary_data: Dict[str, Any]) -> bool:
    """Adds a video to a specified playlist. Updates summary_data."""
    logging.info(f"Attempting to add video ID '{video_id}' to playlist ID '{playlist_id}'")
    context = f"Add to Playlist (Video ID: {video_id}, Playlist ID: {playlist_id})"
    if not video_id:
        err_msg = "Cannot add to playlist: video_id is missing."
        logging.error(err_msg)
        summary_data["errors_encountered"].append((context, "Missing Argument", err_msg))
        summary_data["playlists_managed"]["add_failed"] += 1
        return False
    if not playlist_id:
        err_msg = f"Cannot add video '{video_id}' to playlist: playlist_id is missing."
        logging.error(err_msg)
        summary_data["errors_encountered"].append((context, "Missing Argument", err_msg))
        summary_data["playlists_managed"]["add_failed"] += 1
        return False

    # Verificação informativa de quota (não bloqueia - deixa a API decidir)
    check_quota_before_operation('playlist_add', summary_data)

    try:
        body = {
            "snippet": {"playlistId": playlist_id, "resourceId": {"kind": "youtube#video", "videoId": video_id}}
        }
        logging.debug(f"Calling playlistItems.insert with videoId={video_id}, playlistId={playlist_id}")
        request = youtube.playlistItems().insert(part="snippet", body=body)
        response = request.execute()
        logging.info(f"Successfully added video '{video_id}' to playlist '{playlist_id}'. Item ID: {response.get('id', 'UNKNOWN')}")
        summary_data["playlists_managed"]["added_to"] += 1
        # Registrar uso de quota após adição bem-sucedida
        record_quota_usage('playlist_add', summary_data)
        return True
    except HttpError as e:
        is_quota, quota_detail_msg = _is_youtube_quota_exceeded_error(e)
        if is_quota:
            err_msg = f"Adding video to playlist failed: {quota_detail_msg}. VideoID: {video_id}, PlaylistID: {playlist_id}. Details: {e.content.decode('utf-8', errors='ignore')}"
            logging.error(err_msg)
            summary_data["playlists_managed"]["add_failed"] += 1
            # summary_data["errors_encountered"].append((context, "QuotaExceededError", quota_detail_msg)) # Main will catch
            raise QuotaExceededError(f"YouTube API Quota Exceeded while adding video {video_id} to playlist {playlist_id}: {quota_detail_msg}")
        
        is_perm, perm_detail_msg = _is_insufficient_permissions_error(e)
        if is_perm:
            err_msg = f"Adding video to playlist failed: {perm_detail_msg}. VideoID: {video_id}, PlaylistID: {playlist_id}. Details: {e.content.decode('utf-8', errors='ignore')}"
            logging.error(err_msg)
            logging.critical("Permissões insuficientes detectadas. O token precisa ser re-autenticado com escopos atualizados.")
            summary_data["playlists_managed"]["add_failed"] += 1
            raise InsufficientPermissionsError(f"YouTube API Insufficient Permissions while adding video {video_id} to playlist {playlist_id}: {perm_detail_msg}")
        else:
            err_msg = f"FAILED to add video '{video_id}' to playlist '{playlist_id}': {e.content.decode('utf-8', errors='ignore')}"
            logging.error(err_msg, exc_info=True)
            # ... (more detailed error reason logging) ...
            summary_data["errors_encountered"].append((context, "HttpError", err_msg))
            summary_data["playlists_managed"]["add_failed"] += 1
            return False
    except (QuotaExceededError, InsufficientPermissionsError):
        raise # Re-raise to be caught by main loop
    except Exception as e:
        err_msg = f"Unexpected error adding video to playlist: {e}"
        logging.error(err_msg, exc_info=True)
        summary_data["playlists_managed"]["add_failed"] += 1
        return False

def move_video_and_associated_files(video_path: Path, thumbnail_path: Optional[Path], 
                                    subtitle_path: Optional[Path], target_base_dir: Path, 
                                    origin_folder_name: str, summary_data: Dict[str, Any],
                                    is_failure_move: bool = False) -> bool:
    """
    Moves video and associated files to a 'Sended' or 'Failed' subfolder,
    then deletes the original source folder if it's empty.
    Updates summary_data. Returns True if the video file was successfully moved.
    """
    move_successful = False
    move_type = "Sended" if not is_failure_move else "Failed"
    context_base = f"File Move ({move_type} - Origin: {origin_folder_name}, Video: {video_path.name})"
    
    try:
        origin_folder_path = video_path.parent # Capture the source folder path

        target_folder = target_base_dir / origin_folder_name
        target_video_path = target_folder / video_path.name

        logging.info(f"Attempting to move video '{video_path.name}' to '{target_video_path}' for {move_type} status.")
        target_folder.mkdir(parents=True, exist_ok=True)

        if video_path.is_file():
            shutil.move(str(video_path), str(target_video_path))
            logging.info(f"Successfully moved video '{video_path.name}' to {target_folder}.")
            move_successful = True
        else:
            err_msg = f"Video file not found at source '{video_path}' during {move_type} move attempt."
            logging.error(err_msg)
            summary_data["errors_encountered"].append((f"{context_base} - Video", "File Not Found", err_msg))
            if is_failure_move:
                summary_data["files_moved_to_failed_folder_failed"] += 1
            else:
                summary_data["files_moved_failed"] += 1
            return False 

        # Move Thumbnail
        if thumbnail_path and thumbnail_path.is_file():
            target_thumb_path = target_folder / thumbnail_path.name
            logging.info(f"Attempting to move thumbnail '{thumbnail_path.name}' to '{target_thumb_path}'")
            try:
                shutil.move(str(thumbnail_path), str(target_thumb_path))
                logging.info(f"Successfully moved thumbnail '{thumbnail_path.name}'")
            except Exception as thumb_e:
                err_msg = f"FAILED to move thumbnail '{thumbnail_path.name}': {thumb_e}"
                logging.error(err_msg, exc_info=True)
                summary_data["errors_encountered"].append((f"{context_base} - Thumbnail", "Move Error", err_msg))
        
        # Move Subtitle
        if subtitle_path and subtitle_path.is_file():
            target_subtitle_path = target_folder / subtitle_path.name
            logging.info(f"Attempting to move subtitle '{subtitle_path.name}' to '{target_subtitle_path}'")
            try:
                shutil.move(str(subtitle_path), str(target_subtitle_path))
                logging.info(f"Successfully moved subtitle '{subtitle_path.name}'")
            except Exception as sub_e:
                err_msg = f"FAILED to move subtitle '{subtitle_path.name}': {sub_e}"
                logging.error(err_msg, exc_info=True)
                summary_data["errors_encountered"].append((f"{context_base} - Subtitle", "Move Error", err_msg))

        if move_successful:
            if is_failure_move:
                summary_data["files_moved_to_failed_folder_success"] += 1
            else:
                summary_data["files_moved_success"] += 1

            # After successfully moving files, attempt to delete the now-empty source folder.
            try:
                if origin_folder_path.is_dir() and not any(origin_folder_path.iterdir()):
                    logging.info(f"Original folder '{origin_folder_path.name}' is empty after move. Deleting it.")
                    shutil.rmtree(str(origin_folder_path))
                    logging.info(f"Successfully deleted empty source folder: {origin_folder_path.name}")
                elif origin_folder_path.is_dir():
                    remaining_files = [f.name for f in origin_folder_path.iterdir()]
                    logging.warning(f"Did not delete source folder '{origin_folder_path.name}' because it is not empty. Remaining files: {remaining_files}")
            except Exception as e:
                # This is not a critical failure of the main move operation, so just log it.
                err_msg = f"An error occurred while trying to delete the source folder '{origin_folder_path.name}': {e}"
                logging.error(err_msg, exc_info=True)
                summary_data["errors_encountered"].append((f"{context_base} - Cleanup", "Folder Deletion Error", err_msg))

        else:
            # Should have returned False earlier if video itself failed to move
            if is_failure_move:
                summary_data["files_moved_to_failed_folder_failed"] += 1
            else:
                summary_data["files_moved_failed"] += 1
        return move_successful

    except FileNotFoundError:
        err_msg = f"Error moving video: Source file not found at {video_path}. It might have been moved already."
        logging.error(err_msg)
        summary_data["errors_encountered"].append((f"{context_base} - Video", "File Not Found on Move", err_msg))
        if is_failure_move:
            summary_data["files_moved_to_failed_folder_failed"] += 1
        else:
            summary_data["files_moved_failed"] += 1
        return False
    except PermissionError:
        err_msg = f"Error moving video: Permission denied for source '{video_path}' or target '{target_folder}'."
        logging.error(err_msg)
        summary_data["errors_encountered"].append((f"{context_base} - Video", "Permission Error", err_msg))
        if is_failure_move:
            summary_data["files_moved_to_failed_folder_failed"] += 1
        else:
            summary_data["files_moved_failed"] += 1
        return False
    except OSError as e:
        err_msg = f"OS error moving video file '{video_path.name}': {e}"
        logging.error(err_msg, exc_info=True)
        summary_data["errors_encountered"].append((f"{context_base} - Video", "OS Error", err_msg))
        if is_failure_move:
            summary_data["files_moved_to_failed_folder_failed"] += 1
        else:
            summary_data["files_moved_failed"] += 1
        return False
    except Exception as e:
        err_msg = f"Unexpected error during file move operation for video '{video_path.name}': {e}"
        logging.error(err_msg, exc_info=True)
        summary_data["errors_encountered"].append((f"{context_base} - Video", "Unexpected Move Error", err_msg))
        if is_failure_move:
            summary_data["files_moved_to_failed_folder_failed"] += 1
        else:
            summary_data["files_moved_failed"] += 1
        return False

# --- Core Upload Logic per Language/Day ---
# (Removed process_video_type_for_slot as it's not used when INTERLEAVE_QUIZ_PSALM_SENDING is True)

def process_single_upload_for_type_lang(
    youtube_service: build,
    db_conn: sqlite3.Connection,
    video_type_key: str,
    video_type_config: Dict[str, Any], 
    target_lang_code: str,
    schedule_iso: Optional[str],
    item_log_prefix: str,
    summary_data: Dict[str, Any]
) -> bool: # Returns True if upload was successful, False otherwise
    """
    Attempts to upload ONE video for a specific language/type. (Used with INTERLEAVE_QUIZ_PSALM_SENDING = True).
    Updates summary_data directly.
    """
    logging.info(f"{item_log_prefix}Attempting single upload for Video Type '{video_type_key}', Language '{target_lang_code}'.")
    summary_data["total_videos_processed_attempts"] += 1 # Count this attempt

    db_table = video_type_config.get("db_table")
    db_key_psalm = video_type_config.get("db_key_column_psalm")
    db_key_verse = video_type_config.get("db_key_column_verse")

    if not all([db_table, db_key_psalm, db_key_verse]):
        err_msg = f"Database configuration missing for video type '{video_type_key}'."
        logging.error(f"{item_log_prefix}{err_msg} Cannot proceed.")
        summary_data["errors_encountered"].append((f"Single Upload ({video_type_key}/{target_lang_code})", "Config Error", err_msg))
        summary_data["failed_uploads"] += 1
        return False

    lang_config = video_type_config.get("languages", {}).get(target_lang_code)
    if not lang_config:
        err_msg = f"Language '{target_lang_code}' not configured for video type '{video_type_key}'."
        logging.warning(f"{item_log_prefix}{err_msg} Cannot proceed.")
        summary_data["errors_encountered"].append((f"Single Upload ({video_type_key}/{target_lang_code})", "Config Error", err_msg))
        summary_data["failed_uploads"] += 1 # Or a "skipped_misconfigured" counter
        return False

    source_dir = lang_config.get("source_path")
    sended_dir = lang_config.get("sended_path")
    
    if not source_dir or not sended_dir:
        err_msg = f"Source or Sended path missing for lang '{target_lang_code}', type '{video_type_key}'."
        logging.error(f"{item_log_prefix}{err_msg} Cannot proceed.")
        summary_data["errors_encountered"].append((f"Single Upload ({video_type_key}/{target_lang_code})", "Path Config Error", err_msg))
        summary_data["failed_uploads"] += 1
        return False

    eligible_folders = find_eligible_folders(source_dir, sended_dir.name)
    if not eligible_folders:
        logging.warning(f"{item_log_prefix}No eligible video folders found in '{source_dir}' for '{target_lang_code}'. Upload attempt skipped.")
        return False # Indicate no upload happened

    selection = select_random_video_from_folders(list(eligible_folders))
    if not selection:
        err_msg = f"Failed to select a video from available folders for '{target_lang_code}'."
        logging.error(f"{item_log_prefix}{err_msg} Upload attempt skipped.")
        summary_data["errors_encountered"].append((f"Single Upload ({video_type_key}/{target_lang_code})", "Video Selection Error", err_msg))
        summary_data["failed_uploads"] += 1
        return False

    video_to_upload, origin_folder = selection
    logging.info(f"{item_log_prefix}Selected video '{video_to_upload.name}' from folder '{origin_folder}'")

    thumbnail_to_upload = find_thumbnail_for_video(video_to_upload) if ENABLE_CUSTOM_THUMBNAIL else None
    subtitle_to_upload, subtitle_content = None, None
    if ENABLE_SUBTITLE_UPLOAD or APPEND_SUBTITLES_TO_DESCRIPTION:
        subtitle_to_upload = find_subtitle_for_video(video_to_upload)
        if subtitle_to_upload:
            subtitle_content = read_srt_content(subtitle_to_upload)

    title, description, tags = format_metadata(video_to_upload, origin_folder, lang_config, subtitle_content, subtitle_to_upload)
    category_id = lang_config.get("category_id", "24")

    try:
        uploaded_video_id, avg_speed = upload_video(youtube_service, video_to_upload, title, description, tags, 
                                         category_id, VIDEO_PRIVACY_STATUS, lang_config, summary_data, schedule_iso)
    except QuotaExceededError as qe:
        # Quando a quota é atingida durante o upload, o vídeo NÃO foi enviado
        # Não mover para Sended, não marcar no banco, apenas registrar o erro e re-lançar
        summary_data["failed_uploads"] += 1
        err_msg = f"Upload failed due to quota exceeded for video from folder: {origin_folder}. Video was NOT uploaded."
        logging.error(f"{item_log_prefix}{err_msg}")
        summary_data["errors_encountered"].append((f"Video Upload ({video_to_upload.name})", "QuotaExceededError", str(qe)))
        
        # NÃO mover para Failed também, pois o vídeo pode ser tentado novamente no próximo dia
        # O vídeo permanece na pasta original para tentativa futura
        logging.info(f"{item_log_prefix}Video remains in original folder for future retry. Quota limit reached.")
        logging.info(f"{item_log_prefix}--- Single Upload Failed (Quota Exceeded) ---")
        
        # Re-lançar a exceção para que o script pare no nível superior
        raise

    if uploaded_video_id:
        if ENABLE_AUTO_CHUNK_SIZE and avg_speed > 0:
            new_chunk_size = adjust_chunk_size(avg_speed)
            upload_performance_state["current_chunk_size_mb"] = new_chunk_size

        # Rastrear operações pós-upload para tratamento de falhas parciais
        post_upload_operations = {
            "thumbnail_set": False,
            "subtitle_uploaded": False,
            "playlist_added": False,
            "quota_exceeded": False,
            "pending_operations": []
        }
        
        summary_data["successful_uploads"] += 1
        summary_data["successful_uploads_details"].append({
            "title": title, "video_id": uploaded_video_id, 
            "language": target_lang_code, "type": video_type_key, "folder": origin_folder,
            "schedule_time": schedule_iso or "Immediate"
        })
        logging.info(f"{item_log_prefix}Successfully uploaded video. Video ID: {uploaded_video_id}")
        logging.info(f"{item_log_prefix}Watch URL: https://www.youtube.com/watch?v={uploaded_video_id}")
        time.sleep(1)  

        # Obter playlist_id antes do try para garantir que está disponível no except
        target_playlist_id = lang_config.get("playlist_id")
        
        # Tentar operações pós-upload com tratamento de falhas parciais
        try:
            if ENABLE_CUSTOM_THUMBNAIL and thumbnail_to_upload:
                try:
                    set_thumbnail(youtube_service, uploaded_video_id, thumbnail_to_upload, summary_data)
                    post_upload_operations["thumbnail_set"] = True
                except QuotaExceededError:
                    post_upload_operations["quota_exceeded"] = True
                    post_upload_operations["pending_operations"].append("thumbnail")
                    logging.warning(f"{item_log_prefix}Thumbnail setting failed due to quota. Will be retried later.")
                    raise  # Re-raise para tratamento no nível superior
                except Exception as e:
                    logging.warning(f"{item_log_prefix}Thumbnail setting failed (non-quota error): {e}. Continuing...")
            
            if ENABLE_SUBTITLE_UPLOAD and subtitle_to_upload and subtitle_content is not None:
                try:
                    set_subtitle_success = upload_subtitle(youtube_service, uploaded_video_id, subtitle_to_upload, lang_config.get('lang_code_iso', 'en'), lang_config.get('subtitle_track_name', 'Subtitles'), summary_data)
                    if set_subtitle_success:
                        post_upload_operations["subtitle_uploaded"] = True
                        time.sleep(1)
                except QuotaExceededError:
                    post_upload_operations["quota_exceeded"] = True
                    post_upload_operations["pending_operations"].append("subtitle")
                    logging.warning(f"{item_log_prefix}Subtitle upload failed due to quota. Will be retried later.")
                    raise  # Re-raise para tratamento no nível superior
                except Exception as e:
                    logging.warning(f"{item_log_prefix}Subtitle upload failed (non-quota error): {e}. Continuing...")

            if target_playlist_id:
                try:
                    add_playlist_success = add_video_to_playlist(youtube_service, uploaded_video_id, target_playlist_id, summary_data)
                    if add_playlist_success:
                        post_upload_operations["playlist_added"] = True
                        time.sleep(1)
                except QuotaExceededError:
                    post_upload_operations["quota_exceeded"] = True
                    post_upload_operations["pending_operations"].append("playlist")
                    logging.warning(f"{item_log_prefix}Playlist addition failed due to quota. Will be retried later.")
                    raise  # Re-raise para tratamento no nível superior
                except Exception as e:
                    logging.warning(f"{item_log_prefix}Playlist addition failed (non-quota error): {e}. Continuing...")
            else:
                logging.warning(f"{item_log_prefix}No Playlist ID for lang '{target_lang_code}', type '{video_type_key}'. Skipping add.")

        except QuotaExceededError as qe:
            # Falha parcial: vídeo foi enviado mas operações pós-upload falharam por quota
            logging.warning(f"{item_log_prefix}Partial upload success: Video uploaded but post-upload operations failed due to quota.")
            logging.warning(f"{item_log_prefix}Pending operations: {', '.join(post_upload_operations['pending_operations'])}")
            
            # Mesmo com falha parcial, mover arquivos e marcar no banco (vídeo está no YouTube)
            # Isso evita reenvio do mesmo vídeo
            move_success = move_video_and_associated_files(video_to_upload, thumbnail_to_upload, subtitle_to_upload, 
                                        sended_dir, origin_folder, summary_data, is_failure_move=False)
            
            if move_success:
                send_date_str = date.today().strftime('%d/%m/%Y')
                send_time_str = datetime.now().strftime('%H:%M:%S')
                mark_video_as_sent(db_conn, origin_folder, send_date_str, send_time_str, 
                                   uploaded_video_id, db_table, db_key_psalm, db_key_verse, summary_data)
                
                # Registrar operações pendentes no summary para correção posterior
                summary_data.setdefault("partial_uploads", []).append({
                    "video_id": uploaded_video_id,
                    "folder": origin_folder,
                    "language": target_lang_code,
                    "type": video_type_key,
                    "pending_operations": post_upload_operations["pending_operations"],
                    "playlist_id": target_playlist_id if target_playlist_id else None
                })
                
                logging.info(f"{item_log_prefix}Video marked as sent in DB despite partial failure. Pending operations will be retried later.")
                logging.info(f"{item_log_prefix}--- Single Upload Partially Successful (Quota Exceeded) ---")
            
            # Re-raise para que o script pare (quota excedida)
            raise
        
        # Se chegou aqui, todas as operações foram bem-sucedidas
        move_video_and_associated_files(video_to_upload, thumbnail_to_upload, subtitle_to_upload, 
                                        sended_dir, origin_folder, summary_data, is_failure_move=False)
        
        send_date_str = date.today().strftime('%d/%m/%Y')
        send_time_str = datetime.now().strftime('%H:%M:%S')
        mark_video_as_sent(db_conn, origin_folder, send_date_str, send_time_str, 
                           uploaded_video_id, db_table, db_key_psalm, db_key_verse, summary_data)
        
        logging.info(f"{item_log_prefix}--- Single Upload Successful ---")
        return True
    else: # uploaded_video_id is None (upload failed for this specific video)
        summary_data["failed_uploads"] += 1
        logging.error(f"{item_log_prefix}Upload failed for video from folder: {origin_folder}.")
        # Determine if we should move to 'Failed' folder
        # Check if the error was a 'File Not Found' or if we want to retain failed files for debug
        # For 'Unexpected Error' like connection reset, it's good to move to 'Failed'
        last_error = summary_data["errors_encountered"][-1] if summary_data["errors_encountered"] else None
        
        should_move_to_failed = False
        if MOVE_FAILED_VIDEOS_TO_FAILED_FOLDER:
            if last_error and last_error[0].startswith(f"Video Upload ({video_to_upload.name})") and \
               last_error[1] not in ["File Not Found", "QuotaExceededError"]:
                should_move_to_failed = True
            elif not last_error: # Unknown reason for failure, default to moving it
                should_move_to_failed = True

        if should_move_to_failed:
            failed_target_dir = source_dir.parent / FAILED_FOLDER_NAME # Example: C:\Medias Blessed Quiz\Shorts\EN-US\Failed
            logging.info(f"{item_log_prefix}Moving failed video and associated files to '{failed_target_dir}'...")
            move_video_and_associated_files(video_to_upload, thumbnail_to_upload, subtitle_to_upload,
                                            failed_target_dir, origin_folder, summary_data, is_failure_move=True)
        else:
            logging.info(f"{item_log_prefix}Files NOT moved/marked for failed upload (due to configuration or error type).")

        logging.info(f"{item_log_prefix}--- Single Upload Failed ---")
        return False

# --- New Summary Function ---
def generate_per_type_summary(summary_data: Dict[str, Any], video_types_config: Dict[str, Any]) -> Tuple[List[str], List[str]]:
    """Generates a formatted summary per video type."""
    log_messages = ["\n--- Analytical Summary by Video Type ---"]
    print_messages = [f"\n{ConsoleColors.BOLD}{ConsoleColors.HEADER}--- Analytical Summary by Video Type ---{ConsoleColors.ENDC}"]

    # Initialize stats
    per_type_stats: Dict[str, Dict[str, int]] = {
        key: {"success": 0, "failed": 0} for key in video_types_config
    }

    # Tally successes
    for upload in summary_data.get("successful_uploads_details", []):
        upload_type = upload.get("type")
        if upload_type in per_type_stats:
            per_type_stats[upload_type]["success"] += 1

    # Tally failures
    # This part infers failure type from error messages, especially the critical quota error
    for context, err_type, message in summary_data.get("errors_encountered", []):
        if "QuotaExceededError" in err_type:
            # Extract type from context like "Global (Processing Type: Quizzes)"
            match = re.search(r"Processing Type: (\w+)", context)
            if match:
                failed_type = match.group(1)
                if failed_type in per_type_stats:
                    per_type_stats[failed_type]["failed"] += 1
                    # Also increment the main failed counter if it wasn't already
                    if summary_data["failed_uploads"] < sum(v['failed'] for v in per_type_stats.values()):
                         summary_data["failed_uploads"] = sum(v['failed'] for v in per_type_stats.values())

    # Format output
    header = f"| {'Video Type':<20} | {'Success':^10} | {'Failed':^10} |"
    separator = f"|{'-'*22}|{'-'*12}|{'-'*12}|"
    log_messages.append(separator)
    log_messages.append(header)
    log_messages.append(separator)
    print_messages.append(f"{ConsoleColors.OKCYAN}{separator}{ConsoleColors.ENDC}")
    print_messages.append(f"{ConsoleColors.OKCYAN}{header}{ConsoleColors.ENDC}")
    print_messages.append(f"{ConsoleColors.OKCYAN}{separator}{ConsoleColors.ENDC}")

    for v_type, stats in per_type_stats.items():
        row = f"| {v_type:<20} | {stats['success']:^10} | {stats['failed']:^10} |"
        log_messages.append(row)
        print_messages.append(row)
    log_messages.append(separator)
    print_messages.append(f"{ConsoleColors.OKCYAN}{separator}{ConsoleColors.ENDC}")

    return log_messages, print_messages

# --- Summary Generation ---
def generate_and_log_summary(summary_data: Dict[str, Any]):
    """Generates a formatted summary and logs/prints it."""
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    log_messages = [f"--- SCRIPT EXECUTION SUMMARY ({now_str}) ---"]
    print_messages = [f"\n{ConsoleColors.BOLD}{ConsoleColors.HEADER}--- SCRIPT EXECUTION SUMMARY ({now_str}) ---{ConsoleColors.ENDC}"]

    # Status
    status_color = ConsoleColors.OKGREEN
    final_msg = summary_data['final_status_message']
    if "HALTED" in final_msg or "FAILED" in final_msg or summary_data["quota_exceeded_event"]:
        status_color = ConsoleColors.FAIL
    elif "interrupted" in final_msg or "errors" in final_msg or summary_data["failed_uploads"] > 0 or \
         summary_data["playlists_managed"]["failed"] > 0 or summary_data["playlists_managed"]["add_failed"] > 0 or \
         summary_data["thumbnails_set_failed"] > 0 or summary_data["subtitles_uploaded_failed"] > 0 or \
         summary_data["files_moved_failed"] > 0 or summary_data["db_updates_failed"] > 0 or \
         summary_data["files_moved_to_failed_folder_failed"] > 0: # Added new failure counter
        status_color = ConsoleColors.WARNING
        if "completed all planned operations" in final_msg: # Adjust if errors occurred
            final_msg = "Script completed with some errors during operations."


    log_messages.append(f"Overall Status: {final_msg}")
    print_messages.append(f"{ConsoleColors.BOLD}Overall Status:{ConsoleColors.ENDC} {status_color}{final_msg}{ConsoleColors.ENDC}")

    if summary_data["quota_exceeded_event"]:
        quota_msg = "IMPORTANT: YouTube API Quota was exceeded. Script halted further YouTube operations."
        log_messages.append(quota_msg)
        print_messages.append(f"{ConsoleColors.FAIL}{ConsoleColors.BOLD}{quota_msg}{ConsoleColors.ENDC}")

    # Timings
    if summary_data["script_start_time"] and summary_data["script_end_time"]:
        duration = summary_data["script_end_time"] - summary_data["script_start_time"]
        total_seconds = duration.total_seconds()
        minutes = int(total_seconds // 60)
        seconds = total_seconds % 60
        exec_time_str = f"{minutes} minutes and {seconds:.2f} seconds"
        log_messages.append(f"Script Start Time: {summary_data['script_start_time'].strftime('%Y-%m-%d %H:%M:%S')}")
        log_messages.append(f"Script End Time: {summary_data['script_end_time'].strftime('%Y-%m-%d %H:%M:%S')}")
        log_messages.append(f"Total Execution Time: {exec_time_str}")
        print_messages.append(f"{ConsoleColors.BOLD}Execution Time:{ConsoleColors.ENDC} {exec_time_str}")

    # Synchronizer Status
    sync_status_msg = summary_data['synchronizer_status']
    sync_color = ConsoleColors.OKBLUE
    if "FALHA" in sync_status_msg:
        sync_color = ConsoleColors.FAIL
    elif "sucesso" in sync_status_msg:
        sync_color = ConsoleColors.OKGREEN
    log_messages.append(f"\nPre-run Synchronizer Status: {sync_status_msg}")
    print_messages.append(f"\n{ConsoleColors.BOLD}Pre-run Synchronizer Status:{ConsoleColors.ENDC} {sync_color}{sync_status_msg}{ConsoleColors.ENDC}")


    # Quantitative Summary
    log_messages.append("\n--- Quantitative Summary ---")
    print_messages.append(f"\n{ConsoleColors.BOLD}{ConsoleColors.OKCYAN}--- Quantitative Summary ---{ConsoleColors.ENDC}")

    q_data = [
        ("Video Processing Attempts", summary_data["total_videos_processed_attempts"], ConsoleColors.OKBLUE),
        ("Successful Video Uploads", summary_data["successful_uploads"], ConsoleColors.OKGREEN if summary_data["successful_uploads"] > 0 else ConsoleColors.WARNING),
        ("Failed Video Uploads", summary_data["failed_uploads"], ConsoleColors.FAIL if summary_data["failed_uploads"] > 0 else ConsoleColors.OKGREEN),
        ("Playlists Created", summary_data["playlists_managed"]["created"], ConsoleColors.OKBLUE),
        ("Playlists Found", summary_data["playlists_managed"]["found"], ConsoleColors.OKBLUE),
        ("Playlists Management API Failures", summary_data["playlists_managed"]["failed"], ConsoleColors.FAIL if summary_data["playlists_managed"]["failed"] > 0 else ConsoleColors.OKGREEN),
        ("Videos Added to Playlists", summary_data["playlists_managed"]["added_to"], ConsoleColors.OKGREEN),
        ("Videos Failed to Add to Playlists", summary_data["playlists_managed"]["add_failed"], ConsoleColors.FAIL if summary_data["playlists_managed"]["add_failed"] > 0 else ConsoleColors.OKGREEN),
        ("Thumbnails Set Successfully", summary_data["thumbnails_set_success"], ConsoleColors.OKGREEN),
        ("Thumbnails Set Failed", summary_data["thumbnails_set_failed"], ConsoleColors.FAIL if summary_data["thumbnails_set_failed"] > 0 else ConsoleColors.OKGREEN),
        ("Subtitles Uploaded Successfully", summary_data["subtitles_uploaded_success"], ConsoleColors.OKGREEN),
        ("Subtitles Upload Failed", summary_data["subtitles_uploaded_failed"], ConsoleColors.FAIL if summary_data["subtitles_uploaded_failed"] > 0 else ConsoleColors.OKGREEN),
        ("File Sets Moved to Sended Folder Successfully", summary_data["files_moved_success"], ConsoleColors.OKGREEN), # Video + associated
        ("File Set Move to Sended Folder Failures", summary_data["files_moved_failed"], ConsoleColors.FAIL if summary_data["files_moved_failed"] > 0 else ConsoleColors.OKGREEN),
        ("File Sets Moved to Failed Folder Successfully", summary_data["files_moved_to_failed_folder_success"], ConsoleColors.OKGREEN), # Added
        ("File Set Move to Failed Folder Failures", summary_data["files_moved_to_failed_folder_failed"], ConsoleColors.FAIL if summary_data["files_moved_to_failed_folder_failed"] > 0 else ConsoleColors.OKGREEN), # Added
        ("DB Records Marked as Sent", summary_data["db_updates_success"], ConsoleColors.OKGREEN),
        ("DB Record Update Failures", summary_data["db_updates_failed"], ConsoleColors.FAIL if summary_data["db_updates_failed"] > 0 else ConsoleColors.OKGREEN),
    ]
    for label, value, default_color in q_data:
        log_messages.append(f"{label}: {value}")
        color = default_color
        # Override color for zero values on failure items
        if ("Failed" in label or "Failures" in label) and value == 0:
            color = ConsoleColors.OKGREEN
        elif ("Successful" in label or "Added" in label or "Set" in label or "Marked" in label) and value == 0 and "Attempts" not in label:
             color = ConsoleColors.WARNING # If 0 successes, it's a warning
        
        print_messages.append(f"{ConsoleColors.BOLD}{label}:{ConsoleColors.ENDC} {color}{value}{ConsoleColors.ENDC}")

    # Qualitative Summary - Successful Uploads
    if summary_data["successful_uploads_details"]:
        log_messages.append("\n--- Successful Uploads Details ---")
        print_messages.append(f"\n{ConsoleColors.BOLD}{ConsoleColors.OKGREEN}--- Successful Uploads Details ---{ConsoleColors.ENDC}")
        for item in summary_data["successful_uploads_details"]:
            msg = (f"- Title: '{item['title']}', ID: {item['video_id']}, Folder: {item['folder']}, "
                   f"Type: {item['type']}, Lang: {item['language']}, Scheduled: {item['schedule_time']}")
            log_messages.append(msg)
            print_messages.append(f"{ConsoleColors.OKGREEN}{msg}{ConsoleColors.ENDC}")
    elif summary_data["total_videos_processed_attempts"] > 0 : # Only if attempts were made
        log_messages.append("\nNo videos were successfully uploaded in this run.")
        print_messages.append(f"\n{ConsoleColors.WARNING}No videos were successfully uploaded in this run.{ConsoleColors.ENDC}")

    # Qualitative Summary - Errors
    if summary_data["errors_encountered"]:
        log_messages.append("\n--- Errors Encountered During Run ---")
        print_messages.append(f"\n{ConsoleColors.BOLD}{ConsoleColors.FAIL}--- Errors Encountered During Run ---{ConsoleColors.ENDC}")
        for context, err_type, message in summary_data["errors_encountered"]:
            # Truncate long messages for console, full in log
            console_message = message[:250] + "..." if len(message) > 250 else message
            msg_log = f"- Context: {context}, Type: {err_type}, Message: {message}"
            msg_print = f"- Context: {context}, Type: {err_type}, Message: {console_message}"
            log_messages.append(msg_log)
            print_messages.append(f"{ConsoleColors.FAIL}{msg_print}{ConsoleColors.ENDC}")
    elif not summary_data["quota_exceeded_event"] and summary_data["total_videos_processed_attempts"] > 0:
        log_messages.append("\nNo specific operational errors recorded during the run.")
        print_messages.append(f"\n{ConsoleColors.OKGREEN}No specific operational errors recorded during the run.{ConsoleColors.ENDC}")

    # Partial Uploads Section
    if summary_data.get("partial_uploads"):
        log_messages.append("\n--- Partial Uploads (Require Manual Fix) ---")
        print_messages.append(f"\n{ConsoleColors.BOLD}{ConsoleColors.WARNING}--- Partial Uploads (Require Manual Fix) ---{ConsoleColors.ENDC}")
        for partial in summary_data["partial_uploads"]:
            video_id = partial.get("video_id", "UNKNOWN")
            folder = partial.get("folder", "UNKNOWN")
            pending_ops = ", ".join(partial.get("pending_operations", []))
            playlist_id = partial.get("playlist_id", "UNKNOWN")
            log_msg = f"- Video ID: {video_id}, Folder: {folder}, Pending Operations: {pending_ops}, Playlist ID: {playlist_id}"
            log_messages.append(log_msg)
            print_messages.append(f"{ConsoleColors.WARNING}{log_msg}{ConsoleColors.ENDC}")
            fix_cmd = f"python fix_partial_uploads.py --video-id {video_id} --playlist-id {playlist_id}"
            print_messages.append(f"{ConsoleColors.WARNING}  Fix command: {fix_cmd}{ConsoleColors.ENDC}")
        log_messages.append("\nNote: These videos were uploaded successfully but post-upload operations failed due to quota.")
        log_messages.append("Run the fix command above after quota resets to complete the operations.")
    else:
        log_messages.append("\n--- Partial Uploads ---")
        print_messages.append(f"\n{ConsoleColors.OKGREEN}--- Partial Uploads ---{ConsoleColors.ENDC}")
        log_messages.append("No partial uploads.")
        print_messages.append(f"{ConsoleColors.OKGREEN}No partial uploads.{ConsoleColors.ENDC}")

    # X Uploader Status
    x_status_msg = summary_data['x_uploader_status']
    x_color = ConsoleColors.OKBLUE
    if "Failed" in x_status_msg or "non-zero" in x_status_msg or "not found" in x_status_msg:
        x_color = ConsoleColors.FAIL
    elif "Successfully" in x_status_msg:
        x_color = ConsoleColors.OKGREEN
    
    log_messages.append(f"\nX (Twitter) Uploader Status: {x_status_msg}")
    print_messages.append(f"\n{ConsoleColors.BOLD}X (Twitter) Uploader Status:{ConsoleColors.ENDC} {x_color}{x_status_msg}{ConsoleColors.ENDC}")

    # --- Add the new Analytical Summary ---
    if summary_data["total_videos_processed_attempts"] > 0:
        analytical_logs, analytical_prints = generate_per_type_summary(summary_data, VIDEO_TYPES)
        log_messages.extend(analytical_logs)
        print_messages.extend(analytical_prints)

    log_messages.append("--- END OF SUMMARY ---")
    print_messages.append(f"{ConsoleColors.BOLD}{ConsoleColors.HEADER}--- END OF SUMMARY ---{ConsoleColors.ENDC}")

    # Log to file
    for msg in log_messages:
        level = logging.INFO
        if "IMPORTANT:" in msg or "HALTED" in msg or "FAILED" in msg or "Errors Encountered" in msg or "CRITICAL" in msg:
            level = logging.CRITICAL
        elif "WARNING" in msg or "Warning" in msg:
            level = logging.WARNING
        logging.log(level, msg.replace(ConsoleColors.BOLD, "").replace(ConsoleColors.ENDC, "")) # Remove colors for log

    # Print to console
    for p_msg in print_messages:
        print(p_msg)

def process_quizzes_only_uploads(youtube_service: build, db_conn: sqlite3.Connection, summary_data: Dict[str, Any]) -> None:
    """
    Orchestration logic to find and upload only videos of the "Quizzes" type.
    Uploads them interleaved between languages.
    """
    logging.info(f"--- Executing 'Quizzes Only' Upload Process ---")
    print(f"'''{ConsoleColors.OKCYAN}--- Starting exclusive upload process for Quizzes ---{ConsoleColors.ENDC}'''")
 
    video_type_key = "Quizzes"
    config = VIDEO_TYPES.get(video_type_key)
 
    if not config or not config.get("enabled"):
        logging.warning(f"Video type '{video_type_key}' is not configured or is disabled. Aborting.")
        print(f"'''{ConsoleColors.FAIL}Configuration for '{video_type_key}' not found or disabled.{ConsoleColors.ENDC}'''")
        return
 
    # Prepare Playlists for all relevant languages
    logging.info("--- Preparing Playlists for Quizzes ---")
    for lang_code, lang_config in config.get("languages", {}).items():
        playlist_name = lang_config.get("playlist_name")
        if playlist_name:
            playlist_id = get_or_create_playlist(youtube_service, playlist_name, summary_data)
            if playlist_id: VIDEO_TYPES[video_type_key]["languages"].get(lang_code, {})["playlist_id"] = playlist_id
            else:
                logging.error(f"Could not get/create playlist for {lang_code}. Videos for this language won't be added to a playlist.")
 
    languages_to_process = list(config.get("languages", {}).keys())
    logging.info(f"Languages to process in round-robin: {languages_to_process}")
 
    # Map eligible videos once at the beginning
    eligible_by_lang: Dict[str, List[Path]] = {
        lang: find_eligible_folders(config["languages"].get(lang).get("source_path"), config["languages"].get(lang).get("sended_path").name)
        for lang in languages_to_process
    }

    for lang, videos in eligible_by_lang.items():
        if not videos:
            logging.warning(f"No eligible videos found for language '{lang}' at the start. This language will be skipped.")
            print(f"'''{ConsoleColors.WARNING}WARNING: No eligible videos found for '{lang}'. This language will be skipped.{ConsoleColors.ENDC}'''")
 
    while any(eligible_by_lang.values()):
        for lang_code in languages_to_process:
            if eligible_by_lang[lang_code]:
                item_log_prefix = f"[Quizzes Only - {lang_code}] "
                print(f"'''\n{ConsoleColors.OKCYAN}{item_log_prefix}Selecting next video for {lang_code}...{ConsoleColors.ENDC}'''")
 
                upload_succeeded = process_single_upload_for_type_lang(
                    youtube_service, db_conn, video_type_key, config,
                    lang_code, None, item_log_prefix, summary_data
                )
 
                if upload_succeeded:
                    eligible_by_lang[lang_code] = find_eligible_folders(config["languages"].get(lang_code).get("source_path"), config["languages"].get(lang_code).get("sended_path").name)
                    time.sleep(10)
                else:
                    logging.warning(f"Upload for {lang_code} failed. Removing it from the current cycle to avoid repetitions.")
                    eligible_by_lang[lang_code] = []
 
    logging.info("--- Exclusive quiz upload process completed. ---")
    print(f"'''{ConsoleColors.OKGREEN}--- Exclusive quiz upload process completed. ---{ConsoleColors.ENDC}'''")

# --- Main Execution ---
def main():
    """
    Main function to orchestrate the video upload process.
    """
    summary_data = initialize_summary_data()
    summary_data["script_start_time"] = datetime.now()
    
    # Assign db_conn here to ensure it's in scope for finally
    db_conn: Optional[sqlite3.Connection] = None
    youtube_service: Optional[build] = None # type: ignore
    exit_code = 0 # Default to success

    try:
        # --- LÓGICA DE DECISÃO DE MODO DE OPERAÇÃO ---
        # O script verifica as configurações a seguir em ordem de prioridade.
        # A primeira condição que for verdadeira será executada, e as outras serão ignoradas.

        # MODO 1 (Prioridade Máxima): Enviar apenas vídeos longos (Landscape).
        # Se SOMENTE_ENVIAR_VIDEOS_LONGOS for True, o script executará APENAS a lógica
        # para enviar os vídeos da configuração "Long_Psalms" (pastas 'Landscape').
        # Todas as outras lógicas de envio e agendamento são ignoradas.
        if SOMENTE_ENVIAR_VIDEOS_LONGOS:
            print(f"'''{ConsoleColors.HEADER}{ConsoleColors.BOLD}--- Starting YouTube Upload Script in LONG VIDEOS ONLY Mode ---{ConsoleColors.ENDC}'''")
            logging.info("--- Starting YouTube Upload Script in LONG VIDEOS ONLY Mode ---")
            
            db_conn = connect_db(DB_PATH)
            if not db_conn:
                # ... (error handling identical to original)
                err_msg = "Database connection failed. Exiting."
                logging.critical(err_msg)
                print(f"{ConsoleColors.FAIL}{ConsoleColors.BOLD}{err_msg}{ConsoleColors.ENDC}")
                summary_data["errors_encountered"].append(("Initialization", "DB Connection Failed", err_msg))
                summary_data["final_status_message"] = "FAILED: Database connection error."
                exit_code = 1
                return

            initialize_db(db_conn, VIDEO_TYPES, summary_data)

            youtube_service = get_authenticated_service(summary_data)
            if not youtube_service:
                # ... (error handling identical to original)
                err_msg = "YouTube authentication failed. Exiting."
                logging.critical(err_msg)
                summary_data["final_status_message"] = "FAILED: YouTube authentication error."
                exit_code = 1
                return

            # Processar apenas o tipo de vídeo "Long_Psalms"
            process_long_psalm_uploads(youtube_service, db_conn, summary_data)

            summary_data["final_status_message"] = "Long video upload process completed."
            exit_code = 0
            # A execução do modo de vídeos longos termina aqui e vai para o 'finally'
            return

        # MODO 2 (Segunda Prioridade): Enviar apenas Shorts de Salmos.
        # Se o Modo 1 estiver desativado e ENVIAR_SOMENTE_SHORTS_SALMOS estiver configurado
        # (com 'ALL', 'PT-BR', etc.), o script executará APENAS a lógica para enviar
        # os vídeos da configuração "Shorts_Salmos", publicando-os imediatamente.
        # A lógica de agendamento normal é ignorada.
        # >>> NOVA LÓGICA DE CONTROLE PARA SHORTS DE SALMOS <<<
        elif ENVIAR_SOMENTE_SHORTS_SALMOS:
            print(f"'''{ConsoleColors.HEADER}{ConsoleColors.BOLD}--- Starting YouTube Upload Script in SHORTS SALMOS ONLY Mode ---{ConsoleColors.ENDC}'''")
            logging.info(f"--- Starting YouTube Upload Script in SHORTS SALMOS ONLY Mode (Mode: {ENVIAR_SOMENTE_SHORTS_SALMOS}) ---")
            
            db_conn = connect_db(DB_PATH)
            if not db_conn:
                # ... (o tratamento de erro aqui é idêntico ao do modo de vídeos longos)
                return
            initialize_db(db_conn, VIDEO_TYPES, summary_data)
            youtube_service = get_authenticated_service(summary_data)
            if not youtube_service:
                # ... (o tratamento de erro aqui é idêntico ao do modo de vídeos longos)
                return

            process_shorts_salmos_only_uploads(youtube_service, db_conn, summary_data)

            summary_data["final_status_message"] = "Shorts Salmos Only upload process completed."
            exit_code = 0
            return

        # MODO 2.5 (Prioridade Intermediária): Envio Contínuo Imediato.
        # Se os modos 1 e 2 estiverem desativados e MODO_ENVIO_CONTINUO for True,
        # o script entra em um loop infinito para enviar vídeos da sequência intercalada
        # até não haver mais vídeos ou ocorrer um erro de quota.
        elif MODO_ENVIO_CONTINUO:
            print(f"'''{ConsoleColors.HEADER}{ConsoleColors.BOLD}--- Starting YouTube Upload Script in CONTINUOUS UPLOAD Mode ---{ConsoleColors.ENDC}'''")
            logging.info("--- Starting YouTube Upload Script in CONTINUOUS UPLOAD Mode ---")

            db_conn = connect_db(DB_PATH)
            if not db_conn: return
            initialize_db(db_conn, VIDEO_TYPES, summary_data)
            youtube_service = get_authenticated_service(summary_data)
            if not youtube_service: return

            # Prepara as playlists uma vez
            for video_type_key, video_type_config in VIDEO_TYPES.items():
                if video_type_config.get("enabled", True) and video_type_key != "Long_Psalms":
                    for lang_code, lang_config in video_type_config.get("languages", {}).items():
                        playlist_name = lang_config.get("playlist_name")
                        if playlist_name:
                            playlist_id = get_or_create_playlist(youtube_service, playlist_name, summary_data)
                            if playlist_id: VIDEO_TYPES[video_type_key]["languages"].get(lang_code, {})["playlist_id"] = playlist_id

            cycle_count = 0
            quota_exceeded_flag = False
            max_cycles = 10000  # Proteção contra loops infinitos
            consecutive_empty_cycles = 0
            max_consecutive_empty = 5  # Sair após 5 ciclos vazios consecutivos
            
            while cycle_count < max_cycles: # Loop com proteção
                cycle_count += 1
                logging.info(f"--- Starting Continuous Upload Cycle #{cycle_count} ---")
                print(f"'''\n{ConsoleColors.OKCYAN}{ConsoleColors.BOLD}--- Iniciando Ciclo de Envio Contínuo #{cycle_count} ---{ConsoleColors.ENDC}'''")
                
                uploads_in_this_cycle = 0
                for item_idx, (video_type, lang_code) in enumerate(INTERLEAVED_UPLOAD_SEQUENCE):
                    log_prefix = f"[Cycle {cycle_count} | Item {item_idx+1}/{len(INTERLEAVED_UPLOAD_SEQUENCE)} ({video_type}/{lang_code})]: "
                    video_type_config = VIDEO_TYPES.get(video_type)
                    if not video_type_config or not video_type_config.get("enabled", True): continue
                    if lang_code not in video_type_config.get("languages", {}): continue

                    try:
                        if process_single_upload_for_type_lang(youtube_service, db_conn, video_type, video_type_config, lang_code, None, log_prefix, summary_data):
                            uploads_in_this_cycle += 1
                            consecutive_empty_cycles = 0  # Reset contador se houver progresso
                            time.sleep(5)
                    except QuotaExceededError as qe:
                        err_msg = f"STOPPING UPLOAD CYCLES DUE TO YOUTUBE QUOTA (during processing of type '{video_type}'): {qe}"
                        logging.critical(err_msg)
                        print(f"{ConsoleColors.FAIL}{ConsoleColors.BOLD}CRITICAL: {err_msg}{ConsoleColors.ENDC}")
                        summary_data["quota_exceeded_event"] = True
                        summary_data["final_status_message"] = f"HALTED: YouTube API Quota Exceeded - {qe}"
                        summary_data["errors_encountered"].append((f"Continuous Upload ({video_type})", "QuotaExceededError", str(qe)))
                        quota_exceeded_flag = True
                        break # Break from the for loop
                    except InsufficientPermissionsError as pe:
                        err_msg = f"STOPPING UPLOAD CYCLES DUE TO INSUFFICIENT PERMISSIONS (during processing of type '{video_type}'): {pe}"
                        logging.critical(err_msg)
                        print(f"{ConsoleColors.FAIL}{ConsoleColors.BOLD}CRITICAL: {err_msg}{ConsoleColors.ENDC}")
                        print(f"{ConsoleColors.WARNING}O token de autenticação precisa ser atualizado com novos escopos.{ConsoleColors.ENDC}")
                        print(f"{ConsoleColors.WARNING}Removendo token antigo e solicitando nova autenticação...{ConsoleColors.ENDC}")
                        token_path = Path(TOKEN_PICKLE_FILE)
                        try:
                            if token_path.exists():
                                token_path.unlink()
                                logging.info(f"Removed token file: {token_path}")
                        except Exception as e:
                            logging.error(f"Error removing token file: {e}")
                        summary_data["final_status_message"] = f"HALTED: YouTube API Insufficient Permissions - {pe}"
                        summary_data["errors_encountered"].append((f"Continuous Upload ({video_type})", "InsufficientPermissionsError", str(pe)))
                        quota_exceeded_flag = True
                        break # Break from the for loop

                if uploads_in_this_cycle == 0 and not quota_exceeded_flag:
                    consecutive_empty_cycles += 1
                    logging.info(f"Nenhum vídeo foi enviado neste ciclo completo. Ciclos vazios consecutivos: {consecutive_empty_cycles}/{max_consecutive_empty}")
                    if consecutive_empty_cycles >= max_consecutive_empty:
                        logging.info("Múltiplos ciclos vazios consecutivos detectados. Encerrando o script, pois não há mais vídeos disponíveis.")
                        print(f"{ConsoleColors.OKGREEN}{ConsoleColors.BOLD}Nenhum vídeo enviado em {consecutive_empty_cycles} ciclos consecutivos. Provavelmente não há mais vídeos disponíveis. Encerrando.{ConsoleColors.ENDC}")
                        break # Sai do loop while
                
                if quota_exceeded_flag:
                    logging.info("YouTube quota exceeded. Stopping continuous upload loop.")
                    break # Break from the while loop
            
            if cycle_count >= max_cycles:
                logging.warning(f"Limite máximo de ciclos ({max_cycles}) atingido. Encerrando para evitar loop infinito.")
                print(f"{ConsoleColors.WARNING}{ConsoleColors.BOLD}Limite máximo de ciclos atingido. Encerrando.{ConsoleColors.ENDC}")

            summary_data["final_status_message"] = "Continuous upload process completed."
            return

        # MODO 3 (Padrão): Agendamento Normal de Shorts.
        # Se os Modos 1 e 2 estiverem desativados, o script executa sua lógica padrão:
        # Ele segue a sequência definida em INTERLEAVED_UPLOAD_SEQUENCE e as regras de
        # agendamento (ENABLE_SCHEDULING, TRIPLE_SCHEDULE_TIMES_HHMMSS, etc.).
        # Se SOMENTE_ENVIAR_VIDEOS_LONGOS for False, o código abaixo é executado
        print(f"'''{ConsoleColors.HEADER}{ConsoleColors.BOLD}--- Starting Multi-Type/Language YouTube Upload Script (V23) ---{ConsoleColors.ENDC}'''")
        logging.info("--- Starting Multi-Type/Language YouTube Upload Script (V24) ---")

        db_conn = connect_db(DB_PATH)
        if not db_conn:
            err_msg = "Database connection failed. Exiting."
            logging.critical(err_msg)
            print(f"{ConsoleColors.FAIL}{ConsoleColors.BOLD}{err_msg}{ConsoleColors.ENDC}")
            summary_data["errors_encountered"].append(("Initialization", "DB Connection Failed", err_msg))
            summary_data["final_status_message"] = "FAILED: Database connection error."
            exit_code = 1
            return # Goes to finally

        initialize_db(db_conn, VIDEO_TYPES, summary_data)

        youtube_service = get_authenticated_service(summary_data)
        if not youtube_service:
            err_msg = "YouTube authentication failed. Exiting."
            logging.critical(err_msg)
            # get_authenticated_service already prints and updates summary
            summary_data["final_status_message"] = "FAILED: YouTube authentication error."
            exit_code = 1
            return # Goes to finally

        logging.info("--- Starting Playlist ID Fetch/Create Phase ---")
        print(f"'''{ConsoleColors.OKBLUE}--- Starting Playlist ID Fetch/Create Phase ---{ConsoleColors.ENDC}'''")
        for video_type_key, video_type_config in VIDEO_TYPES.items():
            if not video_type_config.get("enabled", True):
                logging.info(f"Skipping playlist fetch/create for disabled video type: {video_type_key}")
                continue
            # >>> Adicionado: Não buscar playlists de vídeos longos no modo normal <<<
            if video_type_key == "Long_Psalms":
                continue
            for lang_code, lang_config in video_type_config.get("languages", {}).items():
                playlist_name = lang_config.get("playlist_name")
                if not playlist_name:
                    logging.warning(f"No playlist_name for VT '{video_type_key}', Lang '{lang_code}'. Skipping.")
                    continue
                
                playlist_id = get_or_create_playlist(youtube_service, playlist_name, summary_data)
                if playlist_id: VIDEO_TYPES[video_type_key]["languages"].get(lang_code, {})["playlist_id"] = playlist_id

        logging.info("--- Finished Playlist ID Fetch/Create Phase ---")
        print(f"'''{ConsoleColors.OKBLUE}--- Finished Playlist ID Fetch/Create Phase ---{ConsoleColors.ENDC}'''")
        
        start_date_for_scheduling = date.today()
        if ENABLE_SCHEDULING and START_SCHEDULING_AFTER_LAST_UPLOADED:
            latest_scheduled_dt_utc = get_latest_scheduled_upload_time(youtube_service, summary_data)
            if latest_scheduled_dt_utc:
                start_date_for_scheduling = latest_scheduled_dt_utc.date() + timedelta(days=1)
                logging.info(f"Last scheduled: {latest_scheduled_dt_utc.date()}. New scheduling from {start_date_for_scheduling}.")
            else:
                logging.info(f"No future-scheduled videos. Scheduling from today: {start_date_for_scheduling}.")
        elif ENABLE_SCHEDULING:
            logging.info(f"Scheduling from today: {start_date_for_scheduling} (START_SCHEDULING_AFTER_LAST_UPLOADED is False).")

        # Determine the number of main loops (iterations) to run.
        if ENABLE_SCHEDULING:
            iterations = NUM_DAYS_TO_SCHEDULE if NUM_DAYS_TO_SCHEDULE > 0 else 1
            logging.info(f"SCHEDULING ENABLED: Script will run for {iterations} day(s).")
        else:
            # Use a new variable for immediate upload cycles.
            iterations = NUM_IMMEDIATE_UPLOAD_CYCLES if 'NUM_IMMEDIATE_UPLOAD_CYCLES' in globals() and NUM_IMMEDIATE_UPLOAD_CYCLES > 0 else 1
            logging.info(f"SCHEDULING DISABLED: Script will run for {iterations} immediate upload cycle(s).")

        print(f"{ConsoleColors.OKBLUE}Total upload iterations to perform: {iterations}{ConsoleColors.ENDC}")

        base_schedule_time_str = "21:00:00"
        base_schedule_offset_str = "+00:00"
        if ENABLE_SCHEDULING:
            match = re.search(r"T(\d{2}:\d{2}:\d{2})(.*)", SCHEDULE_BASE_DATETIME_ISO)
            if match:
                base_schedule_time_str = match.group(1)
                offset_part = match.group(2)
                if offset_part == 'Z' or re.match(r"^[+-]\d{2}:\d{2}$", offset_part):
                    base_schedule_offset_str = offset_part
                logging.info(f"Using schedule time '{base_schedule_time_str}' and offset '{base_schedule_offset_str}'.")
            else:
                logging.warning(f"Could not parse SCHEDULE_BASE_DATETIME_ISO. Using defaults.")

        for day_offset in range(iterations):
            publish_date = start_date_for_scheduling + timedelta(days=day_offset)
            schedule_slots_for_this_day: List[Optional[str]] = []
            day_description_for_log = f"Day {day_offset+1}/{iterations} ({publish_date.strftime('%Y-%m-%d')})"
            
            if ENABLE_SCHEDULING:
                times_to_schedule = TRIPLE_SCHEDULE_TIMES_HHMMSS if ENABLE_TRIPLE_SCHEDULING else [base_schedule_time_str]
                logging.info(f"[{day_description_for_log}] Preparing {len(times_to_schedule)} schedule slot(s).")
                for time_hhmmss in times_to_schedule:
                    try:
                        slot_iso = f"{publish_date.strftime('%Y-%m-%d')}T{time_hhmmss}{base_schedule_offset_str}"
                        schedule_slots_for_this_day.append(slot_iso)
                    except Exception as e:
                        logging.error(f"[{day_description_for_log}] Error constructing ISO for slot {time_hhmmss}: {e}. Slot skipped.")
            else:
                logging.info(f"--- Upload Cycle: Immediate Upload (Scheduling Disabled) ---")
                schedule_slots_for_this_day.append(None)

            if not schedule_slots_for_this_day and ENABLE_SCHEDULING:
                logging.warning(f"[{day_description_for_log}] No valid schedule slots prepared. Skipping this day.")
                continue

            for slot_index, current_schedule_iso_for_slot in enumerate(schedule_slots_for_this_day):
                slot_desc_log = f"Slot {slot_index+1}/{len(schedule_slots_for_this_day)}" if ENABLE_SCHEDULING else "Immediate"
                day_log_prefix = f"[{day_description_for_log} | {slot_desc_log} - Target: {current_schedule_iso_for_slot or 'Now'}] "
                logging.info(f"--- Processing {day_log_prefix}---")
                print(f"'''\n{ConsoleColors.OKCYAN}{ConsoleColors.BOLD}--- Processing {day_log_prefix}---{ConsoleColors.ENDC}'''")
                
                if INTERLEAVE_QUIZ_PSALM_SENDING:
                    logging.info(f"{day_log_prefix}Interleaved sending enabled. Processing sequence...")
                    for item_idx, (video_type_to_process, lang_to_process) in enumerate(INTERLEAVED_UPLOAD_SEQUENCE):
                        item_specific_log_prefix = f"{day_log_prefix}Interleave Item {item_idx+1}/{len(INTERLEAVED_UPLOAD_SEQUENCE)} ({video_type_to_process}/{lang_to_process}): "
                        
                        video_type_config = VIDEO_TYPES.get(video_type_to_process)
                        if not video_type_config or not video_type_config.get("enabled", True):
                            logging.warning(f"{item_specific_log_prefix}VT '{video_type_to_process}' not found or disabled. Skipping.")
                            continue

                        if lang_to_process not in video_type_config.get("languages", {}):
                            logging.warning(f"{item_specific_log_prefix}Lang '{lang_to_process}' not configured for VT '{video_type_to_process}'. Skipping.")
                            continue
                            
                        # This function now handles file movement for failed uploads based on config
                        upload_succeeded = process_single_upload_for_type_lang(
                            youtube_service, db_conn, video_type_to_process, video_type_config,
                            lang_to_process, current_schedule_iso_for_slot, item_specific_log_prefix, summary_data
                        )
                        if upload_succeeded:
                            logging.info(f"{item_specific_log_prefix}Successfully processed. Pausing briefly.")
                            # time.sleep(10) # Pause between different types/languages in interleaved
                            time.sleep(5) # Pause between different types/languages in interleaved
                        else:
                            logging.info(f"{item_specific_log_prefix}Processing failed or skipped for this item. Proceeding to next item.")
                else: 
                    logging.info(f"{day_log_prefix}Batch sending enabled (by video type, then all its languages).")
                    for video_type_key, video_type_config in VIDEO_TYPES.items():
                        if not video_type_config.get("enabled", True):
                            logging.info(f"{day_log_prefix}Skipping disabled video type: {video_type_key}")
                            continue
                        
                        # When not interleaved, process_single_upload_for_type_lang is called for each lang individually
                        languages_for_type = video_type_config.get("languages", {})
                        if not languages_for_type:
                            logging.warning(f"{day_log_prefix}No languages configured for video type '{video_type_key}'. Skipping.")
                            continue
                        
                        for lang_code, lang_config in languages_for_type.items():
                            item_specific_log_prefix = f"{day_log_prefix}[Batch {video_type_key}/{lang_code}]: "
                            upload_succeeded = process_single_upload_for_type_lang(
                                youtube_service, db_conn, video_type_key, video_type_config,
                                lang_code, current_schedule_iso_for_slot, item_specific_log_prefix, summary_data
                            )
                            if upload_succeeded:
                                # time.sleep(10) # Pause between uploads within the same batch/language
                                time.sleep(5) # Pause between uploads within the same batch/language
                            else:
                                logging.info(f"{item_specific_log_prefix}Processing failed or skipped for this item. Proceeding to next language/type.")
                
                logging.info(f"{day_log_prefix}--- Finished processing slot. ---")
            logging.info(f"--- Finished all processing for {day_description_for_log}. ---")
            print(f"'''{ConsoleColors.OKCYAN}{ConsoleColors.BOLD}--- Finished all processing for {day_description_for_log}. ---{ConsoleColors.ENDC}'''")

        # Determine final status message if no major error occurred
        if not summary_data["quota_exceeded_event"] and exit_code == 0:
            if summary_data["failed_uploads"] > 0 or \
               summary_data["playlists_managed"]["failed"] > 0 or \
               summary_data["playlists_managed"]["add_failed"] > 0 or \
               summary_data["thumbnails_set_failed"] > 0 or \
               summary_data["subtitles_uploaded_failed"] > 0 or \
               summary_data["files_moved_failed"] > 0 or \
               summary_data["files_moved_to_failed_folder_failed"] > 0 or \
               summary_data["db_updates_failed"] > 0:
                summary_data["final_status_message"] = "Script completed operations with some errors."
                exit_code = 2 # Completed with non-critical errors
            else:
                summary_data["final_status_message"] = "Script completed all planned operations successfully."
                exit_code = 0 # All good

    except QuotaExceededError as qe:
        # Determine which video type was being processed when quota was hit
        failed_context_type = "Unknown"
        try:
            # These variables should be in scope from the loop where the error occurred
            if 'video_type_to_process' in locals():
                failed_context_type = video_type_to_process
            elif 'video_type_key' in locals():
                failed_context_type = video_type_key
        except NameError:
            pass # Stick with "Unknown"
        err_msg = f"STOPPING SCRIPT DUE TO YOUTUBE QUOTA (during processing of type '{failed_context_type}'): {qe}"
        logging.critical(err_msg)
        print(f"{ConsoleColors.FAIL}{ConsoleColors.BOLD}CRITICAL: {err_msg}{ConsoleColors.ENDC}")
        summary_data["quota_exceeded_event"] = True
        summary_data["final_status_message"] = f"HALTED: YouTube API Quota Exceeded - {qe}"
        summary_data["errors_encountered"].append((f"Global (Processing Type: {failed_context_type})", "QuotaExceededError", str(qe)))
        exit_code = 1
    except InsufficientPermissionsError as pe:
        # Determine which video type was being processed when permissions error was hit
        failed_context_type = "Unknown"
        try:
            if 'video_type_to_process' in locals():
                failed_context_type = video_type_to_process
            elif 'video_type_key' in locals():
                failed_context_type = video_type_key
        except NameError:
            pass
        err_msg = f"STOPPING SCRIPT DUE TO INSUFFICIENT PERMISSIONS (during processing of type '{failed_context_type}'): {pe}"
        logging.critical(err_msg)
        print(f"{ConsoleColors.FAIL}{ConsoleColors.BOLD}CRITICAL: {err_msg}{ConsoleColors.ENDC}")
        print(f"{ConsoleColors.WARNING}O token de autenticação precisa ser atualizado com novos escopos.{ConsoleColors.ENDC}")
        print(f"{ConsoleColors.WARNING}Removendo token antigo. Na próxima execução, será solicitada nova autenticação.{ConsoleColors.ENDC}")
        token_path = Path(TOKEN_PICKLE_FILE)
        try:
            if token_path.exists():
                token_path.unlink()
                logging.info(f"Removed token file: {token_path}")
        except Exception as e:
            logging.error(f"Error removing token file: {e}")
        summary_data["final_status_message"] = f"HALTED: YouTube API Insufficient Permissions - {pe}"
        summary_data["errors_encountered"].append((f"Global (Processing Type: {failed_context_type})", "InsufficientPermissionsError", str(pe)))
        exit_code = 1
    except KeyboardInterrupt:
        logging.warning("Script execution interrupted by user (Ctrl+C).")
        print(f"\n{ConsoleColors.WARNING}{ConsoleColors.BOLD}Script execution interrupted by user (Ctrl+C).{ConsoleColors.ENDC}")
        summary_data["final_status_message"] = "INTERRUPTED: By user (Ctrl+C)."
        exit_code = 1
    except Exception as e:
        err_msg = f"An unexpected critical error occurred in main execution: {e}"
        logging.critical(err_msg, exc_info=True)
        print(f"{ConsoleColors.FAIL}{ConsoleColors.BOLD}CRITICAL: {err_msg}{ConsoleColors.ENDC}")
        summary_data["final_status_message"] = f"FAILED: Unexpected critical error - {e}"
        summary_data["errors_encountered"].append(("Global", "CriticalError", str(e)))
        exit_code = 1
    finally:
        summary_data["script_end_time"] = datetime.now()
        if db_conn:
            db_conn.close()
            logging.info("Database connection closed.")

        # --- Execute X (Twitter) Uploader Script if configured ---
        if EXECUTE_X_UPLOADER_SCRIPT:
            logging.info(f"--- Attempting to execute X (Twitter) uploader script: {X_UPLOADER_SCRIPT_NAME} ---")
            print(f"'''{ConsoleColors.OKBLUE}--- Attempting to execute X (Twitter) uploader script: {X_UPLOADER_SCRIPT_NAME} ---{ConsoleColors.ENDC}'''")
            try:
                current_script_dir = Path(__file__).resolve().parent
                path_to_x_script = current_script_dir / X_UPLOADER_SUBDIR / X_UPLOADER_SCRIPT_NAME
                if path_to_x_script.is_file():
                    logging.info(f"Executing: {sys.executable} {str(path_to_x_script)}")
                    # Passa o número de uploads e um arquivo de controle de espera para o script do X.
                    num_uploads_arg = str(summary_data.get("successful_uploads", 0))
                    wait_file_path = str(current_script_dir / X_UPLOADER_SUBDIR / "twitter_wait.flag")

                    # A saída do script do X será exibida diretamente no console para feedback em tempo real.
                    # O parâmetro `capture_output` foi removido para permitir isso.
                    result = subprocess.run([sys.executable, str(path_to_x_script), num_uploads_arg, "--wait-file", wait_file_path], check=False, text=True)
                    
                    if result.returncode == 0:
                        summary_data["x_uploader_status"] = f"Successfully executed (exit code {result.returncode})."
                    else:
                        x_err_msg = f"Finished with non-zero exit code {result.returncode}. Check X uploader logs."
                        summary_data["x_uploader_status"] = x_err_msg
                        summary_data["errors_encountered"].append(("X Uploader", "ExecutionError", f"Script {X_UPLOADER_SCRIPT_NAME} exit code {result.returncode}"))
                        if exit_code == 0 : exit_code = 2 # If main script was fine, but X failed, mark as partial success
                else:
                    x_err_msg = f"X Uploader script not found at: {str(path_to_x_script)}"
                    logging.error(x_err_msg)
                    summary_data["x_uploader_status"] = x_err_msg
                    summary_data["errors_encountered"].append(("X Uploader", "File Not Found", x_err_msg))
                    if exit_code == 0 : exit_code = 2
            except Exception as e_x:
                x_err_msg = f"Failed to execute X (Twitter) uploader script: {e_x}"
                logging.error(x_err_msg, exc_info=True)
                print(f"{ConsoleColors.FAIL}{x_err_msg}{ConsoleColors.ENDC}")
                summary_data["x_uploader_status"] = f"Failed to execute: {e_x}"
                summary_data["errors_encountered"].append(("X Uploader", "ExecutionError", f"Failed to run: {e_x}"))
                if exit_code == 0 : exit_code = 2
        else:
            summary_data["x_uploader_status"] = "Execution disabled by configuration."

        generate_and_log_summary(summary_data)
        
        logging.info(f"--- YouTube Upload Script (V24) Finished with exit code {exit_code} ---")
        print(f"'''{ConsoleColors.HEADER}{ConsoleColors.BOLD}--- YouTube Upload Script (V23) Finished with exit code {exit_code} ---{ConsoleColors.ENDC}'''")
        sys.exit(exit_code)

# --- NEW SECTION: LOGIC FOR LONG VIDEOS ---

def get_sent_long_psalms(conn: sqlite3.Connection, lang_code: str, table_name: str) -> Set[int]:
    """
    Busca no banco de dados os números dos salmos longos que já foram enviados para um idioma específico.
    """
    sent_psalms = set()
    logging.info(f"Checking DB table '{table_name}' for already sent long psalms for language '{lang_code}'.")
    try:
        cursor = conn.cursor()
        query = f"SELECT psalm_number FROM {table_name} WHERE language_code = ? AND (dt_envio_youtube IS NOT NULL AND dt_envio_youtube != '');"
        cursor.execute(query, (lang_code,))
        rows = cursor.fetchall()
        sent_psalms = {row['psalm_number'] for row in rows}
        logging.info(f"Found {len(sent_psalms)} previously sent long psalms for '{lang_code}': {sent_psalms}")
    except sqlite3.Error as e:
        logging.error(f"Error fetching sent long psalms from DB for lang '{lang_code}': {e}", exc_info=True)
    return sent_psalms

def find_eligible_long_psalm_folders(source_dir: Path, sended_folder_name: str, sent_psalms: Set[int]) -> List[Path]:
    """
    Escaneia o diretório de origem em busca de pastas de salmos longos (`VideoLongo_*`)
    que ainda não foram enviadas.
    """
    eligible_folders = []
    if not source_dir.is_dir():
        logging.error(f"Long video source directory not found: {source_dir}")
        return []

    logging.info(f"Scanning for eligible long video folders in '{source_dir}', excluding already sent psalms.")
    for item in source_dir.iterdir():
        if item.is_dir() and item.name.lower() not in [sended_folder_name.lower(), FAILED_FOLDER_NAME.lower()]:
            match = re.match(r"VideoLongo_(\d+)", item.name, re.IGNORECASE)
            if match:
                psalm_num = int(match.group(1))
                if psalm_num in sent_psalms:
                    logging.debug(f"Skipping folder '{item.name}': Psalm {psalm_num} already sent for this language.")
                    continue
                
                if any(item.glob(f'*{ext}') for ext in ALLOWED_VIDEO_EXTENSIONS):
                    logging.debug(f"Found eligible, unsent long video folder: {item.name}")
                    eligible_folders.append(item)
                else:
                    logging.debug(f"Skipping folder '{item.name}' (Psalm {psalm_num}): No video files found.")
            else:
                 logging.debug(f"Skipping folder '{item.name}': Does not match 'VideoLongo_*' format.")

    if not eligible_folders:
        logging.warning(f"No new, eligible long psalm folders found in {source_dir}")
    
    # Ordena as pastas pelo número do salmo para envio em ordem
    eligible_folders.sort(key=lambda p: int(re.match(r"VideoLongo_(\d+)", p.name, re.IGNORECASE).group(1)))
    return eligible_folders

def format_long_psalm_metadata(video_path: Path, folder_name: str, lang_config: Dict[str, Any], subtitle_content: Optional[str] = None) -> Tuple[str, str, List[str]]:
    """
    Formata metadados especificamente para vídeos longos de salmos.
    """
    logging.info(f"Formatting metadata for long video '{video_path.name}' from folder '{folder_name}'.")
    psalm_num_str = "N/A"
    match = re.search(r"(\d+)", folder_name)
    if match:
        psalm_num_str = match.group(1)

    subtitle_text_for_desc = SUBTITLE_DESCRIPTION_PLACEHOLDER
    if APPEND_SUBTITLES_TO_DESCRIPTION and subtitle_content:
        parsed_text = parse_srt_to_text(subtitle_content)
        if parsed_text:
            subtitle_text_for_desc = parsed_text    
    else:
        logging.debug("No subtitle content provided or appending is disabled. Using placeholder for description.")

    replacements = {"psalm_num": psalm_num_str, "subtitle_text": subtitle_text_for_desc}
    
    title_template = lang_config.get("title_template", "Psalm {psalm_num}")
    description_template = lang_config.get("description_template", "{subtitle_text}")
    base_tags = lang_config.get("tags", [])

    title = title_template.format(**replacements)    
    description_raw = description_template.format(**replacements)

    # Limpa a descrição de caracteres inválidos como '<' e '>' que causam erro na API.
    description = re.sub(r'[<>]', '', description_raw)

    # Garante que a descrição não exceda o limite de 5000 bytes do YouTube.
    max_desc_bytes = 5000
    description_bytes = description.encode('utf-8')
    if len(description_bytes) > max_desc_bytes:
        logging.warning(f"Formatted long video description exceeds {max_desc_bytes} bytes ({len(description_bytes)}), truncating.")
        # Tenta não cortar uma palavra ao meio
        if ' ' in description:
            description = description.rsplit(' ', 1)[0]
        description += "\n\n[... Description truncated due to length limit ...]"
        logging.warning(f"Truncated description (start): {description[:150]}...")

    # Formata as tags, substituindo o placeholder
    tags_list = [tag.format(**replacements) for tag in base_tags]

    logging.debug(f"Formatted Long Video Title: {title}")
    return title, description, tags_list

def mark_long_psalm_as_sent(conn: sqlite3.Connection, psalm_number: int, lang_code: str, video_id: str,
                              db_table: str, summary_data: Dict[str, Any]) -> bool:
    """
    Marca um salmo longo como enviado na tabela dedicada.
    """
    send_date = date.today().strftime('%d/%m/%Y')
    send_time = datetime.now().strftime('%H:%M:%S')
    logging.info(f"Marking long Psalm {psalm_number} ({lang_code}) as sent in table '{db_table}'.")
    context = f"DB Update (Long Psalm {psalm_number}, {lang_code})"
    try:
        cursor = conn.cursor()
        # Usa INSERT OR IGNORE para o caso de a entrada já existir, e depois UPDATE.
        # Isso lida com o caso de uma falha anterior após a inserção.
        query_insert = f"INSERT OR IGNORE INTO {db_table} (psalm_number, language_code) VALUES (?, ?);"
        cursor.execute(query_insert, (psalm_number, lang_code))

        query_update = f'''
            UPDATE {db_table} 
            SET dt_envio_youtube = ?, hr_envio_youtube = ?, video_id_youtube = ? 
            WHERE psalm_number = ? AND language_code = ?;
            '''
        cursor.execute(query_update, (send_date, send_time, video_id, psalm_number, lang_code))
        conn.commit()
        
        if cursor.rowcount > 0:
            logging.info(f"Successfully marked long Psalm {psalm_number} ({lang_code}) as sent.")
            summary_data["db_updates_success"] += 1
            return True
        else:
            # Isso pode acontecer se o registro já estiver lá com os mesmos dados, o que não é um erro
            logging.warning(f"No rows were updated for long Psalm {psalm_number} ({lang_code}). It might have been already marked.")
            # Não contamos como falha, mas também não como sucesso novo.
            return True

    except sqlite3.Error as e:
        err_msg = f"SQLite error marking long Psalm {psalm_number} ({lang_code}) as sent: {e}"
        logging.error(err_msg, exc_info=True)
        summary_data["errors_encountered"].append((context, "SQLite Error", err_msg))
        summary_data["db_updates_failed"] += 1
        conn.rollback()
        return False
    return False

def process_long_psalm_uploads(youtube_service: build, db_conn: sqlite3.Connection, summary_data: Dict[str, Any]):
    """
    Lógica de orquestração para encontrar e enviar vídeos longos de salmos
    de forma intercalada (round-robin) entre os idiomas.
    """
    logging.info("--- Starting Interleaved Long Psalm Upload Process ---")
    video_type_key = "Long_Psalms"
    config = VIDEO_TYPES.get(video_type_key)

    if not config or not config.get("enabled"):
        logging.warning("Long Psalm upload is not configured or is disabled. Aborting.")
        return

    db_table = config["db_table"]
    
    # 1. Preparar Playlists para todos os idiomas primeiro
    logging.info("--- Preparing Playlists for Long Psalms ---")
    for lang_code, lang_config in config.get("languages", {}).items():
        playlist_name = lang_config.get("playlist_name")
        if playlist_name:
            playlist_id = get_or_create_playlist(youtube_service, playlist_name, summary_data)
            if playlist_id: VIDEO_TYPES[video_type_key]["languages"].get(lang_code, {})["playlist_id"] = playlist_id
            else:
                logging.error(f"Could not get/create playlist for {lang_code}. Videos for this language won't be added to a playlist.")

    # 2. Mapear TODOS os vídeos elegíveis para CADA idioma antes de começar a enviar
    eligible_by_lang: Dict[str, List[Path]] = {}
    language_order = [lang_code for lang_code in config.get("languages", {}).keys()] # Define a ordem: PT-BR, EN-US, ES-ES...
    
    logging.info("--- Mapping all eligible long videos for all languages ---")
    for lang_code in language_order:
        lang_config = config["languages"].get(lang_code)
        if not lang_config: continue # Should not happen if language_order is correct
        source_dir = lang_config.get("source_path")
        sended_dir = lang_config.get("sended_path")

        if not source_dir or not sended_dir:
            logging.error(f"Source/Sended path not configured for {lang_code}. Skipping this language.")
            eligible_by_lang[lang_code] = []
            continue
        
        sent_psalms = get_sent_long_psalms(db_conn, lang_code, db_table)
        eligible_folders = find_eligible_long_psalm_folders(source_dir, sended_dir.name, sent_psalms)
        eligible_by_lang[lang_code] = eligible_folders
        logging.info(f"Found {len(eligible_folders)} new long psalms to upload for {lang_code}.")

    # 3. Iniciar o ciclo de envio intercalado (round-robin)
    logging.info("--- Starting interleaved upload cycle ---")
    
    # Verificar se há vídeos para processar antes de entrar no loop
    total_eligible = sum(len(videos) for videos in eligible_by_lang.values())
    if total_eligible == 0:
        logging.info("No eligible videos found. Skipping upload cycle.")
        return
    
    cycle_count = 0
    max_cycles = 1000  # Proteção contra loops infinitos
    consecutive_empty_cycles = 0
    max_consecutive_empty = 3  # Sair após 3 ciclos vazios consecutivos
    
    while cycle_count < max_cycles:
        cycle_count += 1
        videos_uploaded_in_this_cycle = 0
        
        # Verificar se ainda há vídeos disponíveis
        total_remaining = sum(len(videos) for videos in eligible_by_lang.values())
        if total_remaining == 0:
            logging.info("No more videos available in any language. Ending cycle.")
            break
        
        logging.info(f"--- Cycle {cycle_count}: {total_remaining} videos remaining across all languages ---")
        
        for lang_code in language_order:
            if eligible_by_lang[lang_code]:
                # Pega o próximo vídeo da fila para este idioma
                folder_path = eligible_by_lang[lang_code].pop(0)
                lang_config = config["languages"].get(lang_code)
                if not lang_config: continue # Should not happen
                sended_dir = lang_config["sended_path"]
                
                logging.info(f"--- Processing next in queue for {lang_code}: folder '{folder_path.name}' ---")
                summary_data["total_videos_processed_attempts"] += 1
                origin_folder = folder_path.name
                
                video_files = [f for ext in ALLOWED_VIDEO_EXTENSIONS for f in folder_path.glob(f'*{ext}')]
                if not video_files:
                    logging.warning(f"No video file found in eligible folder '{origin_folder}'. Skipping.")
                    continue
                video_to_upload = video_files[0]
                
                psalm_num_match = re.search(r"(\d+)", origin_folder)
                if not psalm_num_match:
                    logging.error(f"Could not extract psalm number from folder '{origin_folder}'. Skipping.")
                    continue
                psalm_number = int(psalm_num_match.group(1))

                logging.info(f"Uploading '{video_to_upload.name}' from folder '{origin_folder}'")

                subtitle_to_upload, subtitle_content = None, None
                if ENABLE_SUBTITLE_UPLOAD or APPEND_SUBTITLES_TO_DESCRIPTION:
                    subtitle_to_upload = find_subtitle_for_video(video_to_upload)
                    if subtitle_to_upload:
                        subtitle_content = read_srt_content(subtitle_to_upload)

                title, description, tags = format_long_psalm_metadata(video_to_upload, origin_folder, lang_config, subtitle_content)
                
                uploaded_video_id, avg_speed = upload_video(youtube_service, video_to_upload, title, description, tags, 
                                                 lang_config.get("category_id", "22"), VIDEO_PRIVACY_STATUS, 
                                                 lang_config, summary_data, schedule_iso=None)
                
                if uploaded_video_id:
                    if ENABLE_AUTO_CHUNK_SIZE and avg_speed > 0:
                        new_chunk_size = adjust_chunk_size(avg_speed)
                        upload_performance_state["current_chunk_size_mb"] = new_chunk_size

                    videos_uploaded_in_this_cycle += 1
                    summary_data["successful_uploads"] += 1
                    summary_data["successful_uploads_details"].append({
                        "title": title, "video_id": uploaded_video_id, "language": lang_code,
                        "type": video_type_key, "folder": origin_folder, "schedule_time": "Immediate"
                    })
                    time.sleep(2)

                    thumbnail_to_upload = find_thumbnail_for_video(video_to_upload)
                    if ENABLE_CUSTOM_THUMBNAIL and thumbnail_to_upload:
                        set_thumbnail(youtube_service, uploaded_video_id, thumbnail_to_upload, summary_data)
                    
                    if ENABLE_SUBTITLE_UPLOAD and subtitle_to_upload:
                        upload_subtitle(youtube_service, uploaded_video_id, subtitle_to_upload, lang_config.get('lang_code_iso', 'en'), lang_config.get('subtitle_track_name', 'Subtitles'), summary_data)
                    
                    playlist_id = lang_config.get("playlist_id")
                    if playlist_id:
                        add_video_to_playlist(youtube_service, uploaded_video_id, playlist_id, summary_data)

                    move_video_and_associated_files(video_to_upload, thumbnail_to_upload, subtitle_to_upload, sended_dir, origin_folder, summary_data)
                    mark_long_psalm_as_sent(db_conn, psalm_number, lang_code, uploaded_video_id, db_table, summary_data)
                    
                    logging.info(f"--- Successfully uploaded Long Psalm {psalm_number} for {lang_code}. Pausing before next language. ---")
                    time.sleep(10) # Pausa entre envios de idiomas diferentes
            else:
                logging.debug(f"No more videos in queue for {lang_code}.")

        # Se nenhum vídeo foi enviado em um ciclo completo, incrementar contador
        if videos_uploaded_in_this_cycle == 0:
            consecutive_empty_cycles += 1
            logging.info(f"Empty cycle {consecutive_empty_cycles}/{max_consecutive_empty}. No videos uploaded in this cycle.")
            if consecutive_empty_cycles >= max_consecutive_empty:
                logging.info("Multiple consecutive empty cycles detected. All eligible long videos have been uploaded. Ending cycle.")
                break
        else:
            consecutive_empty_cycles = 0  # Reset contador se houver progresso
    
    if cycle_count >= max_cycles:
        logging.warning(f"Maximum cycle limit ({max_cycles}) reached. Stopping to prevent infinite loop.")

def process_shorts_salmos_only_uploads(youtube_service: build, db_conn: sqlite3.Connection, summary_data: Dict[str, Any]) -> None:
    """
    Lógica de orquestração para encontrar e enviar apenas vídeos de "Shorts_Salmos".
    - Se ENVIAR_SOMENTE_SHORTS_SALMOS == "ALL", envia de forma intercalada entre os idiomas.
    - Se ENVIAR_SOMENTE_SHORTS_SALMOS == "PT-BR" (ou outro idioma), envia todos daquele idioma.
    """
    mode = ENVIAR_SOMENTE_SHORTS_SALMOS
    logging.info(f"--- Executing 'Shorts Salmos Only' Upload Process (Mode: {mode}) ---")
    print(f"'''{ConsoleColors.OKCYAN}--- Iniciando processo de envio exclusivo de Shorts de Salmos (Modo: {mode}) ---{ConsoleColors.ENDC}'''")
 
    video_type_key = "Shorts_Salmos"
    config = VIDEO_TYPES.get(video_type_key)
 
    if not config or not config.get("enabled"):
        logging.warning(f"O tipo de vídeo '{video_type_key}' não está configurado ou está desabilitado. Abortando.")
        print(f"{ConsoleColors.FAIL}Configuração para '{video_type_key}' não encontrada ou desabilitada.{ConsoleColors.ENDC}")
        return
 
    # Preparar Playlists para os idiomas relevantes
    logging.info("--- Preparing Playlists for Shorts Salmos ---")
    for lang_code, lang_config in config.get("languages", {}).items():
        playlist_name = lang_config.get("playlist_name")
        if playlist_name:
            playlist_id = get_or_create_playlist(youtube_service, playlist_name, summary_data)
            if playlist_id: VIDEO_TYPES[video_type_key]["languages"].get(lang_code, {})["playlist_id"] = playlist_id
            else:
                logging.error(f"Could not get/create playlist for {lang_code}. Videos for this language won't be added to a playlist.")
 
    # 1. Determinar quais idiomas processar
    languages_to_process = []
    if mode == "ALL":
        languages_to_process = list(config.get("languages", {}).keys())
        logging.info(f"Modo 'ALL' selecionado. Idiomas a processar em rodízio: {languages_to_process}")
    elif mode in config.get("languages", {}).keys():
        languages_to_process = [mode]
        logging.info(f"Modo de idioma único selecionado: {mode}")
    else:
        logging.error(f"Modo '{mode}' inválido para ENVIAR_SOMENTE_SHORTS_SALMOS. Opções válidas: 'ALL' ou um código de idioma configurado (ex: 'PT-BR').")
        print(f"{ConsoleColors.FAIL}Modo '{mode}' inválido. Verifique a variável ENVIAR_SOMENTE_SHORTS_SALMOS.{ConsoleColors.ENDC}")
        return
 
    # 3. Iniciar o ciclo de envio
    logging.info("--- Iniciando ciclo de envio de Shorts de Salmos ---")
    print(f"'''{ConsoleColors.OKBLUE}--- Iniciando ciclo de envio... ---{ConsoleColors.ENDC}'''")
 
    if mode != "ALL":
        # Processar todos os vídeos de um único idioma
        lang_code = languages_to_process[0]
        lang_config = config["languages"].get(lang_code)
        if not lang_config: return # Should not happen
        source_dir = lang_config.get("source_path")
        sended_dir_name = lang_config.get("sended_path").name
 
        initial_count = len(find_eligible_folders(source_dir, sended_dir_name))
        logging.info(f"Encontrados {initial_count} vídeos para o idioma {lang_code}. Iniciando uploads em sequência.")
        print(f"Encontrados {initial_count} vídeos para o idioma {lang_code}. Iniciando uploads em sequência.")
 
        uploaded_count = 0
        max_attempts = initial_count + 10  # Proteção: permitir alguns tentativas extras para erros
        consecutive_failures = 0
        max_consecutive_failures = 3  # Sair após 3 falhas consecutivas
        
        while uploaded_count < max_attempts:
            item_log_prefix = f"[Shorts Salmos Only - {lang_code} | Vídeo {uploaded_count + 1}/{initial_count}] "

            # A função process_single_upload_for_type_lang já busca e seleciona um vídeo aleatório.
            # Se ela retornar False, significa que não encontrou mais vídeos ou falhou.
            upload_succeeded = process_single_upload_for_type_lang(
                youtube_service, db_conn, video_type_key, config,
                lang_code, None, item_log_prefix, summary_data
            )

            if upload_succeeded:
                uploaded_count += 1
                consecutive_failures = 0  # Reset contador de falhas
                logging.info(f"Upload {uploaded_count} de {initial_count} concluído para {lang_code}. Pausando...")
                time.sleep(10) # Pausa entre os uploads
            else:
                consecutive_failures += 1
                # Se a função falhou, pode ser porque não há mais vídeos ou ocorreu um erro.
                # A própria função já logou o motivo.
                if consecutive_failures >= max_consecutive_failures:
                    logging.info(f"Encerrando o loop para {lang_code}. {consecutive_failures} falhas consecutivas detectadas.")
                    break
                else:
                    logging.warning(f"Upload falhou para {lang_code}. Tentativas consecutivas: {consecutive_failures}/{max_consecutive_failures}")
                    time.sleep(5)  # Pequena pausa antes de tentar novamente
        
        if uploaded_count >= max_attempts:
            logging.warning(f"Limite máximo de tentativas ({max_attempts}) atingido para {lang_code}. Encerrando loop.")

    else: # Modo "ALL"
        logging.info("Iniciando ciclo de envio intercalado para 'ALL'.")
        # Mapeia os vídeos elegíveis uma vez no início para saber se deve continuar
        eligible_by_lang: Dict[str, List[Path]] = {
            lang: find_eligible_folders(config["languages"].get(lang).get("source_path"), config["languages"].get(lang).get("sended_path").name)
            for lang in languages_to_process
        }
        # Adiciona um log inicial para informar sobre idiomas sem vídeos
        for lang, videos in eligible_by_lang.items():
            if not videos:
                logging.warning(f"Nenhum vídeo elegível encontrado para o idioma '{lang}' no início do processo. Este idioma será pulado.")
                print(f"{ConsoleColors.WARNING}AVISO: Nenhum vídeo elegível encontrado para '{lang}'. Este idioma será pulado.{ConsoleColors.ENDC}")
        
        # Verificar se há vídeos para processar antes de entrar no loop
        total_eligible = sum(len(videos) for videos in eligible_by_lang.values())
        if total_eligible == 0:
            logging.info("Nenhum vídeo elegível encontrado para processar. Encerrando.")
            return
        
        cycle_count = 0
        max_cycles = 10000  # Proteção contra loops infinitos
        consecutive_empty_cycles = 0
        max_consecutive_empty = 5  # Sair após 5 ciclos vazios consecutivos
        
        while any(eligible_by_lang.values()) and cycle_count < max_cycles:
            cycle_count += 1
            uploads_in_cycle = 0
            
            # Verificar quantos vídeos restam
            total_remaining = sum(len(videos) for videos in eligible_by_lang.values())
            logging.info(f"--- Ciclo {cycle_count}: {total_remaining} vídeos restantes ---")
            
            for lang_code in languages_to_process:
                # Verifica se ainda há vídeos para este idioma
                if eligible_by_lang[lang_code]:
                    item_log_prefix = f"[Shorts Salmos Only - ALL | Interleave {lang_code}] "
                    print(f"\n{ConsoleColors.OKCYAN}{item_log_prefix}Selecionando próximo vídeo para {lang_code}...{ConsoleColors.ENDC}")
 
                    upload_succeeded = process_single_upload_for_type_lang(
                        youtube_service, db_conn, video_type_key, config,
                        lang_code, None, item_log_prefix, summary_data
                    )
 
                    if upload_succeeded:
                        uploads_in_cycle += 1
                        consecutive_empty_cycles = 0  # Reset contador se houver progresso
                        # Atualiza a lista de elegíveis para este idioma após o envio bem-sucedido
                        eligible_by_lang[lang_code] = find_eligible_folders(config["languages"].get(lang_code).get("source_path"), config["languages"].get(lang_code).get("sended_path").name)
                        time.sleep(10) # Pausa entre os idiomas
                    else:
                        # Se o upload falhou, remove todos os vídeos deste idioma da lista para evitar loops infinitos em caso de erro persistente.
                        logging.warning(f"Upload para {lang_code} falhou. Removendo-o do ciclo atual para evitar repetições.")
                        eligible_by_lang[lang_code] = []
            
            # Verificar se houve progresso neste ciclo
            if uploads_in_cycle == 0:
                consecutive_empty_cycles += 1
                logging.warning(f"Ciclo {cycle_count} vazio. Ciclos vazios consecutivos: {consecutive_empty_cycles}/{max_consecutive_empty}")
                if consecutive_empty_cycles >= max_consecutive_empty:
                    logging.info("Múltiplos ciclos vazios consecutivos detectados. Encerrando loop.")
                    break
            else:
                consecutive_empty_cycles = 0  # Reset contador se houver progresso
        
        if cycle_count >= max_cycles:
            logging.warning(f"Limite máximo de ciclos ({max_cycles}) atingido. Encerrando para evitar loop infinito.")
 
    logging.info("--- Processo de envio exclusivo de Shorts de Salmos concluído. ---")
    print(f"'''{ConsoleColors.OKGREEN}--- Processo de envio exclusivo de Shorts de Salmos concluído. ---{ConsoleColors.ENDC}'''")

if __name__ == "__main__":
    print("DEBUG: Entering __main__ block.")
    main()
