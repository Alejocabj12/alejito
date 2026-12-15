"""Video 1 · TELE — "El penal". Fondo 3D de todas las tomas (el cierre lo arma Remotion).

blender -b --factory-startup -P blender/tele.py -- --salida build/tele/fondo [--tomas S1] [--fotos 30]
Los tiempos salen de audio/tele/palabras-final.json (voz real ya recortada).
"""
import json
import math
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402

import base as B  # noqa: E402
import elenco  # noqa: E402
import escenarios as E  # noqa: E402
import objetos as O  # noqa: E402
import personajes as P  # noqa: E402
from base import s2f  # noqa: E402

args = B.argumentos()
PAL = json.load(open(os.path.join(B.RAIZ, "audio", "tele", "palabras-final.json"), encoding="utf-8"))


def t(palabra, desde=0.0):
    """Segundo en que empieza la primera palabra que arranca con `palabra` después de `desde`."""
    for w in PAL:
        if w["inicio"] >= desde and "".join(c for c in w["texto"].lower() if c.isalnum()).startswith(palabra):
            return w["inicio"]
    raise KeyError(palabra)


def tf(palabra, desde=0.0):
    for w in PAL:
        if w["inicio"] >= desde and "".join(c for c in w["texto"].lower() if c.isalnum()).startswith(palabra):
            return w["fin"]
    raise KeyError(palabra)


# ------------------------------------------------------------------ línea de tiempo (frames)
F = {}
F["S1"] = 1
F["S2"] = s2f(t("afuera"))
F["S3"] = s2f(t("el", t("niño") + 0.3))
F["PUM"] = s2f(t("pum"))
F["S4"] = F["PUM"] - 3
F["S5"] = s2f(t("la", t("antena")))
F["PFF"] = s2f(t("pfff"))
F["S5b"] = s2f(tf("murió")) - 4
F["S6"] = s2f(t("el", t("murió"))) - 12
F["S7"] = s2f(t("en", t("vecino")))
F["MEGA"] = s2f(t("mega"))
F["S8"] = s2f(t("una", t("milenium")))
F["S9"] = s2f(t("paraguas"))
F["TRIUN"] = s2f(t("triunvirato"))
F["S10"] = s2f(t("docena"))
F["S11"] = s2f(t("listo"))
F["FIN"] = s2f(t("sábado"))
print("TIEMPOS", F, flush=True)

s = B.escena_base(args.muestras, args.escala, blur=not args.sin_blur)
B.bloom(1.2, 0.25, 0.5)

# ================================================================== LIVING
L = E.living()
tv = L["tele"]
ctl = tv["ctl"]
ruben = P.personaje("ruben", elenco.ELENCO["ruben"])
R = ruben
SENT = Vector((0, 0.08, 0.1))


def sentado_en_sillon(f):
    B.pos(R["raiz"], f, SENT)
    P.sentado(R, f, 10)
    P.pose(R, f, {"cintura": (-10, 0, 0), "cuello": (6, 0, 0)})


B.clave(R["raiz"], "rotation_euler", 1, (0, 0, 0))
sentado_en_sillon(1)
mate = O.mate("mate", R["manoR"], (0.0, -0.05, -0.06))
mate.scale = (1.3, 1.3, 1.3)
alm = O.almohadon("almohadon_abrazo", R["cintura"], (0.0, -0.34, 0.22))
alm.rotation_euler = (math.radians(8), 0, 0)

# --- S1 gancho: tensión, mate frenado a mitad de camino, gota de sudor
f0, f1 = F["S1"], F["S2"] - 1
P.pose(R, f0, {"hombroR": (-58, 0, -24), "codoR": (-95, 0, 25), "hombroL": (-30, 0, 30), "codoL": (-80, 0, -40),
               "cabeza": (4, 0, 0)})
P.pose(R, f1, {"hombroR": (-60, 0, -24), "codoR": (-97, 0, 25), "cabeza": (2, 0, -2)})
P.ojos_escala(R, f0, 1.12, 1.08)
P.cejas(R, f0, -16, 0.012)
P.boca(R, f0, 0.15, 0, 0.3, 0.2)
P.mirar_a(R, f0, 0, 2)
P.mirar_a(R, f1, 0, 2)
P.lagrima("sudor", R["cabeza"], (0.1, -0.2, 0.15), f0 + 4, f1 - 4, caida=0.2)

