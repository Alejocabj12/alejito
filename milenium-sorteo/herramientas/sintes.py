"""Sintetizador mínimo (numpy) para la música y los efectos de los 4 videos.

Todo el sonido sale de acá: osciladores, ruido filtrado y envolventes. No se usa ningún tema ni
muestra de terceros (ver audio/LICENCIAS.md).
"""
import numpy as np
from scipy import signal

SR = 44100
rng = np.random.default_rng(7)


def t(d):
    return np.arange(int(d * SR)) / SR


def nota(n):
    """Nombre de nota ('A4', 'C#3', 'Bb2') → Hz."""
    nombres = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}
    base = nombres[n[0]]
    i = 1
    if n[i:i + 1] == "#":
        base += 1
        i += 1
    elif n[i:i + 1] == "b":
        base -= 1
        i += 1
    octava = int(n[i:])
    midi = 12 * (octava + 1) + base
    return 440 * 2 ** ((midi - 69) / 12)


def env(n, a=0.005, d=0.1, s=0.0, r=0.05, sustain_len=None):
    """ADSR en muestras para una nota de n muestras."""
    a_, d_, r_ = int(a * SR), int(d * SR), int(r * SR)
    e = np.zeros(n)
    a_ = min(a_, n)
    e[:a_] = np.linspace(0, 1, a_, endpoint=False) if a_ else 1
    k = a_
    dd = min(d_, n - k)
    e[k:k + dd] = np.linspace(1, s, dd, endpoint=False) if dd > 0 else 0
    k += dd
    e[k:] = s
    if r_ and n > r_:
        e[-r_:] *= np.linspace(1, 0, r_)
    return e


def lp(x, fc, orden=2):
    b, a = signal.butter(orden, min(fc / (SR / 2), 0.99), "low")
    return signal.lfilter(b, a, x)


def hp(x, fc, orden=2):
    b, a = signal.butter(orden, min(fc / (SR / 2), 0.99), "high")
    return signal.lfilter(b, a, x)


def bp(x, f1, f2, orden=2):
    b, a = signal.butter(orden, [f1 / (SR / 2), min(f2 / (SR / 2), 0.99)], "band")
    return signal.lfilter(b, a, x)


def ruido(d):
    return rng.standard_normal(int(d * SR))


def rosa(d):
    w = ruido(d)
    b = [0.049922035, -0.095993537, 0.050612699, -0.004408786]
    a = [1, -2.494956002, 2.017265875, -0.522189400]
    return signal.lfilter(b, a, w) * 3


def saw(f, d, armonicos=20):
    tt = t(d)
    x = np.zeros_like(tt)
    for k in range(1, armonicos + 1):
        if f * k > SR / 2.2:
            break
        x += np.sin(2 * np.pi * f * k * tt) / k
    return x * 0.6


def cuadrada(f, d, armonicos=15):
    tt = t(d)
    x = np.zeros_like(tt)
    for k in range(1, armonicos * 2, 2):
        if f * k > SR / 2.2:
            break
        x += np.sin(2 * np.pi * f * k * tt) / k
    return x * 0.7


def seno(f, d, fase=0.0):
    return np.sin(2 * np.pi * f * t(d) + fase)


def barrido(f0, f1, d, curva="exp"):
    tt = t(d)
    if curva == "exp":
        fr = f0 * (f1 / f0) ** (tt / d)
    else:
        fr = f0 + (f1 - f0) * tt / d
    return np.sin(2 * np.pi * np.cumsum(fr) / SR)


def reverb(x, largo=1.2, mezcla=0.25, brillo=4000):
    ir = rosa(largo) * np.exp(-np.linspace(0, 6, int(largo * SR)))
    ir = lp(ir, brillo)
    ir /= np.sqrt(np.sum(ir ** 2)) + 1e-9
    mojado = signal.fftconvolve(x, ir)[: len(x)]
    return x * (1 - mezcla) + mojado * mezcla


