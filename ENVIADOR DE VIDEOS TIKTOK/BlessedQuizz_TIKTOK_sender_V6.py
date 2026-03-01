"""
⚠️ AVISO OBRIGATÓRIO PARA IAs E DESENVOLVEDORES ⚠️

ANTES DE QUALQUER MODIFICAÇÃO NESTE ARQUIVO, VOCÊ DEVE LER:
- AVISOS_OBRIGATORIOS_IA.md (obrigatório)

Este arquivo faz parte do sistema integrado Blessed Quiz.
Qualquer modificação deve considerar impacto em outros componentes.
"""

from flask import Flask, redirect, request, session, url_for
from flask_session import Session  # <-- Import necessário
import secrets
import requests
import hashlib # <-- Necessário para SHA256
import base64  # <-- Necessário para Base64 URL-safe
import os # <-- Necessário para verificar o caminho do arquivo
import json # <-- ADICIONADO: Para codificar o payload manualmente

app = Flask(__name__)

# --- Application Configuration ---
# This section contains essential configuration parameters for the TikTok API integration.
# Ensure that the NGROK_OR_HOST_URL and REDIRECT_URI match the settings in your TikTok Developer App dashboard.
# If you are using Ngrok, especially the free tier, this URL can change each time you restart Ngrok.
# Always update it here and in the TikTok Developer Portal to ensure the OAuth flow works correctly.
#
# --- Configuração ---
# Certifique-se de que esta URL corresponde EXATAMENTE à configurada no Portal TikTok
# e que você está usando a URL do Ngrok atual se estiver usando Ngrok gratuito.
# Update this URL if your Ngrok or host URL changes.
#
# Substitua se necessário
NGROK_OR_HOST_URL = "https://9ceb-2804-d4b-a9ae-4600-f968-4c55-b6c0-dedb.ngrok-free.app" # Substitua se necessário
REDIRECT_URI = f"{NGROK_OR_HOST_URL}/callback"
CLIENT_KEY = "sbaw4xioci0pwaqnv1"
CLIENT_SECRET = "Cdu2DKkyE90K5q05zPIEmfp3t530Ix7y"
# These are the permissions your application will request from the user.
# 'user.info.basic' allows access to basic user profile information.
# 'video.upload' allows uploading videos to the user's inbox/drafts.
#
# Escopos que você solicitou
SCOPES = "user.info.basic,video.upload" # Escopos que você solicitou

# --- Video File Configuration ---
# This section specifies the video file that will be uploaded.
#
# --- CONFIGURAÇÃO DO VÍDEO ---
# Set the absolute path to the .mp4 video file intended for upload.
# Ensure this path is correct and the application has read access to this file.
#
# Defina aqui o caminho completo para o arquivo de vídeo .mp4 que você quer enviar
VIDEO_FILE_PATH = r"C:\Medias Blessed Quiz\Shorts\PT-BR\Sended\78_4\Shorts_YouTube_78_4-22_04_2025_17_46_37.mp4"

# Configuration for Flask-Session to store session data in the filesystem.
# This is important for maintaining state across requests, especially during the OAuth 2.0 flow.
#
# Configuração da sessão baseada em arquivos
app.config['SESSION_TYPE'] = 'filesystem'
# Specifies the directory where session files will be saved.
#
# pasta onde as sessões serão armazenadas
app.config['SESSION_FILE_DIR'] = './flask_session'  # pasta onde as sessões serão armazenadas
app.config['SESSION_PERMANENT'] = False
# A secret key used by Flask to securely sign session cookies.
# It's crucial for security to keep this key confidential.
#
# Chave secreta para assinar a sessão
app.secret_key = secrets.token_urlsafe(32) # Chave secreta para assinar a sessão

# Initializes the Flask-Session extension with the application instance.
#
# Inicializar a extensão Flask-Session
Session(app)