# --- luz de la tele: titila suave mientras está prendida
B.clave(L["luz_tele"].data, "energy", 1, 120)
B.clave(L["luz_tele"].data, "energy", F["PFF"], 120)
B.ruido(L["luz_tele"].data, "energy", 0, 35, 3)
B.clave(L["luz_tele"].data, "energy", F["PFF"] + 9, 0)

# --- S3: el nueve toma carrera; zoom al arquero; Rubén aprieta el almohadón
mp = ctl["mapping"]
for f, z in ((1, 1.0), (F["S3"], 1.05), (F["S4"] + 2, 1.75)):
    c = (0.5, 0.56)
    mp.inputs["Scale"].default_value = (1 / z, 1 / z, 1)
    mp.inputs["Location"].default_value = (c[0] * (1 - 1 / z), c[1] * (1 - 1 / z), 0)
    mp.inputs["Scale"].keyframe_insert("default_value", frame=f)
    mp.inputs["Location"].keyframe_insert("default_value", frame=f)
for k, f in enumerate(range(F["S3"] + 4, F["S4"], 9)):
    B.esc(alm, f, (0.82, 1.0, 1.1))
    B.esc(alm, f + 4, (1.0, 1.0, 1.0))
P.pose(R, F["S3"], {"hombroL": (-35, 0, 35), "codoL": (-95, 0, -50), "cintura": (-4, 0, 0)})
P.pose(R, F["S4"], {"cintura": (6, 0, 0), "cabeza": (8, 0, 0)})

# --- S5: la tele hace pfff y se muere (se cierra en un puntito, humito)
nt = ctl["nodos"]
O.clave_nodo(nt, ctl["sy"], F["PFF"], 1.0)
O.clave_nodo(nt, ctl["sy"], F["PFF"] + 4, 0.015)
O.clave_nodo(nt, ctl["sx"], F["PFF"] + 4, 1.0)
O.clave_nodo(nt, ctl["sx"], F["PFF"] + 9, 0.01)
O.clave_nodo(nt, ctl["brillo"], F["PFF"] + 4, 3.0)
O.clave_nodo(nt, ctl["brillo"], F["PFF"] + 9, 8.0)
O.clave_nodo(nt, ctl["brillo"], F["PFF"] + 13, 0.0)
humo_pos = (0, -2.45, 0.95 + tv["alto"] / 2 + 0.05)
O.humo("humo_tele", humo_pos, F["PFF"] + 6, dur=45, n=8)
P.ojos_escala(R, F["S5"], 1.0, 1.0)
P.boca(R, F["S5"], 0.1, 0, 0.2, 0.0)
P.boca(R, F["PFF"] + 2, 0.4, 0, 0, 0.9)
P.ojos_escala(R, F["PFF"] + 2, 1.3, 1.15)
P.cejas(R, F["PFF"] + 2, -22, 0.03)

# --- S5b: se acerca a la tele, se ve "en el reflejo" y le da dos palmaditas
FRENTE = Vector((0.05, -1.3, 0.0))
fb = F["S5b"]
B.clave(R["raiz"], "location", fb - 1, SENT, interp="CONSTANT")
B.clave(R["raiz"], "location", fb - 0.4, FRENTE, interp="CONSTANT")
B.clave(R["raiz"], "location", F["S6"] - 1, FRENTE, interp="CONSTANT")
B.clave(R["raiz"], "location", F["S6"] - 0.4, SENT)
P.pose(R, fb - 1, {"caderaL": (-90, 0, 10), "caderaR": (-90, 0, -10), "rodillaL": (90, 0, 0), "rodillaR": (90, 0, 0),
                   "cintura": (-10, 0, 0)}, interp="CONSTANT")
