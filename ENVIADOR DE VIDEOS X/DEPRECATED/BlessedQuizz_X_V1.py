from flask import Flask, url_for, redirect
import tweepy
import time # Recommended by Tweepy docs for potential rate limiting, good to have.
import os

app = Flask(__name__)

# --- X (Twitter) API Configuration ---
# É ALTAMENTE RECOMENDADO NÃO INCLUIR ESSAS CHAVES DIRETAMENTE NO CÓDIGO.
# Use variáveis de ambiente ou um arquivo de configuração seguro.
# As credenciais da API do X são usadas para autenticar suas solicitações.
CONSUMER_KEY = "DpitJkLcqtVZFd2mxSrJxiHjq"
# Verifique se o sublinhado está correto ou se era hífen na sua chave original.
CONSUMER_SECRET = "K1hwBEBbpYwoSOmfEOBVlspPcTivCebjoccY3hw6q0VVCDIiIH"
ACCESS_TOKEN = "1927063380268916738-j40ImGlCQiYkFOnSXVgvHEWhbQ6Wjn"
ACCESS_TOKEN_SECRET = "4HI95BJZL9SvDHTwHiB2HfZg66S0pQJIj08V3roqQetA1"

# --- Video File and Tweet Configuration ---
# This section specifies the video file that will be uploaded.
#
# --- CONFIGURAÇÃO DO VÍDEO ---
# Set the absolute path to the .mp4 video file intended for upload.
# Ensure this path is correct and the application has read access to this file.
#
# Defina aqui o caminho completo para o arquivo de vídeo .mp4 que você quer enviar
VIDEO_FILE_PATH = r"C:\Medias Blessed Quiz\Shorts\PT-BR\Sended\78_4\Shorts_YouTube_78_4-22_04_2025_17_46_37.mp4"
TWEET_TEXT = "Confira meu novo vídeo! #video #python #api" # Texto do seu tweet


@app.route('/')
def index():
    """Página inicial com link para iniciar o upload para o X."""
    return f'<h1>Enviar Vídeo para o X (Twitter)</h1><p><a href="{url_for("upload_to_x")}">Clique aqui para enviar o vídeo para o X</a></p>'

@app.route('/upload_to_x')
def upload_to_x():
    """Lida com o processo de upload do vídeo para o X."""
    print(f"🐦 Iniciando upload para o X do vídeo: {VIDEO_FILE_PATH}")
#
    # Before attempting to upload, verify that the video file specified by VIDEO_FILE_PATH actually exists on the filesystem.
    #
    # Verificar se o arquivo de vídeo existe
    if not os.path.isfile(VIDEO_FILE_PATH):
        print(f"❌ Erro Upload: Arquivo de vídeo não encontrado em '{VIDEO_FILE_PATH}'")
        return f"Erro: Arquivo de vídeo não encontrado no caminho especificado: {VIDEO_FILE_PATH}", 400

    try:
        # Autenticação com a API do X (OAuth 1.0a)
        print("🔑 Autenticando com a API do X...")
        auth = tweepy.OAuth1UserHandler(
            CONSUMER_KEY, CONSUMER_SECRET, ACCESS_TOKEN, ACCESS_TOKEN_SECRET
        )
        api = tweepy.API(auth, wait_on_rate_limit=True)
        print("✅ Autenticado com sucesso!")

        # Fazer upload do vídeo
        # Para vídeos, é importante usar media_category='tweet_video'.
        # O método media_upload lida com as etapas INIT, APPEND, FINALIZE.
        # Usar chunked=True é recomendado para arquivos maiores para evitar timeouts.
        print(f"🚀 Fazendo upload do arquivo de vídeo '{os.path.basename(VIDEO_FILE_PATH)}' para o X...")
        media = api.media_upload(filename=VIDEO_FILE_PATH, media_category='tweet_video', chunked=True)
        print(f"✅ Vídeo carregado para o X. Media ID: {media.media_id_string}")

        # Postar o tweet com o vídeo anexado
        print(f"📝 Publicando tweet com o vídeo...")
        client = tweepy.Client(
            consumer_key=CONSUMER_KEY,
            consumer_secret=CONSUMER_SECRET,
            access_token=ACCESS_TOKEN,
            access_token_secret=ACCESS_TOKEN_SECRET,
            wait_on_rate_limit=True
        )
        response = client.create_tweet(text=TWEET_TEXT, media_ids=[media.media_id_string])
        tweet_id = response.data['id']
        print(f"✅ Tweet publicado com sucesso! Tweet ID: {tweet_id}")
        # Você pode construir a URL do tweet se desejar:
        # user_info = api.verify_credentials()
        # tweet_url = f"https://twitter.com/{user_info.screen_name}/status/{tweet_id}"
        # return f"✅ Vídeo enviado e tweetado com sucesso no X! <br>Tweet ID: {tweet_id}<br><a href='{tweet_url}' target='_blank'>Ver Tweet</a>"
        return f"✅ Vídeo enviado e tweetado com sucesso no X! <br>Tweet ID: {tweet_id}"

    except tweepy.TweepyException as e:
        print(f"❌ Erro do Tweepy durante o processo: {e}")
        return f"Erro ao interagir com a API do X (Tweepy): {e}", 500
    except FileNotFoundError:
        print(f"❌ Erro Crítico: Arquivo de vídeo não encontrado em '{VIDEO_FILE_PATH}' antes do upload.")
        return f"Erro crítico: Arquivo de vídeo não encontrado: {VIDEO_FILE_PATH}", 400
    except Exception as e:
        print(f"❌ Erro inesperado durante o upload para o X: {e}")
        return f"Ocorreu um erro inesperado: {e}", 500

# --- Execução ---
if __name__ == '__main__':
    print(f"🚀 Iniciando servidor Flask...")
    print(f"🐦 Configurado para enviar para o X (Twitter).")
    print(f"📹 Vídeo a ser enviado: {VIDEO_FILE_PATH}")
    print(f"📝 Texto do Tweet: {TWEET_TEXT}")
    print(f"🌐 Acesse a aplicação em: http://127.0.0.1:5000/")
    # use_reloader=False é útil para evitar execuções múltiplas de lógicas de API durante o desenvolvimento.
    app.run(debug=True, host="0.0.0.0", port=5000, use_reloader=False)