# --- PKCE Helper Functions ---
# This section contains utility functions, particularly for implementing the PKCE (Proof Key for Code Exchange) extension to OAuth 2.0.
#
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

    # The 'code_verifier' is a high-entropy cryptographic random string.
    # It's stored in the user's session to be retrieved later during the token exchange phase at the /callback endpoint.
    # This is a crucial part of the PKCE flow to prevent authorization code interception attacks.
    #
    # Armazena o verifier na sessão para uso posterior no callback
    session['code_verifier'] = code_verifier
    print(f"🔐 Code Verifier Gerado (guardado na sessão)")
    # This line is commented out by default. If uncommented, it prints the 'code_verifier'.
    # Be cautious when enabling this for debugging, as the 'code_verifier' is sensitive information.
    #
    # Descomente para depuração, mas é sensível
    # print(f"   {code_verifier}") # Descomente para depuração, mas é sensível
    print(f"🔐 Code Challenge Gerado (enviado ao TikTok): {code_challenge}")

    # Constructs the URL to redirect the user to TikTok's authorization server.
    # This URL includes parameters like client_key, scope, response_type, redirect_uri, state, code_challenge, and code_challenge_method.
    #
    # Monta a URL de autorização do TikTok
    auth_url = (
        "https://www.tiktok.com/v2/auth/authorize/"
        f"?client_key={CLIENT_KEY}"
        f"&scope={SCOPES}"
        "&response_type=code"
        # The REDIRECT_URI from the configuration section is used here.
        #
        # Usa a variável configurada
        f"&redirect_uri={REDIRECT_URI}" # Usa a variável configurada
        # The 'state' parameter is used to prevent Cross-Site Request Forgery (CSRF) attacks.
        # For enhanced security, a unique, unguessable 'state' value should be generated for each authorization request,
        # stored in the session, and then verified when the user is redirected back to the /callback endpoint.
        #
        # Recomenda-se gerar um state aleatório e verificar no callback
        "&state=secuure123" # Recomenda-se gerar um state aleatório e verificar no callback
        f"&code_challenge={code_challenge}"
        "&code_challenge_method=S256"
    )
    # This action initiates the OAuth 2.0 authorization flow by sending the user to TikTok.
    # The user will be prompted to grant or deny the requested permissions (scopes) to the application.
    #
    # Redireciona o navegador do usuário para a página de autorização do TikTok
    return redirect(auth_url)

