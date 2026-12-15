"""Premio del cierre girando despacio sobre fondo transparente (modelo genérico, sin marcas).

blender -b --factory-startup -P blender/premio.py -- --salida build/premios/tv --premio tv [--fotos 1,70]
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402

import base as B  # noqa: E402
import objetos as O  # noqa: E402

argv = sys.argv[sys.argv.index("--") + 1:]
premio = argv[argv.index("--premio") + 1]
argv = [a for i, a in enumerate(argv) if a != "--premio" and (i == 0 or argv[i - 1] != "--premio")]
sys.argv = sys.argv[:sys.argv.index("--") + 1] + argv
args = B.argumentos()
FR = 150

s = B.escena_base(args.muestras, args.escala, blur=False)
s.render.resolution_x, s.render.resolution_y = 1080, 1080
s.render.film_transparent = True
s.render.image_settings.color_mode = "RGBA"
B.color_mundo(B.hx("#3A2418"), 0.8)
raiz = B.vacio("premio")


def aire():
    r = B.vacio("aire", (0, 0, 0), raiz)
    blanco = B.mat("aire_blanco", B.hx("#F4F4F2"), 0.3, coat=0.5)
    gris = B.mat("aire_gris", B.hx("#B8BCC4"), 0.4)
    B.caja("aire_cuerpo", (0.44, 0.36, 0.78), (0, 0, 0.45), blanco, r, bisel=0.06)
    for i in range(9):  # rejilla de salida arriba
        B.caja(f"aire_rejilla{i}", (0.34, 0.012, 0.012), (0, -0.182, 0.62 + i * 0.022), gris, r, bisel=0.004)
    B.caja("aire_panel", (0.3, 0.2, 0.012), (0, 0.0, 0.846), B.mat("panel", B.hx("#2A2A30"), 0.2, coat=1), r, bisel=0.01)
    B.caja("aire_display", (0.08, 0.04, 0.004), (0.06, -0.03, 0.853), B.mat_emision("display", B.hx("#5AD0FF"), 3), r)
    for k in range(3):
        B.cilindro(f"aire_boton{k}", 0.012, 0.006, (-0.08 + k * 0.035, 0.04, 0.855),
                   material=B.mat_emision("boton", B.hx("#FFFFFF"), 1.5), padre=r)
    B.caja("aire_filtro", (0.3, 0.01, 0.34), (0, -0.181, 0.3), gris, r, bisel=0.008)
    for x in (-0.16, 0.16):
        for y in (-0.12, 0.12):
            B.esfera(f"aire_rueda{x}{y}", 0.03, (x, y, 0.03), material=B.mat("rueda", B.hx("#2A2A2A"), 0.5), padre=r)
    # manguera de salida
    for i in range(14):
        B.toro(f"aire_mang{i}", 0.07, 0.012, (0.0, 0.2 + i * 0.022, 0.55 - i * 0.012), rot=(math.radians(90), 0, 0),
               material=gris, padre=r)
    # aire frío saliendo (ondas celestes)
    for k in range(3):
        B.toro(f"aire_frio{k}", 0.12 + k * 0.05, 0.006, (0, -0.25 - k * 0.07, 0.72), rot=(math.radians(80), 0, 0),
               arco=120, material=B.mat("frio", B.hx("#9FE0FF"), 0.2, alfa=0.6, emis=B.hx("#9FE0FF"), fuerza=1.5),
               padre=r)
    return r, Vector((0, 0, 0.45)), 1.9


def parlante():
    r = B.vacio("parlante", (0, 0, 0), raiz)
    negro = B.mat("parl_negro", B.hx("#1E1E22"), 0.55)
    B.caja("parl_cuerpo", (0.42, 0.3, 0.62), (0, 0, 0.36), negro, r, bisel=0.07)
    for z, rr in ((0.47, 0.13), (0.22, 0.09)):
        B.cilindro(f"parl_cono{z}", rr, 0.02, (0, -0.15, z), rot=(math.radians(90), 0, 0),
                   material=B.mat("cono", B.hx("#2A2A2E"), 0.35), padre=r)
        B.toro(f"parl_aro{z}", rr + 0.008, 0.012, (0, -0.16, z), rot=(math.radians(90), 0, 0),
               material=B.mat_emision("aro_led", B.hx("#F2A229"), 6), padre=r)
        B.esfera(f"parl_centro{z}", rr * 0.3, (0, -0.16, z), escala=(1, 0.4, 1),
                 material=B.mat("centro", B.hx("#3A3A40"), 0.2, coat=1), padre=r)
    B.toro("parl_manija", 0.12, 0.022, (0, 0, 0.7), rot=(0, 0, 0), arco=180, material=negro, padre=r).rotation_euler = (
        math.radians(90), 0, 0)
    for k in range(4):
        B.cilindro(f"parl_boton{k}", 0.012, 0.008, (-0.06 + k * 0.04, -0.06, 0.672),
                   material=B.mat_emision("parl_btn", B.hx("#FFFFFF"), 1.2), padre=r)
    # notas musicales flotando
    for k in range(3):
        n = B.texto(f"nota{k}", "♪", 0.14, (0.25 - k * 0.25, -0.2, 0.8 + (k % 2) * 0.1),
                    B.mat_emision("nota", B.hx("#F2A229"), 3), r, rot=(math.radians(90), 0, 0), extrusion=0.01,
                    fuente="C:/Windows/Fonts/seguisym.ttf")
        _ = n
    return r, Vector((0, 0, 0.42)), 1.7


def lunch():
    r = B.vacio("lunch", (0, 0, 0), raiz)
    plata = B.mat("bandeja", B.hx("#D8D8DC"), 0.2, metal=1.0)
    B.cilindro("bandeja", 0.55, 0.02, (0, 0, 0.01), material=plata, padre=r, seg=64, bisel=0.008)
    B.cilindro("blonda", 0.5, 0.004, (0, 0, 0.024), material=B.mat("blonda", B.hx("#FFFFFF"), 0.8), padre=r, seg=24)
    pan = B.mat("pan_miga", B.hx("#F6EEDC"), 0.85)
    jamon = B.mat("jamon", B.hx("#E89A98"), 0.6)
    queso = B.mat("queso", B.hx("#F2D26A"), 0.6)
    lechuga = B.mat("lechuga", B.hx("#7CC05A"), 0.6)
    random.seed(3)
    k = 0
    for anillo, n in ((0.36, 12), (0.18, 6)):
        for i in range(n):
            a = 2 * math.pi * i / n
            g = B.vacio(f"sandw{k}", (math.cos(a) * anillo, math.sin(a) * anillo, 0.03), r)
            g.rotation_euler = (0, 0, a + math.pi / 2)
            for j, (m, h) in enumerate(((pan, 0.012), (jamon, 0.006), (pan, 0.012), (queso, 0.006), (lechuga, 0.004),
                                        (pan, 0.012))):
                z = sum(hh for _, hh in [(pan, 0.012), (jamon, 0.006), (pan, 0.012), (queso, 0.006), (lechuga, 0.004),
                                         (pan, 0.012)][:j])
                me = B.caja(f"sw{k}_{j}", (0.12, 0.09, h), (0, 0, z + h / 2), m, g, bisel=0.003)
                me.scale = (1, 1, 1)
            # cortado en triángulo: lo rotamos 45° y escalamos para sugerir el corte
            g.scale = (0.9, 0.9, 1.8)
            k += 1
    # torta en el centro y bocaditos
    O.torta("torta_lunch", r, (0, 0, 0.03), 0.12)
    for i in range(8):
        a = 2 * math.pi * i / 8 + 0.2
        O.factura(f"bocadito{i}", r, (math.cos(a) * 0.47, math.sin(a) * 0.47, 0.06), tipo=i % 2)
    # copas y sidra genérica (sin etiqueta de marca)
    vidrio = B.mat("copa", B.hx("#EAF4FF"), 0.02, alfa=0.3, coat=1)
    for x in (-0.68, 0.68):
        B.cilindro(f"copa{x}", 0.045, 0.16, (x, 0.1, 0.2), r2=0.035, material=vidrio, padre=r, tapa=False)
        B.cilindro(f"copa_tallo{x}", 0.006, 0.12, (x, 0.1, 0.06), material=vidrio, padre=r)
        B.cilindro(f"copa_liq{x}", 0.04, 0.1, (x, 0.1, 0.18), r2=0.036,
                   material=B.mat("sidra_liq", B.hx("#F2C24A"), 0.05, alfa=0.7, emis=B.hx("#F2C24A"), fuerza=0.3), padre=r)
    B.cilindro("botella", 0.07, 0.42, (0, 0.62, 0.21), material=B.mat("botella", B.hx("#2E6A3A"), 0.1, coat=1, alfa=0.85),
               padre=r)
    B.cilindro("botella_cuello", 0.025, 0.14, (0, 0.62, 0.49), r2=0.022,
               material=B.mat("botella", B.hx("#2E6A3A"), 0.1, coat=1, alfa=0.85), padre=r)
    B.cilindro("botella_papel", 0.028, 0.1, (0, 0.62, 0.53), material=B.mat("papel_dorado", B.hx("#E8B54A"), 0.3, 0.8),
               padre=r)
    B.cilindro("etiqueta", 0.071, 0.14, (0, 0.62, 0.2), material=B.mat("etiqueta", B.hx("#FBF5E6"), 0.6), padre=r)
    return r, Vector((0, 0.05, 0.15)), 2.25


def tv():
    t = O.tele_premio("tv_premio", raiz, (0, 0, 0.5))
    return t["raiz"], Vector((0, 0, 0.5)), 3.0


obj, centro, dist = {"tv": tv, "aire": aire, "parlante": parlante, "lunch": lunch}[premio]()
# luces de estudio cálidas
B.luz_area("key", centro + Vector((-1.6, -2.0, 1.8)), centro, (1.0, 0.85, 0.7), 300, 1.5)
B.luz_area("fill", centro + Vector((1.8, -1.5, 0.8)), centro, (0.9, 0.9, 1.0), 120, 2.0)
B.luz_area("rim", centro + Vector((0.5, 2.2, 1.6)), centro, (1.0, 0.7, 0.4), 400, 1.2)
# giro suave de vaivén
B.rot(raiz, 1, (0, 0, -28))
B.rot(raiz, FR, (0, 0, 22))
cam = B.camara("cam", 50)
alto = 0.55 if premio != "lunch" else 1.1
cam.location = centro + Vector((0, -dist, alto))
B.mirar(cam, centro)
B.renderizar([("premio", 1, FR, cam)], args)