P.pose(R, fb - 0.4, {"caderaL": (-10, 0, 6), "caderaR": (-10, 0, -6), "rodillaL": (20, 0, 0), "rodillaR": (20, 0, 0),
                     "cintura": (24, 0, 0), "cabeza": (-10, 0, 8), "hombroL": (-20, 0, 20), "codoL": (-30, 0, 0)},
       interp="CONSTANT")
P.cejas(R, fb, -26, 0.03)
P.boca(R, fb, 0.0, 0.0, 1.0, 0.0)
P.ojos_escala(R, fb, 1.0, 1.0)
for k, fp in enumerate((fb + 6, fb + 18)):
    P.pose(R, fp - 5, {"hombroR": (-70, 0, -10), "codoR": (-30, 0, 0)})
    P.pose(R, fp, {"hombroR": (-92, 0, -6), "codoR": (-6, 0, 0)})
    P.pose(R, fp + 5, {"hombroR": (-70, 0, -10), "codoR": (-30, 0, 0)})
P.pose(R, F["S6"] - 1, {"hombroR": (-70, 0, -10), "codoR": (-30, 0, 0)}, interp="CONSTANT")

# --- S6: el vecino grita el gol, tiembla el cuadro; Rubén con una lagrimita y el mate goteando
f6 = F["S6"]
sentado_en_sillon(f6 - 0.4)
P.pose(R, f6 - 0.4, {"cintura": (-6, 0, 0), "cabeza": (10, 0, -6), "hombroR": (-40, 0, -24), "codoR": (-80, 0, 20),
                     "hombroL": (-30, 0, 30), "codoL": (-80, 0, -40)})
cuadro = L["cuadro"]
B.rot(cuadro, f6 + 2, (0, 0, -90))
B.rot(cuadro, f6 + 30, (0, 0, -90))
B.ruido(cuadro, "rotation_euler", 1, 0.12, 1.2)
B.rot(cuadro, f6 + 34, (0, 0, -90))
P.boca(R, f6, 0.0, 0.0, 1.0, 0.0)
P.cejas(R, f6, -28, 0.02)
P.ojos_escala(R, f6, 0.85, 1.0)
P.mirar_a(R, f6, 20, -8)
P.lagrima("lagrima", R["cabeza"], (0.1, -0.215, 0.02), f6 + 12, F["S7"] - 2, caida=0.16)
for k in range(4):
    g = B.esfera(f"gota_mate{k}", 0.012, (0, -0.05, -0.08), escala=(0.8, 0.8, 1.3),
                 material=B.mat("agua_mate", B.hx("#7A9A3A"), 0.05, transmision=0.3), padre=R["manoR"])
    a = f6 + 8 + k * 10
    B.esc(g, 0, 0.001)
    B.esc(g, a, 1.0)
    B.pos(g, a, (0, -0.05, -0.08))
    B.pos(g, a + 9, (0, -0.05, -0.45))
    B.esc(g, a + 10, 0.001)

# --- S7: vibra el celu en el apoyabrazos
cel = O.celular("celu", L["raiz"], (-0.44, 0.05, 0.69), fuerza=0.0)
cel["raiz"].rotation_euler = (0, 0, math.radians(-14))
mcel = cel["material"]
bsdf = mcel.node_tree.nodes["Principled BSDF"]
bsdf.inputs["Emission Strength"].default_value = 0.0
bsdf.inputs["Emission Strength"].keyframe_insert("default_value", frame=F["S7"] + 2)
bsdf.inputs["Emission Strength"].default_value = 0.9
bsdf.inputs["Emission Strength"].keyframe_insert("default_value", frame=F["S7"] + 5)
base_cel = Vector((-0.44, 0.05, 0.69))
for k, f in enumerate(range(F["S7"] + 4, F["S8"] - 2, 2)):
    zumba = (f - F["S7"] - 4) % 24 < 14
    d = 0.006 if zumba else 0.0
    B.pos(cel["raiz"], f, base_cel + Vector((d * (1 if k % 2 else -1), 0, 0)))
P.boca(R, F["S7"], 0.0, 0.0, 0.6, 0.0)