class Pista:
    """Línea de tiempo estéreo donde se suman sonidos en segundos."""

    def __init__(self, dur):
        self.x = np.zeros((int(dur * SR) + SR, 2))

    def poner(self, s, en, vol=1.0, pan=0.0):
        if s.ndim == 1:
            izq, der = np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)
            s = np.stack([s * izq * 1.41, s * der * 1.41], axis=1)
        i = int(en * SR)
        if i < 0:
            s = s[-i:]
            i = 0
        n = min(len(s), len(self.x) - i)
        if n > 0:
            self.x[i:i + n] += s[:n] * vol


# ------------------------------------------------------------------ instrumentos
def kick(d=0.35):
    tt = t(d)
    f = 50 + 110 * np.exp(-tt * 30)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 9)


def caja(d=0.2):
    tt = t(d)
    return (bp(ruido(d), 1500, 7000) * 0.6 + np.sin(2 * np.pi * 190 * tt) * 0.5) * np.exp(-tt * 22)


def hihat(d=0.05):
    return hp(ruido(d), 7000) * np.exp(-t(d) * 70) * 0.5


def shaker(d=0.09):
    tt = t(d)
    return bp(ruido(d), 4000, 12000) * np.sin(np.pi * tt / d) ** 2 * 0.5


def guiro(d=0.16):
    """Raspado de güiro: ruido con pulsos rápidos."""
    tt = t(d)
    pulsos = (np.sin(2 * np.pi * 55 * tt) > 0.6).astype(float)
    return bp(ruido(d), 2500, 9000) * pulsos * np.sin(np.pi * tt / d) * 0.6


def conga(f=200, d=0.25):
    tt = t(d)
    fr = f * (1 + 0.4 * np.exp(-tt * 40))
    return np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-tt * 14)


def pluck(f, d=0.5, brillo=0.5):
    """Cuerda pulsada (Karplus-Strong)."""
    n = int(d * SR)
    p = max(2, int(SR / f))
    buf = rng.uniform(-1, 1, p)
    buf = lp(buf, 1500 + 6000 * brillo)
    out = np.zeros(n)
    for i in range(n):
        out[i] = buf[i % p]
        buf[i % p] = 0.5 * (buf[i % p] + buf[(i + 1) % p]) * 0.996
    return out


def marimba(f, d=0.45):
    tt = t(d)
    return (np.sin(2 * np.pi * f * tt) + 0.25 * np.sin(2 * np.pi * f * 4 * tt) * np.exp(-tt * 30)) * np.exp(-tt * 7)


def bajo(f, d=0.4):
    tt = t(d)
    x = np.sin(2 * np.pi * f * tt) + 0.3 * lp(saw(f, d, 8), 600)
    return x * env(len(tt), 0.005, 0.15, 0.55, 0.05)


def silbido(f, d, vibrato=5.5):
    tt = t(d)
    fr = f * (1 + 0.012 * np.sin(2 * np.pi * vibrato * tt) * np.clip(tt * 3, 0, 1))
    x = np.sin(2 * np.pi * np.cumsum(fr) / SR) + 0.04 * ruido(d)
    return x * env(len(tt), 0.03, 0.1, 0.8, 0.08)


def acordeon(f, d):
    """Sonido tipo acordeón: dos cuadradas levemente desafinadas, filtradas, con trémolo."""
    tt = t(d)
    x = cuadrada(f, d, 10) + cuadrada(f * 1.004, d, 10) + 0.5 * cuadrada(f * 2, d, 6)
    x = lp(x, 3000) * (1 + 0.12 * np.sin(2 * np.pi * 6 * tt))
    return x * env(len(tt), 0.02, 0.1, 0.8, 0.06) * 0.35


def pad(fs, d):
    x = sum(lp(saw(f, d, 12) + saw(f * 1.006, d, 12), 1400) for f in fs)
    return x * env(int(d * SR), 0.4, 0.2, 0.9, 0.5) / len(fs)


