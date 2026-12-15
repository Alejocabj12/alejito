"""Video 2 · AIRE — "El charquito". Fondo 3D de todas las tomas (el cierre lo arma Remotion).

blender -b --factory-startup -P blender/aire.py -- --salida build/aire/fondo [--tomas S1] [--fotos 30]
Los tiempos salen de audio/aire/palabras-final.json (voz real ya recortada).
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
from base import s2f  # noqa: E402

args = B.argumentos()
V = K.Voz("aire")
t, f_ = V.t, V.f

# ------------------------------------------------------------------ línea de tiempo (frames)
F = {}
F["S1"] = 1
F["S2"] = f_("gustavo")
F["S3"] = f_("gira")
F["CLAC"] = s2f(V.tf("va")) - 2
F["S4"] = f_("y", t("va") + 0.1)
F["S5"] = f_("queda")
F["ECHA"] = f_("encima")
F["S6"] = f_("hasta")
F["VIBRA"] = f_("vibra")
F["MEGA"] = f_("mega")
F["AIRE"] = f_("aire")
F["S7"] = f_("el", t("portátil"))
F["NOTIF_FIN"] = F["S7"]
F["PLOP"] = F["S7"] + 6
F["S8"] = f_("y", t("golpe"))
F["TRIUN"] = f_("triunvirato")
F["S9"] = f_("unas")
F["S10"] = f_("listo")
F["VENT"] = f_("ventilador", t("participando"))
F["FIN"] = f_("sábado")
print("TIEMPOS", F, flush=True)

s = B.escena_base(args.muestras, args.escala, blur=not args.sin_blur)
B.bloom(1.2, 0.25, 0.5)
tomas = K.Tomas()

# ================================================================== LIVING al rojo
L = E.living("calor")
G = P.personaje("gustavo", elenco.ELENCO["gustavo"])
SENT = Vector((0, 0.08, 0.1))
B.clave(G["raiz"], "rotation_euler", 1, (0, 0, 0))
B.pos(G["raiz"], 1, SENT)
P.sentado(G, 1, 14)
P.pose(G, 1, {"cintura": (22, 0, 0), "cuello": (10, 0, 0), "hombroL": (-20, 0, 40), "hombroR": (-20, 0, -40),
              "codoL": (-10, 0, 0), "codoR": (-10, 0, 0)})
P.boca(G, 1, 0.5, 0.0, 0.6, 0.0)
P.cejas(G, 1, 14, 0.02)
P.ojos_escala(G, 1, 0.55, 1.1)
P.parpadeos(G, F["S2"], F["S4"])
O2.gotas("sudor_g", G["cabeza"], (0.12, -0.18, 0.12), 6, F["S4"], cada=9, caida=0.25, r=0.016)
O2.gotas("sudor_g2", G["cabeza"], (-0.14, -0.15, 0.16), 10, F["S4"], cada=11, caida=0.25, r=0.014)

# termómetro en la pared del vecino; el mercurio sube y el tapón salta como un corcho
termo = O2.termometro("termo", L["raiz"], (2.49, 0.75, 1.55), math.radians(-90))
merc, tapon = termo["mercurio"], termo["tapon"]
B.esc(merc, 1, (1, 1, 0.35))
B.esc(merc, 26, (1, 1, 1.0))
tp = Vector(tapon.location)
B.pos(tapon, 27, tp)
B.pos(tapon, 33, tp + Vector((0.0, -0.25, 0.55)))
B.pos(tapon, 44, tp + Vector((0.0, -0.9, -1.4)))
B.rot(tapon, 27, (0, 0, 0))
B.rot(tapon, 44, (540, 200, 0))
chorro = B.esfera("termo_chorro", 0.03, (0, 0, 0), escala=(0.6, 0.6, 1.5),
                  material=B.mat("mercurio", B.hx("#E2231A"), 0.2), padre=termo["raiz"])
B.pos(chorro, 27, (0, -0.03, 0.26))
B.pos(chorro, 35, (0, -0.06, 0.5))
B.esc(chorro, 0, 0.001)
B.esc(chorro, 27, 0.001)
B.esc(chorro, 29, 1.0)
B.esc(chorro, 37, 0.001)

# ventilador viejito frente a Gustavo, soplándole en la cara
vent = O2.ventilador("ventilador", L["raiz"], (0.12, -0.62, 0), math.pi)
vent["raiz"].scale = (1.12, 1.12, 1.12)
O2.animar_ventilador(vent, 1, F["S3"], 9, 9)
O2.animar_ventilador(vent, F["S3"], F["CLAC"], 9, 0.0, curva=0.7)
cab = vent["cabezal"]
B.rot(cab, F["CLAC"], (0, 0, 0))
B.rot(cab, F["CLAC"] + 2, (-14, 0, 0), "LINEAR")  # el "clac": se le cae la cabeza
B.rot(cab, F["CLAC"] + 5, (-11, 0, 0))
for k, c in enumerate(vent["cintas"]):
    B.rot(c, F["CLAC"] + 4, (0, 0, 0))
# a medida que frena, Gustavo se va inclinando hacia el ventilador (buscando el último airecito)
P.pose(G, F["S3"], {"cintura": (22, 0, 0)})
P.pose(G, F["CLAC"] - 4, {"cintura": (34, 0, 0), "cuello": (16, 0, 0)})
P.boca(G, F["S3"], 0.3, 0.0, 0.5)
P.ojos_escala(G, F["CLAC"] - 6, 1.0, 1.0)
P.mirar_a(G, F["CLAC"] - 6, 0, -6)
P.boca(G, F["CLAC"] + 2, 0.0, 0.0, 1.0, 0.0)
P.cejas(G, F["CLAC"] + 2, -24, 0.03)

# --- S4: se derrite: se le caen las orejas, la nariz, se achata y resbala del sillón al piso
f4, f5 = F["S4"], F["S5"]
P.pose(G, f4, {"cintura": (6, 0, 0), "cuello": (0, 0, 0), "hombroL": (0, 0, 30), "hombroR": (0, 0, -30)})
P.ojos_escala(G, f4, 0.8, 1.0)
P.boca(G, f4, 0.3, 0.0, 1.0)
nariz = G["nariz"]
B.esc(nariz, f4, 1.0)
B.esc(nariz, f4 + 22, (0.9, 0.9, 1.9))
B.esc(G["cabeza"], f4, 1.0)
B.esc(G["cabeza"], f4 + 30, (1.15, 1.15, 0.82))
B.esc(G["raiz"], f4, 1.0)
B.esc(G["raiz"], f4 + 18, (1.06, 1.06, 0.88))
B.esc(G["raiz"], f5 - 8, (1.5, 1.5, 0.12))
B.pos(G["raiz"], f4 + 18, SENT)
B.pos(G["raiz"], f5 - 8, Vector((-0.5, -0.7, 0.0)))
O2.gotas("goteo", G["cintura"], (0, -0.2, -0.1), f4 + 6, f5 - 8, cada=3, caida=0.5, r=0.025)
B.visible(G["raiz"], 0, f5 - 6)
CH = Vector((-0.55, -0.78, 0.005))
ch = O2.charco("charco", L["raiz"], CH)
B.esc(ch["raiz"], 0, 0.001)
B.esc(ch["raiz"], f5 - 7, (0.5, 0.5, 1))
B.esc(ch["raiz"], f5 - 2, (1.1, 1.1, 1))
B.esc(ch["raiz"], f5 + 4, 1.0)
oj1 = O2.ojota("ojota_izq", L["raiz"], CH + Vector((-0.38, -0.3, 0)), rz=0.5)
oj2 = O2.ojota("ojota_der", L["raiz"], CH + Vector((0.42, -0.22, 0)), rz=-0.3)
toa = O2.toalla_piso("toalla_piso", L["raiz"], CH + Vector((0.25, 0.32, 0.01)))
for o in (oj1, oj2, toa):
    B.visible(o, f5 - 6, F["PLOP"] + 2)

# --- S5: llega Pancho, se acuesta encima del charco y suspira feliz
pan = O2.perro("pancho", L["raiz"], (-1.9, -1.2, 0))
pancho = pan["raiz"]
B.rot(pancho, 1, (0, 0, -75))
B.visible(pancho, F["S5"])
B.pos(pancho, F["S5"] + 4, Vector((-1.9, -1.0, 0)))
B.pos(pancho, F["ECHA"] - 4, CH + Vector((-0.12, -0.02, 0.012)))
B.rot(pancho, F["ECHA"] - 4, (0, 0, -95))
O2.perro_camina(pan, F["S5"] + 4, F["ECHA"] - 4)
O2.perro_echado(pan, F["ECHA"] + 2)
B.rot(pan["cabeza"], F["ECHA"] + 2, (0, 0, 0))
B.rot(pan["cabeza"], F["ECHA"] + 8, (-20, 0, 0))
for o in pan["ojos"]:
    B.esc(o, F["ECHA"] + 4, 1.0)
    B.esc(o, F["ECHA"] + 9, (1, 1, 0.15))
for k, oreja in enumerate(pan["orejas"]):
    B.rot(oreja, F["ECHA"] + 2, (0, 0, 0))
    B.rot(oreja, F["ECHA"] + 8, (0, (40 if k == 0 else -40), 0))
# el charco se aplasta un poquito cuando se le tira encima
B.esc(ch["cuerpo"], F["ECHA"] + 1, 1.0)
B.esc(ch["cuerpo"], F["ECHA"] + 4, (1.08, 1.08, 0.7))
B.esc(ch["cuerpo"], F["ECHA"] + 9, 1.0)

# --- S6: vibra el celu al lado del charco; aparecen los ojos y se estira para ver la pantalla
cel = O.celular("celu", L["raiz"], CH + Vector((0.62, -0.2, 0.006)), fuerza=0.0)
cel["raiz"].rotation_euler = (0, 0, math.radians(18))
bsdf = cel["material"].node_tree.nodes["Principled BSDF"]
bsdf.inputs["Emission Strength"].default_value = 0.0
bsdf.inputs["Emission Strength"].keyframe_insert("default_value", frame=F["VIBRA"])
bsdf.inputs["Emission Strength"].default_value = 0.9
bsdf.inputs["Emission Strength"].keyframe_insert("default_value", frame=F["VIBRA"] + 3)
base_cel = Vector(cel["raiz"].location)
for k, f in enumerate(range(F["VIBRA"], F["S7"] - 2, 2)):
    zumba = (f - F["VIBRA"]) % 24 < 14
    d = 0.008 if zumba else 0.0
    B.pos(cel["raiz"], f, base_cel + Vector((d * (1 if k % 2 else -1), 0, 0)))
ojos = ch["ojos"]
B.esc(ojos, F["VIBRA"] + 6, 0.001)
B.esc(ojos, F["VIBRA"] + 12, (1.2, 1.2, 1.2))
B.esc(ojos, F["VIBRA"] + 16, 1.0)
B.pos(ojos, F["VIBRA"] + 12, (0, -0.05, 0.02))
B.pos(ojos, F["MEGA"] + 6, (0.3, -0.2, 0.05))
B.rot(ojos, F["MEGA"] + 6, (0, 0, -30))
for pu in ch["pupilas"]:
    B.pos(pu, F["VIBRA"] + 12, (0, -0.045, 0.005))
    B.pos(pu, F["MEGA"] + 6, (0.02, -0.045, -0.012))
B.esc(ch["cuerpo"], F["MEGA"], 1.0)
B.esc(ch["cuerpo"], F["MEGA"] + 8, (1.0, 1.0, 1.0))
B.esc(ojos, F["AIRE"], 1.0)
B.esc(ojos, F["AIRE"] + 6, (1.5, 1.5, 1.6))
# el perro abre un ojo, intrigado
for o in pan["ojos"]:
    B.esc(o, F["AIRE"], (1, 1, 0.15))
    B.esc(o, F["AIRE"] + 5, (1, 1, 0.7))

# --- S7: ¡plop! el charco se rearma en Gustavo (goteando, decidido); Pancho queda ofendido
fp = F["PLOP"]
G2 = P.personaje("gustavo_mojado", elenco.ELENCO["gustavo"])
GP = CH + Vector((0, 0.0, 0))
B.pos(G2["raiz"], 1, GP)
B.rot(G2["raiz"], 1, (0, 0, 0))
P.parado(G2, 1)
B.visible(G2["raiz"], fp)
B.esc(G2["raiz"], fp, (1.5, 1.5, 0.12))
B.esc(G2["raiz"], fp + 4, (0.85, 0.85, 1.2))
B.esc(G2["raiz"], fp + 8, (1.05, 1.05, 0.95))
B.esc(G2["raiz"], fp + 12, 1.0)
B.visible(ch["raiz"], 0, fp)
P.cejas(G2, fp, -22, 0.0)
P.boca(G2, fp, 0.0, 0.7)
P.pose(G2, fp + 6, {"hombroL": (-30, 0, 20), "hombroR": (-30, 0, -20), "codoL": (-90, 0, 0), "codoR": (-90, 0, 0)})
P.pose(G2, fp + 12, {"hombroL": (-20, 0, 30), "hombroR": (-20, 0, -30)})
P.parpadeos(G2, fp + 10, F["S8"])
O2.gotas("goteo2", G2["cintura"], (0.1, -0.15, 0.0), fp + 4, F["S8"], cada=4, caida=0.6, r=0.02)
O2.gotas("goteo3", G2["cabeza"], (-0.12, -0.1, 0.1), fp + 6, F["S8"], cada=6, caida=1.0, r=0.018)
B.rot(G2["raiz"], fp + 14, (0, 0, 0))
B.rot(G2["raiz"], F["S8"] - 4, (0, 0, -60))
P.caminar(G2, fp + 16, F["S8"] + 2, periodo=10, amp=30, brazos=30)
B.pos(G2["raiz"], fp + 16, GP)
B.pos(G2["raiz"], F["S8"] + 2, GP + Vector((0.7, -0.4, 0)))
# Pancho cae al piso seco y lo mira ofendido
B.pos(pancho, fp, CH + Vector((-0.12, -0.02, 0.012)))
B.pos(pancho, fp + 4, CH + Vector((-0.12, -0.02, 0.25)))
B.pos(pancho, fp + 9, CH + Vector((-0.12, -0.02, 0.0)))
B.rot(pan["cabeza"], fp + 6, (-20, 0, 0))
B.rot(pan["cabeza"], fp + 12, (10, 0, -40))
for o in pan["ojos"]:
    B.esc(o, fp + 2, (1, 1, 0.7))
    B.esc(o, fp + 5, (1.3, 1.3, 1.3))
    B.esc(o, fp + 14, (1.1, 1.1, 0.5))

# ================================================================== MAPA a pleno sol, con huellitas mojadas
M = E.mapa("sol")
gm = P.personaje("gustavo_mapa", elenco.ELENCO["gustavo"])
P.cejas(gm, F["S8"], -18, 0.0)
P.boca(gm, F["S8"], 0.1, 0.8)
K.secuencia_mapa(tomas, M, [gm], F["S8"], F["TRIUN"] + 4, F["S9"], huellitas=True, nombre_toma="S8")
O2.gotas("goteo_mapa", gm["cintura"], (0, 0, -0.1), F["S8"], F["S9"], cada=4, caida=0.5, r=0.03)

# ================================================================== LOCAL: facturas, cupón y "Ventilador... estás despedido"
LC = E.local()
cli = P.personaje("gustavo_local", elenco.ELENCO["gustavo"])
band = O2.bandeja_facturas("bandeja", None, E.LOCAL)


def despedido(c, f0):
    fv = F["VENT"]
    # mira a un costado, a un ventilador imaginario, y lo señala serio
    P.pose(c, fv - 4, {"cabeza": (0, 0, 0), "hombroR": (-20, 0, -20), "codoR": (-20, 0, 0)})
    P.pose(c, fv + 4, {"cabeza": (0, 0, 40), "hombroR": (-85, 0, 35), "codoR": (-5, 0, 0)})
    P.mirar_a(c, fv + 4, 0.03, 0)
    P.cejas(c, fv + 2, -22, 0.0)
    P.pose(c, F["FIN"] - 2, {"cabeza": (0, 0, 10), "hombroR": (-85, 0, 30)})


K.secuencia_local(tomas, V, cli, band, F["S9"], F["S10"], F["FIN"], t("listo"), t("sábado"), gesto=despedido,
                  sonrisa=0.4)

# ================================================================== CÁMARAS Y LUZ POR TOMA
CALOR = (B.hx("#F0B888"), 0.35)
K.mundo_por_toma(0, *CALOR)
K.mundo_por_toma(F["S8"], *M["mundo"])
K.mundo_por_toma(F["S9"], B.hx("#3A2A1A"), 0.3)

tm = Vector((2.49, 0.75, 1.55))
c2 = K.cabeza(G, F["S2"])
tomas.toma("S1", F["S1"], F["S2"] - 1,
           [(1, tm + Vector((-0.55, -0.12, 0.0)), tm + Vector((0, 0, 0.05))),
            (30, tm + Vector((-0.75, -0.2, 0.05)), tm + Vector((0, -0.1, 0.12))),
            (40, Vector((1.55, -0.6, 1.6)), Vector((0.4, 0.2, 1.15))),
            (F["S2"] - 1, Vector((1.5, -1.75, 1.6)), Vector((0.1, 0.0, 1.0)))], lente=30, foco=None)
tomas.toma("S2", F["S2"], F["S3"] - 1,
           [(F["S2"], c2 + Vector((1.6, -0.45, 0.0)), c2 + Vector((0.0, -0.3, -0.15))),
            (F["S3"] - 1, c2 + Vector((1.35, -0.4, 0.0)), c2 + Vector((0.0, -0.3, -0.12)))], lente=28,
           foco=G["cabeza"], apertura=2.8)
vc = Vector((0.12, -0.62, 1.12))
tomas.toma("S3", F["S3"], F["S4"] - 1,
           [(F["S3"], vc + Vector((0.85, 0.45, 0.12)), vc + Vector((0, 0.0, -0.02))),
            (F["S4"] - 1, vc + Vector((0.6, 0.35, 0.06)), vc + Vector((0, 0.0, -0.06)))], lente=32,
           foco=vent["cabezal"], apertura=3.2)
c4 = K.cabeza(G, F["S4"])
tomas.toma("S4", F["S4"], F["S5"] - 1,
           [(F["S4"], c4 + Vector((-0.9, -1.0, 0.05)), c4 + Vector((0, 0, -0.12))),
            (F["S5"] - 1, Vector((-1.3, -2.0, 0.9)), Vector((-0.4, -0.5, 0.15)))], lente=30)
tomas.toma("S5", F["S5"], F["S6"] - 1,
           [(F["S5"], CH + Vector((0.1, -1.6, 0.75)), CH + Vector((-0.4, 0, 0.05))),
            (F["S6"] - 1, CH + Vector((0.05, -1.2, 0.6)), CH + Vector((-0.1, 0, 0.05)))], lente=30)
tomas.toma("S6", F["S6"], F["S7"] - 1,
           [(F["S6"], CH + Vector((0.55, -1.45, 0.75)), CH + Vector((0.3, -0.12, 0.0))),
            (F["AIRE"], CH + Vector((0.4, -1.2, 0.6)), CH + Vector((0.22, -0.1, 0.03))),
            (F["S7"] - 1, CH + Vector((0.35, -1.05, 0.52)), CH + Vector((0.18, -0.08, 0.04)))], lente=32,
           foco=ch["ojos"], apertura=2.4)
tomas.toma("S7", F["S7"], F["S8"] - 1,
           [(F["S7"], CH + Vector((1.5, -1.0, 0.8)), CH + Vector((0, 0, 0.55))),
            (F["S8"] - 1, CH + Vector((1.65, -0.75, 0.9)), CH + Vector((0.3, -0.1, 0.65)))], lente=28)
tomas.lista.sort(key=lambda x: x[1])
# en el mapa la cámara viaja rápido: menos obturador para que no se empaste
B.OBTURADOR["S8"] = 0.15
K.guardar_tiempos("aire", F, tomas)
B.renderizar(tomas.lista, args)
