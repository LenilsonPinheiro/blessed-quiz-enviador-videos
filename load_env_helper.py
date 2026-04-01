# -*- coding: utf-8 -*-
"""
Helper para carregar variáveis de ambiente do arquivo .env

Autor: Auto (IA)
Versão: 1.0
Data: 2026-02-27
"""

import os
from pathlib import Path
from typing import Optional

# Nunca armazene PAT no código. Use ficheiro .env ou variável GITHUB_TOKEN.
DEFAULT_GITHUB_TOKEN = ''


def load_env_file(env_path: Optional[Path] = None) -> dict:
    """
    Carrega variáveis de ambiente de um arquivo .env
    
    Args:
        env_path: Caminho para o arquivo .env. Se None, tenta encontrar automaticamente.
    
    Returns:
        dict: Dicionário com as variáveis de ambiente carregadas
    """
    if env_path is None:
        # Tentar encontrar .env na raiz do projeto
        current_dir = Path(__file__).parent
        env_path = current_dir / '.env'
    
    env_vars = {}
    
    if env_path.exists():
        with open(env_path, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                # Ignorar linhas vazias e comentários
                if not line or line.startswith('#'):
                    continue
                # Processar linhas no formato KEY=VALUE
                if '=' in line:
                    key, value = line.split('=', 1)
                    key = key.strip()
                    value = value.strip().strip('"').strip("'")
                    env_vars[key] = value
                    # Também definir na variável de ambiente do sistema
                    os.environ[key] = value
    
    return env_vars


def get_github_token() -> str:
    """
    Obtém o token GitHub de forma segura
    
    Prioridade:
    1. Variável de ambiente GITHUB_TOKEN
    2. Arquivo .env
    3. String vazia (nunca commite PAT no código)
    
    Returns:
        str: Token GitHub
    """
    # Primeiro, tentar variável de ambiente
    token = os.getenv('GITHUB_TOKEN')
    if token:
        return token
    
    # Segundo, tentar carregar do .env
    env_vars = load_env_file()
    token = env_vars.get('GITHUB_TOKEN')
    if token:
        return token
    
    return DEFAULT_GITHUB_TOKEN or ''


# Carregar automaticamente ao importar
load_env_file()

# Exportar token como variável global
GITHUB_TOKEN = get_github_token()