# ------------------------------------------------------------------ efectos
def lluvia(d, intensidad=1.0, adentro=False):
    x = lp(rosa(d), 5000 if not adentro else 1500) * 0.35
    gotas = np.zeros(int(d * SR))
    for _ in range(int(d * 60 * intensidad)):
        i = rng.integers(0, len(gotas) - 800)
        g = bp(ruido(0.015), 2000, 6000) * np.exp(-t(0.015) * 300)
        gotas[i:i + len(g)] += g * rng.uniform(0.1, 0.5)
    if adentro:
        gotas = lp(gotas, 1800)
    return (x + gotas) * intensidad


def trueno(d=3.5):
    tt = t(d)
    crack = hp(ruido(0.25), 800) * np.exp(-t(0.25) * 18)
    rumble = lp(rosa(d), 180) * (np.exp(-tt * 1.2) * (1 + 0.6 * np.sin(2 * np.pi * 1.7 * tt)))
    x = rumble * 1.4
    x[: len(crack)] += crack * 1.2
    return x


def zap(d=0.7):
    tt = t(d)
    buzz = cuadrada(60, d, 30) * (rng.uniform(0.3, 1, len(tt)) > 0.5)
    return hp(buzz, 200) * np.exp(-tt * 4) * 0.5 + hp(ruido(d), 3000) * np.exp(-tt * 12) * 0.4


def tele_apagandose():
    a = barrido(2400, 150, 0.45) * np.exp(-t(0.45) * 4) * 0.35
    click = hp(ruido(0.02), 1000) * 0.6
    est = hp(ruido(0.8), 2000) * np.exp(-t(0.8) * 6) * 0.2
    x = np.zeros(int(0.9 * SR))
    x[: len(a)] += a
    x[: len(click)] += click
    x[: len(est)] += est
    return x


def hinchada_tv(d):
    """Murmullo de estadio por el parlante de una tele (ruido rosa con olas), sin cantos."""
    tt = t(d)
    x = bp(rosa(d), 300, 2500) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.3 * tt) ** 2)
    return x * 0.5


def toc(f=900):
    tt = t(0.12)
    return (np.sin(2 * np.pi * f * tt) * 0.5 + bp(ruido(0.12), 500, 3000) * 0.5) * np.exp(-tt * 45)


def vibracion(d=1.6):
    tt = t(d)
    on = ((tt % 0.55) < 0.32).astype(float)
    on = lp(on, 60)
    return (cuadrada(170, d, 4) * 0.5 + seno(85, d) * 0.5) * on * 0.6


def ding():
    tt = t(1.0)
    return (np.sin(2 * np.pi * 1318 * tt) + 0.5 * np.sin(2 * np.pi * 1975 * tt) + 0.3 * np.sin(
        2 * np.pi * 2637 * tt)) * np.exp(-tt * 5) * 0.35


def campanita():
    tt = t(1.4)
    return sum(np.sin(2 * np.pi * f * tt) * a for f, a in ((2093, 0.5), (3136, 0.3), (4186, 0.2))) * np.exp(-tt * 3.5) * 0.4


def whoosh(d=0.5, sube=True):
    tt = t(d)
    x = ruido(d)
    out = np.zeros_like(x)
    pasos = 24
    for k in range(pasos):
        a, b = int(k * len(x) / pasos), int((k + 1) * len(x) / pasos)
        fc = 400 + 4000 * ((k / pasos) if sube else (1 - k / pasos))
        out[a:b] = bp(x[a:b], fc * 0.7, fc * 1.3)
    return out * np.sin(np.pi * tt / d) ** 1.5 * 0.7


def pop():
    tt = t(0.12)
    return np.sin(2 * np.pi * (300 + 900 * np.exp(-tt * 40)) * tt) * np.exp(-tt * 30) * 0.6


def ojota(f=1):
    tt = t(0.08)
    return bp(ruido(0.08), 600, 3500) * np.exp(-tt * 60) * 0.6 + np.sin(2 * np.pi * 220 * tt) * np.exp(-tt * 80) * 0.3


