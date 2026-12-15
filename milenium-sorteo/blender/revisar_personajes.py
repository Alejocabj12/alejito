"""Renders de revisión de personajes (de cerca y cuerpo entero) antes de animar.

blender -b --factory-startup -P blender/revisar_personajes.py -- --salida build/revision --quien ruben
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import bpy  # noqa: E402

import base as B  # noqa: E402
import elenco  # noqa: E402
import personajes as P  # noqa: E402

argv = sys.argv[sys.argv.index("--") + 1:]
salida = argv[argv.index("--salida") + 1]
quien = argv[argv.index("--quien") + 1].split(",")
os.makedirs(salida, exist_ok=True)

for q in quien:
    s = B.escena_base(muestras=32)
    s.render.resolution_x, s.render.resolution_y = 1080, 1080
    B.color_mundo(B.hx("#3A2418"), 0.6)
    p = P.personaje(q, elenco.ELENCO[q])
    P.boca(p, 1, 0.0, 0.6)
    B.caja("piso", (6, 6, 0.1), (0, 0, -0.05), B.mat("pisoq", B.hx("#B98A62"), 0.6))
    B.luz_area("key", (-1.6, -2.2, 2.6), (0, 0, 1.2), (1, 0.82, 0.65), 380, 2.0)
    B.luz_area("fill", (2.2, -1.6, 1.6), (0, 0, 1.1), (0.75, 0.85, 1), 120, 2.5)
    B.luz_area("rim", (0.5, 2.2, 2.4), (0, 0, 1.3), (1, 0.75, 0.5), 300, 1.5)
    cam = B.camara("cam", 60)
    h = elenco.ELENCO[q].get("altura", 1.0)
    for nombre_toma, cpos, mira, lente in (("cara", (0.45, -1.35, 1.47 * h), (0, 0, 1.40 * h), 70),
                                           ("cuerpo", (1.2, -3.6, 1.0 * h), (0, 0, 0.82 * h), 50)):
        cam.location = cpos
        B.mirar(cam, mira)
        cam.data.lens = lente
        s.camera = cam
        s.frame_set(1)
        s.render.filepath = os.path.abspath(os.path.join(salida, f"{q}-{nombre_toma}.png"))
        bpy.ops.render.render(write_still=True)
