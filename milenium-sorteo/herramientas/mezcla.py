"""Arma la banda de sonido de cada video: voz + música compuesta por código + efectos sintetizados.

python herramientas/mezcla.py tele
Lee audio/<video>/voz-final.wav, los tiempos de build/<video>-tiempos.json y escribe
audio/<video>/mezcla.wav (estéreo 44,1 kHz) con la música bajando cuando habla la voz.
"""
import json
import math
import os
import subprocess
import sys
import wave

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sintes as S  # noqa: E402

RAIZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
SR = S.SR


def leer(ruta):
    out = subprocess.run(["ffmpeg", "-v", "error", "-i", ruta, "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(out, np.int16).astype(np.float64) / 32768


def fade(x, ini=0.02, fin=0.3):
    n = len(x)
    a, b = int(ini * SR), int(fin * SR)
    e = np.ones(n)
    if a:
        e[:a] = np.linspace(0, 1, a)
    if b and n > b:
        e[-b:] *= np.linspace(1, 0, b)
    return x * (e if x.ndim == 1 else e[:, None])


def recorte(x, d):
    n = int(d * SR)
    if len(x) >= n:
        return x[:n]
    reps = n // len(x) + 1
    return np.concatenate([x] * reps)[:n] if x.ndim == 1 else np.concatenate([x] * reps, axis=0)[:n]


def tele(F, sec, dur, voz_pal):
    m = S.Pista(dur)  # música
    e = S.Pista(dur)  # efectos
    pum = sec(F["PUM"])
    # tensión hasta el rayo, después silencio (solo lluvia) hasta la notificación
    m.poner(fade(S.suspenso(pum + 0.1), 0.3, 0.08), 0, 0.55)
    t_notif = sec(F["S7"])
    m.poner(fade(S.tema_milenium(dur - t_notif + 0.5), 0.6, 0.9), t_notif, 0.55)
    # lluvia: adentro bajita, afuera fuerte
    e.poner(fade(S.lluvia(sec(F["S9"]), 0.8, adentro=True), 0.01, 0.4), 0, 0.35)
    for a, b in ((F["S2"], F["S3"]), (F["S4"], F["S5"])):
        e.poner(fade(S.lluvia(sec(b) - sec(a), 1.2), 0.05, 0.12), sec(a), 0.5)
    e.poner(fade(S.lluvia(sec(F["S10"]) - sec(F["S9"]), 1.0), 0.2, 0.3), sec(F["S9"]), 0.35)
    # la tele: murmullo del estadio hasta que se apaga
    e.poner(fade(S.hinchada_tv(sec(F["PFF"])), 0.2, 0.05), 0, 0.22)
    e.poner(S.trueno(), pum - 0.02, 0.9)
    e.poner(S.zap(), pum + 0.05, 0.45)
    e.poner(S.tele_apagandose(), sec(F["PFF"]), 0.6)
    for k in (6, 18):
        e.poner(S.toc(700), sec(F["S5b"] + k), 0.55)
    gol = S.lp(leer(os.path.join(RAIZ, "audio", "tele", "vecino-gol.mp3")), 900, 4)
    gol = S.reverb(gol, 0.8, 0.3, 1200)
    e.poner(gol, sec(F["S6"]) + 0.05, 0.9, pan=0.5)
    for k in range(2, 30, 2):
        e.poner(S.toc(2600) * 0.5, sec(F["S6"] + k), 0.18, pan=0.5)
    e.poner(S.vibracion(1.7), sec(F["S7"] + 4), 0.45)
    e.poner(S.ding(), sec(F["MEGA"]) - 0.08, 0.5)
    e.poner(S.whoosh(0.5), sec(F["S9"]) - 0.25, 0.35)
    for f in range(F["S9"] + 2, F["TRIUN"], 5):
        e.poner(S.ojota(), sec(f), 0.14, pan=0.2 * (1 if f % 2 else -1))
    e.poner(S.pop(), sec(F["TRIUN"] + 2), 0.45)
    e.poner(S.whoosh(0.45, False), sec(F["S10"]) - 0.2, 0.3)
    e.poner(S.campanita(), sec(F["S10"]) + 0.05, 0.3)
    e.poner(S.papel(0.5), sec(F["S10"]) + 0.15, 0.35)
    e.poner(S.birome(sec(F["S11"]) - sec(F["S10"]) - 0.75), sec(F["S10"] + 20), 0.4)
    e.poner(S.papel(0.35), sec(F["S11"]) + 0.05, 0.3)
    e.poner(S.golpe_suave(), sec(F["S11"] + 16), 0.3)
    e.poner(S.whoosh(0.4), sec(F["FIN"]) - 0.25, 0.3)
    e.poner(S.pop(), sec(F["FIN"]) + 0.15, 0.4)
    e.poner(S.platillo_final(), dur - 1.6, 0.3)
    return m.x, e.x


def aire(F, sec, dur, voz_pal):
    m = S.Pista(dur)
    e = S.Pista(dur)
    # siesta pesada hasta que suena el celu; después la firma de Milenium
    m.poner(fade(S.siesta(sec(F["VIBRA"]) + 0.3), 0.2, 0.4), 0, 0.5)
    m.poner(fade(S.tema_milenium(dur - sec(F["MEGA"]) + 0.3), 0.3, 0.9), sec(F["MEGA"]) - 0.25, 0.55)
    # chicharras toda la parte del living, bajando al llegar al local
    e.poner(fade(S.chicharras(sec(F["S8"])), 0.05, 0.5), 0, 0.22)
    e.poner(fade(S.chicharras(sec(F["S9"]) - sec(F["S8"])), 0.2, 0.3), sec(F["S8"]), 0.3)
    # termómetro: sube y salta el corcho
    e.poner(S.barrido(300, 1400, 0.85) * np.linspace(0, 0.25, int(0.85 * SR)), 0.0, 0.5)
    e.poner(S.pop(), sec(27), 0.8)
    # ventilador a full, frena y "clac"
    e.poner(fade(S.ventilador(sec(F["S3"]), 1.0, 1.0), 0.02, 0.02), 0, 0.3)
    e.poner(fade(S.ventilador(sec(F["CLAC"]) - sec(F["S3"]), 1.0, 0.0), 0.02, 0.05), sec(F["S3"]), 0.3)
    e.poner(S.clac(), sec(F["CLAC"]), 0.7)
    # se derrite
    e.poner(S.derretir(sec(F["S5"]) - sec(F["S4"])), sec(F["S4"]) + 0.1, 0.55)
    e.poner(S.gotitas(sec(F["S5"]) - sec(F["S4"]) - 0.3), sec(F["S4"]) + 0.2, 0.35)
    # Pancho: pasitos, se tira y suspira
    for f in range(F["S5"] + 4, F["ECHA"] - 4, 4):
        e.poner(S.toc(2400) * 0.4, sec(f), 0.12)
    e.poner(S.golpe_suave() + 0, sec(F["ECHA"]), 0.35)
    e.poner(S.gota(0.3), sec(F["ECHA"]) + 0.02, 0.4)
    e.poner(S.suspiro_perro(), sec(F["ECHA"]) + 0.25, 0.6)
    # celu
    e.poner(S.vibracion(1.6), sec(F["VIBRA"]), 0.45)
    e.poner(S.pop() * 0.6, sec(F["VIBRA"] + 7), 0.35)
    e.poner(S.ding(), sec(F["MEGA"]) - 0.08, 0.5)
    # ¡plop! se rearma, goteando, y sale
    e.poner(S.plop(), sec(F["PLOP"]), 0.8)
    e.poner(S.gotitas(sec(F["S8"]) - sec(F["PLOP"])), sec(F["PLOP"]) + 0.15, 0.35)
    for f in range(F["PLOP"] + 16, F["S8"], 5):
        e.poner(S.ojota(), sec(f), 0.22)
    e.poner(S.whoosh(0.5), sec(F["S8"]) - 0.25, 0.35)
    for f in range(F["S8"] + 2, F["TRIUN"], 5):
        e.poner(S.ojota() + 0, sec(f), 0.14, pan=0.2 * (1 if f % 2 else -1))
        e.poner(S.gota(0.7) * 0.3, sec(f) + 0.03, 0.1)
    e.poner(S.pop(), sec(F["TRIUN"] + 2), 0.45)
    e.poner(S.whoosh(0.45, False), sec(F["S9"]) - 0.2, 0.3)
    e.poner(S.campanita(), sec(F["S9"]) + 0.05, 0.3)
    e.poner(S.papel(0.5), sec(F["S9"]) + 0.2, 0.35)
    e.poner(S.birome(sec(F["S10"]) - sec(F["S9"]) - 0.7), sec(F["S9"] + 18), 0.4)
    e.poner(S.papel(0.35), sec(F["S10"]) + 0.05, 0.3)
    e.poner(S.golpe_suave(), sec(F["S10"] + 16), 0.3)
    e.poner(S.whoosh(0.3), sec(F["VENT"]) + 0.05, 0.2)
    e.poner(S.whoosh(0.4), sec(F["FIN"]) - 0.25, 0.3)
    e.poner(S.pop(), sec(F["FIN"]) + 0.15, 0.4)
    e.poner(S.platillo_final(), dur - 1.6, 0.3)
    return m.x, e.x


def comunes_local(e, F, sec, dur, ini, listo):
    e.poner(S.whoosh(0.45, False), sec(ini) - 0.2, 0.3)
    e.poner(S.campanita(), sec(ini) + 0.05, 0.3)
    e.poner(S.papel(0.5), sec(ini) + 0.2, 0.35)
    e.poner(S.birome(max(0.4, sec(listo) - sec(ini) - 0.7)), sec(ini + 18), 0.4)
    e.poner(S.papel(0.35), sec(listo) + 0.05, 0.3)
    e.poner(S.golpe_suave(), sec(listo + 16), 0.3)
    e.poner(S.whoosh(0.4), sec(F["FIN"]) - 0.25, 0.3)
    e.poner(S.pop(), sec(F["FIN"]) + 0.15, 0.4)
    e.poner(S.platillo_final(), dur - 1.6, 0.3)


def parlante(F, sec, dur, voz_pal):
    m = S.Pista(dur)
    e = S.Pista(dur)
    # la cumbia sale del parlantito hasta que se queda sin batería
    off = sec(F["OFF"])
    m.poner(fade(S.parlantito(S.cumbia(off + 0.2)), 0.01, 0.12), 0, 0.75)
    e.poner(S.tutu(), sec(F["TUTU"]), 0.55)
    e.poner(S.apagado(), off - 0.05, 0.6)
    e.poner(fade(S.grillo(sec(F["MEGA"]) - off), 0.3, 0.5), off + 0.2, 0.35)
    e.poner(S.hojita(1.4), sec(F["S5"]) + 0.7, 0.4)
    e.poner(S.vibracion(1.6), sec(F["VIBRA"]), 0.45)
    e.poner(S.ding(), sec(F["MEGA"]) - 0.08, 0.5)
    prox = sec(F["PROX"])
    m.poner(fade(S.tema_milenium(prox - sec(F["MEGA"]) + 0.6), 0.3, 0.6), sec(F["MEGA"]) - 0.25, 0.55)
    # "la próxima, la cumbia no para": vuelve la cumbia hasta el final
    m.poner(fade(S.cumbia(dur - prox + 0.2), 0.4, 0.8), prox - 0.1, 0.5)
    e.poner(S.whoosh(0.5), sec(F["S7"]) - 0.25, 0.35)
    for f in range(F["S7"] + 2, F["TRIUN"], 3):
        e.poner(S.ojota(), sec(f), 0.1, pan=0.3 * (1 if f % 2 else -1))
    e.poner(S.pop(), sec(F["TRIUN"] + 2), 0.45)
    comunes_local(e, F, sec, dur, F["S8"], F["S9"])
    return m.x, e.x


def lunch(F, sec, dur, voz_pal):
    m = S.Pista(dur)
    e = S.Pista(dur)
    s5 = sec(F["S5"])
    m.poner(fade(S.tension(s5 + 0.1), 0.2, 0.05), 0, 0.55)
    e.poner(S.sorbo(), sec(F["S4"] + 14), 0.5)
    # se despierta de golpe
    e.poner(S.whoosh(0.35), s5 - 0.1, 0.5)
    e.poner(S.golpe_suave(), sec(F["S5"] + 9), 0.5)
    e.poner(S.latido(), sec(F["S5"] + 11), 0.6)
    e.poner(fade(S.pajaritos(sec(F["S7"]) - s5), 0.3, 0.3), s5, 0.4)
    e.poner(S.vibracion(1.6), sec(F["VIBRA"]), 0.45)
    e.poner(S.ding(), sec(F["MEGA"]) - 0.08, 0.5)
    m.poner(fade(S.tema_milenium(dur - sec(F["MEGA"]) + 0.3), 0.3, 0.9), sec(F["MEGA"]) - 0.25, 0.55)
    e.poner(S.whoosh(0.5), sec(F["S7"]) - 0.25, 0.35)
    for f in range(F["S7"] + 2, F["TRIUN"], 3):
        e.poner(S.golpe_suave() * 0.5, sec(f), 0.12)
    e.poner(S.pop(), sec(F["TRIUN"] + 2), 0.45)
    comunes_local(e, F, sec, dur, F["S8"], F["S9"])
    return m.x, e.x


VIDEOS = {"tele": tele, "aire": aire, "parlante": parlante, "lunch": lunch}


def escribir(ruta, x):
    x = np.clip(x, -1, 1)
    with wave.open(ruta, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((x * 32767).astype(np.int16).tobytes())


def normalizar(entrada, salida, lufs=-14.0, pico=-1.5):
    """loudnorm de ffmpeg en dos pasadas (lineal): -14 LUFS integrados, pico verdadero -1,5 dB."""
    filtro = f"loudnorm=I={lufs}:TP={pico}:LRA=11"
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", entrada, "-af", filtro + ":print_format=json", "-f", "null", "-"],
                       capture_output=True, text=True)
    txt = r.stderr[r.stderr.rindex("{"):r.stderr.rindex("}") + 1]
    m = json.loads(txt)
    f2 = (f"{filtro}:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}"
          f":measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", entrada, "-af", f2, "-ar", str(SR), salida], check=True)


def main():
    video = sys.argv[1]
    tiempos = json.load(open(os.path.join(RAIZ, "build", f"{video}-tiempos.json")))
    F = tiempos["F"]
    pal0 = json.load(open(os.path.join(RAIZ, "audio", video, "palabras-final.json"), encoding="utf-8"))
    dur = math.ceil((pal0[-1]["fin"] + 0.45) * 30) / 30  # igual que la duración del video en Remotion

    def sec(f):
        return (f - 1) / 30

    voz = leer(os.path.join(RAIZ, "audio", video, "voz-final.wav"))
    pal = json.load(open(os.path.join(RAIZ, "audio", video, "palabras-final.json"), encoding="utf-8"))
    musica, efectos = VIDEOS[video](F, sec, dur, pal)
    n = int(dur * SR)
    musica, efectos = recorte(musica, dur), recorte(efectos, dur)
    v = np.zeros(n)
    v[: min(n, len(voz))] = voz[:n]
    # la voz a -1 dB de pico y la música baja cuando habla (sidechain simple)
    v = v / (np.max(np.abs(v)) + 1e-9) * 0.89
    ventana = int(0.05 * SR)
    envv = np.sqrt(np.convolve(v ** 2, np.ones(ventana) / ventana, mode="same"))
    envv = S.lp(envv, 4)
    duck = 1 - 0.55 * np.clip(envv / 0.06, 0, 1)
    musica = musica * duck[:, None]
    mezcla = np.stack([v, v], axis=1) + musica + efectos
    # nivel: RMS de la mezcla en voz ~ -16 dBFS y limitador suave
    rms = np.sqrt(np.mean(mezcla[envv > 0.02] ** 2)) if np.any(envv > 0.02) else 0.1
    mezcla *= 10 ** (-16 / 20) / rms
    mezcla = np.tanh(mezcla * 1.1) / np.tanh(1.1) * 0.95
    # fundido de salida corto
    k = int(0.25 * SR)
    mezcla[-k:] *= np.linspace(1, 0, k)[:, None]
    ruta = os.path.join(RAIZ, "audio", video, "mezcla.wav")
    tmp = ruta.replace(".wav", "-tmp.wav")
    escribir(tmp, mezcla * 0.7)
    normalizar(tmp, ruta)
    os.remove(tmp)
    escribir(os.path.join(RAIZ, "audio", video, "solo-musica.wav"), musica * 0.8)
    print(f"ok {ruta} ({dur:.2f} s)")


if __name__ == "__main__":
    main()