def papel(d=0.4):
    tt = t(d)
    x = bp(ruido(d), 2000, 9000) * (rng.uniform(0, 1, len(tt)) ** 6)
    return lp(x, 9000) * np.sin(np.pi * tt / d) * 1.4


def birome(d=1.5):
    tt = t(d)
    trazos = (np.sin(2 * np.pi * 3.2 * tt) > -0.2).astype(float)
    x = bp(ruido(d), 1500, 6000) * trazos * (0.6 + 0.4 * np.sin(2 * np.pi * 9 * tt))
    return lp(x, 6000) * 0.35


def golpe_suave():
    tt = t(0.2)
    return lp(ruido(0.2), 400) * np.exp(-tt * 30) * 0.8 + np.sin(2 * np.pi * 120 * tt) * np.exp(-tt * 25) * 0.5


def latido():
    tt = t(0.5)
    a = np.sin(2 * np.pi * 55 * tt) * np.exp(-tt * 18)
    b = np.zeros_like(tt)
    k = int(0.16 * SR)
    b[k:] = a[: len(tt) - k] * 0.7
    return lp(a + b, 200)


def grillo(d=2.0):
    tt = t(d)
    chirp = ((tt % 0.5) < 0.12).astype(float) * (np.sin(2 * np.pi * 30 * tt) > 0)
    return np.sin(2 * np.pi * 4300 * tt) * lp(chirp.astype(float), 300) * 0.25


def platillo_final():
    tt = t(1.6)
    return hp(ruido(1.6), 5000) * np.exp(-tt * 3) * 0.3


# ------------------------------------------------------------------ temas
def tema_milenium(dur, bpm=116, vol=1.0, tonica="F"):
    """Tema alegre propio para el tramo de la notificación al cierre (igual en los 4, como firma)."""
    beat = 60 / bpm
    p = Pista(dur)
    # progresión I - V - vi - IV en F: F, C, Dm, Bb
    acordes = {"F": ["F3", "A3", "C4"], "C": ["C3", "E3", "G3"], "Dm": ["D3", "F3", "A3"], "Bb": ["Bb2", "D3", "F3"]}
    raiz = {"F": "F2", "C": "C2", "Dm": "D2", "Bb": "Bb1"}
    prog = ["F", "C", "Dm", "Bb"]
    melodia = [("C5", 1), ("A4", 0.5), ("C5", 0.5), ("D5", 1), ("C5", 1),
               ("G4", 1), ("A4", 0.5), ("Bb4", 0.5), ("C5", 2),
               ("D5", 1), ("C5", 0.5), ("A4", 0.5), ("F4", 1), ("A4", 1),
               ("Bb4", 1), ("A4", 0.5), ("G4", 0.5), ("F4", 2)]
    compases = int(dur / (4 * beat)) + 1
    for c in range(compases):
        ac = prog[c % 4]
        t0 = c * 4 * beat
        # bajo
        for b, largo in ((0, 1.4), (1.5, 0.5), (2, 1.4), (3.5, 0.5)):
            f = nota(raiz[ac]) * (2 if b in (1.5, 3.5) else 1)
            p.poner(bajo(f, largo * beat), t0 + b * beat, 0.5)
        # arpegio de marimba en corcheas
        for k in range(8):
            f = nota(acordes[ac][[0, 1, 2, 1][k % 4]]) * 2
            p.poner(marimba(f, 0.4), t0 + k * beat / 2, 0.22, pan=-0.3 + 0.2 * (k % 2))
        # batería
        for b in range(4):
            p.poner(kick(), t0 + b * beat, 0.5 if b in (0, 2) else 0.25)
            if b in (1, 3):
                p.poner(caja(), t0 + b * beat, 0.3)
            for h in range(2):
                p.poner(shaker(), t0 + (b + h / 2) * beat, 0.18, pan=0.4)
    # melodía silbada
    tt0 = 0.0
    while tt0 < dur:
        for n, largo in melodia:
            if tt0 >= dur:
                break
            p.poner(silbido(nota(n), largo * beat * 0.95), tt0, 0.16, pan=0.15)
            tt0 += largo * beat
    x = p.x
    x = np.stack([reverb(x[:, 0], 1.0, 0.18), reverb(x[:, 1], 1.0, 0.18)], axis=1)
    return x * vol


