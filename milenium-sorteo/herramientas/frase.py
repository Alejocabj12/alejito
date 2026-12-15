"""Genera una frase suelta con la misma voz (Eleven v4) para un efecto: ej. el "¡GOOOL!" del vecino.

python herramientas/frase.py tele vecino-gol "[shouting] ¡GOOOOOOOOL!"
→ audio/tele/vecino-gol.mp3
"""
import base64
import json
import os
import sys
import urllib.error
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from voz import RAIZ, leer_env  # noqa: E402

video, nombre, texto = sys.argv[1], sys.argv[2], sys.argv[3]
env = leer_env()
req = urllib.request.Request(
    f"https://api.elevenlabs.io/v1/text-to-speech/{env['ELEVENLABS_VOICE_ID']}/with-timestamps?output_format=mp3_44100_128",
    data=json.dumps({"text": texto, "model_id": "eleven_v4",
                     "voice_settings": {"stability": 0.2, "similarity_boost": 0.75}}).encode("utf-8"),
    headers={"xi-api-key": env["ELEVENLABS_API_KEY"], "Content-Type": "application/json"}, method="POST")
try:
    with urllib.request.urlopen(req, timeout=120) as r:
        res = json.loads(r.read())
except urllib.error.HTTPError as e:
    sys.exit(f"ElevenLabs respondió {e.code}: {e.read().decode('utf-8', 'replace')[:300]}")
ruta = os.path.join(RAIZ, "audio", video, nombre + ".mp3")
open(ruta, "wb").write(base64.b64decode(res["audio_base64"]))
print("ok", ruta)
