"""SpeakApp: converte texto em áudio (TTS) com Flask e pyttsx3."""

import os
import tempfile
import uuid
from datetime import date
from functools import lru_cache

import pyttsx3
from flask import Flask, abort, flash, render_template_string, request, send_from_directory

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY") or os.urandom(24)

AUDIO_DIR = os.path.join(tempfile.gettempdir(), "speakapp")
os.makedirs(AUDIO_DIR, exist_ok=True)
MAX_CHARS = 20_000


@lru_cache(maxsize=1)
def get_voice_options():
    """Lista as vozes TTS instaladas no sistema (nome e idioma)."""
    engine = pyttsx3.init()
    options = []
    for voice in engine.getProperty("voices"):
        lang = voice.languages[0] if voice.languages else ""
        if isinstance(lang, bytes):
            lang = lang.decode("utf-8", errors="ignore")
        options.append({"id": voice.id, "name": voice.name, "lang": str(lang).strip("\x05")})
    return tuple(options)


def gerar_audio(texto, voice_id):
    """Gera o arquivo de áudio e devolve o nome dele dentro de AUDIO_DIR."""
    filename = f"{uuid.uuid4().hex}.wav"
    engine = pyttsx3.init()
    if voice_id:
        engine.setProperty("voice", voice_id)
    engine.save_to_file(texto, os.path.join(AUDIO_DIR, filename))
    engine.runAndWait()
    return filename


HTML_TEMPLATE = '''
<!DOCTYPE html>
<html lang="pt-br">
<head>
    <meta charset="UTF-8">
    <title>Conversor Texto para Áudio</title>
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/css/bootstrap.min.css" rel="stylesheet">
    <style>
        body {background: linear-gradient(120deg,#395886 0,#79bbff 100%); min-height: 100vh;}
        .card {margin-top: 80px; border-radius: 18px; box-shadow: 0 2px 8px #0001;}
        .form-label {font-weight: 500;}
        .footer {margin-top: 70px; color: #fff8; font-size: 0.9rem;}
        .navbar {border-radius:0 0 18px 18px;}
    </style>
</head>
<body>
<nav class="navbar navbar-dark bg-primary mb-4">
    <div class="container">
        <span class="navbar-brand mx-auto fs-4">Conversor de Texto para Áudio</span>
    </div>
</nav>
<div class="container d-flex justify-content-center">
    <div class="card p-4 col-md-8">
        <form method="POST" enctype="multipart/form-data">
            <div class="mb-3">
                <label for="file" class="form-label">Selecione um arquivo .txt <b>ou</b> cole o texto abaixo:</label>
                <input class="form-control" type="file" name="file" id="file" accept=".txt">
            </div>
            <div class="mb-3">
                <textarea class="form-control" name="text" id="text" rows="8" maxlength="{{max_chars}}" placeholder="Cole ou digite seu texto aqui...">{{text}}</textarea>
            </div>
            <div class="mb-3">
                <label for="voice" class="form-label">Escolha a voz:</label>
                <select class="form-select" name="voice" id="voice">
                {% for v in voices %}
                    <option value="{{v.id}}" {% if v.id == selected_voice %}selected{% endif %}>{{v.name}} [{{v.lang}}]</option>
                {% endfor %}
                </select>
            </div>
            <button type="submit" class="btn btn-success w-100 fw-bold">Gerar Áudio</button>
        </form>
        {% with messages = get_flashed_messages() %}
        {% if messages %}
            <div class="alert alert-danger mt-3">{{ messages[0] }}</div>
        {% endif %}
        {% endwith %}
        {% if audio_url %}
            <div class="alert alert-success mt-4">
                <h5>Áudio gerado!</h5>
                <audio controls src="{{ audio_url }}"></audio>
                <br>
                <a href="{{ audio_url }}" download="audio.wav" class="btn btn-primary mt-2">Baixar Áudio</a>
            </div>
        {% endif %}
    </div>
</div>
<div class="text-center footer">
    Desenvolvido com Flask e pyttsx3 &middot; <small>Enzo Hideki &copy; {{year}}</small>
</div>
</body>
</html>
'''


def render(**ctx):
    defaults = {
        "audio_url": None,
        "voices": get_voice_options(),
        "year": date.today().year,
        "max_chars": MAX_CHARS,
        "text": "",
        "selected_voice": None,
    }
    defaults.update(ctx)
    return render_template_string(HTML_TEMPLATE, **defaults)


@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "GET":
        return render()

    texto = request.form.get("text", "")
    voice_id = request.form.get("voice") or None
    arquivo = request.files.get("file")

    if arquivo and arquivo.filename:
        if not arquivo.filename.lower().endswith(".txt"):
            flash("Envie apenas arquivos .txt!")
            return render(text=texto, selected_voice=voice_id)
        try:
            texto = arquivo.read().decode("utf-8")
        except UnicodeDecodeError:
            flash("Não consegui ler o arquivo. Salve-o em UTF-8 e tente de novo.")
            return render(selected_voice=voice_id)

    if not texto.strip():
        flash("Por favor, envie um arquivo ou cole algum texto!")
        return render(selected_voice=voice_id)
    if len(texto) > MAX_CHARS:
        flash(f"Texto muito longo: o limite é {MAX_CHARS:,} caracteres.".replace(",", "."))
        return render(text=texto[:MAX_CHARS], selected_voice=voice_id)

    if voice_id and voice_id not in {v["id"] for v in get_voice_options()}:
        voice_id = None

    filename = gerar_audio(texto, voice_id)
    return render(audio_url=f"/audio/{filename}", text=texto, selected_voice=voice_id)


@app.route("/audio/<filename>")
def audio(filename):
    path = os.path.join(AUDIO_DIR, filename)
    if not os.path.isfile(path):
        abort(404)
    return send_from_directory(AUDIO_DIR, filename, mimetype="audio/wav")


if __name__ == "__main__":
    app.run(debug=os.getenv("FLASK_DEBUG") == "1")