# --- S8: ojos enormes con la tele de 65" reflejada, sonrisa
f8 = F["S8"]
P.pose(R, f8, {"cintura": (8, 0, 0), "cabeza": (-4, 0, 0)})
P.ojos_escala(R, f8, 1.0, 1.0)
P.ojos_escala(R, f8 + 8, 1.35, 1.22)
P.cejas(R, f8, -10, 0.045)
P.boca(R, f8, 0.0, 0.2)
P.boca(R, f8 + 10, 0.55, 1.0)
P.mirar_a(R, f8, 0, 0)
for k, mir in enumerate(R["miradas"]):
    refl = B.plano(f"reflejo_tv{k}", 0.032, 0.018, (0, -0.06 * 0.75 - 0.008, 0.005),
                   B.mat_emision("reflejo_tv", (0.9, 0.95, 1.0), 4.0), mir, rot=(math.radians(90), 0, 0))
    B.esc(refl, 0, 0.001)
    B.esc(refl, f8 + 4, 0.001)
    B.esc(refl, f8 + 16, 1.0)
P.parpadeos(R, 1, F["S5"])
P.parpadeos(R, F["S7"], F["S8"])

# ================================================================== EXTERIOR (S2 y S4)
X = E.exterior()
cab = X["antena_cab"]
B.rot(cab, 1, (0, 0, 0))
B.rot(cab, F["S4"] + 40, (0, 0, 0))
B.ruido(cab, "rotation_euler", 2, 0.25, 6)
B.ruido(cab, "rotation_euler", 0, 0.08, 4)
B.rot(X["antena"], 1, (0, 0, 0))
B.rot(X["antena"], F["S4"] + 40, (0, 0, 0))
B.ruido(X["antena"], "rotation_euler", 1, 0.04, 7)
punta = X["punta_antena"]
rayo = O.rayo("rayo", punta + Vector((3, 6, 26)), punta, ancho=0.12)
B.visible(rayo, F["PUM"], F["PUM"] + 7)
rayo2 = O.rayo("rayo_rama", punta + Vector((3, 6, 26)) * 0.5 + punta * 0.5 + Vector((0, 0, 2)),
               punta + Vector((-6, 4, 6)), ancho=0.05)
B.visible(rayo2, F["PUM"] + 1, F["PUM"] + 5)
for fl, e in ((F["PUM"] - 1, 0), (F["PUM"], 60000), (F["PUM"] + 2, 8000), (F["PUM"] + 4, 50000), (F["PUM"] + 9, 0)):
    B.clave(X["flash"].data, "energy", fl, e, interp="LINEAR")
for fl, e in ((F["PUM"] - 1, 0), (F["PUM"], 1500), (F["PUM"] + 3, 300), (F["PUM"] + 5, 1200), (F["PUM"] + 10, 0)):
    B.clave(L["flash"].data, "energy", fl, e, interp="LINEAR")
O.chispas("chispas", punta, F["PUM"] + 1, n=26, alcance=1.6)
O.chispas("chispas2", punta, F["PUM"] + 6, n=14, alcance=1.0)
O.humo("humo_antena", punta + Vector((0, 0, 0.1)), F["PUM"] + 6, dur=50, n=6, color="#505058")

# ================================================================== MAPA (S9)
M = E.mapa("lluvia")
ruta = M["ruta"]
largo = E.largo_ruta(ruta)
f9a, f9b = F["S9"], F["TRIUN"] + 4
caminante = P.personaje("ruben_mapa", elenco.ELENCO["ruben"])
caminante["raiz"].scale = (9, 9, 9)
par = O.paraguas("paraguas_mapa", caminante["manoR"], (0, 0, 0.42), color="#D23A3A")
P.pose(caminante, f9a, {"hombroR": (-150, 0, -10), "codoR": (-20, 0, 0)})
P.caminar(caminante, f9a, f9b, periodo=10, amp=34, brazos=0)
P.pose(caminante, f9a + 1, {"hombroR": (-150, 0, -10), "codoR": (-20, 0, 0)})
P.boca(caminante, f9a, 0.2, 1.0)
P.cejas(caminante, f9a, 18, 0.0)
cuerpo = caminante["raiz"]
for f in range(f9a - 2, f9b + 12, 2):
    k = B.base.suave((f - f9a) / (f9b - f9a)) if False else 0.5 - 0.5 * math.cos(math.pi * max(0, min(1, (f - f9a) / (f9b - f9a))))
    p, d = E.punto_en_ruta(ruta, k * (largo - 6))
    cuerpo.location = E.MAPA + p + Vector((0, 0, 0.3))
    cuerpo.rotation_euler = (0, 0, math.atan2(d.y, d.x) + math.pi / 2)
    cuerpo.keyframe_insert("location", frame=f)
    cuerpo.keyframe_insert("rotation_euler", frame=f)
