"""Video 4 · LUNCH — "La mirada". Fondo 3D de todas las tomas (el cierre lo arma Remotion).

blender -b --factory-startup -P blender/lunch.py -- --salida build/lunch/fondo [--tomas S1] [--fotos 30]
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
from mathutils import Vector  # noqa: E402

import base as B  # noqa: E402
import comunes as K  # noqa: E402
import elenco  # noqa: E402
import escenarios as E  # noqa: E402
import objetos as O  # noqa: E402
import objetos2 as O2  # noqa: E402
import personajes as P  # noqa: E402

args = B.argumentos()
V = K.Voz("lunch")
t, f_ = V.t, V.f

F = {}
F["S1"] = 1
F["S2"] = f_("treinta")
F["GALLE"] = f_("galletitas")
F["S3"] = f_("el", t("galletitas"))
F["S4"] = f_("la", t("mesa", t("tío")))
F["FALTA"] = f_("no", t("nada"))
F["S5"] = f_("y", t("falta"))
F["DESP"] = f_("despierta")
F["S6"] = f_("le", t("pesadilla"))
F["VIBRA"] = f_("vibra")
F["MEGA"] = f_("mega")
F["LUNCH"] = f_("lunch")
F["S7"] = f_("derecho")
F["NOTIF_FIN"] = F["S7"]
F["TRIUN"] = f_("triunvirato")
F["S8"] = f_("una", t("triunvirato"))
F["S9"] = f_("listo")
F["ARG"] = f_("argumentos")
F["FIN"] = f_("sábado")
print("TIEMPOS", F, flush=True)

s = B.escena_base(args.muestras, args.escala, blur=not args.sin_blur)
B.bloom(1.0, 0.35, 0.55)
tomas = K.Tomas()
CO = E.COMEDOR
CM = E.comedor()

# ================================================================== LA MESA DEL 31
SILLA_Z = 0.05
SENTADOS = {"norma": ((-2.0, 0.0), 90), "lucia": ((-1.25, -0.62), 180), "tia": ((-1.25, 0.62), 0),
            "nene": ((-0.45, 0.62), 0), "tio": ((0.35, 0.62), 0), "nena": ((0.35, -0.62), 180)}
J = {}
for q, ((x, y), rz) in SENTADOS.items():
    p = P.personaje(q, elenco.ELENCO[q])
    alto = 0.26 if q in ("nene", "nena") else SILLA_Z
    B.pos(p["raiz"], 1, CO + Vector((x, y, alto)))
    B.rot(p["raiz"], 1, (0, 0, rz))
    P.sentado(p, 1, 10)
    P.pose(p, 1, {"hombroL": (-30, 0, 20), "hombroR": (-30, 0, -20), "codoL": (-60, 0, 0), "codoR": (-60, 0, 0)})
    P.parpadeos(p, 1, F["S5"])
    J[q] = p
N, LU, TIO = J["norma"], J["lucia"], J["tio"]

# --- S1: los ojos de Norma se achican detrás de los anteojos; la ceja sube sola
P.mirar_a(N, 1, 0.0, -0.01)
P.boca(N, 1, 0.0, 0.0, 0.5, 0.0)
P.ojos_escala(N, 1, 1.0, 1.0)
P.ojos_escala(N, 30, 0.42, 1.05)
P.cejas(N, 1, 0, 0.0, 0.0)
P.cejas(N, 20, 10, 0.0, 0.0)
P.cejas(N, F["S2"] - 20, 10, 0.0, 0.05)
P.cejas(N, F["S2"] - 12, 10, 0.0, 0.045)
# el resto de la familia, expectante
for q, p in J.items():
    if q == "norma":
        continue
    P.boca(p, 1, 0.1, 0.5)
P.cejas(LU, 1, -14, 0.02)
P.boca(LU, 1, 0.0, 0.0, 0.8)
P.mirar_a(LU, 1, -0.03, 0)

# --- S3: el tío señala el paquete, divertido; los chicos con la boca abierta
f3 = F["S3"]
P.pose(TIO, f3, {"hombroR": (-30, 0, -20), "codoR": (-60, 0, 0)})
P.pose(TIO, f3 + 8, {"hombroR": (-75, 0, 18), "codoR": (-10, 0, 0), "cintura": (8, 0, 0)})
for k in range(4):
    P.pose(TIO, f3 + 10 + k * 8, {"cintura": (8 + (4 if k % 2 else 0), 0, 0)})
P.boca(TIO, f3 + 6, 0.6, 1.0)
P.cejas(TIO, f3 + 6, -6, 0.03)
for q in ("nene", "nena"):
    P.boca(J[q], f3 + 4, 0.0, 0.0, 0.0, 1.0)
    P.ojos_escala(J[q], f3 + 4, 1.3, 1.15)
    P.cejas(J[q], f3 + 4, -10, 0.035)
P.mirar_a(TIO, f3, 0.0, -0.03)

# --- S4: Norma sorbe la sidra sin sacarle los ojos de encima a Lucía; Lucía transpira
f4 = F["S4"]
copa = B.cilindro("copa_norma", 0.035, 0.1, (0, 0, 0), r2=0.03, padre=N["manoR"],
                  material=B.mat("copa_sidra", B.hx("#F2C24A"), 0.05, alfa=0.75, coat=1))
copa.location = (0.0, -0.04, 0.03)
B.visible(copa, f4)
P.pose(N, f4, {"hombroR": (-60, 0, -10), "codoR": (-95, 0, 30), "cabeza": (0, 0, -28), "cuello": (0, 0, 0)})
P.pose(N, f4 + 14, {"hombroR": (-78, 0, -10), "codoR": (-128, 0, 30)})
P.pose(N, F["S5"] - 4, {"hombroR": (-78, 0, -10), "codoR": (-130, 0, 30)})
P.mirar_a(N, f4, 0.02, 0.0)
P.ojos_escala(N, f4, 0.45, 1.05)
P.cejas(N, f4, 10, 0.0, 0.05)
P.cejas(N, F["FALTA"], 14, 0.0, 0.07)
P.pose(LU, f4, {"cabeza": (0, 0, 20), "cintura": (-6, 0, 0)})
P.mirar_a(LU, f4, -0.03, 0)
P.cejas(LU, f4, -22, 0.025)
O2.gotas("sudor_lucia", LU["cabeza"], (0.12, -0.17, 0.12), f4 + 4, F["S5"], cada=8, caida=0.22, r=0.015)
O2.gotas("sudor_lucia2", LU["cabeza"], (-0.13, -0.15, 0.15), f4 + 9, F["S5"], cada=10, caida=0.22, r=0.013)

# ================================================================== DORMITORIO: era una pesadilla
DO = E.dormitorio()
D = E.DORMITORIO
L2 = P.personaje("lucia_cama", elenco.ELENCO["lucia"])
f5 = F["S5"]
ACOST = D + Vector((0, -0.75, 0.62))
SENT = D + Vector((0, -0.13, 0.12))
B.clave(L2["raiz"], "location", 1, ACOST)
B.rot(L2["raiz"], 1, (-90, 0, 0))
P.parado(L2, 1)
P.ojos_escala(L2, 1, 0.08, 1.0)
P.boca(L2, 1, 0.0, 0.0, 0.6, 0.0)
P.cejas(L2, 1, -20, 0.0)
for k in range(3):  # se revuelve
    B.rot(L2["raiz"], f5 + k * 2, (-90, (6 if k % 2 else -6), 0))
fd = f5 + 6
B.clave(L2["raiz"], "location", fd, ACOST)
B.rot(L2["raiz"], fd, (-90, 0, 0))
B.clave(L2["raiz"], "location", fd + 5, SENT)
B.rot(L2["raiz"], fd + 5, (10, 0, 0))
B.rot(L2["raiz"], fd + 9, (-4, 0, 0))
B.rot(L2["raiz"], fd + 13, (0, 0, 0))
P.pose(L2, fd, {"caderaL": (0, 0, 0), "caderaR": (0, 0, 0)})
P.pose(L2, fd + 5, {"caderaL": (-88, 0, 6), "caderaR": (-88, 0, -6), "rodillaL": (6, 0, 0), "rodillaR": (6, 0, 0),
                    "hombroL": (-20, 0, 60), "hombroR": (-20, 0, -60), "codoL": (-30, 0, 0), "codoR": (-30, 0, 0)})
P.ojos_escala(L2, fd + 2, 1.45, 1.25)
P.boca(L2, fd + 2, 0.9, 0.0, 0.0, 0.6)
P.cejas(L2, fd + 2, -12, 0.05)
P.ojos_escala(L2, F["S6"] - 10, 1.0, 1.0)
P.boca(L2, F["S6"] - 10, 0.2, 0.2, 0.3)
P.parpadeos(L2, fd + 14, F["S7"])
# despeinada: mechones parados
pelo = B.mat("lucia_pelo_desp", B.hx("#5A2E1A"), 0.6, sheen=0.3)
for k, (az, el) in enumerate(((-40, 60), (10, 75), (50, 55), (-80, 30), (85, 35))):
    a, e = math.radians(az), math.radians(el)
    d = Vector((math.sin(a) * math.cos(e), math.cos(a) * math.cos(e) * 0.6 + 0.1, math.sin(e)))
    m = B.capsula(f"mechon{k}", 0.035, 0.16, pelo, L2["cabeza"], pos=d * 0.25)
    m.rotation_mode = "QUATERNION"
    m.rotation_quaternion = Vector((0, 0, -1)).rotation_difference(d)
# celu en la mesita de luz; vibra, lo agarra y lo abraza
cel = O.celular("celu", None, DO["mesita_top"] + Vector((0, 0, 0.006)), fuerza=0.0)
cel["raiz"].rotation_euler = (0, 0, math.radians(200))
bsdf = cel["material"].node_tree.nodes["Principled BSDF"]
bsdf.inputs["Emission Strength"].default_value = 0.0
bsdf.inputs["Emission Strength"].keyframe_insert("default_value", frame=F["VIBRA"])
bsdf.inputs["Emission Strength"].default_value = 0.9
bsdf.inputs["Emission Strength"].keyframe_insert("default_value", frame=F["VIBRA"] + 3)
base_cel = Vector(cel["raiz"].location)
for k, f in enumerate(range(F["VIBRA"], F["MEGA"] + 4, 2)):
    B.pos(cel["raiz"], f, base_cel + Vector(((0.007 if k % 2 else -0.007), 0, 0)))
fa = F["MEGA"] + 6  # lo agarra
B.visible(cel["raiz"], 0, fa)
cel2 = O.celular("celu_mano", L2["manoR"], (0, -0.03, 0.0), fuerza=0.9)
cel2["raiz"].rotation_euler = (math.radians(-80), 0, 0)
B.visible(cel2["raiz"], fa)
P.pose(L2, F["VIBRA"], {"cabeza": (0, 0, 0)})
P.pose(L2, F["VIBRA"] + 6, {"cabeza": (10, 0, -35)})
P.mirar_a(L2, F["VIBRA"] + 6, 0.03, -0.01)
P.pose(L2, fa - 6, {"hombroR": (-20, 0, -60), "codoR": (-30, 0, 0), "cintura": (0, 0, 0)})
P.pose(L2, fa, {"hombroR": (-40, 0, -70), "codoR": (-20, 0, 0), "cintura": (0, 0, -20), "cabeza": (14, 0, -25)})
P.pose(L2, fa + 8, {"hombroR": (-70, 0, -10), "codoR": (-90, 0, 0), "cintura": (6, 0, 0), "cabeza": (16, 0, 0)})
P.ojos_escala(L2, F["LUNCH"], 1.0, 1.0)
P.ojos_escala(L2, F["LUNCH"] + 6, 1.4, 1.2)
P.boca(L2, F["LUNCH"] + 4, 0.6, 1.0)
P.cejas(L2, F["LUNCH"] + 4, -8, 0.05)
# lo abraza
P.pose(L2, F["LUNCH"] + 10, {"hombroR": (-60, 0, 40), "codoR": (-120, 0, 0), "hombroL": (-60, 0, -40),
                             "codoL": (-120, 0, 0), "cabeza": (6, 0, 0)})
P.ojos_escala(L2, F["LUNCH"] + 14, 0.15, 1.1)
P.boca(L2, F["LUNCH"] + 14, 0.2, 1.0)

# ================================================================== MAPA de mañana
M = E.mapa("manana")
lm = P.personaje("lucia_mapa", elenco.ELENCO["lucia"])
P.cejas(lm, F["S7"], -16, 0.0)
P.boca(lm, F["S7"], 0.2, 0.8)
K.secuencia_mapa(tomas, M, [lm], F["S7"], F["TRIUN"] + 3, F["S8"], periodo=6, nombre_toma="S7", inicio=0.5)

# ================================================================== LOCAL: una torta; atrás, Norma también con su cupón
LC = E.local()
cli = P.personaje("lucia_local", elenco.ELENCO["lucia"])
torta = O.torta("torta_compra", None, E.LOCAL, 0.13)
NL = P.personaje("norma_local", elenco.ELENCO["norma"])
NPOS = E.LOCAL + Vector((1.08, 0.08, 0))
B.pos(NL["raiz"], 1, NPOS)
B.rot(NL["raiz"], 1, (0, 0, 172))
P.parado(NL, 1)
P.pose(NL, 1, {"cintura": (14, 0, 0), "cabeza": (16, 0, 6), "hombroR": (-55, 0, 10), "codoR": (-60, 0, 0),
               "hombroL": (-40, 0, -10), "codoL": (-70, 0, 0)})
O.birome("birome_norma", NL["manoR"], (0.0, -0.02, -0.05)).rotation_euler = (math.radians(30), 0, 0)
cn = O.cupon("cupon_norma", None, NPOS + Vector((0.0, 0.42, 1.006)))
cn.rotation_euler.z = math.pi
for k, f in enumerate(range(F["S8"], F["ARG"] - 10, 3)):
    P.pose(NL, f, {"hombroR": (-55 + (3 if k % 2 else -3), 0, 10 + (k % 5) * 2)})
P.parpadeos(NL, F["S8"], F["FIN"])
P.ojos_escala(NL, 1, 0.55, 1.05)
fg = F["ARG"] - 8
B.rot(NL["raiz"], fg, (0, 0, 172))
B.rot(NL["raiz"], fg + 12, (0, 0, 335))
P.pose(NL, fg, {"cintura": (14, 0, 0), "cabeza": (16, 0, 6)})
P.pose(NL, fg + 10, {"cintura": (2, 0, 0), "cabeza": (0, 0, -30), "hombroR": (-30, 0, 10), "codoR": (-40, 0, 0)})
P.mirar_a(NL, fg + 10, 0.03, 0)
P.cejas(NL, fg + 10, 10, 0.0, 0.07)
P.boca(NL, fg + 10, 0.0, 0.0, 0.4, 0.0)


def decidida(c, f0):
    P.cejas(c, F["ARG"] - 6, -14, 0.0)
    P.pose(c, F["ARG"] - 6, {"hombroR": (-20, 0, -20), "codoR": (-20, 0, 0)})
    P.pose(c, F["ARG"] + 4, {"hombroR": (-30, 0, -60), "codoR": (-90, 0, 0), "cabeza": (0, 0, -6)})


K.secuencia_local(tomas, V, cli, torta, F["S8"], F["S9"], F["FIN"], t("listo"), t("sábado"), panadera=None,
                  gesto=decidida, sonrisa=0.7)

# ================================================================== CÁMARAS
K.mundo_por_toma(0, B.hx("#2A1A30"), 0.3)
K.mundo_por_toma(F["S5"], B.hx("#D8E6F2"), 0.5)
K.mundo_por_toma(F["S7"], *M["mundo"])
K.mundo_por_toma(F["S8"], B.hx("#3A2A1A"), 0.3)
cn1 = K.cabeza(N, 1)
fw = Vector((1, 0, 0))  # Norma mira a +X
tomas.toma("S1", F["S1"], F["S2"] - 1,
           [(1, cn1 + fw * 0.62 + Vector((0, 0.02, 0.06)), cn1 + Vector((0, 0, 0.06))),
            (F["S2"] - 1, cn1 + fw * 0.85 + Vector((0, -0.12, 0.08)), cn1 + Vector((0, 0, 0.03)))], lente=50,
           foco=N["cabeza"], apertura=2.0)
tomas.toma("S2", F["S2"], F["S3"] - 1,
           [(F["S2"], CO + Vector((3.0, -2.1, 2.2)), CO + Vector((-0.5, 0.0, 0.75))),
            (F["GALLE"] - 6, CO + Vector((2.3, -1.6, 1.75)), CO + Vector((-0.3, 0.0, 0.8))),
            (F["S3"] - 1, CO + Vector((0.55, -0.6, 1.1)), CO + Vector((0.0, 0.0, 0.85)))], lente=28)
tomas.toma("S3", F["S3"], F["S4"] - 1,
           [(F["S3"], CO + Vector((0.6, -1.9, 1.4)), CO + Vector((-0.1, 0.6, 1.05))),
            (F["S4"] - 1, CO + Vector((0.4, -1.6, 1.35)), CO + Vector((-0.05, 0.6, 1.05)))], lente=30,
           foco=TIO["cabeza"], apertura=3.5)
cn4 = K.cabeza(N, F["S4"] + 10)
tomas.toma("S4", F["S4"], F["S5"] - 1,
           [(F["S4"], CO + Vector((-0.1, -0.35, 1.5)), cn4 + Vector((0, -0.2, -0.08))),
            (F["S5"] - 1, CO + Vector((-0.6, -0.28, 1.45)), cn4 + Vector((0, -0.1, 0.0)))], lente=36,
           foco=N["cabeza"], apertura=2.4)
tomas.toma("S5", F["S5"], F["S6"] - 1,
           [(F["S5"], D + Vector((0.9, -2.1, 1.4)), D + Vector((0, -0.1, 0.9))),
            (F["S6"] - 1, D + Vector((0.7, -1.8, 1.45)), D + Vector((0, -0.1, 1.05)))], lente=30,
           foco=L2["cabeza"], apertura=3)
tomas.toma("S6", F["S6"], F["S7"] - 1,
           [(F["S6"], D + Vector((1.5, -0.4, 1.05)), DO["mesita_top"] + Vector((-0.25, -0.1, 0.12))),
            (F["MEGA"] + 4, D + Vector((1.6, -1.3, 1.35)), D + Vector((0.35, -0.1, 0.95))),
            (F["S7"] - 1, D + Vector((1.3, -1.8, 1.45)), D + Vector((0.05, -0.1, 1.1)))], lente=28,
           foco=L2["cabeza"], apertura=3.5)
tomas.lista.sort(key=lambda x: x[1])
B.OBTURADOR["S7"] = 0.15
K.guardar_tiempos("lunch", F, tomas)
B.renderizar(tomas.lista, args)