def suspenso(dur, acelera_hasta=None):
    """Tensión: drone grave, trémolo y latidos que se aceleran."""
    p = Pista(dur)
    tt = t(dur)
    drone = lp(saw(nota("A1"), dur, 10) + saw(nota("Bb1"), dur, 10), 300) * 0.35
    trem = lp(saw(nota("E3"), dur, 12) + saw(nota("F3"), dur, 12), 1200) * (0.5 + 0.5 * np.sin(2 * np.pi * 9 * tt)) * 0.12
    cresc = np.linspace(0.4, 1.0, len(tt))
    p.poner((drone + trem) * cresc, 0)
    f = 0.0
    periodo = 0.85
    while f < dur - 0.3:
        p.poner(latido(), f, 0.9)
        f += periodo
        periodo = max(0.38, periodo * 0.9)
    return p.x


def cumbia(dur, bpm=96, vol=1.0):
    """Cumbia original compuesta por código: güiro, congas, bajo en tumbao y melodía de acordeón."""
    beat = 60 / bpm
    p = Pista(dur)
    prog = [("Am", ["A3", "C4", "E4"], "A1"), ("G", ["G3", "B3", "D4"], "G1"), ("F", ["F3", "A3", "C4"], "F1"),
            ("E", ["E3", "G#3", "B3"], "E1")]
    melodia = [("E5", 0.5), ("E5", 0.5), ("D5", 0.5), ("C5", 0.5), ("B4", 1), ("A4", 1),
               ("D5", 0.5), ("D5", 0.5), ("C5", 0.5), ("B4", 0.5), ("A4", 1), ("G4", 1),
               ("C5", 0.5), ("C5", 0.5), ("B4", 0.5), ("A4", 0.5), ("G4", 1), ("F4", 1),
               ("E4", 0.5), ("G#4", 0.5), ("B4", 0.5), ("D5", 0.5), ("C5", 1), ("B4", 1)]
    compases = int(dur / (4 * beat)) + 1
    for c in range(compases):
        nombre, notas, r = prog[c % 4]
        t0 = c * 4 * beat
        # güiro: larga-corta-corta
        for b in range(4):
            p.poner(guiro(beat * 0.45), t0 + b * beat, 0.35, pan=0.35)
            p.poner(guiro(beat * 0.2), t0 + (b + 0.5) * beat, 0.25, pan=0.35)
            p.poner(guiro(beat * 0.2), t0 + (b + 0.75) * beat, 0.25, pan=0.35)
        # congas
        for b, f in ((0.5, 260), (1.5, 200), (2.5, 260), (3, 330), (3.5, 200)):
            p.poner(conga(f), t0 + b * beat, 0.35, pan=-0.35)
        # bajo tumbao (raíz y quinta)
        quinta = nota(r) * 1.5
        for b, f, largo in ((0, nota(r), 1.0), (1.5, quinta, 0.5), (2, nota(r), 1.0), (3.5, quinta, 0.5)):
            p.poner(bajo(f, largo * beat), t0 + b * beat, 0.55)
        # acordes de acordeón a contratiempo
        for b in (0.5, 1.5, 2.5, 3.5):
            for n in notas:
                p.poner(acordeon(nota(n), beat * 0.35), t0 + b * beat, 0.09)
        p.poner(kick(), t0, 0.3)
        p.poner(kick(), t0 + 2 * beat, 0.3)
    tt0 = 0.0
    while tt0 < dur:
        for n, largo in melodia:
            if tt0 >= dur:
                break
            p.poner(acordeon(nota(n), largo * beat * 0.9), tt0, 0.3, pan=0.1)
            tt0 += largo * beat
    x = p.x
    return np.stack([reverb(x[:, 0], 0.8, 0.15), reverb(x[:, 1], 0.8, 0.15)], axis=1) * vol