ruta_o = M["ruta_obj"]
ruta_o.data.bevel_factor_end = 0.0
ruta_o.data.keyframe_insert("bevel_factor_end", frame=f9a)
ruta_o.data.bevel_factor_end = 1.0
ruta_o.data.keyframe_insert("bevel_factor_end", frame=f9b)
pin = M["pin"]
pin_final = Vector(pin.location)
B.esc(pin, 0, 0.001)
B.esc(pin, F["TRIUN"] - 8, 0.001)
B.pos(pin, F["TRIUN"] - 8, pin_final + Vector((0, 0, 40)))
B.esc(pin, F["TRIUN"] - 7, 1.0)
B.pos(pin, F["TRIUN"] + 2, pin_final, interp="BEZIER")
B.esc(pin, F["TRIUN"] + 2, (1.25, 1.25, 0.75))
B.esc(pin, F["TRIUN"] + 7, (0.92, 0.92, 1.12))
B.esc(pin, F["TRIUN"] + 12, 1.0)
pin.rotation_euler.z = 0

# ================================================================== LOCAL (S10 y S11)
LC = E.local()
cli = P.personaje("ruben_local", elenco.ELENCO["ruben"])
pan = P.personaje("panadera", elenco.ELENCO["panadera"])
CLI = E.LOCAL + Vector((0.55, -0.05, 0))
B.pos(cli["raiz"], 1, CLI)
B.rot(cli["raiz"], 1, (0, 0, 180))
P.parado(cli, 1)
B.pos(pan["raiz"], 1, E.LOCAL + Vector((0.45, 1.35, 0)))
P.parado(pan, 1)
P.boca(pan, 1, 0.0, 0.8)
P.parpadeos(pan, F["S10"], F["FIN"])
P.parpadeos(cli, F["S10"], F["FIN"])
f10, f11 = F["S10"], F["S11"]
# la panadera le da la bolsa
bol = O.bolsa("bolsa", None, E.LOCAL + Vector((0.45, 0.95, 1.0)))
B.pos(bol, f10, E.LOCAL + Vector((0.45, 1.05, 1.15)))
B.pos(bol, f10 + 14, E.LOCAL + Vector((0.62, 0.42, 1.0)))
P.pose(pan, f10, {"hombroL": (-60, 0, 10), "hombroR": (-60, 0, -10), "codoL": (-30, 0, 0), "codoR": (-30, 0, 0)})
P.pose(pan, f10 + 16, {"hombroL": (0, 10, 0), "hombroR": (0, -10, 0), "codoL": (-10, 0, 0), "codoR": (-10, 0, 0)})
# cupón sobre el mostrador; Rubén lo completa con la lengua afuera
cup = O.cupon("cupon", None, E.LOCAL + Vector((0.45, 0.42, 1.006)))
cup.rotation_euler.z = math.radians(180)
cup_lleno = O.cupon("cupon_lleno", None, E.LOCAL + Vector((0.45, 0.42, 1.006)), lleno=True)
cup_lleno.rotation_euler.z = math.radians(180)
B.visible(cup, 0, f10 + 40)
B.visible(cup_lleno, f10 + 40, None)
bir = O.birome("birome", cli["manoR"], (0.0, -0.02, -0.05))
bir.rotation_euler = (math.radians(30), 0, 0)
P.pose(cli, f10, {"cintura": (14, 0, 0), "cabeza": (16, 0, -8), "hombroR": (-55, 0, 10), "codoR": (-60, 0, 0),
                  "hombroL": (-40, 0, -10), "codoL": (-70, 0, 0)})
