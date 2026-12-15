"""Mide cómo "suena" una locución: ritmo, pausas, rango de tono y dinámica.

python herramientas/analizar_voz.py archivo1 [archivo2 ...]
Sirve para comparar una voz generada con la del video de referencia.
"""
import subprocess
import sys

import numpy as np
import parselmouth

SR = 44100


def cargar(ruta):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", ruta, "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.int16).astype(np.float64) / 32768


def medir(ruta):
    x = cargar(ruta)
    snd = parselmouth.Sound(x, SR)
    p = snd.to_pitch(time_step=0.01, pitch_floor=70, pitch_ceiling=500)
    f0 = p.selected_array["frequency"]
    voz = f0[f0 > 0]
    st = 12 * np.log2(voz / np.median(voz))
    # energía en ventanas de 10 ms
    v = int(0.01 * SR)
    n = len(x) // v
    e = 20 * np.log10(np.sqrt((x[: n * v].reshape(n, v) ** 2).mean(1)) + 1e-9)
    habla = e > (e.max() - 35)
    # sílabas aproximadas: picos de intensidad
    it = snd.to_intensity(time_step=0.01)
    iv = it.values[0]
    picos = sum(1 for i in range(1, len(iv) - 1) if iv[i] > iv[i - 1] and iv[i] >= iv[i + 1] and iv[i] > iv.max() - 18)
    dur_habla = habla.sum() * 0.01
    ev = e[habla]
    return {
        "dur_s": round(len(x) / SR, 2),
        "silabas_por_s": round(picos / max(dur_habla, 0.1), 2),
        "habla_%": round(100 * habla.mean(), 1),
        "tono_mediana_Hz": round(float(np.median(voz)), 1),
        "rango_tono_st (p5-p95)": round(float(np.percentile(st, 95) - np.percentile(st, 5)), 2),
        "variacion_tono_st (desv)": round(float(st.std()), 2),
        "dinamica_dB (p10-p95)": round(float(np.percentile(ev, 95) - np.percentile(ev, 10)), 2),
        "picos_fuertes_por_s": round(float(((ev > np.percentile(ev, 90)).sum() * 0.01) / max(dur_habla, 0.1)), 3),
    }


if __name__ == "__main__":
    filas = {r: medir(r) for r in sys.argv[1:]}
    claves = list(next(iter(filas.values())).keys())
    ancho = max(len(r.split("/")[-1]) for r in filas) + 2
    print("".ljust(ancho) + " | ".join(k for k in claves))
    for r, m in filas.items():
        print(r.split("/")[-1].ljust(ancho) + " | ".join(str(m[k]).rjust(len(k)) for k in claves))
