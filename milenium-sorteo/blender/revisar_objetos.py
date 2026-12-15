"""Render de revisión de los objetos nuevos (AIRE) y de Gustavo antes de animar.

blender -b --factory-startup -P blender/revisar_objetos.py -- --salida build/revision
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import bpy  # noqa: E402

import base as B  # noqa: E402
import elenco  # noqa: E402
import objetos2 as O2  # noqa: E402
import personajes as P  # noqa: E402

argv = sys.argv[sys.argv.index("--") + 1:]
salida = argv[argv.index("--salida") + 1]
s = B.escena_base(muestras=32)
s.render.resolution_x, s.render.resolution_y = 1600, 1000
B.color_mundo(B.hx("#3A2418"), 0.6)
B.caja("piso", (12, 12, 0.1), (0, 0, -0.05), B.mat("pisoq", B.hx("#B98A62"), 0.6))
g = P.personaje("gustavo", elenco.ELENCO["gustavo"])
P.boca(g, 1, 0.3, 0.2, 0.6)
P.cejas(g, 1, -18, 0.02)
v = O2.ventilador("vent", None, (-1.0, 0, 0), math.radians(20))
O2.animar_ventilador(v, 1, 3, 4, 4)
t = O2.termometro("termo", None, (-1.7, 0.0, 0.9))
t["mercurio"].scale = (1, 1, 0.8)
d = O2.perro("pancho", None, (1.0, -0.3, 0))
d["raiz"].rotation_euler.z = math.radians(-40)
c = O2.charco("charco", None, (0.9, -1.3, 0.01))
c["ojos"].scale = (1, 1, 1)
O2.ojota("oj1", None, (0.55, -1.25, 0.0), rz=0.3)
O2.toalla_piso("toa", None, (1.3, -1.1, 0))
O2.bandeja_facturas("band", None, (1.9, 0.3, 0))
B.luz_area("key", (-1.6, -3.2, 2.6), (0, 0, 0.8), (1, 0.82, 0.65), 600, 2.5)
B.luz_area("fill", (2.2, -2.6, 1.6), (0, 0, 0.6), (0.75, 0.85, 1), 200, 2.5)
B.luz_area("rim", (0.5, 2.2, 2.4), (0, 0, 1.0), (1, 0.75, 0.5), 300, 1.5)
cam = B.camara("cam", 28)
cam.location = (0.1, -4.6, 1.5)
B.mirar(cam, (0.1, 0, 0.6))
s.camera = cam
s.frame_set(2)
s.render.filepath = os.path.abspath(os.path.join(salida, "aire-objetos.png"))
bpy.ops.render.render(write_still=True)
cam.location = (0.95, -2.0, 0.5)
B.mirar(cam, (0.95, -1.1, 0.05))
cam.data.lens = 35
s.render.filepath = os.path.abspath(os.path.join(salida, "aire-charco.png"))
bpy.ops.render.render(write_still=True)
