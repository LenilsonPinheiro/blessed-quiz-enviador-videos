# -*- coding: utf-8 -*-
"""
Script para verificar o status da quota do YouTube API.
"""
import os
import sys
from pathlib import Path
from datetime import datetime, timezone, timedelta
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
import json

# Configurações
CLIENT_SECRETS_FILE = 'client_secret_Enviador_BlessedQUIZ.json'
TOKEN_PICKLE_FILE = 'token.json'
SCOPES = [
    'https://www.googleapis.com/auth/youtube.upload',
    'https://www.googleapis.com/auth/youtube.force-ssl',
    'https://www.googleapis.com/auth/youtube'
]

def get_authenticated_service():
    """Autentica e retorna o serviço do YouTube."""
    creds = None
    
    if os.path.exists(TOKEN_PICKLE_FILE):
        creds = Credentials.from_authorized_user_file(TOKEN_PICKLE_FILE, SCOPES)
    
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            if not os.path.exists(CLIENT_SECRETS_FILE):
                print(f"ERRO: Arquivo {CLIENT_SECRETS_FILE} não encontrado!")
                return None
            flow = InstalledAppFlow.from_client_secrets_file(CLIENT_SECRETS_FILE, SCOPES)
            creds = flow.run_local_server(port=0)
        
        with open(TOKEN_PICKLE_FILE, 'w') as token:
            token.write(creds.to_json())
    
    try:
        service = build('youtube', 'v3', credentials=creds)
        return service
    except Exception as e:
        print(f"ERRO ao construir serviço: {e}")
        return None

def check_quota_status(service):
    """Verifica o status da quota fazendo uma requisição simples."""
    print("=" * 70)
    print("VERIFICAÇÃO DE QUOTA DO YOUTUBE API")
    print("=" * 70)
    print()
    
    # Tentar uma operação simples que consome pouca quota
    try:
        print("Tentando listar canais (operação de baixo custo)...")
        request = service.channels().list(part='snippet', mine=True)
        response = request.execute()
        print("[OK] Sucesso! A quota esta disponivel.")
        print()
        print("A quota do YouTube API reseta diariamente à meia-noite (horário do servidor).")
        print("Horário do servidor: Pacific Time (PT) - geralmente UTC-8 ou UTC-7")
        print()
        
        # Calcular quando será o próximo reset (meia-noite PT)
        now_utc = datetime.now(timezone.utc)
        # Pacific Time é UTC-8 (PST) ou UTC-7 (PDT)
        # Vamos assumir UTC-8 para cálculo
        pt_offset = timedelta(hours=-8)
        now_pt = now_utc + pt_offset
        
        # Próxima meia-noite PT
        if now_pt.hour >= 0:
            # Já passou da meia-noite hoje, próximo reset é amanhã
            next_reset_pt = (now_pt + timedelta(days=1)).replace(hour=0, minute=0, second=0, microsecond=0)
        else:
            # Ainda não passou da meia-noite hoje
            next_reset_pt = now_pt.replace(hour=0, minute=0, second=0, microsecond=0)
        
        # Converter de volta para UTC e depois para horário local
        next_reset_utc = next_reset_pt - pt_offset
        next_reset_local = next_reset_utc.astimezone()
        
        now_local = datetime.now(next_reset_local.tzinfo)
        print(f"Horario atual (local): {now_local.strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"Proximo reset estimado: {next_reset_local.strftime('%Y-%m-%d %H:%M:%S')} (horario local)")
        
        time_until_reset = next_reset_local - now_local
        hours = int(time_until_reset.total_seconds() // 3600)
        minutes = int((time_until_reset.total_seconds() % 3600) // 60)
        print(f"Tempo até o reset: aproximadamente {hours} horas e {minutes} minutos")
        print()
        return True
        
    except HttpError as e:
        error_content = e.content.decode('utf-8', errors='ignore')
        
        if e.resp.status == 403:
            try:
                error_json = json.loads(error_content)
                errors = error_json.get('error', {}).get('errors', [])
                
                for error_detail in errors:
                    reason = error_detail.get('reason', '')
                    message = error_detail.get('message', '')
                    
                    if reason == 'quotaExceeded':
                        print("[ERRO] QUOTA EXCEDIDA!")
                        print()
                        print(f"Motivo: {message}")
                        print()
                        print("A quota do YouTube API reseta diariamente à meia-noite (horário do servidor).")
                        print("Horário do servidor: Pacific Time (PT) - geralmente UTC-8 ou UTC-7")
                        print()
                        
                        # Calcular quando será o próximo reset
                        now_utc = datetime.now(timezone.utc)
                        pt_offset = timedelta(hours=-8)
                        now_pt = now_utc + pt_offset
                        
                        if now_pt.hour >= 0:
                            next_reset_pt = (now_pt + timedelta(days=1)).replace(hour=0, minute=0, second=0, microsecond=0)
                        else:
                            next_reset_pt = now_pt.replace(hour=0, minute=0, second=0, microsecond=0)
                        
                        next_reset_utc = next_reset_pt - pt_offset
                        next_reset_local = next_reset_utc.astimezone()
                        
                        now_local = datetime.now(next_reset_local.tzinfo)
                        print(f"Horario atual (local): {now_local.strftime('%Y-%m-%d %H:%M:%S')}")
                        print(f"Proximo reset estimado: {next_reset_local.strftime('%Y-%m-%d %H:%M:%S')} (horario local)")
                        
                        time_until_reset = next_reset_local - now_local
                        hours = int(time_until_reset.total_seconds() // 3600)
                        minutes = int((time_until_reset.total_seconds() % 3600) // 60)
                        print(f"Tempo até o reset: aproximadamente {hours} horas e {minutes} minutos")
                        print()
                        print("NOTA: O horário exato pode variar. Verifique no Google Cloud Console:")
                        print("https://console.cloud.google.com/apis/api/youtube.googleapis.com/quotas")
                        return False
                    else:
                        print(f"[ERRO] Erro 403: {reason} - {message}")
                        return False
            except json.JSONDecodeError:
                if "quota" in error_content.lower() or "exceeded" in error_content.lower():
                    print("[ERRO] QUOTA EXCEDIDA!")
                    print()
                    print("A quota do YouTube API reseta diariamente à meia-noite (horário do servidor).")
                    return False
                else:
                    print(f"[ERRO] Erro 403: {error_content}")
                    return False
        else:
            print(f"[ERRO] Erro HTTP {e.resp.status}: {error_content}")
            return False
    except Exception as e:
        print(f"[ERRO] Erro inesperado: {e}")
        return False

def main():
    print()
    service = get_authenticated_service()
    if not service:
        print("Não foi possível autenticar. Verifique as credenciais.")
        return
    
    check_quota_status(service)
    print("=" * 70)

if __name__ == "__main__":
    main()

