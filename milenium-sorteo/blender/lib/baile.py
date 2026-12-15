"""Baile de la juntada (cumbia a ~96 bpm), trencito y helpers de grupo."""
import math

import personajes as P
from base import clave


def bailar(p, f0, f1, bpm=96, fase=0.0, brazos="arriba", fuerza=1.0):
    """Paso de cumbia: cadera que va y viene, rebote en las rodillas, brazos arriba o a los costados."""
    beat = 30 * 60 / bpm  # frames por tiempo
    f = f0
    while f <= f1:
        u = (f - f0) / beat + fase
        lado = math.sin(math.pi * u)
        rebote = abs(math.sin(math.pi * u))
        a = {"cintura": (4 * fuerza, 0, 14 * lado * fuerza), "cabeza": (0, 6 * lado * fuerza, -6 * lado * fuerza),
             "caderaL": (-8 - 10 * rebote * fuerza, 0, 6), "caderaR": (-8 - 10 * (1 - rebote) * fuerza, 0, -6),
             "rodillaL": (14 + 16 * rebote * fuerza, 0, 0), "rodillaR": (14 + 16 * (1 - rebote) * fuerza, 0, 0)}
        if brazos == "arriba":
            a.update({"hombroL": (-160 + 15 * lado, 0, 15), "hombroR": (-160 - 15 * lado, 0, -15),
                      "codoL": (-20, 0, 0), "codoR": (-20, 0, 0)})
        elif brazos == "costado":
            a.update({"hombroL": (-30 * rebote, 0, 30 + 15 * lado), "hombroR": (-30 * (1 - rebote), 0, -30 + 15 * lado),
                      "codoL": (-70, 0, 0), "codoR": (-70, 0, 0)})
        P.pose(p, int(f), a)
        clave(p["cintura"], "location", int(f), (0, 0, 0.62 - 0.03 * rebote * fuerza))
        f += beat / 2


def congelar(p, f):
    """Clava la pose que tenga en el frame f (sirve para cortar el baile en seco)."""
    import bpy
    bpy.context.scene.frame_set(int(f))
    for k in P.ARTIC:
        p[k].keyframe_insert("rotation_euler", frame=int(f))
    p["cintura"].keyframe_insert("location", frame=int(f))