# ------------------------------------------------------------------ efectos del AIRE
def chicharras(d=4.0):
    """Chicharras de la siesta: ruido agudo pulsado muy rápido, con oleadas."""
    tt = t(d)
    x = bp(ruido(d), 4500, 7500)
    pulso = 0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 48 * tt))
    ola = 0.55 + 0.45 * np.sin(2 * np.pi * 0.35 * tt + 1.0)
    return lp(x * lp(pulso, 400), 8000) * ola * 0.5


def ventilador(d, vel_ini=1.0, vel_fin=0.0):
    """Motor + aire del ventilador; la velocidad baja de vel_ini a vel_fin (1 = a full)."""
    tt = t(d)
    v = np.linspace(vel_ini, vel_fin, len(tt)) ** 1.4
    f = 95 * (0.3 + 0.7 * v)
    motor = np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.4 * np.sin(2 * np.pi * np.cumsum(f * 2) / SR)
    aspas = 1 + 0.35 * np.sin(2 * np.pi * np.cumsum(f * 0.25) / SR)
    aire = lp(ruido(d), 1800) * aspas
    return (motor * 0.25 + aire * 0.6) * v


def clac():
    tt = t(0.25)
    a = bp(ruido(0.25), 1200, 5000) * np.exp(-tt * 70)
    b = np.zeros_like(tt)
    k = int(0.06 * SR)
    b[k:] = (bp(ruido(0.25), 300, 2000) * np.exp(-tt * 50))[: len(tt) - k]
    return (a + b * 0.8) * 0.9


def derretir(d=2.0):
    """Silbato que baja (tipo dibujito) + chapoteo blando."""
    tt = t(d)
    f = 900 * np.exp(-tt * 1.3) + 120
    silb = np.sin(2 * np.pi * np.cumsum(f) / SR) * env(len(tt), 0.05, 0.2, 0.8, 0.3) * 0.35
    blub = np.zeros(len(tt))
    for k in range(5):
        g = gota(0.6 - 0.1 * k) * 0.5
        i = int(SR * (0.3 + k * d * 0.13))
        if i < len(tt):
            blub[i:i + len(g)] += g[: len(tt) - i]
    return silb + blub


def gota(tono=0.5):
    tt = t(0.18)
    f = (500 + 900 * tono) * (1 + 1.5 * np.exp(-tt * 40))
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 28) * 0.6


def plop():
    """El charco que se rearma: blup grande que sube."""
    tt = t(0.45)
    f = 120 + 700 * (1 - np.exp(-tt * 8))
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 7) * 0.7
    return x + lp(ruido(0.45), 900) * np.exp(-tt * 18) * 0.5


def suspiro_perro():
    tt = t(1.2)
    x = bp(ruido(1.2), 300, 1500) * env(len(tt), 0.25, 0.3, 0.6, 0.5)
    tono = np.sin(2 * np.pi * (520 - 200 * tt) * tt) * env(len(tt), 0.1, 0.4, 0.3, 0.4) * 0.15
    return (x * 0.6 + tono) * 0.8


def gotitas(d, cada=0.22):
    out = np.zeros(int(d * SR))
    k = 0.05
    while k < d - 0.2:
        g = gota(rng.uniform(0.2, 0.9)) * rng.uniform(0.3, 0.7)
        i = int(k * SR)
        out[i:i + len(g)] += g[:len(out) - i]
        k += cada * rng.uniform(0.6, 1.4)
    return out


