"""Acorta los silencios entre palabras de la voz y, si hace falta, saca la frase recortable.

Uso: python herramientas/recortar_voz.py tele [--pausa 0.22] [--sacar "Rubén ni respira."] [--tempo 1.0]
- Lee audio/<video>/voz.mp3 y palabras.json.
- Solo acorta tramos que de verdad son silencio (energía baja); risas y respiraciones con sonido quedan.
- --sacar: texto de la frase a quitar (palabras consecutivas exactas), se corta su audio.
- --tempo: acelera sin cambiar el tono (atempo de ffmpeg), si hiciera falta.
- Escribe audio/<video>/voz-final.wav y palabras-final.json (tiempos ya corridos).
"""
import argparse
import json
import os
import subprocess
import wave

import numpy as np

RAIZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
SR = 44100


def leer(ruta):
    out = subprocess.run(["ffmpeg", "-v", "error", "-i", ruta, "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(out, np.int16).astype(np.float32) / 32768


def norm(t):
    return "".join(c for c in t.lower() if c.isalnum())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video")
    ap.add_argument("--pausa", type=float, default=0.22, help="silencio que queda entre frases")
    ap.add_argument("--pausa-corta", type=float, default=0.08, help="silencio máximo dentro de una frase")
    ap.add_argument("--sacar", action="append", default=[])
    ap.add_argument("--tempo", type=float, default=1.0)
    a = ap.parse_args()
    carpeta = os.path.join(RAIZ, "audio", a.video)
    x = leer(os.path.join(carpeta, "voz.mp3"))
    pal = json.load(open(os.path.join(carpeta, "palabras.json"), encoding="utf-8"))

    # energía en ventanas de 10 ms
    hop = SR // 100
    rms = np.sqrt(np.convolve(x ** 2, np.ones(hop) / hop, mode="same"))[::hop]
    umbral = max(0.006, np.percentile(rms, 20) * 2.5)

    # 1) quitar frases recortables: marcar sus palabras
    quitar = []
    for frase in a.sacar:
        objetivo = [norm(w) for w in frase.split()]
        for i in range(len(pal) - len(objetivo) + 1):
            if [norm(p["texto"]) for p in pal[i:i + len(objetivo)]] == objetivo:
                ini = pal[i]["inicio"] - 0.02
                fin = pal[i + len(objetivo) - 1]["fin"] + 0.02
                quitar.append((ini, fin, i, i + len(objetivo)))
                break
        else:
            raise SystemExit(f"No encontré la frase a sacar: {frase}")
    fuera = set()
    for _, _, i, j in quitar:
        fuera.update(range(i, j))

    # 2) cortes: cada tramo de silencio real (energía < -45 dB) más largo que la pausa se acorta.
    #    Los tiempos de ElevenLabs estiran las palabras sobre el silencio, por eso se mira el audio.
    cortes = [(ini, fin) for ini, fin, _, _ in quitar]
    db = 20 * np.log10(rms + 1e-6)
    sil = list(db < -45) + [False]
    run0 = None
    for k, s_ in enumerate(sil):
        if s_ and run0 is None:
            run0 = k
        if not s_ and run0 is not None:
            t0, t1 = run0 / 100, k / 100
            run0 = None
            if any(c0 <= t0 <= c1 or c0 <= t1 <= c1 for c0, c1 in cortes):
                continue
            if t0 < 0.05:  # silencio del principio: casi todo afuera
                if t1 > 0.06:
                    cortes.append((0.0, t1 - 0.04))
                continue
            # frase terminada (silencio largo) o pausa corta dentro de la frase
            deja = a.pausa if t1 - t0 > 0.35 else min(t1 - t0, a.pausa_corta)
            if t1 - t0 > deja + 0.03:
                cortes.append((t0 + deja / 2, t1 - deja / 2))
    cortes.sort()

    # 3) armar audio con fundidos cortos en cada corte y mapa de tiempos
    fade = int(0.008 * SR)
    trozos, mapa, t_out, t_in = [], [], 0.0, 0.0
    for c0, c1 in cortes + [(len(x) / SR, len(x) / SR)]:
        seg = x[int(t_in * SR):int(c0 * SR)].copy()
        if len(seg) > 2 * fade:
            seg[:fade] *= np.linspace(0, 1, fade)
            seg[-fade:] *= np.linspace(1, 0, fade)
        mapa.append((t_in, c0, t_out))
        trozos.append(seg)
        t_out += len(seg) / SR
        t_in = c1
    y = np.concatenate(trozos)

    def nuevo(t):
        for i0, i1, o in mapa:
            if i0 - 1e-6 <= t <= i1 + 1e-6:
                return o + (t - i0)
        # cae en un corte: al inicio del trozo siguiente
        for i0, i1, o in mapa:
            if t < i0:
                return o
        return t_out

    salida = []
    for k, p in enumerate(pal):
        if k in fuera:
            continue
        salida.append({"texto": p["texto"], "inicio": round(nuevo(p["inicio"]) / a.tempo, 3),
                       "fin": round(nuevo(p["fin"]) / a.tempo, 3)})

    tmp = os.path.join(carpeta, "_tmp.wav")
    with wave.open(tmp, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((np.clip(y, -1, 1) * 32767).astype(np.int16).tobytes())
    filtro = ["-af", f"atempo={a.tempo}"] if abs(a.tempo - 1) > 1e-3 else []
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp, *filtro, os.path.join(carpeta, "voz-final.wav")], check=True)
    os.remove(tmp)
    json.dump(salida, open(os.path.join(carpeta, "palabras-final.json"), "w", encoding="utf-8"), ensure_ascii=False,
              indent=1)
    dur = len(y) / SR / a.tempo
    print(f"{a.video}: {len(x) / SR:.2f} s → {dur:.2f} s ({len(cortes)} cortes, tempo {a.tempo})")


if __name__ == "__main__":
    main()