for k, f in enumerate(range(f10 + 18, f11 - 4, 3)):
    P.pose(cli, f, {"hombroR": (-55 + (3 if k % 2 else -3), 0, 10 + (k % 5) * 2)})
P.lengua_afuera(cli, f10 + 14, False)
P.lengua_afuera(cli, f10 + 18, True)
P.lengua_afuera(cli, f11 - 2, True)
P.lengua_afuera(cli, f11 + 2, False)
P.boca(cli, f10 + 16, 0.35, 0.0)
P.mirar_a(cli, f10 + 10, 0, -18)
P.cejas(cli, f10 + 10, 14, 0.0)
# S11: mete el cupón en la urna y habla a cámara
urna_top = E.LOCAL + Vector((1.25, 0.55, 1.0 + 0.37))
B.pos(cup_lleno, f11, E.LOCAL + Vector((0.45, 0.42, 1.006)))
B.pos(cup_lleno, f11 + 10, urna_top + Vector((0, 0, 0.18)))
B.rot(cup_lleno, f11, (0, 0, 180))
B.rot(cup_lleno, f11 + 10, (90, 0, 180))
B.pos(cup_lleno, f11 + 16, urna_top + Vector((0, 0, -0.06)))
B.esc(cup_lleno, f11 + 15, 1.0)
B.esc(cup_lleno, f11 + 17, 0.001)
P.pose(cli, f11, {"cintura": (6, 0, 0), "cabeza": (4, 0, -20), "hombroL": (-70, 0, -30), "codoL": (-20, 0, 0)})
P.pose(cli, f11 + 16, {"hombroL": (-30, 0, 10), "codoL": (-20, 0, 0)})
B.rot(cli["raiz"], f11 + 14, (0, 0, 180))
B.rot(cli["raiz"], f11 + 26, (0, 0, 338))
P.pose(cli, f11 + 26, {"cintura": (0, 0, 0), "cabeza": (0, 0, 0), "hombroR": (-20, 0, -20), "codoR": (-20, 0, 0)})
P.mirar_a(cli, f11 + 20, 0, 0)
P.cejas(cli, f11 + 20, -6, 0.025)
P.hablar(cli, PAL, t("listo"), t("sábado"), s2f, sonrisa=0.8)
# pulgar arriba en "en grande"
fg = s2f(t("grande")) - 6
P.pose(cli, fg, {"hombroL": (-90, 0, 20), "codoL": (-80, 0, 0)})
P.pose(cli, fg - 8, {"hombroL": (-30, 0, 10), "codoL": (-20, 0, 0)})

# ================================================================== CÁMARAS
tomas = []


def toma(nombre, f0, f1, claves, lente=35, foco=None, apertura=2.8):
    cam = B.camara("cam_" + nombre, lente, dof=foco, apertura=apertura)
    B.recorrido_camara(cam, [(f, Vector(p), Vector(m)) for f, p, m in claves])
    tomas.append((nombre, f0, f1, cam))
    return cam


def cabeza(p, f, extra=(0, 0, 0)):
    """Posición real (mundo) de la cara del personaje en el frame f."""
    s.frame_set(int(f))
    return p["cabeza"].matrix_world.translation + Vector(extra)


def mundo_por_toma(f, rgb, fuerza):
    bg = s.world.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value = (*rgb, 1)
    bg.inputs["Strength"].default_value = fuerza
    for inp in (bg.inputs["Color"], bg.inputs["Strength"]):
        inp.keyframe_insert("default_value", frame=f)
    for fc in B._fcurves(s.world.node_tree.animation_data.action):
        for k in fc.keyframe_points:
            k.interpolation = "CONSTANT"


NOCHE = (B.hx("#1E1830"), 0.25)
for nombre_, f_ in (("S1", 0), ("S5", F["S5"]), ("S10", F["S10"])):
    mundo_por_toma(f_, *NOCHE)
