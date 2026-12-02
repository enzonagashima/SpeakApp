# SpeakApp — conversor de texto para áudio

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-3-000000?logo=flask&logoColor=white)
![Bootstrap](https://img.shields.io/badge/Bootstrap-5-7952B3?logo=bootstrap&logoColor=white)

Aplicação web em Flask que transforma texto em fala (TTS) usando as vozes já instaladas no sistema operacional, via `pyttsx3`. Funciona offline: nenhum texto é enviado para serviços externos.

## Funcionalidades

- Cole o texto ou envie um arquivo `.txt` (UTF-8)
- Escolha entre as vozes instaladas no sistema, com o idioma de cada uma
- Ouça o resultado no próprio navegador e baixe o arquivo `.wav`
- Validação de entrada (arquivo inválido, texto vazio, limite de 20.000 caracteres)

## Tecnologias

- **Backend:** Python, Flask, pyttsx3
- **Frontend:** HTML com Jinja2 e Bootstrap 5, tudo em um único `app.py`

## Como rodar

Pré-requisitos: Python 3.10+ e um motor de voz no sistema. Windows (SAPI5) e macOS (NSSpeechSynthesizer) já têm. No Linux, instale o eSpeak:

```bash
sudo apt install espeak-ng
```

Depois:

```bash
git clone https://github.com/enzonagashima/SpeakApp.git
cd SpeakApp
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

Acesse **http://127.0.0.1:5000**.

### Variáveis de ambiente (opcionais)

| Variável      | Uso                                                              |
| ------------- | ---------------------------------------------------------------- |
| `SECRET_KEY`  | Chave de sessão do Flask. Sem ela, uma chave aleatória é gerada. |
| `FLASK_DEBUG` | `1` liga o modo debug.                                           |

## Como funciona

1. O formulário envia o texto (ou o `.txt`) e o ID da voz escolhida.
2. O `pyttsx3` grava o áudio num arquivo com nome aleatório (UUID) numa pasta temporária.
3. A página recarrega com um player apontando para `/audio/<arquivo>` e um botão de download.

## Próximos passos

- Ajuste de velocidade e volume da fala
- Limpeza automática dos áudios antigos
- Conversão para MP3 com `ffmpeg`

---

Feito por [Enzo Hideki](https://github.com/enzonagashima).