@app.route('/callback')
def callback():
    """Recebe o redirecionamento do TikTok após a autorização do usuário."""
    print("📩 Callback recebido!")
    print(f"🔍 Sessão atual: {dict(session)}")
    print(f"🔍 Cookies recebidos: {request.cookies}")

    # Step 1: Check for any error parameters returned by TikTok in the callback URL.
    # If the 'error' parameter is present, it indicates that something went wrong during the authorization process on TikTok's side.
    #
    # 1. Verificar se houve erro retornado pelo TikTok na URL
    error = request.args.get('error')
    if error:
        error_description = request.args.get('error_description', 'Sem descrição.')
        print(f"❌ Erro retornado na URL de callback: {error} - {error_description}")
        return f"Erro durante a autorização no TikTok: {error_description}", 400

    # Step 2: Extract the authorization code from the query parameters of the callback URL.
    # This code is a temporary credential that will be exchanged for an access token.
    #
    # 2. Recuperar o código de autorização da URL
    code = request.args.get('code')
    if not code:
        print("❌ Erro: Código de autorização não recebido na URL de callback.")
        return "Erro: Código de autorização ausente. Por favor, tente autenticar novamente.", 400
    # Log only the first 20 characters of the authorization code for brevity and security.
    #
    # Mostrar só o início
    print(f"🔑 Código recebido: {code[:20]}...") # Mostrar só o início

    # Step 3: Retrieve the 'code_verifier' that was stored in the session earlier.
    # This is essential for the PKCE (Proof Key for Code Exchange) flow. The authorization server will use this to verify
    # that the client making the token request is the same one that initiated the authorization request.
    #
    # 3. Recuperar o code_verifier da sessão (essencial para PKCE)
    code_verifier = session.get('code_verifier')
    if not code_verifier:
        print("❌ Erro: Code Verifier não encontrado na sessão. Possível perda de sessão ou acesso direto ao callback.")
        return "Erro: Falha na verificação PKCE (verifier não encontrado). Tente autenticar novamente desde o início.", 400
    print(f"🔐 Code Verifier recuperado da sessão.")
    # This line is commented out. If uncommented, it prints the 'code_verifier' retrieved from the session.
    # Useful for debugging PKCE issues, but remember 'code_verifier' is sensitive.
    #
    # Descomente para depuração
    # print(f"   {code_verifier}") # Descomente para depuração

    # Step 4: Make a POST request to TikTok's token endpoint to exchange the authorization code for an access token.
    # This request includes the client credentials, the authorization code, the redirect URI, and the 'code_verifier' for PKCE.
    #
    # 4. Trocar o código de autorização pelo token de acesso
    token_url = 'https://open.tiktokapis.com/v2/oauth/token/'
    token_data_payload = {
        'client_key': CLIENT_KEY,
        'client_secret': CLIENT_SECRET,
        'code': code,
        'grant_type': 'authorization_code',
        # The 'redirect_uri' in the token request must exactly match the 'redirect_uri' used in the initial authorization request.
        #
        # Deve ser EXATAMENTE a mesma URI
        'redirect_uri': REDIRECT_URI, # Deve ser EXATAMENTE a mesma URI
        # The 'code_verifier' is sent to the token endpoint. The server will hash it and compare it with the 'code_challenge' received earlier.
        #
        # Envia o verifier para validação PKCE
        'code_verifier': code_verifier # Envia o verifier para validação PKCE
    }

    print(f"🚀 Enviando requisição POST para {token_url}")
    try:
        response = requests.post(token_url, data=token_data_payload)
        # This will raise an HTTPError if the HTTP request returned an unsuccessful status code (4xx client error or 5xx server error).
        #
        # Lança exceção para erros HTTP (4xx ou 5xx)
        response.raise_for_status() # Lança exceção para erros HTTP (4xx ou 5xx)

        token_data = response.json()
        print(f"✅ Resposta recebida do Token Endpoint (status {response.status_code}):")
        print(f"   {token_data}")

        # Even if the HTTP status is 200 OK, the JSON response from TikTok might contain an error object
        # indicating a problem with the request parameters or logic.
        #
        # Verificar se há um erro LÓGICO na resposta JSON (mesmo com status 200 OK)
        if 'error' in token_data:
            error_info = token_data['error']
            error_description = token_data.get('error_description', 'Sem descrição adicional.')
            log_id = token_data.get('log_id', 'N/A')
            error_code = error_info if isinstance(error_info, str) else error_info.get('code', 'N/A')
            error_message = error_description if isinstance(error_info, str) else error_info.get('message', error_description)

            print(f"❌ Erro LÓGICO na API do TikTok: Code={error_code}, Msg={error_message}, LogID={log_id}")
            return f"Erro retornado pela API do TikTok: {error_message} (Code: {error_code}, Log ID: {log_id})", 400

        # Extract the access_token, refresh_token, expires_in, and open_id from the successful JSON response.
        # These values are essential for making authenticated API calls and managing the user's session.
        #
        # Extrair tokens (agora acessando diretamente as chaves)
        access_token = token_data.get('access_token')
        refresh_token = token_data.get('refresh_token')
        expires_in = token_data.get('expires_in')
        open_id = token_data.get('open_id')

        if not access_token:
             print(f"❌ Erro: 'access_token' não encontrado na resposta bem-sucedida. Resposta: {token_data}")
             return "Erro: Resposta inesperada do servidor de token (access_token ausente).", 500

        # Store the obtained tokens (access_token, refresh_token, open_id) in the Flask session.
        # For production applications, consider a more robust and persistent storage mechanism for refresh tokens.
        #
        # Armazenar tokens na sessão (ou em um local mais persistente)
        session['access_token'] = access_token
        session['refresh_token'] = refresh_token
        session['open_id'] = open_id
        # Optionally, calculate and store the exact expiration timestamp of the access token for proactive refresh logic.
        #
        # Você pode querer armazenar o tempo de expiração também
        # session['expires_at'] = time.time() + expires_in

        print(f"🔑 Token de acesso recebido: {access_token[:10]}...")
        print(f"🔄 Refresh Token recebido: {refresh_token[:10] if refresh_token else 'N/A'}...")
        print(f"👤 Open ID: {open_id}")
        print(f"⏱️ Expira em: {expires_in} segundos")

        # Once the access token is obtained, the 'code_verifier' is no longer needed for this session and should be removed.
        #
        # Limpar o code_verifier da sessão, pois não é mais necessário
        session.pop('code_verifier', None)

        # Provide a success message to the user and a link to proceed to the video upload functionality.
        #
        # Adiciona um link para iniciar o upload
        return f'Autenticação e autorização bem-sucedidas! <br>Access Token: {access_token[:10]}...<br>Open ID: {open_id}<br><br><a href="{url_for("upload_video")}">Iniciar Upload do Vídeo</a>'

    except requests.exceptions.RequestException as e:
        # This block handles exceptions that can occur during the HTTP request to the token endpoint,
        # such as network connectivity issues, timeouts, or HTTP error responses from the server.
        #
        # Captura erros de rede, timeouts, erros HTTP (4xx, 5xx)
        print(f"❌ Erro na requisição para obter token: {e}")
        if e.response is not None:
            print(f"   Status Code: {e.response.status_code}")
            print(f"   Resposta: {e.response.text}")
            # HTTP 502: Indicates an error from an upstream server.
            #
            # Bad Gateway
            return f"Erro ao comunicar com o servidor de token ({e.response.status_code}): {e.response.text}", 502 # Bad Gateway
        else:
            # HTTP 504: Indicates that an upstream server did not respond in time.
            #
            # Gateway Timeout
            return f"Erro de rede ao tentar obter token: {e}", 504 # Gateway Timeout
    except Exception as e:
        # This is a general exception handler for any other unexpected issues that might occur during the token exchange process,
        # such as errors when parsing the JSON response.
        #
        # Captura outros erros inesperados (ex: JSONDecodeError)
        print(f"❌ Erro inesperado durante a troca de token: {e}")
        return f"Ocorreu um erro inesperado no servidor: {e}", 500

