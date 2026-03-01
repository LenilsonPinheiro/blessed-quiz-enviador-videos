import os
import base64
import hashlib
import secrets
import requests
from flask import Flask, redirect, request, session, render_template_string

app = Flask(__name__)
app.secret_key = secrets.token_hex(16)

# Credenciais do TikTok (Sandbox)
CLIENT_KEY = "sbaw4xioci0pwaqnv1"  # client_key do Sandbox
CLIENT_SECRET = "Cdu2DKkyE90K5q05zPIEmfp3t530Ix7y"  # client_secret do Sandbox
# REDIRECT_URI = "http://localhost:5000/callback"
REDIRECT_URI = "https://11b8-2804-d4b-a9ae-4600-aca7-925a-e818-e60d.ngrok-free.app"
SCOPES = "video.upload"  # Escopo para enviar vídeos

# HTML simples com login e envio
HTML_FORM = """
<!DOCTYPE html>
<html>
<head><title>Uploader TikTok</title></head>
<body>
<h2>Envio de Vídeo para TikTok</h2>
<form method="post" enctype="multipart/form-data" action="/upload">
  <label>Título:</label><br>
  <input type="text" name="title" required><br><br>
  <label>Vídeo (MP4):</label><br>
  <input type="file" name="video" accept="video/mp4" required><br><br>
  <input type="submit" value="Enviar vídeo">
</form>
</body>
</html>
"""

def generate_code_verifier():
    return base64.urlsafe_b64encode(secrets.token_bytes(32)).decode('utf-8').rstrip('=')

def generate_code_challenge(verifier):
    digest = hashlib.sha256(verifier.encode('utf-8')).digest()
    return base64.urlsafe_b64encode(digest).decode('utf-8').rstrip('=')

@app.route('/')
def index():
    code_verifier = generate_code_verifier()
    code_challenge = generate_code_challenge(code_verifier)

    session['code_verifier'] = code_verifier  # Armazenar para uso posterior

    auth_url = (
        f"https://www.tiktok.com/v2/auth/authorize/"
        f"?client_key={CLIENT_KEY}"
        f"&scope={SCOPES}"
        f"&response_type=code"
        f"&redirect_uri={REDIRECT_URI}"
        f"&state=secure123"
        f"&code_challenge={code_challenge}"
        f"&code_challenge_method=S256"
    )

    return f'<a href="{auth_url}">Login com TikTok</a>'

@app.route('/callback')
def callback():
    code = request.args.get('code')
    if not code:
        return "Erro: código de autorização não recebido."

    code_verifier = session.get('code_verifier')
    if not code_verifier:
        return "Erro: código de verificação PKCE não encontrado na sessão."

    # Trocar o code por access_token
    token_url = "https://open.tiktokapis.com/v2/oauth/token/"
    data = {
        "client_key": CLIENT_KEY,
        "client_secret": CLIENT_SECRET,
        "code": code,
        "grant_type": "authorization_code",
        "redirect_uri": REDIRECT_URI,
        "code_verifier": code_verifier
    }

    response = requests.post(token_url, data=data)
    if response.status_code != 200:
        return f"Erro ao obter token: {response.text}"

    access_token = response.json().get("access_token")
    if not access_token:
        return "Erro: token não encontrado na resposta."

    session["access_token"] = access_token
    return HTML_FORM  # mostra formulário de envio

@app.route('/upload', methods=['POST'])
def upload_video():
    access_token = session.get("access_token")
    if not access_token:
        return "Erro: sem access token. Faça login novamente."

    video_file = request.files.get("video")
    title = request.form.get("title")

    if not video_file or not title:
        return "Erro: vídeo ou título ausente."

    # Etapa 1: inicializar upload
    init_url = "https://open.tiktokapis.com/v2/post/publish/inbox/video/init/"
    headers = {"Authorization": f"Bearer {access_token}"}
    file_size = len(video_file.read())
    video_file.seek(0)

    init_payload = {
        "video_size": file_size,
        "upload_type": "video"
    }
    init_resp = requests.post(init_url, json=init_payload, headers=headers)
    if init_resp.status_code != 200:
        return f"Erro ao inicializar upload: {init_resp.text}"

    upload_url = init_resp.json()['data']['upload_url']
    video_id = init_resp.json()['data']['video_id']

    # Etapa 2: envio do vídeo
    put_resp = requests.put(upload_url, data=video_file)
    if put_resp.status_code != 200:
        return f"Erro ao enviar vídeo: {put_resp.text}"

    # Etapa 3: publicar
    publish_url = "https://open.tiktokapis.com/v2/post/publish/video/"
    publish_payload = {
        "video_id": video_id,
        "title": title
    }
    publish_resp = requests.post(publish_url, json=publish_payload, headers=headers)
    if publish_resp.status_code != 200:
        return f"Erro ao publicar vídeo: {publish_resp.text}"

    return "✅ Vídeo enviado com sucesso para o TikTok!"

if __name__ == '__main__':
    app.run(debug=True)
