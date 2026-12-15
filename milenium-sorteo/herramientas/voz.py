"""Genera la voz de un video con ElevenLabs (Eleven v4, endpoint con marcas de tiempo).

Uso:  python herramientas/voz.py tele [--ingles] [--semilla N]
- Toma el texto EXACTO del bloque "Texto para ElevenLabs" del video en guiones.md.
- Con --ingles cambia las marcas de emoción en castellano por su equivalente en inglés
  (por si v3 no interpreta alguna).
- Lee ELEVENLABS_API_KEY y ELEVENLABS_VOICE_ID de milenium-sorteo/.env (nunca los imprime).
- Escribe audio/<video>/voz.mp3, audio/<video>/marcas.json (alignment por carácter) y
  audio/<video>/palabras.json (palabras habladas con inicio y fin en segundos, sin las marcas).
"""
import argparse
import base64
import json
import os
import re
import sys
import urllib.error
import urllib.request

RAIZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
TITULOS = {"tele": "## 1 · TELE", "aire": "## 2 · AIRE", "parlante": "## 3 · PARLANTE", "lunch": "## 4 · LUNCH"}
EN = {"susurrando": "whispers", "gritando": "shouting", "indignado": "angry", "indignada": "angry",
      "risas": "laughs", "suspira": "sighs", "orgulloso": "proudly", "decidido": "determined",
      "decidida": "determined", "aliviado": "relieved", "canchero": "playfully"}


def texto_del_guion(video):
    g = open(os.path.join(RAIZ, "guiones.md"), encoding="utf-8").read()
    i = g.index(TITULOS[video])
    j = g.index("### Texto para ElevenLabs", i)
    a = g.index("```", j) + 3
    b = g.index("```", a)
    return g[a:b].strip("\n")


def leer_env():
    env = {}
    for linea in open(os.path.join(RAIZ, ".env"), encoding="utf-8"):
        if "=" in linea and not linea.strip().startswith("#"):
            k, v = linea.strip().split("=", 1)
            env[k.strip()] = v.strip().strip('"').strip("'")
    return env


def palabras(alig):
    """Agrupa el alignment por carácter en palabras habladas (salta lo que está entre corchetes)."""
    chars = alig["characters"]
    ini = alig["character_start_times_seconds"]
    fin = alig["character_end_times_seconds"]
    out, actual, dentro = [], None, False
    for c, a, b in zip(chars, ini, fin):
        if c == "[":
            dentro = True
        if dentro:
            if c == "]":
                dentro = False
            if actual:
                out.append(actual)
                actual = None
            continue
        if c.isspace():
            if actual:
                out.append(actual)
                actual = None
            continue
        if actual is None:
            actual = {"texto": c, "inicio": a, "fin": b}
        else:
            actual["texto"] += c
            actual["fin"] = b
    if actual:
        out.append(actual)
    # solo puntuación suelta (ej. "...") se pega a la palabra anterior
    limpias = []
    for p in out:
        if not re.search(r"\w", p["texto"]) and limpias:
            limpias[-1]["texto"] += p["texto"]
            limpias[-1]["fin"] = p["fin"]
        else:
            limpias.append(p)
    return limpias


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video", choices=list(TITULOS))
    ap.add_argument("--ingles", action="store_true")
    ap.add_argument("--semilla", type=int, default=None)
    ap.add_argument("--estabilidad", type=float, default=0.2)
    ap.add_argument("--velocidad", type=float, default=None)
    ap.add_argument("--sufijo", default="")
    a = ap.parse_args()

    texto = texto_del_guion(a.video)
    if a.ingles:
        texto = re.sub(r"\[([^\]]+)\]", lambda m: f"[{EN.get(m.group(1), m.group(1))}]", texto)
    env = leer_env()
    clave, voz = env.get("ELEVENLABS_API_KEY"), env.get("ELEVENLABS_VOICE_ID")
    if not clave or not voz:
        sys.exit("Faltan ELEVENLABS_API_KEY o ELEVENLABS_VOICE_ID en milenium-sorteo/.env")
    cuerpo = {"text": texto, "model_id": "eleven_v4",
              "voice_settings": {"stability": a.estabilidad, "similarity_boost": 0.75}}
    if a.velocidad:
        cuerpo["voice_settings"]["speed"] = a.velocidad
    if a.semilla is not None:
        cuerpo["seed"] = a.semilla
    req = urllib.request.Request(
        f"https://api.elevenlabs.io/v1/text-to-speech/{voz}/with-timestamps?output_format=mp3_44100_128",
        data=json.dumps(cuerpo).encode("utf-8"),
        headers={"xi-api-key": clave, "Content-Type": "application/json", "Accept": "application/json"},
        method="POST")
    try:
        with urllib.request.urlopen(req, timeout=300) as r:
            res = json.loads(r.read())
    except urllib.error.HTTPError as e:
        sys.exit(f"ElevenLabs respondió {e.code}: {e.read().decode('utf-8', 'replace')[:400]}")
    carpeta = os.path.join(RAIZ, "audio", a.video + a.sufijo)
    os.makedirs(carpeta, exist_ok=True)
    open(os.path.join(carpeta, "voz.mp3"), "wb").write(base64.b64decode(res["audio_base64"]))
    alig = res.get("alignment") or res.get("normalized_alignment")
    json.dump({"texto": texto, "alignment": alig}, open(os.path.join(carpeta, "marcas.json"), "w", encoding="utf-8"),
              ensure_ascii=False)
    pal = palabras(alig)
    json.dump(pal, open(os.path.join(carpeta, "palabras.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"ok {a.video}: {len(texto)} caracteres, {pal[-1]['fin']:.2f} s, {len(pal)} palabras")


if __name__ == "__main__":
    main()