mundo_por_toma(F["S2"], B.hx("#2A1E4A"), 0.6)
mundo_por_toma(F["S3"], *NOCHE)
mundo_por_toma(F["S4"], B.hx("#2A1E4A"), 0.6)
mundo_por_toma(F["S9"], *M["mundo"])
mundo_por_toma(F["S10"], B.hx("#3A2A1A"), 0.3)

ext = E.EXTERIOR
c1 = cabeza(R, F["S1"])
toma("S1", F["S1"], F["S2"] - 1,
     [(F["S1"], c1 + Vector((0.18, -1.15, -0.02)), c1 + Vector((0, 0, -0.06))),
      (F["S2"] - 1, c1 + Vector((0.08, -0.78, 0.0)), c1 + Vector((0, 0, -0.03)))],
     lente=40, foco=R["cabeza"], apertura=2.0)
toma("S2", F["S2"], F["S3"] - 1,
     [(F["S2"], ext + Vector((1.6, -5.2, 1.5)), ext + Vector((-1.3, 2, 4.9))),
      (F["S3"] - 1, ext + Vector((0.9, -4.2, 1.8)), ext + Vector((-1.45, 2, 5.8)))], lente=24)
toma("S3", F["S3"], F["S4"] - 1,
     [(F["S3"], (0.55, 0.75, 1.55), (0, -2.45, 1.0)), (F["S4"] - 1, (0.4, 0.2, 1.42), (0, -2.45, 1.0))],
     lente=35, foco=tv["pantalla"], apertura=4)
cam4 = toma("S4", F["S4"], F["S5"] - 1,
            [(F["S4"], ext + Vector((0.8, -4.6, 1.8)), ext + Vector((-1.4, 2, 6.0))),
             (F["S5"] - 1, ext + Vector((2.4, -9.5, 1.5)), ext + Vector((-0.6, 2, 4.4)))], lente=22)
B.ruido(cam4, "location", 0, 0.06, 1.5)
B.ruido(cam4, "location", 2, 0.05, 1.5, 3)
toma("S5", F["S5"], F["S5b"] - 1,
     [(F["S5"], (0.75, -0.55, 1.35), (-0.05, -2.45, 0.98)), (F["S5b"] - 1, (0.6, -0.9, 1.25), (-0.05, -2.45, 1.0))],
     lente=30, foco=tv["pantalla"], apertura=4)
cam5b = toma("S5b", F["S5b"], F["S6"] - 1,
             [(F["S5b"], (0.0, -2.36, 1.0), (0.05, -1.0, 1.25)), (F["S6"] - 1, (0.0, -2.36, 1.02), (0.05, -1.0, 1.3))],
             lente=26)
B.visible(tv["pantalla"], 0, F["S5b"])
B.visible(tv["pantalla"], F["S6"], None) if False else None
luz5b = B.luz_area("luz_reflejo", (0.0, -2.2, 1.3), (0.05, -1.2, 1.2), (0.7, 0.8, 1.0), 0, 0.8)
for fl, e in ((F["S5b"] - 1, 0), (F["S5b"], 45), (F["S6"] - 1, 45), (F["S6"], 0)):
    B.clave(luz5b.data, "energy", fl, e, interp="CONSTANT")
luz8 = B.luz_area("luz_cara_feliz", (-0.3, -1.3, 1.7), (0, 0.05, 1.4), (1.0, 0.9, 0.75), 0, 0.8)
for fl, e in ((F["S6"] + 21, 0), (F["S6"] + 22, 45), (F["S8"], 70), (F["S9"] - 1, 70), (F["S9"], 0)):
    B.clave(luz8.data, "energy", fl, e, interp="CONSTANT")
vid = B.plano("vidrio_reflejo", 0.3, 0.3, (0, 0, -0.04), B.mat("reflejo_negro", (0.01, 0.012, 0.03), 0.08, alfa=0.42,
              coat=1.0), cam5b)
B.visible(vid, F["S5b"], F["S6"])
for fp in (F["S5b"] + 6, F["S5b"] + 18):
    B.clave(cam5b, "location", fp - 1, cam5b.location.copy())