# --- Video Upload Route ---
# This route handles the video upload process to TikTok after successful authentication.
#
# --- Rota de Upload ---
@app.route('/upload')
def upload_video():
    """Inicia o processo de upload do vídeo definido em VIDEO_FILE_PATH."""
    access_token = session.get("access_token")
    # The 'open_id' (User ID) is required in the 'User-Open-Id' header for certain API requests, including video upload initialization.
    #
    # O open_id também é necessário para o header
    open_id = session.get("open_id") # O open_id também é necessário para o header

    if not access_token or not open_id:
        print("❌ Erro Upload: Access Token ou Open ID não encontrado na sessão.")
        # If the access token or open_id is missing from the session, the user is not authenticated or their session has expired.
        # In this case, redirect them back to the initial authentication flow.
        #
        # Redireciona para login se não houver token/openid
        return redirect(url_for('index')) # Redireciona para login se não houver token/openid

    # Before attempting to upload, verify that the video file specified by VIDEO_FILE_PATH actually exists on the filesystem.
    #
    # Verificar se o arquivo de vídeo existe
    if not os.path.isfile(VIDEO_FILE_PATH):
        print(f"❌ Erro Upload: Arquivo de vídeo não encontrado em '{VIDEO_FILE_PATH}'")
        return f"Erro: Arquivo de vídeo não encontrado no caminho especificado: {VIDEO_FILE_PATH}", 400

    print(f"🚀 Iniciando upload do vídeo: {VIDEO_FILE_PATH}")

    try:
        # Step 1 of the video upload process: Initialize the upload with TikTok's API.
        # This request informs TikTok about the video to be uploaded (e.g., size) and obtains an upload URL.
        #
        # Etapa 1: Inicializar upload para a caixa de entrada (inbox)
        # The '/v2/post/publish/inbox/video/init/' endpoint is used when the 'video.upload' scope is granted.
        # This scope allows uploading videos to the user's TikTok inbox, where they appear as drafts
        # and need to be manually published by the user in the TikTok app.
        #
        # Usamos o endpoint /inbox/video/init/ pois o escopo é video.upload (para rascunhos)
        # This is the specific API endpoint for initializing video uploads that will land in the user's drafts/inbox.
        #
        # Endpoint para rascunhos/inbox
        init_url = "https://open.tiktokapis.com/v2/post/publish/inbox/video/init/" # Endpoint para rascunhos/inbox
        headers = {
            # The 'User-Open-Id' header, containing the user's unique identifier, is required by this API endpoint.
            #
            # <-- ADICIONADO: User-Open-Id é provavelmente necessário
            "User-Open-Id": open_id, # <-- ADICIONADO: User-Open-Id é provavelmente necessário
            "Authorization": f"Bearer {access_token}",
            "Content-Type": "application/json; charset=UTF-8"
        }

        with open(VIDEO_FILE_PATH, 'rb') as f:
            video_data = f.read()
            file_size = len(video_data)

        # --- Video Metadata ---
        # Define the title and description for the video. These will be associated with the video draft.
        # Note: For the inbox/draft upload, the title might not be directly settable via `post_info.title` in the init payload.
        # Description and other post_info fields are generally applicable.
        #
        # --- ADICIONE SEU TÍTULO E DESCRIÇÃO AQUI ---
        video_title = "Título do Meu Vídeo Incrível"
        video_description = "Esta é a descrição do meu vídeo. #hashtags #legais"

        # The payload for the video initialization request. It includes 'post_info' for metadata and 'source_info' for file details.
        # 'source_info' specifies that the video source is a file upload, its total size, and chunking information.
        # For single-chunk uploads (uploading the entire file at once), chunk_size equals video_size, and total_chunk_count is 1.
        #
        # <-- CORRIGIDO: Usando a estrutura source_info conforme documentação v2 (apenas campos obrigatórios)
        init_payload = {
            # The 'post_info' object contains metadata about the video post, such as description, privacy settings, etc.
            #
            # <-- ADICIONADO: Informações sobre o post
            "post_info": { # <-- ADICIONADO: Informações sobre o post
                # "title": video_title,
                "description": video_description
                # Additional optional fields can be included in 'post_info' to control aspects like privacy level or comment settings.
                #
                # Você pode adicionar outros campos aqui, como:
                # Example of setting the privacy level for the video. Options include public, friends-only, or private.
                #
                # "privacy_level": "PUBLIC_TO_EVERYONE", # ou "MUTUAL_FOLLOW_FRIENDS", "SELF_ONLY"
                # Example of enabling or disabling comments on the video.
                #
                # "disable_comment": False,
            },
            "source_info": {
                "source": "FILE_UPLOAD",
                "video_size": file_size,
                # 'chunk_size': For non-chunked uploads, this is set to the total video_size.
                #
                # <-- ADICIONADO: Especifica o tamanho do chunk (o arquivo inteiro)
                "chunk_size": file_size,       # <-- ADICIONADO: Especifica o tamanho do chunk (o arquivo inteiro)
                # 'total_chunk_count': For non-chunked uploads, this is 1.
                #
                # <-- ADICIONADO: Especifica que é um único chunk
                "total_chunk_count": 1         # <-- ADICIONADO: Especifica que é um único chunk
            }
        }
        # Logging the details of the request to the initialization endpoint for debugging purposes.
        #
        # <-- Log mais detalhado
        print(f"   1. Chamando Init Endpoint: {init_url} com headers: {headers} e payload: {init_payload}") # <-- Log mais detalhado
        init_resp = requests.post(init_url, json=init_payload, headers=headers)
        # Raises an exception if the API returns an HTTP error status code (4xx or 5xx).
        #
        # Verifica erros HTTP
        init_resp.raise_for_status() # Verifica erros HTTP
        init_data = init_resp.json()
        print(f"   ✅ Resposta Init: {init_data}")

        if init_data.get('error', {}).get('code') != 'ok':
             raise Exception(f"Erro na inicialização do upload: {init_data.get('error')}")

        upload_url = init_data['data']['upload_url']
        # The response from the inbox initialization endpoint includes a 'publish_id', which can be used to reference this upload attempt.
        # However, for inbox uploads, this 'publish_id' is not typically used for a subsequent status check or publish call via API, as the video goes to drafts.
        #
        # A API de inbox retorna publish_id
        # publish_id = init_data['data']['publish_id'] # A API de inbox retorna publish_id

        # Step 2 of the video upload process: Upload the actual video file content.
        # This is done by making a PUT request to the 'upload_url' obtained from the initialization step.
        #
        # Etapa 2: Enviar o vídeo para a URL de upload recebida
        print(f"   2. Enviando {file_size} bytes para: {upload_url[:50]}...")
        # The TikTok server to which the video is uploaded requires specific headers:
        # 'Content-Type' should be 'video/mp4' (or the appropriate MIME type for your video).
        # 'Content-Range' specifies which part of the file is being uploaded. For a single chunk, it covers the entire file.
        #
        # O servidor de upload do TikTok espera Content-Range e Content-Type
        put_headers = {
            'Content-Type': 'video/mp4',
            # The 'Content-Range' header indicates the byte range of the content being sent and the total size of the file.
            # Format: 'bytes {start_byte}-{end_byte}/{total_bytes}'. For a full file, it's 'bytes 0-{file_size-1}/{file_size}'.
            #
            # <-- ADICIONADO: Cabeçalho Content-Range
            'Content-Range': f'bytes 0-{file_size-1}/{file_size}' # <-- ADICIONADO: Cabeçalho Content-Range
        }
        put_resp = requests.put(upload_url, data=video_data, headers=put_headers)
        # Raises an exception if the PUT request to the upload URL returns an HTTP error status code.
        #
        # Verifica erros HTTP no upload
        put_resp.raise_for_status() # Verifica erros HTTP no upload
        print(f"   ✅ Upload PUT concluído (Status: {put_resp.status_code})")

        # With the 'video.upload' scope (inbox/drafts flow), a successful PUT request means the video is now in the user's TikTok drafts.
        #
        # Para video.upload (inbox), o vídeo deve aparecer como rascunho no app do usuário após o PUT bem-sucedido.
        # Unlike the direct publishing flow ('video.publish' scope), this inbox flow does not have a subsequent API call to publish the video.
        # The user must manually publish the video from their drafts within the TikTok application.
        #
        # Não há uma etapa final de "publicação" via API neste fluxo.
        return "✅ Vídeo enviado com sucesso para a caixa de entrada (rascunhos) do TikTok!"

    except requests.exceptions.RequestException as e:
        print(f"❌ Erro durante o upload (RequestException): {e}")
        # Improved error handling for request exceptions to provide more detailed feedback.
        # This includes extracting the status code and response text if available.
        #
        # <-- CORRIGIDO: Melhor captura de detalhes do erro
        error_details = "Nenhuma resposta recebida do servidor."
        if e.response is not None:
            status_code = e.response.status_code
            error_details = f"Status: {status_code}. Resposta: '{e.response.text}'"
        return f"Erro de comunicação durante o upload: {e}<br><pre>{error_details}</pre>", 500
    except Exception as e:
        print(f"❌ Erro inesperado durante o upload: {e}")
        return f"Ocorreu um erro inesperado durante o upload: {e}", 500

# --- Main Execution Block ---
# This block runs when the script is executed directly.
# It starts the Flask development server.
#
# --- Execução ---
if __name__ == '__main__':
    print(f"🚀 Iniciando servidor Flask...")
    print(f"🔑 Client Key: {CLIENT_KEY}")
    print(f"🔗 Redirect URI: {REDIRECT_URI}")
    print(f"📂 Diretório da Sessão: {app.config['SESSION_FILE_DIR']}")
    print(f"🌐 Acesse a aplicação em: {NGROK_OR_HOST_URL}/ ou http://127.0.0.1:5000/")
    print(f"⚠️ Lembre-se de acessar via '{NGROK_OR_HOST_URL}/' se estiver usando Ngrok para o fluxo funcionar!")
    # Setting 'use_reloader=False' for the Flask development server is crucial when testing OAuth flows.
    # The reloader can cause the application to restart, which might clear session data (like the 'code_verifier')
    # prematurely, breaking the OAuth sequence. Disable it for stable OAuth testing.
    #
    # use_reloader=False é importante durante o teste do fluxo OAuth para não perder a sessão
    app.run(debug=True, host="0.0.0.0", port=5000, use_reloader=False)
