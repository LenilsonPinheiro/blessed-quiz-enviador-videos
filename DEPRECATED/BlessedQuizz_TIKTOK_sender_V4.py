from flask import Flask, redirect, request, session, url_for
from flask_session import Session  # <-- Import necessário
import secrets
import requests
import hashlib # <-- Necessário para SHA256
import base64  # <-- Necessário para Base64 URL-safe
import os # <-- Necessário para verificar o caminho do arquivo
import json # <-- ADICIONADO: Para codificar o payload manualmente

app = Flask(__name__)

# --- Configuração ---
# Certifique-se de que esta URL corresponde EXATAMENTE à configurada no Portal TikTok
# e que você está usando a URL do Ngrok atual se estiver usando Ngrok gratuito.
NGROK_OR_HOST_URL = "https://05de-2804-d4b-a9ae-4600-d942-449b-20a-152a.ngrok-free.app" # Substitua se necessário
REDIRECT_URI = f"{NGROK_OR_HOST_URL}/callback"
CLIENT_KEY = "sbaw4xioci0pwaqnv1"
CLIENT_SECRET = "Cdu2DKkyE90K5q05zPIEmfp3t530Ix7y"
# SCOPES = "user.info.basic,video.upload" # Para rascunhos
SCOPES = "user.info.basic,video.publish" # <-- MUDADO: Escopo para publicação direta

# --- CONFIGURAÇÃO DO VÍDEO ---
# Defina aqui o caminho completo para o arquivo de vídeo .mp4 que você quer enviar
VIDEO_FILE_PATH = r"C:\Medias Blessed Quiz\Shorts\PT-BR\Sended\118_6\Shorts_YouTube_118_6-22_04_2025_17_42_44.mp4"

# Configuração da sessão baseada em arquivos
app.config['SESSION_TYPE'] = 'filesystem'
app.config['SESSION_FILE_DIR'] = './flask_session'  # pasta onde as sessões serão armazenadas
app.config['SESSION_PERMANENT'] = False
app.secret_key = secrets.token_urlsafe(32) # Chave secreta para assinar a sessão

# Inicializar a extensão Flask-Session
Session(app)

# --- Funções Auxiliares ---
def generate_code_challenge(verifier):
    """Gera o code_challenge PKCE usando S256."""
    digest = hashlib.sha256(verifier.encode('utf-8')).digest()
    return base64.urlsafe_b64encode(digest).decode('utf-8').rstrip('=')

# --- Rotas Flask ---
@app.route('/')
def index():
    """Inicia o fluxo de autorização OAuth 2.0 com PKCE."""
    code_verifier = secrets.token_urlsafe(64)
    code_challenge = generate_code_challenge(code_verifier)

    # Armazena o verifier na sessão para uso posterior no callback
    session['code_verifier'] = code_verifier
    print(f"🔐 Code Verifier Gerado (guardado na sessão)")
    # print(f"   {code_verifier}") # Descomente para depuração, mas é sensível
    print(f"🔐 Code Challenge Gerado (enviado ao TikTok): {code_challenge}")

    # Monta a URL de autorização do TikTok
    auth_url = (
        "https://www.tiktok.com/v2/auth/authorize/"
        f"?client_key={CLIENT_KEY}"
        f"&scope={SCOPES}"
        "&response_type=code"
        f"&redirect_uri={REDIRECT_URI}" # Usa a variável configurada
        "&state=secuure123" # Recomenda-se gerar um state aleatório e verificar no callback
        f"&code_challenge={code_challenge}"
        "&code_challenge_method=S256"
    )
    # Redireciona o navegador do usuário para a página de autorização do TikTok
    return redirect(auth_url)