F["S6b"] = F["S6"] + 22
toma("S6", F["S6"], F["S6b"] - 1,
     [(F["S6"], (1.25, -1.75, 1.55), (2.5, -0.6, 1.72)), (F["S6b"] - 1, (1.5, -1.45, 1.62), (2.5, -0.6, 1.75))],
     lente=34)
toma("S6b", F["S6b"], F["S7"] - 1,
     [(F["S6b"], cabeza(R, F["S6b"], (0.45, -1.15, 0.0)), cabeza(R, F["S6b"], (0, 0, -0.1))),
      (F["S7"] - 1, cabeza(R, F["S7"] - 1, (0.25, -0.85, 0.05)), cabeza(R, F["S7"] - 1, (0, 0, -0.06)))], lente=34,
     foco=R["cabeza"], apertura=2.8)
toma("S7", F["S7"], F["S8"] - 1,
     [(F["S7"], (-0.75, -0.25, 1.15), (-0.44, 0.05, 0.69)), (F["S8"] - 1, (-0.6, -0.05, 1.02), (-0.44, 0.05, 0.69))],
     lente=40, foco=cel["raiz"], apertura=2.2)
toma("S8", F["S8"], F["S9"] - 1,
     [(F["S8"], cabeza(R, F["S8"], (0.05, -1.25, 0.02)), cabeza(R, F["S8"], (0, 0, -0.04))),
      (F["S9"] - 1, cabeza(R, F["S9"] - 1, (0.0, -0.85, 0.04)), cabeza(R, F["S9"] - 1, (0, 0, 0.0)))],
     lente=45, foco=R["cabeza"], apertura=2.0)
# mapa: la cámara sigue al caminante desde arriba y termina mirando el pin
cam9 = B.camara("cam_S9", 30)
claves9 = []
for f in range(F["S9"], F["S10"] - 8, 10):
    k = 0.5 - 0.5 * math.cos(math.pi * max(0, min(1, (f - f9a) / (f9b - f9a))))
    p, d = E.punto_en_ruta(ruta, k * (largo - 6))
    atras = -d * 70 + Vector((-d.y, d.x, 0)) * 20
    claves9.append((f, E.MAPA + p + atras + Vector((0, 0, 80 - 25 * k)), E.MAPA + p + d * 30 + Vector((0, 0, 6))))
p_fin = M["local"]
claves9.append((F["S10"] - 1, E.MAPA + p_fin - M["normal"] * 55 + Vector((0, 0, 34)), E.MAPA + p_fin + Vector((0, 0, 14))))
B.recorrido_camara(cam9, claves9)
tomas.append(("S9", F["S9"], F["S10"] - 1, cam9))
O.lluvia("lluvia_mapa", (0, 0, -6), tam=(30, 30, 14), n=1500, padre=cam9, velocidad=30, largo=0.5, fuerza=0.5)
cl = E.LOCAL
toma("S10", F["S10"], F["S11"] - 1,
     [(F["S10"], cl + Vector((2.0, -0.75, 1.62)), cl + Vector((0.45, 0.45, 1.15))),
      (F["S11"] - 1, cl + Vector((1.75, -0.55, 1.5)), cl + Vector((0.5, 0.35, 1.12)))], lente=30, foco=cli["cabeza"],
     apertura=3.5)
toma("S11", F["S11"], F["FIN"] + 2,
     [(F["S11"], cl + Vector((0.2, -1.9, 1.55)), cl + Vector((0.9, 0.3, 1.25))),
      (F["S11"] + 26, cl + Vector((0.4, -1.95, 1.5)), cl + Vector((0.55, 0.0, 1.35))),
      (F["FIN"] + 2, cl + Vector((0.5, -1.45, 1.45)), cl + Vector((0.55, -0.05, 1.35)))], lente=35,
     foco=cli["cabeza"], apertura=2.8)

json.dump({"F": F, "tomas": [(n, a, b) for n, a, b, _ in tomas]},
          open(os.path.join(B.RAIZ, "build", "tele-tiempos.json"), "w"), indent=1)
B.OBTURADOR["S9"] = 0.15
B.renderizar(tomas, args)
