#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script para criar repositório no GitHub automaticamente via API
"""

import requests
import json
import sys
import os
from pathlib import Path

# Configurações
REPO_NAME = "blessed-quiz-enviador-videos"
REPO_DESCRIPTION = "Sistema completo de upload automático de vídeos para YouTube, X/Twitter e TikTok com Business Intelligence integrado"
REPO_VISIBILITY = "public"  # ou "private"

def criar_repositorio_github(token, username):
    """Cria repositório no GitHub via API"""
    
    url = f"https://api.github.com/user/repos"
    
    headers = {
        "Authorization": f"token {token}",
        "Accept": "application/vnd.github.v3+json"
    }
    
    data = {
        "name": REPO_NAME,
        "description": REPO_DESCRIPTION,
        "private": REPO_VISIBILITY == "private",
        "auto_init": False  # Não inicializar com README
    }
    
    try:
        print(f"Criando repositório '{REPO_NAME}' no GitHub...")
        response = requests.post(url, headers=headers, json=data)
        
        if response.status_code == 201:
            repo_data = response.json()
            repo_url = repo_data["html_url"]
            print(f"✅ Repositório criado com sucesso!")
            print(f"🔗 Link: {repo_url}")
            return repo_url
        elif response.status_code == 422:
            print("⚠️ Repositório já existe ou nome inválido")
            return f"https://github.com/{username}/{REPO_NAME}"
        else:
            print(f"❌ Erro ao criar repositório: {response.status_code}")
            print(f"Resposta: {response.text}")
            return None
    except Exception as e:
        print(f"❌ Erro: {e}")
        return None

def configurar_remoto_e_push(repo_url):
    """Configura remoto e faz push"""
    import subprocess
    
    try:
        # Remover remoto antigo se existir
        subprocess.run(["git", "remote", "remove", "origin"], 
                      capture_output=True, check=False)
        
        # Adicionar novo remoto
        print(f"\nConfigurando repositório remoto...")
        subprocess.run(["git", "remote", "add", "origin", f"{repo_url}.git"], 
                      check=True)
        print("✅ Remoto configurado!")
        
        # Fazer push
        print(f"\nFazendo push para GitHub...")
        result = subprocess.run(["git", "push", "-u", "origin", "main"], 
                              capture_output=True, text=True)
        
        if result.returncode == 0:
            print("✅ Push realizado com sucesso!")
            return True
        else:
            print(f"⚠️ Erro no push: {result.stderr}")
            return False
    except Exception as e:
        print(f"❌ Erro: {e}")
        return False

def main():
    print("=" * 80)
    print("CRIAR REPOSITORIO NO GITHUB - Blessed Quiz Enviador de Videos")
    print("=" * 80)
    print()
    
    # Verificar se token está definido
    token = os.environ.get("GITHUB_TOKEN")
    if not token:
        print("⚠️ Token do GitHub não encontrado na variável de ambiente GITHUB_TOKEN")
        print()
        print("Para usar este script:")
        print("1. Crie um Personal Access Token no GitHub:")
        print("   https://github.com/settings/tokens")
        print("   Permissões necessárias: 'repo' (Full control of private repositories)")
        print()
        print("2. Defina a variável de ambiente:")
        print("   Windows PowerShell:")
        print("   $env:GITHUB_TOKEN='seu_token_aqui'")
        print()
        print("   Windows CMD:")
        print("   set GITHUB_TOKEN=seu_token_aqui")
        print()
        print("3. Execute novamente este script")
        print()
        print("OU crie o repositório manualmente:")
        print("   https://github.com/new")
        print("   Nome: blessed-quiz-enviador-videos")
        print()
        return
    
    # Obter username do token
    try:
        headers = {"Authorization": f"token {token}"}
        response = requests.get("https://api.github.com/user", headers=headers)
        if response.status_code == 200:
            username = response.json()["login"]
        else:
            print("❌ Erro ao obter informações do usuário")
            username = input("Digite seu username do GitHub: ")
    except:
        username = input("Digite seu username do GitHub: ")
    
    # Criar repositório
    repo_url = criar_repositorio_github(token, username)
    
    if repo_url:
        print(f"\n{'=' * 80}")
        print("CONFIGURANDO REPOSITORIO LOCAL")
        print("=" * 80)
        
        # Configurar remoto e fazer push
        if configurar_remoto_e_push(repo_url):
            print(f"\n{'=' * 80}")
            print("✅ SUCESSO!")
            print("=" * 80)
            print(f"\n🔗 Repositório criado e configurado:")
            print(f"   {repo_url}")
            print()
        else:
            print(f"\n⚠️ Repositório criado, mas push falhou.")
            print(f"Execute manualmente:")
            print(f"  git remote add origin {repo_url}.git")
            print(f"  git push -u origin main")
    else:
        print("\n⚠️ Não foi possível criar o repositório automaticamente.")
        print("Crie manualmente em: https://github.com/new")

if __name__ == "__main__":
    main()

