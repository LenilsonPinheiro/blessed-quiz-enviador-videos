# -*- coding: utf-8 -*-
"""
Utilitários da API do YouTube para o Script de Reversão

Contém funções para autenticação e busca de dados no YouTube,
com um sistema de cache para eficiência e economia de cota.
"""

import logging
import json
import time
from pathlib import Path
from typing import Optional, Set

# Importações da API do Google
import google.oauth2.credentials
import google_auth_oauthlib.flow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from google.auth.transport.requests import Request

# --- CONSTANTES --- #
CLIENT_SECRETS_FILE = 'client_secret_Enviador_BlessedQUIZ.json'
TOKEN_PICKLE_FILE = 'token.json'
SCOPES = ['https://www.googleapis.com/auth/youtube.readonly']
CACHE_FILE = Path("youtube_videos_cache.json")
CACHE_DURATION_SECONDS = 3600  # 1 hora

def get_authenticated_service() -> Optional[build]:
    """Autentica o usuário e retorna um objeto de serviço do YouTube."""
    credentials = None
    token_path = Path(TOKEN_PICKLE_FILE)
    secrets_path = Path(CLIENT_SECRETS_FILE)

    logging.info("Tentando autenticar com a API do YouTube...")
    if not secrets_path.is_file():
        logging.critical(f"Arquivo de segredos do cliente OAuth não encontrado: {CLIENT_SECRETS_FILE}")
        return None

    if token_path.exists():
        logging.info(f"Carregando credenciais do arquivo: {token_path}")
        credentials = google.oauth2.credentials.Credentials.from_authorized_user_file(str(token_path), SCOPES)

    if not credentials or not credentials.valid:
        if credentials and credentials.expired and credentials.refresh_token:
            logging.info("Credenciais expiradas, tentando atualizar...")
            try:
                credentials.refresh(Request())
                logging.info("Credenciais atualizadas com sucesso.")
            except Exception as e:
                logging.warning(f"Não foi possível atualizar o token: {e}. Requer nova autenticação.")
                try:
                    token_path.unlink(missing_ok=True)
                except OSError as unlink_err:
                    logging.error(f"Erro ao remover o arquivo de token inválido: {unlink_err}")
                credentials = None
        
        if not credentials:
            logging.info("Iniciando fluxo de autenticação do zero.")
            flow = google_auth_oauthlib.flow.InstalledAppFlow.from_client_secrets_file(str(secrets_path), SCOPES)
            print("\n" + "*"*60)
            print("*** AÇÃO NECESSÁRIA PARA AUTENTICAÇÃO ***")
            print("Uma janela do navegador será aberta para você autorizar o script.")
            print("Por favor, faça login e autorize com a conta CORRETA do YouTube.")
            print("*"*60 + "\n")
            credentials = flow.run_local_server(port=0)
        
        logging.info(f"Salvando novas credenciais em: {token_path}")
        with token_path.open('w') as token_file:
            token_file.write(credentials.to_json())

    logging.info("Serviço do YouTube autenticado e construído com sucesso.")
    return build('youtube', 'v3', credentials=credentials)

def get_all_channel_video_titles(youtube: build, force_refresh: bool = False) -> Set[str]:
    """
    Busca todos os títulos de vídeos do canal, utilizando um cache local para eficiência.
    
    Args:
        youtube: O objeto de serviço da API do YouTube autenticado.
        force_refresh: Se True, ignora o cache e busca os dados diretamente da API.

    Returns:
        Um conjunto (set) com todos os títulos de vídeos do canal.
    """
    # Verifica o cache primeiro
    if not force_refresh and CACHE_FILE.exists():
        logging.info(f"Analisando o arquivo de cache: {CACHE_FILE}")
        cache_mod_time = CACHE_FILE.stat().st_mtime
        if (time.time() - cache_mod_time) < CACHE_DURATION_SECONDS:
            logging.info("Cache é recente. Carregando títulos do cache.")
            with CACHE_FILE.open('r', encoding='utf-8') as f:
                try:
                    data = json.load(f)
                    logging.info(f"Sucesso! {len(data['titles'])} títulos carregados do cache.")
                    return set(data['titles'])
                except (json.JSONDecodeError, KeyError) as e:
                    logging.warning(f"Arquivo de cache corrompido ({e}). Buscando da API.")
        else:
            logging.info("Cache expirado. Buscando da API.")

    logging.info("Buscando todos os vídeos do canal via API. Isso pode levar alguns minutos...")
    all_titles = set()
    try:
        request = youtube.channels().list(part="contentDetails", mine=True)
        response = request.execute()
        uploads_playlist_id = response["items"][0]["contentDetails"]["relatedPlaylists"]["uploads"]

        next_page_token = None
        page_num = 0
        while True:
            page_num += 1
            logging.info(f"Buscando página {page_num} de vídeos...")
            request = youtube.playlistItems().list(
                part="snippet",
                playlistId=uploads_playlist_id,
                maxResults=50,
                pageToken=next_page_token
            )
            response = request.execute()

            for item in response.get("items", []):
                title = item["snippet"]["title"]
                all_titles.add(title)
            
            next_page_token = response.get("nextPageToken")
            logging.info(f"  ... {len(all_titles)} títulos únicos encontrados até agora.")
            if not next_page_token:
                break
            time.sleep(0.2) # Cortesia com a API

    except HttpError as e:
        logging.error(f"Erro HTTP ao buscar vídeos do canal: {e}")
        return set() # Retorna um conjunto vazio em caso de erro
    except Exception as e:
        logging.error(f"Erro inesperado ao buscar vídeos do canal: {e}", exc_info=True)
        return set()

    # Salva os resultados no cache
    logging.info(f"Busca da API concluída. Total de {len(all_titles)} títulos encontrados.")
    try:
        with CACHE_FILE.open('w', encoding='utf-8') as f:
            cache_data = {
                'timestamp': time.time(),
                'titles': list(all_titles)
            }
            json.dump(cache_data, f, indent=4)
        logging.info(f"Resultados salvos no arquivo de cache: {CACHE_FILE}")
    except IOError as e:
        logging.error(f"Não foi possível escrever no arquivo de cache: {e}")

    return all_titles
