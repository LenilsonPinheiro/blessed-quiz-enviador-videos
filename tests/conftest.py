#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
⚠️ AVISO OBRIGATÓRIO: Antes de modificar este arquivo, leia AVISOS_OBRIGATORIOS_IA.md

Configuração compartilhada para testes pytest

Este arquivo contém fixtures e configurações compartilhadas entre todos os testes.
"""

import pytest
import sys
import os
import tempfile
import shutil
import sqlite3
from pathlib import Path

# Adicionar caminho do projeto ao path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))


@pytest.fixture(scope="session")
def test_data_dir():
    """Diretório temporário para dados de teste (session scope)"""
    test_dir = tempfile.mkdtemp(prefix="blessed_quiz_test_")
    yield Path(test_dir)
    shutil.rmtree(test_dir, ignore_errors=True)


@pytest.fixture
def temp_db():
    """Banco de dados temporário para testes"""
    db_path = tempfile.mktemp(suffix='.db')
    conn = sqlite3.connect(db_path)
    
    # Criar estrutura básica
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS Psalms (
            psalm_id INTEGER PRIMARY KEY,
            psalm_number TEXT,
            verse_number TEXT,
            text TEXT,
            language_id INTEGER,
            counter_selected_salm INTEGER DEFAULT 0,
            dt_criacao_video TEXT,
            dt_envio_youtube TEXT,
            hr_envio_youtube TEXT,
            video_id_youtube TEXT
        )
    """)
    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS Quizzes (
            quiz_id INTEGER PRIMARY KEY,
            psalm_number TEXT,
            verse_number TEXT,
            text TEXT,
            language_id INTEGER,
            counter_selected_salm INTEGER DEFAULT 0,
            dt_criacao_video TEXT,
            dt_envio_youtube TEXT,
            hr_envio_youtube TEXT,
            video_id_youtube TEXT
        )
    """)
    
    conn.commit()
    yield db_path, conn
    conn.close()
    if os.path.exists(db_path):
        os.remove(db_path)


@pytest.fixture
def sample_youtube_videos():
    """Vídeos de exemplo do YouTube para testes"""
    return {
        'video_id_1': {
            'title': '#Blessed #ShortsPSalms #Psalm 23 #Verse 2 #Shorts Portrait_Salmo_23_2_EN-US_20251011015141',
            'view_count': 1000,
            'like_count': 100,
            'comment_count': 50,
            'published_at': '2025-01-01T00:00:00Z',
            'video_id': 'video_id_1'
        },
        'video_id_2': {
            'title': 'Psalm 47 - Complete Psalm with Narration | Word of God',
            'view_count': 500,
            'like_count': 50,
            'comment_count': 25,
            'published_at': '2025-01-02T00:00:00Z',
            'video_id': 'video_id_2'
        }
    }


@pytest.fixture
def sample_local_videos():
    """Vídeos locais de exemplo para testes"""
    return {
        '#Blessed #ShortsPSalms #Psalm 23 #Verse 2 #Shorts Portrait_Salmo_23_2_EN-US_20251011015141': {
            'path': '/test/path/23_2',
            'type': 'Shorts_Salmos',
            'psalm': 23,
            'verse': 2,
            'language': 'EN-US'
        }
    }


@pytest.fixture
def mock_youtube_service():
    """Mock do serviço do YouTube"""
    mock_service = MagicMock()
    mock_service.channels().list().execute.return_value = {
        'items': [{
            'contentDetails': {
                'relatedPlaylists': {
                    'uploads': 'test_playlist_id'
                }
            }
        }]
    }
    return mock_service