@app.route('/callback')
def callback():
    """Recebe o redirecionamento do TikTok após a autorização do usuário."""
    print("📩 Callback recebido!")
    print(f"🔍 Sessão atual: {dict(session)}")
    print(f"🔍 Cookies recebidos: {request.cookies}")

    # 1. Verificar se houve erro retornado pelo TikTok na URL
    error = request.args.get('error')
    if error:
        error_description = request.args.get('error_description', 'Sem descrição.')
        print(f"❌ Erro retornado na URL de callback: {error} - {error_description}")
        return f"Erro durante a autorização no TikTok: {error_description}", 400

    # 2. Recuperar o código de autorização da URL
    code = request.args.get('code')
    if not code:
        print("❌ Erro: Código de autorização não recebido na URL de callback.")
        return "Erro: Código de autorização ausente. Por favor, tente autenticar novamente.", 400
    print(f"🔑 Código recebido: {code[:20]}...") # Mostrar só o início

    # 3. Recuperar o code_verifier da sessão (essencial para PKCE)
    code_verifier = session.get('code_verifier')
    if not code_verifier:
        print("❌ Erro: Code Verifier não encontrado na sessão. Possível perda de sessão ou acesso direto ao callback.")
        return "Erro: Falha na verificação PKCE (verifier não encontrado). Tente autenticar novamente desde o início.", 400
    print(f"🔐 Code Verifier recuperado da sessão.")
    # print(f"   {code_verifier}") # Descomente para depuração

    # 4. Trocar o código de autorização pelo token de acesso
    token_url = 'https://open.tiktokapis.com/v2/oauth/token/'
    token_data_payload = {
        'client_key': CLIENT_KEY,
        'client_secret': CLIENT_SECRET,
        'code': code,
        'grant_type': 'authorization_code',
        'redirect_uri': REDIRECT_URI, # Deve ser EXATAMENTE a mesma URI
        'code_verifier': code_verifier # Envia o verifier para validação PKCE
    }

    print(f"🚀 Enviando requisição POST para {token_url}")
    try:
        response = requests.post(token_url, data=token_data_payload)
        response.raise_for_status() # Lança exceção para erros HTTP (4xx ou 5xx)

        token_data = response.json()
        print(f"✅ Resposta recebida do Token Endpoint (status {response.status_code}):")
        print(f"   {token_data}")

        # Verificar se há um erro LÓGICO na resposta JSON (mesmo com status 200 OK)
        if 'error' in token_data:
            error_info = token_data['error']
            error_description = token_data.get('error_description', 'Sem descrição adicional.')
            log_id = token_data.get('log_id', 'N/A')
            error_code = error_info if isinstance(error_info, str) else error_info.get('code', 'N/A')
            error_message = error_description if isinstance(error_info, str) else error_info.get('message', error_description)

            print(f"❌ Erro LÓGICO na API do TikTok: Code={error_code}, Msg={error_message}, LogID={log_id}")
            return f"Erro retornado pela API do TikTok: {error_message} (Code: {error_code}, Log ID: {log_id})", 400

        # Extrair tokens (agora acessando diretamente as chaves)
        access_token = token_data.get('access_token')
        refresh_token = token_data.get('refresh_token')
        expires_in = token_data.get('expires_in')
        open_id = token_data.get('open_id')

        if not access_token:
             print(f"❌ Erro: 'access_token' não encontrado na resposta bem-sucedida. Resposta: {token_data}")
             return "Erro: Resposta inesperada do servidor de token (access_token ausente).", 500

        # Armazenar tokens na sessão (ou em um local mais persistente)
        session['access_token'] = access_token
        session['refresh_token'] = refresh_token
        session['open_id'] = open_id
        # Você pode querer armazenar o tempo de expiração também
        # session['expires_at'] = time.time() + expires_in

        print(f"🔑 Token de acesso recebido: {access_token[:10]}...")
        print(f"🔄 Refresh Token recebido: {refresh_token[:10] if refresh_token else 'N/A'}...")
        print(f"👤 Open ID: {open_id}")
        print(f"⏱️ Expira em: {expires_in} segundos")

        # Limpar o code_verifier da sessão, pois não é mais necessário
        session.pop('code_verifier', None)

        # Adiciona um link para iniciar o upload
        return f'Autenticação e autorização bem-sucedidas! <br>Access Token: {access_token[:10]}...<br>Open ID: {open_id}<br><br><a href="{url_for("upload_video")}">Iniciar Upload do Vídeo</a>'

    except requests.exceptions.RequestException as e:
        # Captura erros de rede, timeouts, erros HTTP (4xx, 5xx)
        print(f"❌ Erro na requisição para obter token: {e}")
        if e.response is not None:
            print(f"   Status Code: {e.response.status_code}")
            print(f"   Resposta: {e.response.text}")
            return f"Erro ao comunicar com o servidor de token ({e.response.status_code}): {e.response.text}", 502 # Bad Gateway
        else:
            return f"Erro de rede ao tentar obter token: {e}", 504 # Gateway Timeout
    except Exception as e:
        # Captura outros erros inesperados (ex: JSONDecodeError)
        print(f"❌ Erro inesperado durante a troca de token: {e}")
        return f"Ocorreu um erro inesperado no servidor: {e}", 500

