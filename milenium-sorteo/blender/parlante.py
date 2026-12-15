"""Video 3 · PARLANTE — "El silencio". Fondo 3D de todas las tomas (el cierre lo arma Remotion).

blender -b --factory-startup -P blender/parlante.py -- --salida build/parlante/fondo [--tomas S1] [--fotos 30]
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
from mathutils import Vector  # noqa: E402

import base as B  # noqa: E402
import baile as BA  # noqa: E402
import comunes as K  # noqa: E402
import elenco  # noqa: E402
import escenarios as E  # noqa: E402
import objetos as O  # noqa: E402
import objetos2 as O2  # noqa: E402
import personajes as P  # noqa: E402
from base import s2f  # noqa: E402

args = B.argumentos()
V = K.Voz("parlante")
t, f_ = V.t, V.f

F = {}
F["S1"] = 1
F["S2"] = f_("juntada")
F["S3"] = f_("y", t("parte"))
F["TUTU"] = f_("tutu")
F["OFF"] = f_("batería") + 6
F["S4"] = f_("silencio")
F["S5"] = f_("el", t("miran"))
F["CH1"] = f_("chunchi")
F["CH2"] = f_("chunchi", t("chunchi") + 0.1)
F["S6"] = f_("en", t("acompaña"))
F["VIBRA"] = f_("vibra")
F["MEGA"] = f_("mega")
F["PARL"] = f_("parlante")
F["S7"] = f_("y", t("parlante"))
F["NOTIF_FIN"] = F["S7"]
F["TRIUN"] = f_("triunvirato")
F["S8"] = f_("medialunas")
F["S9"] = f_("listo")
F["PROX"] = f_("próxima")
F["FIN"] = f_("sábado")
print("TIEMPOS", F, flush=True)

s = B.escena_base(args.muestras, args.escala, blur=not args.sin_blur)
B.bloom(1.0, 0.4, 0.6)
tomas = K.Tomas()
PA = E.PATIO
PT = E.patio()

# ================================================================== LA JUNTADA
LUG = {"agus": (0, -0.3, 0), "amiga_anteojos": (-0.85, 0.1, 18), "alto": (0.85, 0.15, -18),
       "bajito": (-0.42, 0.75, 8), "amiga_trenzas": (0.48, 0.8, -8), "primo": (-1.3, -0.45, 28)}
J = {}
for i, (q, (x, y, rz)) in enumerate(LUG.items()):
    p = P.personaje(q, elenco.ELENCO[q])
    B.pos(p["raiz"], 1, PA + Vector((x, y, 0)))
    B.rot(p["raiz"], 1, (0, 0, rz))
    P.parado(p, 1)
    P.boca(p, 1, 0.35, 1.0)
    P.cejas(p, 1, 10, 0.02)
    P.parpadeos(p, 1, F["S8"])
    J[q] = p
A, PR = J["agus"], J["primo"]

# baile a full hasta que se corta la música
for i, (q, p) in enumerate(J.items()):
    if q == "agus":  # en S1 levanta el parlantito: los brazos van aparte
        BA.bailar(p, 1, F["S2"] - 1, fase=0, brazos="nada", fuerza=1.0)
        BA.bailar(p, F["S2"], F["OFF"], fase=0, brazos="arriba", fuerza=1.0)
        continue
    BA.bailar(p, 1, F["OFF"], fase=i * 0.37, brazos="arriba" if i % 2 == 0 else "costado", fuerza=1.0)
# Agus levanta el parlantito como un trofeo (en S1); después queda en la mesa
par_mano = O2.parlantito("parlantito_mano", A["manoR"], (0, -0.02, 0.02))
B.visible(par_mano["raiz"], 0, F["S2"])
for f in range(1, F["S2"], 8):
    P.pose(A, f, {"hombroR": (-172, 0, -8 + (6 if f % 16 else -6)), "codoR": (-6, 0, 0),
                  "hombroL": (-40, 0, 30), "codoL": (-80, 0, 0)})
par_mano["raiz"].scale = (1.6, 1.6, 1.6)
MESA = PA + Vector((-2.3, 2.3, 0.775))
par = O2.parlantito("parlantito", None, MESA + Vector((0.15, -0.15, 0)))
par["raiz"].rotation_euler.z = math.radians(160)
led = par["led"]
O2.led_estado(led, 1, "#30FF60", 6.0)
fl = F["TUTU"] - 8
while fl < F["OFF"]:
    O2.led_estado(led, fl, "#FF2A1A", 9.0)
    O2.led_estado(led, fl + 4, "#FF2A1A", 0.3)
    fl += 8
O2.led_estado(led, F["OFF"], "#FF2A1A", 0.0)
# el parlantito "se desinfla" un poquito al morir
B.esc(par["raiz"], F["OFF"] - 2, 1.0)
B.esc(par["raiz"], F["OFF"] + 2, (1.05, 1.05, 0.9))
B.esc(par["raiz"], F["OFF"] + 6, 1.0)

# --- S4: todos congelados a mitad de paso; se miran
for q, p in J.items():
    BA.congelar(p, F["OFF"] + 1)
    P.boca(p, F["OFF"] + 2, 0.0, 0.0, 0.3, 0.7)
    P.ojos_escala(p, F["OFF"] + 2, 1.25, 1.1)
    P.cejas(p, F["OFF"] + 2, -14, 0.035)
random.seed(4)
nombres = list(J)
for k, q in enumerate(nombres):
    otro = nombres[(k + 1) % len(nombres)]
    dx = 0.03 if LUG[otro][0] > LUG[q][0] else -0.03
    P.mirar_a(J[q], F["S4"] + 4 + k * 3, dx, 0)
    P.mirar_a(J[q], F["S5"] - 6, -dx, 0)

# --- S5: el primo sigue solo con la boca y los hombros; los demás lo miran quietos
BA.bailar(PR, F["S5"], F["S6"] - 2, fase=0, brazos="costado", fuerza=0.55)
P.cejas(PR, F["S5"], 12, 0.03)
for fc in (F["CH1"], F["CH2"], F["CH2"] + 9, F["CH2"] + 17):
    P.boca(PR, fc, 0.6, 0.6, 0, 0.0)
    P.boca(PR, fc + 4, 0.1, 0.8, 0, 0.0)
for q, p in J.items():
    if q == "primo":
        continue
    BA.congelar(p, F["S5"])
    hacia = (PA + Vector(LUG["primo"][:2] + (0,))) - (PA + Vector(LUG[q][:2] + (0,)))
    giro = max(-55, min(55, math.degrees(math.atan2(-hacia.x, -hacia.y)) - LUG[q][2]))
    P.pose(p, F["S5"] + 6, {"cabeza": (0, 0, giro * 0.8)})
    P.mirar_a(p, F["S5"] + 6, 0.03 if giro < 0 else -0.03, 0)
    P.cejas(p, F["S5"] + 6, 16, -0.005)
    P.boca(p, F["S5"] + 6, 0.0, 0.0, 0.6, 0.0)
    P.ojos_escala(p, F["S5"] + 6, 0.6, 1.1)
hoja = O2.hoja_cae("hojita", None, PA + Vector((-0.9, -1.3, 2.0)), F["S5"] + 20, F["S6"] - 2)

# --- S6: vibra el celu de Agus y todos se amontonan atrás para ver
f6 = F["S6"]
JUNTOS = {"agus": (0, -0.3, 0), "amiga_anteojos": (-0.38, -0.02, 10), "alto": (0.36, 0.08, -10),
          "bajito": (-0.55, -0.35, 25), "amiga_trenzas": (0.6, -0.22, -25), "primo": (0.05, 0.1, 0)}
for q, (x, y, rz) in JUNTOS.items():
    p = J[q]
    BA.congelar(p, f6 - 1)
    B.clave(p["raiz"], "location", f6 - 1, PA + Vector(LUG[q][:2] + (0,)), interp="CONSTANT")
    B.rot(p["raiz"], f6 - 1, (0, 0, LUG[q][2]), "CONSTANT")
    B.clave(p["raiz"], "location", f6 - 0.4, PA + Vector((x, y, 0)), interp="CONSTANT")
    B.rot(p["raiz"], f6 - 0.4, (0, 0, rz), "CONSTANT")
    P.parado(p, f6 - 0.4)
    P.pose(p, f6 - 0.4, {"cintura": (14 if q != "agus" else 8, 0, 0), "cabeza": (14, 0, 0), "cuello": (6, 0, 0),
                         "hombroL": (0, 0, 16), "hombroR": (0, 0, -16), "codoL": (-10, 0, 0), "codoR": (-10, 0, 0)},
           interp="CONSTANT")
    B.clave(p["cintura"], "location", f6 - 0.4, (0, 0, 0.62), interp="CONSTANT")
    P.mirar_a(p, f6, 0, -0.03)
    P.boca(p, f6, 0.0, 0.0, 0.2, 0.3)
    P.ojos_escala(p, f6, 1.0, 1.0)
    P.cejas(p, f6, 6, 0.01)
    P.ojos_escala(p, F["PARL"], 1.0, 1.0)
    P.ojos_escala(p, F["PARL"] + 6, 1.35, 1.2)
    P.boca(p, F["PARL"] + 4, 0.7, 1.0)
    P.cejas(p, F["PARL"] + 4, -6, 0.04)
P.pose(A, f6 - 0.4, {"hombroL": (-62, 0, 26), "codoL": (-88, 0, -20)}, interp="CONSTANT")
cel = O.celular("celu", A["manoL"], (0.0, -0.04, 0.0), fuerza=0.0)
cel["raiz"].rotation_euler = (math.radians(-60), 0, 0)
B.visible(cel["raiz"], f6 - 0.4)
b = cel["material"].node_tree.nodes["Principled BSDF"]
b.inputs["Emission Strength"].default_value = 0.0
b.inputs["Emission Strength"].keyframe_insert("default_value", frame=F["VIBRA"])
b.inputs["Emission Strength"].default_value = 1.0
b.inputs["Emission Strength"].keyframe_insert("default_value", frame=F["VIBRA"] + 3)
for k, f in enumerate(range(F["VIBRA"], F["MEGA"], 2)):
    B.rot(cel["raiz"], f, (-60, 0, 4 if k % 2 else -4), "LINEAR")
B.rot(cel["raiz"], F["MEGA"], (-60, 0, 0))
luz_cel = B.luz_punto("luz_celu", PA + Vector((0, -0.55, 1.3)), (0.75, 0.85, 1.0), 0, 0.1)
for fr, e in ((F["VIBRA"], 0), (F["VIBRA"] + 3, 25), (F["S7"] - 1, 25), (F["S7"], 0)):
    B.clave(luz_cel.data, "energy", fr, e, interp="CONSTANT")

# ================================================================== MAPA de noche: trencito
M = E.mapa("noche")
orden = ["agus", "primo", "amiga_anteojos", "alto", "amiga_trenzas", "bajito"]
tren = []
for q in orden:
    c = P.personaje(q + "_mapa", elenco.ELENCO[q])
    P.boca(c, F["S7"], 0.4, 1.0)
    P.cejas(c, F["S7"], 10, 0.02)
    tren.append(c)
K.secuencia_mapa(tomas, M, tren, F["S7"], F["TRIUN"] + 4, F["S8"], periodo=9, trencito=True, separacion=4.4,
                 nombre_toma="S7")

# ================================================================== LOCAL: medialunas para todos
LC = E.local()
cli = P.personaje("agus_local", elenco.ELENCO["agus"])
band = O2.bandeja_medialunas("bandeja_ml", None, E.LOCAL)
for k, (q, d) in enumerate((("primo", (-0.55, -0.55, 200)), ("amiga_anteojos", (-0.15, -1.0, 205)))):
    c = P.personaje(q + "_local", elenco.ELENCO[q])
    B.pos(c["raiz"], 1, E.LOCAL + Vector(d[:2] + (0,)))
    B.rot(c["raiz"], 1, (0, 0, d[2]))
    P.parado(c, 1)
    P.boca(c, 1, 0.2, 1.0)
    P.parpadeos(c, F["S8"], F["FIN"])
    BA.bailar(c, F["PROX"], F["FIN"] + 2, fase=k * 0.5, brazos="costado", fuerza=0.5)


def cumbia_no_para(c, f0):
    BA.bailar(c, F["PROX"] + 4, F["FIN"] + 2, brazos="costado", fuerza=0.45)
    P.cejas(c, F["PROX"], -4, 0.03)


K.secuencia_local(tomas, V, cli, band, F["S8"], F["S9"], F["FIN"], t("listo"), t("sábado"), gesto=cumbia_no_para,
                  sonrisa=0.9)

# ================================================================== CÁMARAS
NOCHE = (B.hx("#1C2250"), 0.35)
K.mundo_por_toma(0, *NOCHE)
K.mundo_por_toma(F["S7"], *M["mundo"])
K.mundo_por_toma(F["S8"], B.hx("#3A2A1A"), 0.3)

C = PA + Vector((0, 0.15, 1.15))


def orbita(ang, radio, alto):
    a = math.radians(ang)
    return C + Vector((math.sin(a) * radio, -math.cos(a) * radio, alto))


tomas.toma("S1", F["S1"], F["S2"] - 1,
           [(F["S1"], orbita(-40, 3.3, 0.25), C + Vector((0, 0, 0.35))),
            ((F["S1"] + F["S2"]) // 2, orbita(-10, 3.1, 0.3), C + Vector((0, 0, 0.35))),
            (F["S2"] - 1, orbita(20, 3.0, 0.3), C + Vector((0, 0, 0.3)))], lente=26, foco=A["cabeza"], apertura=4)
tomas.toma("S2", F["S2"], F["S3"] - 1,
           [(F["S2"], PA + Vector((1.0, -4.6, 2.2)), PA + Vector((0, 0.8, 1.2))),
            (F["S3"] - 1, PA + Vector((0.3, -3.9, 1.9)), PA + Vector((0, 0.8, 1.15)))], lente=24)
pm = MESA + Vector((0.15, -0.15, 0.07))
tomas.toma("S3", F["S3"], F["S4"] - 1,
           [(F["S3"], pm + Vector((-0.45, 0.55, 0.12)), pm + Vector((0, 0, 0.0))),
            (F["S4"] - 1, pm + Vector((-0.25, 0.33, 0.06)), pm + Vector((0, 0, 0.0)))], lente=45,
           foco=par["raiz"], apertura=2.0)
tomas.toma("S4", F["S4"], F["S5"] - 1,
           [(F["S4"], PA + Vector((-1.7, -1.6, 1.5)), PA + Vector((-0.9, 0.3, 1.35))),
            (F["S5"] - 1, PA + Vector((1.5, -1.6, 1.55)), PA + Vector((0.7, 0.4, 1.35)))], lente=32)
pc = K.cabeza(PR, F["S5"])
tomas.toma("S5", F["S5"], F["S6"] - 1,
           [(F["S5"], pc + Vector((0.55, -1.6, 0.05)), pc + Vector((0.45, 0, -0.15))),
            (F["S6"] - 1, pc + Vector((0.35, -1.2, 0.02)), pc + Vector((0.3, 0, -0.1)))], lente=30,
           foco=PR["cabeza"], apertura=3.5)
ca = PA + Vector((0, -0.3, 1.35))
tomas.toma("S6", F["S6"], F["S7"] - 1,
           [(F["S6"], ca + Vector((0.3, -2.3, 0.2)), ca + Vector((0, 0.15, -0.05))),
            (F["PARL"], ca + Vector((0.15, -2.0, 0.15)), ca + Vector((0, 0.15, -0.02))),
            (F["S7"] - 1, ca + Vector((0.1, -1.85, 0.15)), ca + Vector((0, 0.15, 0.0)))], lente=26,
           foco=A["cabeza"], apertura=4)
tomas.lista.sort(key=lambda x: x[1])
B.OBTURADOR["S7"] = 0.15
K.guardar_tiempos("parlante", F, tomas)
B.renderizar(tomas.lista, args)
