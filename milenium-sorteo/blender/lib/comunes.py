"""Piezas que se repiten en los videos: tiempos de la voz, cámaras por toma, el mapa y el local."""
import json
import math
import os

import bpy
from mathutils import Vector

import base as B
import elenco
import escenarios as E
import objetos as O
import personajes as P
from base import s2f


class Voz:
    def __init__(self, video):
        self.pal = json.load(open(os.path.join(B.RAIZ, "audio", video, "palabras-final.json"), encoding="utf-8"))

    @staticmethod
    def _n(w):
        return "".join(c for c in w.lower() if c.isalnum())

    def t(self, palabra, desde=0.0):
        for w in self.pal:
            if w["inicio"] >= desde and self._n(w["texto"]).startswith(palabra):
                return w["inicio"]
        raise KeyError(palabra)

    def tf(self, palabra, desde=0.0):
        for w in self.pal:
            if w["inicio"] >= desde and self._n(w["texto"]).startswith(palabra):
                return w["fin"]
        raise KeyError(palabra)

    def f(self, palabra, desde=0.0):
        return s2f(self.t(palabra, desde))


class Tomas:
    def __init__(self):
        self.lista = []

    def toma(self, nombre, f0, f1, claves, lente=35, foco=None, apertura=2.8):
        cam = B.camara("cam_" + nombre, lente, dof=foco, apertura=apertura)
        B.recorrido_camara(cam, [(f, Vector(p), Vector(m)) for f, p, m in claves])
        self.lista.append((nombre, f0, f1, cam))
        return cam


def cabeza(p, f, extra=(0, 0, 0)):
    bpy.context.scene.frame_set(int(f))
    return p["cabeza"].matrix_world.translation + Vector(extra)


def mundo_por_toma(f, rgb, fuerza):
    s = bpy.context.scene
    bg = s.world.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value = (*rgb, 1)
    bg.inputs["Strength"].default_value = fuerza
    for inp in (bg.inputs["Color"], bg.inputs["Strength"]):
        inp.keyframe_insert("default_value", frame=f)
    for fc in B._fcurves(s.world.node_tree.animation_data.action):
        for k in fc.keyframe_points:
            k.interpolation = "CONSTANT"


def guardar_tiempos(video, F, tomas):
    json.dump({"F": F, "tomas": [(n, a, b) for n, a, b, _ in tomas.lista]},
              open(os.path.join(B.RAIZ, "build", f"{video}-tiempos.json"), "w"), indent=1)