# --- Rota de Upload ---
@app.route('/upload')
def upload_video():
    """Inicia o processo de upload do vídeo definido em VIDEO_FILE_PATH."""
    access_token = session.get("access_token")
    open_id = session.get("open_id") # O open_id também é necessário para o header

    if not access_token or not open_id:
        print("❌ Erro Upload: Access Token ou Open ID não encontrado na sessão.")
        return redirect(url_for('index')) # Redireciona para login se não houver token/openid

    # Verificar se o arquivo de vídeo existe
    if not os.path.isfile(VIDEO_FILE_PATH):
        print(f"❌ Erro Upload: Arquivo de vídeo não encontrado em '{VIDEO_FILE_PATH}'")
        return f"Erro: Arquivo de vídeo não encontrado no caminho especificado: {VIDEO_FILE_PATH}", 400

    print(f"🚀 Iniciando upload do vídeo: {VIDEO_FILE_PATH}")

    try:
        # Etapa 1: Inicializar upload para publicação direta
        # Usamos o endpoint /video/init/ e o escopo video.publish
        init_url = "https://open.tiktokapis.com/v2/post/publish/video/init/" # <-- MUDADO: Endpoint para publicação direta

        headers = {
            "User-Open-Id": open_id, # <-- ADICIONADO: User-Open-Id é provavelmente necessário
            "Authorization": f"Bearer {access_token}",
            "Content-Type": "application/json; charset=UTF-8"
        }

        with open(VIDEO_FILE_PATH, 'rb') as f:
            video_data = f.read()
            file_size = len(video_data)

        # --- ADICIONE SEU TÍTULO E DESCRIÇÃO AQUI ---
        video_title = "Título do Meu Vídeo Incrível"
        video_description = "Descrição para publicação direta. #direto #apitiktok"

        # Payload para publicação direta
        init_payload = {
            "post_info": {
                "title": video_title,
                "description": video_description,
                "privacy_level": "SELF_ONLY", # Ou PUBLIC_TO_EVERYONE, MUTUAL_FOLLOW_FRIENDS
                # "disable_comment": False, # Opcional
                # "disable_duet": False,    # Opcional
                # "disable_stitch": False,  # Opcional
                # "brand_content_toggle": False, # Se for conteúdo de marca
            },
            "source_info": {
                "source": "FILE_UPLOAD",
                "video_size": file_size,
                "chunk_size": file_size,       # <-- ADICIONADO: Especifica o tamanho do chunk (o arquivo inteiro)
                "total_chunk_count": 1         # <-- ADICIONADO: Especifica que é um único chunk
            }
        }
        print(f"   1. Chamando Init Endpoint: {init_url} com headers: {headers} e payload: {init_payload}") # <-- Log mais detalhado
        init_resp = requests.post(init_url, json=init_payload, headers=headers)
        init_resp.raise_for_status() # Verifica erros HTTP
        init_data = init_resp.json()
        print(f"   ✅ Resposta Init: {init_data}")

        if init_data.get('error', {}).get('code') != 'ok':
             raise Exception(f"Erro na inicialização do upload: {init_data.get('error')}")

        upload_url = init_data['data']['upload_url']
        publish_id = init_data['data']['publish_id'] # A API de publicação direta retorna publish_id

        # Etapa 2: Enviar o vídeo para a URL de upload recebida
        print(f"   2. Enviando {file_size} bytes para: {upload_url[:50]}...")
        # O servidor de upload do TikTok espera Content-Range e Content-Type
        put_headers = {
            'Content-Type': 'video/mp4',
            'Content-Range': f'bytes 0-{file_size-1}/{file_size}' # <-- ADICIONADO: Cabeçalho Content-Range
        }
        put_resp = requests.put(upload_url, data=video_data, headers=put_headers)
        put_resp.raise_for_status() # Verifica erros HTTP no upload
        print(f"   ✅ Upload PUT concluído (Status: {put_resp.status_code})")

        # Etapa 3 (Opcional, mas Recomendado): Verificar o status da publicação
        # O vídeo não é publicado instantaneamente. Ele passa por processamento.
        status_fetch_url = "https://open.tiktokapis.com/v2/post/publish/status/fetch/"
        status_payload = {"publish_id": publish_id}
        
        # Você pode querer fazer isso em um loop com algum delay ou em uma tarefa separada
        # Por simplicidade, vamos chamar uma vez aqui.
        print(f"   3. Verificando status da publicação com publish_id: {publish_id}")
        status_resp = requests.post(status_fetch_url, json=status_payload, headers=headers) # Reutiliza os headers com token
        status_resp.raise_for_status()
        status_data = status_resp.json()
        print(f"   ✅ Resposta do Status Fetch: {status_data}")

        if status_data.get('error', {}).get('code') == 'ok':
            publish_status = status_data.get('data', {}).get('status', 'UNKNOWN')
            # Status podem ser: PROCESSING, PUBLISHED, FAILED, PENDING_CONFIRMATION (para contas específicas)
            if publish_status == "PUBLISHED":
                return f"✅ Vídeo enviado e publicado com sucesso! Publish ID: {publish_id}. Status: {publish_status}"
            else:
                return f"✅ Vídeo enviado. Publish ID: {publish_id}. Status atual: {publish_status}. Verifique no app ou refaça o fetch de status mais tarde."
        else:
            return f"✅ Vídeo enviado (Publish ID: {publish_id}), mas houve um erro ao buscar o status: {status_data.get('error')}"

        # return "✅ Vídeo enviado para o fluxo de publicação direta do TikTok! Verifique o status."

    except requests.exceptions.RequestException as e:
        print(f"❌ Erro durante o upload (RequestException): {e}")
        # <-- CORRIGIDO: Melhor captura de detalhes do erro
        error_details = "Nenhuma resposta recebida do servidor."
        if e.response is not None:
            status_code = e.response.status_code
            error_details = f"Status: {status_code}. Resposta: '{e.response.text}'"
        return f"Erro de comunicação durante o upload: {e}<br><pre>{error_details}</pre>", 500
    except Exception as e:
        print(f"❌ Erro inesperado durante o upload: {e}")
        return f"Ocorreu um erro inesperado durante o upload: {e}", 500

# --- Execução ---
if __name__ == '__main__':
    print(f"🚀 Iniciando servidor Flask...")
    print(f"🔑 Client Key: {CLIENT_KEY}")
    print(f"🔗 Redirect URI: {REDIRECT_URI}")
    print(f"📂 Diretório da Sessão: {app.config['SESSION_FILE_DIR']}")
    print(f"🌐 Acesse a aplicação em: {NGROK_OR_HOST_URL}/ ou http://127.0.0.1:5000/")
    print(f"⚠️ Lembre-se de acessar via '{NGROK_OR_HOST_URL}/' se estiver usando Ngrok para o fluxo funcionar!")
    # use_reloader=False é importante durante o teste do fluxo OAuth para não perder a sessão
    app.run(debug=True, host="0.0.0.0", port=5000, use_reloader=False)
