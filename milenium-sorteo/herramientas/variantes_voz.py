"""Genera el mismo texto con distintas configuraciones de ElevenLabs para comparar el énfasis.

python herramientas/variantes_voz.py  → audio/muestras-voz/ref/*.mp3
"""
import base64
import json
import os
import sys
import urllib.error
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from voz import RAIZ, leer_env  # noqa: E402

VOZ = "Agustín - Fast and Energetic"
PLANO = ("Todavía no sacaste la llave y aparece el primero. Chaleco flúo roñoso, trapo en mano. "
         "Te lo cuido, maestro. Cinco lucas por adelantado. Es una calle pública, hermano, no el valet del Alvear. "
         "Hacés diez metros y sale otro de atrás de un contenedor. Amigo, esta cuadra la manejo yo. "
         "¿Qué sos, un gil? Tirame algo. Te ahorraste cinco lucas. El chapista te pide doscientas. "
         "La concha de la lora.")
DIRIGIDO = ("Todavía no sacaste la llave y aparece el primero. Chaleco flúo roñoso, trapo en mano. "
            "[sarcastic] Te lo cuido, maestro. Cinco lucas por adelantado. "
            "[frustrated] ¡Es una calle PÚBLICA, hermano, no el valet del Alvear! "
            "Hacés diez metros y sale otro de atrás de un contenedor. "
            "[mischievously] Amigo, esta cuadra la manejo YO. ¿Qué sos, un gil? Tirame algo. "
            "Te ahorraste cinco lucas... El chapista te pide DOSCIENTAS. "
            "[shouting] ¡La concha de la lora!")
VARIANTES = [
    ("A-v3-estab050", "eleven_v3", 0.5, PLANO),
    ("B-v3-estab000", "eleven_v3", 0.0, PLANO),
    ("C-v4-estab050", "eleven_v4", 0.5, PLANO),
    ("D-v4-estab020", "eleven_v4", 0.2, PLANO),
    ("E-v4-estab020-dirigido", "eleven_v4", 0.2, DIRIGIDO),
    ("F-v3-estab000-dirigido", "eleven_v3", 0.0, DIRIGIDO),
]


def main():
    e = leer_env()
    k = e["ELEVENLABS_API_KEY"]
    voces = json.loads(urllib.request.urlopen(urllib.request.Request(
        "https://api.elevenlabs.io/v2/voices?page_size=100", headers={"xi-api-key": k})).read())["voices"]
    vid = next(v["voice_id"] for v in voces if v["name"] == VOZ)
    out = os.path.join(RAIZ, "audio", "muestras-voz", "ref")
    os.makedirs(out, exist_ok=True)
    for nombre, modelo, estab, texto in VARIANTES:
        if len(sys.argv) > 1 and nombre[0] not in sys.argv[1]:
            continue
        cuerpo = {"text": texto, "model_id": modelo, "voice_settings": {"stability": estab, "similarity_boost": 0.75}}
        url = f"https://api.elevenlabs.io/v1/text-to-speech/{vid}/with-timestamps?output_format=mp3_44100_128"
        req = urllib.request.Request(url, data=json.dumps(cuerpo).encode(),
                                     headers={"xi-api-key": k, "Content-Type": "application/json"})
        try:
            d = json.loads(urllib.request.urlopen(req).read())
        except urllib.error.HTTPError as err:
            print(nombre, "ERROR", err.code, err.read()[:300])
            continue
        open(os.path.join(out, nombre + ".mp3"), "wb").write(base64.b64decode(d["audio_base64"]))
        tiene_ts = bool(d.get("alignment") or d.get("normalized_alignment"))
        print(nombre, "ok · timestamps:", tiene_ts)


if __name__ == "__main__":
    main()