# ------------------------------------------------------------------ mapa
def secuencia_mapa(tomas, M, caminantes, f_ini, f_llega, f_fin, escala=9, periodo=10, nombre_toma="MAPA",
                   altura_cam=80, huellitas=False, trencito=False, lluvia=False, separacion=5.0, inicio=0.0):
    """Uno o varios personajes recorren la ruta dorada hasta Milenium; el pin con el logo cae al llegar.
    caminantes: lista de dicts de personajes (el primero va adelante). Devuelve la cámara."""
    ruta = M["ruta"]
    largo = E.largo_ruta(ruta)
    s0 = inicio * (largo - 8)  # para tomas cortas: se arranca a mitad de camino
    for idx, c in enumerate(caminantes):
        c["raiz"].scale = (escala * c["cfg"].get("altura", 1.0),) * 3
        sigue = trencito and idx > 0
        P.caminar(c, f_ini, f_llega, periodo=periodo, amp=34, brazos=None if sigue else 26)
        if sigue:  # manos en los hombros del de adelante
            P.pose(c, f_ini - 2, {"hombroL": (-78, 0, 12), "hombroR": (-78, 0, -12), "codoL": (-25, 0, 0),
                                  "codoR": (-25, 0, 0)})
        atraso = idx * separacion * escala / 9
        for f in range(f_ini - 2, f_llega + 14, 2):
            k = 0.5 - 0.5 * math.cos(math.pi * max(0, min(1, (f - f_ini) / (f_llega - f_ini))))
            p, d = E.punto_en_ruta(ruta, max(0.0, s0 + k * (largo - 8 - s0) - atraso))
            c["raiz"].location = E.MAPA + p + Vector((0, 0, 0.3))
            c["raiz"].rotation_euler = (0, 0, math.atan2(d.y, d.x) + math.pi / 2)
            c["raiz"].keyframe_insert("location", frame=f)
            c["raiz"].keyframe_insert("rotation_euler", frame=f)
    ro = M["ruta_obj"]
    ro.data.bevel_factor_end = inicio
    ro.data.keyframe_insert("bevel_factor_end", frame=f_ini)
    ro.data.bevel_factor_end = 1.0
    ro.data.keyframe_insert("bevel_factor_end", frame=f_llega)
    pin = M["pin"]
    final = Vector(pin.location)
    B.esc(pin, 0, 0.001)
    B.esc(pin, f_llega - 8, 0.001)
    B.pos(pin, f_llega - 8, final + Vector((0, 0, 40)))
    B.esc(pin, f_llega - 7, 1.0)
    B.pos(pin, f_llega + 2, final)
    B.esc(pin, f_llega + 2, (1.25, 1.25, 0.75))
    B.esc(pin, f_llega + 7, (0.92, 0.92, 1.12))
    B.esc(pin, f_llega + 12, 1.0)
    if huellitas:
        agua = B.mat("huella", B.hx("#5AB8F0"), 0.05, coat=1.0, emis=B.hx("#5AB8F0"), fuerza=0.4)
        paso = 4.5 * escala / 9
        s_ = s0 + 6.0
        k_ = 0
        while s_ < largo - 10:
            p, d = E.punto_en_ruta(ruta, s_)
            lado = Vector((-d.y, d.x, 0)) * (0.9 if k_ % 2 else -0.9) * escala / 9
            h = B.esfera(f"huellita{k_}", 1.0, E.MAPA + p + lado + Vector((0, 0, 1.4)),
                         escala=(0.6 * escala / 9, 1.0 * escala / 9, 0.05), material=agua, seg=16, anillos=8,
                         rot=(0, 0, math.atan2(d.y, d.x) + math.pi / 2))
            # aparece cuando el caminante pasa por ahí
            u = (s_ - s0) / (largo - 8 - s0)
            fpaso = f_ini + (f_llega - f_ini) * math.acos(max(-1, min(1, 1 - 2 * u))) / math.pi
            sc = Vector(h.scale)
            B.esc(h, 0, 0.0001)
            B.esc(h, int(fpaso), 0.0001)
            B.esc(h, int(fpaso) + 3, sc)
            s_ += paso
            k_ += 1
    cam = B.camara("cam_" + nombre_toma, 30)
    claves = []
    for f in range(f_ini, f_fin - 8, 10):
        k = 0.5 - 0.5 * math.cos(math.pi * max(0, min(1, (f - f_ini) / (f_llega - f_ini))))
        p, d = E.punto_en_ruta(ruta, s0 + k * (largo - 6 - s0))
        atras = -d * 70 + Vector((-d.y, d.x, 0)) * 20
        claves.append((f, E.MAPA + p + atras + Vector((0, 0, altura_cam - 25 * k)), E.MAPA + p + d * 30 + Vector((0, 0, 6))))
    claves.append((f_fin - 1, E.MAPA + M["local"] - M["normal"] * 55 + Vector((0, 0, 34)),
                   E.MAPA + M["local"] + Vector((0, 0, 14))))
    B.recorrido_camara(cam, claves)
    tomas.lista.append((nombre_toma, f_ini, f_fin - 1, cam))
    if lluvia:
        O.lluvia("lluvia_mapa", (0, 0, -6), tam=(30, 30, 14), n=1500, padre=cam, velocidad=30, largo=0.5, fuerza=0.5)
    return cam


