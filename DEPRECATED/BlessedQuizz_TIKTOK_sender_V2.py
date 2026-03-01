from flask import Flask, redirect, request, session, url_for
from flask_session import Session  # <-- Import necessário
import secrets

app = Flask(__name__)

# Configuração da sessão baseada em arquivos
app.config['SESSION_TYPE'] = 'filesystem'
app.config['SESSION_FILE_DIR'] = './flask_session'  # pasta onde as sessões serão armazenadas
app.config['SESSION_PERMANENT'] = False
app.secret_key = secrets.token_urlsafe(32)

# Inicializar a extensão Flask-Session
Session(app)

@app.route('/')
def index():
    code_verifier = secrets.token_urlsafe(64)
    code_challenge = secrets.token_urlsafe(64)
    session['code_verifier'] = code_verifier
    print(f"🔐 Code Verifier Gerado: {code_verifier}")
    print(f"🔐 Code Challenge Gerado: {code_challenge}")

    auth_url = (
        "https://www.tiktok.com/v2/auth/authorize/"
        "?client_key=sbaw4xioci0pwaqnv1"
        "&scope=user.info.basic,video.upload"
        "&response_type=code"
        "&redirect_uri=https://9b56-2804-d4b-a9ae-4600-aca7-925a-e818-e60d.ngrok-free.app/callback"
        "&state=secuure123"
        f"&code_challenge={code_challenge}"
        "&code_challenge_method=S256"
    )
    return redirect(auth_url)

@app.route('/callback')
def callback():
    print("📩 Callback recebido!")
    print(f"🔍 Sessão atual: {dict(session)}")
    print(f"🔍 Cookies recebidos: {request.cookies}")

    code = request.args.get('code')
    print(f"🔑 Código recebido: {code}")

    code_verifier = session.get('code_verifier')
    if not code_verifier:
        # Se o código de verificação PKCE não for encontrado, gere um novo
        code_verifier = secrets.token_urlsafe(64)
        session['code_verifier'] = code_verifier
        print(f"🔐 Code Verifier gerado: {code_verifier}")

    return 'Autenticação concluída com sucesso!'

if __name__ == '__main__':
    app.run(debug=True, host="0.0.0.0", port=5000)