def siesta(dur, bpm=72):
    """Tema lento y pesado de calor: bajo que se arrastra, marimba perezosa con trémolo y pad caliente."""
    beat = 60 / bpm
    n = int(dur * SR)
    out = np.zeros(n)
    acordes = [("D3", "F3", "A3"), ("Bb2", "D3", "F3"), ("G2", "Bb2", "D3"), ("A2", "C#3", "E3")]
    k = 0
    tiempo = 0.0
    while tiempo < dur:
        ac = acordes[k % 4]
        dd = beat * 4
        p = pad([nota(x) for x in ac], dd) * 0.25
        b = bajo(nota(ac[0]) / 2, beat * 1.8) * 0.6
        for x, en in ((p, 0), (b, 0), (b * 0.7, beat * 2.5)):
            i = int((tiempo + en) * SR)
            if i < n:
                out[i:i + len(x)] += x[: n - i]
        for j, nn in enumerate((ac[2], ac[1], ac[2], ac[0])):
            m = marimba(nota(nn.replace("3", "4")), beat * 1.2) * 0.25
            i = int((tiempo + j * beat + 0.03 * j) * SR)
            if i < n:
                out[i:i + len(m)] += m[: n - i]
        tiempo += dd
        k += 1
    tt = t(dur)
    out *= 1 + 0.15 * np.sin(2 * np.pi * 4.5 * tt)
    return reverb(out, 1.6, 0.3, 3000)


# ------------------------------------------------------------------ efectos PARLANTE y LUNCH
def parlantito(x):
    """Pasa una mezcla por un parlante chiquito: sin graves, medios al frente, un poco saturado."""
    y = bp(x, 220, 6500)
    return np.tanh(y * 1.6) / 1.2


def tutu():
    """Aviso de batería baja: dos notas que bajan."""
    out = []
    for f, d in ((880, 0.16), (587, 0.42)):
        tt = t(d)
        out.append(np.sin(2 * np.pi * f * tt) * env(len(tt), 0.005, 0.05, 0.8, 0.06) * 0.5)
        out.append(np.zeros(int(0.05 * SR)))
    return np.concatenate(out)


def apagado():
    tt = t(0.35)
    return lp(ruido(0.35), 2000) * np.exp(-tt * 25) * 0.4 + np.sin(2 * np.pi * 60 * tt) * np.exp(-tt * 12) * 0.3


def hojita(d=1.2):
    tt = t(d)
    return bp(ruido(d), 2500, 7000) * (0.5 + 0.5 * np.sin(2 * np.pi * 2.2 * tt)) ** 4 * 0.15


def sorbo():
    tt = t(0.6)
    x = bp(ruido(0.6), 400, 2500) * (0.5 + 0.5 * np.sin(2 * np.pi * 14 * tt)) * env(len(tt), 0.08, 0.2, 0.7, 0.15)
    return x * 0.5


def pajaritos(d=4.0):
    out = np.zeros(int(d * SR))
    k = 0.2
    while k < d - 0.3:
        n = int(rng.integers(2, 5))
        for j in range(n):
            tt = t(0.07)
            f0 = rng.uniform(2800, 4200)
            x = np.sin(2 * np.pi * np.cumsum(f0 * (1 + 0.35 * np.sin(np.pi * tt / 0.07))) / SR) * np.sin(np.pi * tt / 0.07)
            i = int((k + j * 0.09) * SR)
            out[i:i + len(x)] += x[: len(out) - i] * 0.25
        k += rng.uniform(0.6, 1.4)
    return out


def tension(dur):
    """Silencio incómodo de mesa familiar: grave sostenido y un reloj."""
    tt = t(dur)
    dron = (np.sin(2 * np.pi * 55 * tt) + 0.5 * np.sin(2 * np.pi * 82.4 * tt)) * 0.25 * np.clip(tt / 1.5, 0, 1)
    tic = np.zeros_like(tt)
    k = 0.0
    j = 0
    while k < dur - 0.1:
        x = toc(2600 if j % 2 else 2000) * 0.35
        i = int(k * SR)
        tic[i:i + len(x)] += x[: len(tic) - i]
        k += 0.5
        j += 1
    return lp(dron, 300) + tic