# ------------------------------------------------------------------ local
def secuencia_local(tomas, voz, cli, compra, f_compra, f_listo, f_fin, frase_ini, frase_fin, panadera=None,
                    gesto=None, sonrisa=0.8):
    """En Milenium: le dan la compra, completa el cupón (lengua afuera), lo mete en la urna y habla a cámara.
    compra: objeto ya armado (bolsa, bandeja, torta) que se desliza desde la panadera hasta el mostrador.
    gesto(f_desde): función opcional para el remate de cada video. Devuelve (toma A, toma B)."""
    L = E.LOCAL
    CLI = L + Vector((0.55, -0.05, 0))
    B.pos(cli["raiz"], 1, CLI)
    B.rot(cli["raiz"], 1, (0, 0, 180))
    P.parado(cli, 1)
    pan = panadera or P.personaje("panadera", elenco.ELENCO["panadera"])
    B.pos(pan["raiz"], 1, L + Vector((0.45, 1.35, 0)))
    P.parado(pan, 1)
    P.boca(pan, 1, 0.0, 0.8)
    P.parpadeos(pan, f_compra, f_fin)
    P.parpadeos(cli, f_compra, f_fin)
    fa, fb_ = f_compra, f_listo
    B.pos(compra, 1, L + Vector((0.45, 1.05, 1.15)))
    B.pos(compra, fa, L + Vector((0.45, 1.05, 1.15)))
    B.pos(compra, fa + 14, L + Vector((0.66, 0.42, 1.0)))
    P.pose(pan, fa, {"hombroL": (-60, 0, 10), "hombroR": (-60, 0, -10), "codoL": (-30, 0, 0), "codoR": (-30, 0, 0)})
    P.pose(pan, fa + 16, {"hombroL": (0, 16, 0), "hombroR": (0, -16, 0), "codoL": (-10, 0, 0), "codoR": (-10, 0, 0)})
    cup = O.cupon("cupon", None, L + Vector((0.4, 0.42, 1.006)))
    cup.rotation_euler.z = math.pi
    lleno = O.cupon("cupon_lleno", None, L + Vector((0.4, 0.42, 1.006)), lleno=True)
    lleno.rotation_euler.z = math.pi
    escribe = fa + 16
    B.visible(cup, 0, escribe + 22)
    B.visible(lleno, escribe + 22, None)
    bir = O.birome("birome", cli["manoR"], (0.0, -0.02, -0.05))
    bir.rotation_euler = (math.radians(30), 0, 0)
    P.pose(cli, fa, {"cintura": (14, 0, 0), "cabeza": (16, 0, -8), "hombroR": (-55, 0, 10), "codoR": (-60, 0, 0),
                     "hombroL": (-40, 0, -10), "codoL": (-70, 0, 0)})
    for k, f in enumerate(range(escribe, fb_ - 4, 3)):
        P.pose(cli, f, {"hombroR": (-55 + (3 if k % 2 else -3), 0, 10 + (k % 5) * 2)})
    P.lengua_afuera(cli, escribe - 2, False)
    P.lengua_afuera(cli, escribe + 2, True)
    P.lengua_afuera(cli, fb_ - 2, True)
    P.lengua_afuera(cli, fb_ + 2, False)
    P.boca(cli, escribe, 0.35, 0.0)
    P.mirar_a(cli, fa + 10, 0, -18)
    P.cejas(cli, fa + 10, 14, 0.0)
    urna_top = L + Vector((1.25, 0.55, 1.37))
    B.pos(lleno, fb_, L + Vector((0.4, 0.42, 1.006)))
    B.pos(lleno, fb_ + 10, urna_top + Vector((0, 0, 0.18)))
    B.rot(lleno, fb_, (0, 0, 180))
    B.rot(lleno, fb_ + 10, (90, 0, 180))
    B.pos(lleno, fb_ + 16, urna_top + Vector((0, 0, -0.06)))
    B.esc(lleno, fb_ + 15, 1.0)
    B.esc(lleno, fb_ + 17, 0.001)
    P.pose(cli, fb_, {"cintura": (6, 0, 0), "cabeza": (4, 0, -20), "hombroL": (-70, 0, -30), "codoL": (-20, 0, 0)})
    P.pose(cli, fb_ + 16, {"hombroL": (-30, 0, 10), "codoL": (-20, 0, 0)})
    B.rot(cli["raiz"], fb_ + 14, (0, 0, 180))
    B.rot(cli["raiz"], fb_ + 26, (0, 0, 338))
    P.pose(cli, fb_ + 26, {"cintura": (0, 0, 0), "cabeza": (0, 0, 0), "hombroR": (-20, 0, -20), "codoR": (-20, 0, 0)})
    P.mirar_a(cli, fb_ + 20, 0, 0)
    P.cejas(cli, fb_ + 20, -6, 0.025)
    P.hablar(cli, voz.pal, frase_ini, frase_fin, s2f, sonrisa=sonrisa)
    if gesto:
        gesto(cli, fb_ + 26)
    ta = tomas.toma("LOCAL_A", fa, fb_ - 1,
                    [(fa, L + Vector((2.0, -0.75, 1.62)), L + Vector((0.45, 0.45, 1.15))),
                     (fb_ - 1, L + Vector((1.75, -0.55, 1.5)), L + Vector((0.5, 0.35, 1.12)))], lente=30,
                    foco=cli["cabeza"], apertura=3.5)
    tb = tomas.toma("LOCAL_B", fb_, f_fin + 2,
                    [(fb_, L + Vector((0.2, -1.9, 1.55)), L + Vector((0.9, 0.3, 1.25))),
                     (fb_ + 26, L + Vector((0.4, -1.95, 1.5)), L + Vector((0.55, 0.0, 1.35))),
                     (f_fin + 2, L + Vector((0.5, -1.45, 1.45)), L + Vector((0.55, -0.05, 1.35)))], lente=35,
                    foco=cli["cabeza"], apertura=2.8)
    return ta, tb
