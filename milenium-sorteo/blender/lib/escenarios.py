"""Escenarios: living de barrio, frente de una casa, el local de Milenium por dentro y el mapa 3D del barrio.

Cada escenario se arma en su propio lugar del mundo (lejos uno del otro) y devuelve sus puntos útiles.
"""
import json
import math
import os
import random

import bmesh
import bpy
from mathutils import Vector

from base import (RAIZ, _obj, caja, capsula, cilindro, esfera, hx, luz_area, luz_punto, mat, mat_emision, mat_imagen,
                  plano, texto, toro, vacio, FUENTE_GRUESA, MARRON, MARRON_MEDIO, DORADO, CREMA)
import objetos as O

LIVING = Vector((0, 0, 0))
EXTERIOR = Vector((100, 0, 0))
LOCAL = Vector((200, 0, 0))
MAPA = Vector((5000, 0, 0))


def mat_madera(nombre="piso_madera", color="#9A6236", escala=6.0):
    m = bpy.data.materials.new(nombre)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    w = nt.nodes.new("ShaderNodeTexWave")
    w.wave_type = "BANDS"
    w.inputs["Scale"].default_value = escala
    w.inputs["Distortion"].default_value = 3.0
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    c = hx(color)
    ramp.color_ramp.elements[0].color = (*[x * 0.75 for x in c], 1)
    ramp.color_ramp.elements[1].color = (*c, 1)
    nt.links.new(w.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.35
    b.inputs["Coat Weight"].default_value = 0.3
    return m


def mat_baldosa(nombre, c1, c2, escala=4.0, rug=0.3):
    m = bpy.data.materials.new(nombre)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    ch = nt.nodes.new("ShaderNodeTexChecker")
    ch.inputs["Scale"].default_value = escala
    ch.inputs["Color1"].default_value = (*hx(c1), 1)
    ch.inputs["Color2"].default_value = (*hx(c2), 1)
    nt.links.new(ch.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = rug
    return m


# ===================================================================== LIVING
def living(clima="tormenta"):
    """Living chico de barrio. Rubén se sienta en el origen mirando a -Y; la tele está en -Y.
    clima: "tormenta" (noche con lluvia, video TELE) o "calor" (siesta de 41°, video AIRE)."""
    calor = clima == "calor"
    o = LIVING
    r = vacio("living", o)
    pared = mat("pared_living", hx("#C99A6E"), rug=0.9)
    zocalo = mat("zocalo", hx("#6A3E20"), rug=0.5)
    piso = caja("living_piso", (7, 7, 0.1), (0, 0, -0.05), mat_madera(), r)
    _ = piso
    # pared de atrás (con ventana) en +Y, pared de la tele en -Y, pared del vecino en +X
    caja("living_pared_atras_izq", (2.0, 0.15, 2.8), (-2.0, 1.8, 1.4), pared, r)
    caja("living_pared_atras_der", (2.0, 0.15, 2.8), (2.0, 1.8, 1.4), pared, r)
    caja("living_pared_atras_abajo", (2.0, 0.15, 0.9), (0, 1.8, 0.45), pared, r)
    caja("living_pared_atras_arriba", (2.0, 0.15, 0.6), (0, 1.8, 2.5), pared, r)
    caja("living_pared_tele", (7, 0.15, 2.8), (0, -2.9, 1.4), pared, r)
    caja("living_pared_vecino", (0.15, 7, 2.8), (2.6, 0, 1.4), mat("pared_vecino", hx("#D8B890"), rug=0.9), r)
    caja("living_pared_izq", (0.15, 7, 2.8), (-2.9, 0, 1.4), pared, r)
    caja("living_techo", (7, 7, 0.1), (0, 0, 2.85), mat("techo", hx("#F4EADA"), rug=0.9), r)
    for y, ancho in ((-2.82, 7), ):
        caja("living_zocalo1", (ancho, 0.02, 0.1), (0, y, 0.05), zocalo, r)
    caja("living_zocalo2", (0.02, 7, 0.1), (2.52, 0, 0.05), zocalo, r)
    # ventana con marco y vidrio
    marco = mat("marco_ventana", hx("#F2F2EE"), rug=0.4)
    for nombre_, tam, p in (("sup", (2.0, 0.1, 0.08), (0, 1.75, 2.2)), ("inf", (2.0, 0.12, 0.08), (0, 1.72, 0.9)),
                            ("izq", (0.08, 0.1, 1.3), (-0.96, 1.75, 1.55)), ("der", (0.08, 0.1, 1.3), (0.96, 1.75, 1.55)),
                            ("med", (0.05, 0.08, 1.3), (0, 1.75, 1.55))):
        caja("ventana_" + nombre_, tam, p, marco, r)
    plano("ventana_vidrio", 1.9, 1.3, (0, 1.76, 1.55), mat("vidrio_ventana", hx("#B8C8E0"), rug=0.02, alfa=0.12),
          r, rot=(math.radians(90), 0, 0))
    # reja (rombos simples)
    reja = mat("reja", hx("#1E1E22"), rug=0.4, metal=0.6)
    for i in range(9):
        x = -0.88 + i * 0.22
        cilindro(f"reja_{i}", 0.01, 1.3, (x, 1.86, 1.55), material=reja, padre=r, seg=8)
    # afuera: cielo violeta de tormenta y lluvia
    cielo = plano("living_cielo", 12, 6, (0, 6.0, 1.6), (mat_emision("cielo_calor", hx("#FFD27A"), 2.6) if calor else mat_emision("cielo_tormenta", hx("#3A2A5A"), 0.9)), r,
                  rot=(math.radians(90), 0, 0))
    _ = cielo
    medianera = caja("living_medianera_afuera", (6, 0.3, 3), (1.0, 4.0, 1.0), mat("medianera", hx("#7A5A4A"), 0.9), r)
    _ = medianera
    if not calor:
        O.lluvia("lluvia_ventana", (0, 3.0, 0.4), tam=(3.2, 1.6, 2.8), n=260, padre=r, velocidad=8, fuerza=0.8)
    # muebles
    O.sillon("sillon", r, (0, 0.15, 0))
    O.almohadon("almohadon", r, (0.0, 0.42, 0.78)).rotation_euler = (math.radians(-12), 0, 0)
    O.mueble_tv("mueble", r, (0, -2.45, 0))
    tv = O.tele("tele", ancho=1.15, padre=r, posicion=(0, -2.45, 0.5 + 0.12 + 0.33))
    tv["raiz"].rotation_euler = (0, 0, 0)
    tv["raiz"].rotation_euler.z = math.pi  # la pantalla mira hacia +Y (hacia el sillón)
    cuadro = O.cuadro("cuadro", r, (2.5, -0.6, 1.75))
    cuadro.rotation_euler = (0, 0, math.radians(-90))
    # alfombra, lámpara de pie, mesita
    cilindro("alfombra", 1.3, 0.01, (0, -1.0, 0.005), material=mat("alfombra", hx("#7A2E22"), rug=1.0, sheen=0.15),
             padre=r, seg=48)
    cilindro("lampara_pie", 0.02, 1.5, (-1.6, 1.2, 0.75), material=mat("lamp_palo", hx("#3A3A3A"), 0.3, 0.8), padre=r)
    cilindro("lampara_pantalla", 0.25, 0.32, (-1.6, 1.2, 1.55), r2=0.16, material=mat("lamp_tela", hx("#F2D9A8"), 0.9,
             emis=hx("#FFC070"), fuerza=1.6), padre=r, tapa=False)
    luz_punto("luz_lampara", (-1.6, 1.2, 1.5), (1.0, 0.72, 0.45), 90, 0.15)
    caja("mesita", (0.4, 0.4, 0.5), (-0.85, 0.1, 0.25), mat("mesita", hx("#6A3E20"), 0.4), r, bisel=0.02)
    # luces generales
    if calor:
        luz_area("living_key", (-1.6, -1.2, 2.5), (0, 0.2, 1.0), (1.0, 0.8, 0.62), 110, 1.5)
        luz_area("living_rim", (1.2, 1.4, 2.4), (0, 0, 1.2), (1.0, 0.68, 0.45), 100, 1.2)
        luz_area("living_sol_ventana", (0, 2.6, 2.3), (0, -0.5, 0.4), (1.0, 0.72, 0.4), 700, 1.8, 1.2)
    else:
        luz_area("living_key", (-1.6, -1.2, 2.5), (0, 0.2, 1.0), (1.0, 0.78, 0.55), 55, 1.5)
        luz_area("living_rim", (1.2, 1.4, 2.4), (0, 0, 1.2), (0.6, 0.55, 1.0), 70, 1.2)
    tv_luz = luz_area("luz_tele", (0, -2.3, 0.95), (0, 0.2, 1.2), (0.7, 0.85, 1.0), 0 if calor else 260, 1.1, 0.65)
    flash = luz_area("luz_relampago", (0, 3.4, 2.2), (0, 0, 1), (0.85, 0.85, 1.0), 0, 3.0)
    return {"raiz": r, "tele": tv, "cuadro": cuadro, "luz_tele": tv_luz, "flash": flash}


# ===================================================================== EXTERIOR
def exterior():
    """Frente de una casa de barrio de noche con tormenta: terraza, tanque de agua y antena."""
    o = EXTERIOR
    r = vacio("exterior", o)
    revoque = mat("revoque", hx("#D9A070"), rug=0.9)
    ladrillo = mat("ladrillo", hx("#A0522D"), rug=0.9)
    caja("ext_vereda", (30, 4, 0.2), (0, -2, 0.1), mat_baldosa("vereda", "#9A948C", "#8A847C", 30), r)
    caja("ext_calle", (30, 10, 0.1), (0, -9, 0.0), mat("asfalto_mojado", hx("#2A2A33"), rug=0.12), r)
    caja("ext_cordon", (30, 0.2, 0.25), (0, -4.0, 0.12), mat("cordon", hx("#B8B0A8"), 0.8), r)
    # casa
    caja("casa_frente", (8, 0.3, 3.4), (0, 0.15, 1.7), revoque, r)
    caja("casa_cuerpo", (8, 8, 3.3), (0, 4.3, 1.65), revoque, r)
    caja("casa_cornisa", (8.3, 0.5, 0.25), (0, 0.1, 3.5), mat("cornisa", hx("#F2E2C8"), 0.8), r)
    caja("casa_baranda", (8, 0.15, 0.7), (0, 0.15, 3.95), revoque, r)
    caja("casa_puerta", (1.0, 0.05, 2.1), (-2.2, -0.02, 1.05), mat("puerta", hx("#5A3216"), 0.5), r)
    for x in (0.4, 2.7):
        caja(f"casa_ventana{x}", (1.4, 0.05, 1.2), (x, -0.02, 1.7), mat_emision("ventana_luz", hx("#FFC070"), 2.5), r)
        for i in range(7):
            cilindro(f"casa_reja{x}_{i}", 0.012, 1.2, (x - 0.6 + i * 0.2, -0.08, 1.7),
                     material=mat("reja", hx("#1E1E22"), 0.4, 0.6), padre=r, seg=8)
    # vecino (medianera de ladrillo)
    caja("vecino", (7, 8, 5.0), (7.6, 4.3, 2.5), ladrillo, r)
    caja("vecino2", (7, 8, 3.0), (-7.6, 4.3, 1.5), mat("revoque2", hx("#B8C8A8"), 0.9), r)
    # tanque de agua negro
    tanque = vacio("tanque", (2.4, 3.0, 3.3), r)
    for k, (x, y) in enumerate(((-0.5, -0.5), (0.5, -0.5), (-0.5, 0.5), (0.5, 0.5))):
        cilindro(f"tanque_pata{k}", 0.04, 1.0, (x, y, 0.5), material=mat("hierro", hx("#5A5A5A"), 0.5, 0.7), padre=tanque)
    cilindro("tanque_cuerpo", 0.75, 1.3, (0, 0, 1.65), material=mat("tanque", hx("#1A1A1A"), 0.45), padre=tanque,
             bisel=0.05)
    cilindro("tanque_tapa", 0.3, 0.12, (0, 0, 2.36), material=mat("tanque", hx("#1A1A1A"), 0.45), padre=tanque)
    # antena (mástil + varillas) — se bambolea
    antena = vacio("antena", (-1.5, 2.0, 3.3), r)
    hierro = mat("antena_metal", hx("#B8BCC4"), rug=0.3, metal=1.0)
    cilindro("antena_mastil", 0.035, 3.2, (0, 0, 1.6), material=hierro, padre=antena, seg=12)
    cab = vacio("antena_cabeza", (0, 0, 3.0), antena)
    cilindro("antena_brazo", 0.025, 1.9, (0, 0, 0), material=hierro, padre=cab, rot=(math.radians(90), 0, 0), seg=10)
    for i in range(8):
        largo = 1.1 - i * 0.08
        cilindro(f"antena_varilla{i}", 0.012, largo, (0, -0.85 + i * 0.24, 0), material=hierro, padre=cab,
                 rot=(0, math.radians(90), 0), seg=8)
    # cielo y lluvia
    plano("ext_cielo", 120, 60, (0, 40, 15), mat_emision("cielo_ext", hx("#2A1E4A"), 1.0), r,
          rot=(math.radians(90), 0, 0))
    for k, (x, z) in enumerate(((-20, 24), (5, 28), (24, 22), (-8, 30))):
        esfera(f"nube{k}", 9, (x, 34, z), escala=(1.8, 0.6, 0.6), material=mat_emision("nube", hx("#4A3A6A"), 0.8),
               padre=r, seg=24, anillos=12)
    O.lluvia("lluvia_ext", (0, -2, -1), tam=(16, 10, 12), n=1400, padre=r, velocidad=14, largo=0.3, fuerza=0.6)
    luz_area("ext_luna", o + Vector((-6, -12, 12)), o + Vector((0, 2, 3)), (0.55, 0.55, 1.0), 2500, 8)
    luz_punto("ext_farol", o + Vector((5, -3.5, 4.5)), (1.0, 0.7, 0.4), 600, 0.3)
    cilindro("farol_poste", 0.07, 4.6, (5, -3.6, 2.3), material=mat("poste", hx("#3A3A3A"), 0.5), padre=r)
    esfera("farol_lampara", 0.2, (5, -3.5, 4.6), material=mat_emision("farol", hx("#FFC070"), 6), padre=r)
    flash = luz_area("ext_flash", o + Vector((-1.5, -6, 14)), o + Vector((-1.5, 2, 4)), (0.85, 0.88, 1.0), 0, 10)
    return {"raiz": r, "antena": antena, "antena_cab": cab, "flash": flash,
            "punta_antena": o + Vector((-1.5, 2.0, 3.3 + 3.0))}


# ===================================================================== LOCAL (Milenium por dentro)
def local():
    """Interior cálido de Milenium: mostrador con vitrina, estantes con pan y el cartel con el logo.
    El cliente se para en -Y mirando a +Y; la panadera atrás del mostrador."""
    o = LOCAL
    r = vacio("local", o)
    caja("local_piso", (10, 10, 0.1), (0, 0, -0.05), mat_baldosa("piso_local", "#E8DCC4", "#C8A878", 6, 0.25), r)
    pared = mat("pared_local", hx("#F3E6CC"), rug=0.85)
    caja("local_pared_fondo", (10, 0.2, 3.2), (0, 2.6, 1.6), pared, r)
    caja("local_pared_izq", (0.2, 10, 3.2), (-3.4, 0, 1.6), pared, r)
    caja("local_pared_der", (0.2, 10, 3.2), (3.4, 0, 1.6), pared, r)
    caja("local_techo", (10, 10, 0.1), (0, 0, 3.2), mat("techo_local", hx("#F8F0E2"), 0.9), r)
    # revestimiento de madera abajo y franja marrón
    caja("local_boiserie", (10, 0.05, 1.0), (0, 2.48, 0.5), mat("boiserie", hx("#7A4A28"), 0.5, coat=0.2), r)
    # cartel con el logo (textura generada con el PNG oficial)
    m, _ = mat_imagen("cartel_local_m", os.path.join(O.TEX, "cartel.png"), alfa=False, rug=0.5)
    plano("local_cartel", 2.6, 0.65, (0, 2.48, 2.55), m, r, rot=(math.radians(90), 0, 0))
    # estantes con panes
    madera = mat("estante", hx("#8A5A30"), 0.45)
    random.seed(11)
    pan = mat("pan", hx("#C8863A"), 0.6, sss=0.1)
    for k, z in enumerate((1.25, 1.75)):
        for sx in (-1, 1):
            caja(f"estante{k}{sx}", (1.5, 0.35, 0.04), (sx * 1.9, 2.32, z), madera, r)
            for i in range(6):
                capsula(f"pan{k}{sx}{i}", 0.07, 0.18, material=pan, padre=r,
                        pos=(sx * 1.9 - 0.6 + i * 0.24, 2.3, z + 0.08), rot=(0, math.radians(90), random.uniform(-0.3, 0.3)))
    # mostrador + vitrina
    caja("mostrador", (3.6, 0.7, 0.95), (0, 0.6, 0.475), mat("mostrador", hx("#5A3216"), 0.45, coat=0.3), r, bisel=0.02)
    caja("mostrador_tapa", (3.7, 0.8, 0.05), (0, 0.6, 0.975), mat("marmol", hx("#F4EEE6"), 0.2, coat=0.6), r, bisel=0.01)
    vidrio = mat("vidrio_vitrina", hx("#EAF4FF"), rug=0.02, alfa=0.18, coat=1.0)
    caja("vitrina_frente", (2.2, 0.02, 0.45), (-0.5, 0.25, 1.22), vidrio, r)
    caja("vitrina_tapa", (2.2, 0.5, 0.02), (-0.5, 0.5, 1.45), vidrio, r)
    caja("vitrina_lado", (0.02, 0.5, 0.45), (0.6, 0.5, 1.22), vidrio, r)
    caja("vitrina_lado2", (0.02, 0.5, 0.45), (-1.6, 0.5, 1.22), vidrio, r)
    luz_area("vitrina_luz", o + Vector((-0.5, 0.5, 1.42)), o + Vector((-0.5, 0.5, 1.0)), (1.0, 0.8, 0.55), 25, 2.0, 0.4, sombra=False)
    for i in range(8):  # bandeja de medialunas
        O.medialuna(f"ml_vitrina{i}", r, (-1.4 + (i % 4) * 0.16, 0.42 + (i // 4) * 0.16, 1.03), 1.0, random.uniform(0, 6))
    for i in range(6):
        O.factura(f"fact_vitrina{i}", r, (-0.65 + (i % 3) * 0.13, 0.42 + (i // 3) * 0.16, 1.03), tipo=i % 2)
    O.torta("torta_vitrina", r, (0.25, 0.55, 1.0), 0.17)
    urna = O.urna("urna", r, (1.25, 0.55, 1.0))
    # lámparas colgantes cálidas
    for x in (-1.6, 0, 1.6):
        cilindro(f"colgante_cable{x}", 0.006, 0.8, (x, 0.9, 2.8), material=mat("cable", hx("#1A1A1A"), 0.5), padre=r)
        cilindro(f"colgante{x}", 0.2, 0.22, (x, 0.9, 2.32), r2=0.05, material=mat("colgante", hx("#2A1408"), 0.4, 0.3),
                 padre=r, tapa=False)
        esfera(f"foco{x}", 0.06, (x, 0.9, 2.24), material=mat_emision("foco", hx("#FFC880"), 12), padre=r)
        luz_punto(f"luz_colgante{x}", o + Vector((x, 0.9, 2.15)), (1.0, 0.75, 0.5), 180, 0.08)
    luz_area("local_key", o + Vector((-1.5, -2.5, 2.8)), o + Vector((0, 0.5, 1.2)), (1.0, 0.85, 0.7), 260, 2.5)
    luz_area("local_fill", o + Vector((2.5, -1.5, 2.0)), o + Vector((0, 0.5, 1.2)), (1.0, 0.9, 0.8), 90, 2.5)
    return {"raiz": r, "urna": urna, "mostrador_z": 1.0}


# ===================================================================== MAPA
CLIMAS = {
    "lluvia": dict(suelo="#7E8290", calle="#B8BCC6", casa="#C8C8D2", techo="#A8AAB8", arbol="#4E8A4E",
                   mundo="#6A6488", mundo_f=1.0, sol=2.2, sol_color=(0.7, 0.7, 1.0), lluvia=True, faroles=True),
    "sol": dict(suelo="#E2D6C0", calle="#FFFFFF", casa="#F4EEE4", techo="#E8DCCB", arbol="#6CC04A",
                mundo="#BFD8F0", mundo_f=1.0, sol=4.5, sol_color=(1.0, 0.92, 0.78), lluvia=False, faroles=False),
    "noche": dict(suelo="#5A5A78", calle="#A8A8C0", casa="#B4B4D2", techo="#9494B4", arbol="#4A8A5A",
                  mundo="#2A2A58", mundo_f=0.9, sol=1.3, sol_color=(0.6, 0.6, 1.0), lluvia=False, faroles=True),
    "manana": dict(suelo="#E6DCC8", calle="#FFFFFF", casa="#F6F0E6", techo="#EAD8C4", arbol="#6CC04A",
                   mundo="#D8E6F2", mundo_f=1.0, sol=3.5, sol_color=(1.0, 0.85, 0.7), lluvia=False, faroles=False),
}


def _xy(p):
    """Coordenadas del mapa (x este, z sur, en metros) → Blender (x este, y norte)."""
    return Vector((p[0], -p[1], 0))


def mapa(clima="sol"):
    datos = json.load(open(os.path.join(RAIZ, "referencias", "mapa", "map-data.json"), encoding="utf-8"))
    c = CLIMAS[clima]
    o = MAPA
    r = vacio("mapa", o)
    ruta = [_xy(p) for p in datos["route"]]
    centro = sum(ruta, Vector()) / len(ruta)
    radio = 380

    def cerca(x, y):
        return (Vector((x, y, 0)) - centro).length < radio

    caja("mapa_suelo", (radio * 2.6, radio * 2.6, 1), centro + Vector((0, 0, -0.5)), mat("mapa_suelo", hx(c["suelo"]),
         0.25 if clima == "lluvia" else 0.8), r)
    # calles
    bm = bmesh.new()
    for st in datos["streets"]:
        w = st.get("w", 8)
        pts = [_xy(p) for p in st["pts"]]
        for a, b in zip(pts, pts[1:]):
            if not (cerca(a.x, a.y) or cerca(b.x, b.y)):
                continue
            d = (b - a)
            if d.length < 0.01:
                continue
            n = Vector((-d.y, d.x, 0)).normalized() * w / 2
            vs = [bm.verts.new(a - n + Vector((0, 0, 0.05))), bm.verts.new(b - n + Vector((0, 0, 0.05))),
                  bm.verts.new(b + n + Vector((0, 0, 0.05))), bm.verts.new(a + n + Vector((0, 0, 0.05)))]
            bm.faces.new(vs)
        for p in pts:
            if cerca(p.x, p.y):
                ring = [bm.verts.new(p + Vector((math.cos(t) * w / 2, math.sin(t) * w / 2, 0.06)))
                        for t in [2 * math.pi * i / 12 for i in range(12)]]
                bm.faces.new(ring)
    me = bpy.data.meshes.new("mapa_calles")
    bm.to_mesh(me)
    bm.free()
    _obj("mapa_calles", me, r, mat("mapa_calle", hx(c["calle"]), 0.15 if clima == "lluvia" else 0.7), liso=False)
    # plaza
    for pk in datos["parks"]:
        pts = [_xy(p) for p in pk["pts"]]
        bm = bmesh.new()
        vs = [bm.verts.new(p + Vector((0, 0, 0.08))) for p in pts[:-1]]
        bm.faces.new(vs)
        me = bpy.data.meshes.new("plaza")
        bm.to_mesh(me)
        bm.free()
        _obj("plaza", me, r, mat("plaza", hx("#9ACB7A" if clima != "lluvia" else "#6A9A5A"), 0.9), liso=False)
    # edificios: una sola malla
    bm = bmesh.new()
    random.seed(1)
    techo_v = []
    for b in datos["buildings"]:
        x, z, w, d, h, rr = b[0], b[1], b[2], b[3], b[4], b[5]
        p = _xy((x, z))
        if not cerca(p.x, p.y):
            continue
        geo = bmesh.ops.create_cube(bm, size=1.0)
        vs = geo["verts"]
        for v in vs:
            v.co.x *= w
            v.co.y *= d
            v.co.z = (v.co.z + 0.5) * h
            ca, sa = math.cos(rr), math.sin(rr)
            v.co.x, v.co.y = v.co.x * ca - v.co.y * sa, v.co.x * sa + v.co.y * ca
            v.co += p
        techo_v.append(vs)
    me = bpy.data.meshes.new("mapa_casas")
    bm.to_mesh(me)
    bm.free()
    casas = _obj("mapa_casas", me, r, mat("mapa_casa", hx(c["casa"]), 0.8), liso=False)
    bv = casas.modifiers.new("bisel", "BEVEL")
    bv.width = 0.3
    bv.segments = 2
    # ventanas encendidas de noche/lluvia: emisión débil en algunas caras
    # árboles
    bm = bmesh.new()
    for t in datos["trees"]:
        p = _xy((t[0], t[1]))
        if not cerca(p.x, p.y):
            continue
        s = 2.2 + (t[2] if len(t) > 2 else 1) * 0.6
        geo = bmesh.ops.create_icosphere(bm, subdivisions=2, radius=s)
        for v in geo["verts"]:
            v.co += p + Vector((0, 0, s * 1.5))
    me = bpy.data.meshes.new("mapa_arboles")
    bm.to_mesh(me)
    bm.free()
    arb = _obj("mapa_arboles", me, r, mat("mapa_arbol", hx(c["arbol"]), 0.7, sss=0.05))
    _ = arb
    # el local de Milenium en la esquina
    shop = datos["shop"]
    frente = _xy(shop["front"])
    normal = _xy(shop["normal"]).normalized()
    centro_local = frente + normal * 7
    ang = math.atan2(normal.y, normal.x) - math.pi / 2  # +Y local → hacia adentro; el frente mira a -normal
    loc = vacio("mapa_local", centro_local, r)
    loc.rotation_euler.z = ang + math.pi
    caja("mapa_local_cuerpo", (12, 14, 6.5), (0, 0, 3.25), mat("local_mapa", hx("#F3E6CC"), 0.7), loc)
    caja("mapa_local_franja", (12.4, 14.4, 1.2), (0, 0, 6.5), mat("local_mapa_marron", MARRON, 0.5), loc)
    cm, _ = mat_imagen("mapa_cartel_m", os.path.join(O.TEX, "cartel.png"), alfa=False, rug=0.5, emision=0.6)
    plano("mapa_cartel", 11, 2.75, (0, 7.25, 4.9), cm, loc, rot=(math.radians(90), 0, math.pi))
    toldo = mat("toldo", DORADO, 0.7, sheen=0.5)
    caja("mapa_toldo", (12, 2.2, 0.3), (0, 8.0, 3.2), toldo, loc, rot=(math.radians(-14), 0, 0))
    pin = O.pin_logo("mapa_pin", r, centro_local + Vector((0, 0, 8)), tam=4.5)
    # ruta dorada (curva con bisel, se dibuja animando bevel_factor_end)
    cu = bpy.data.curves.new("ruta", "CURVE")
    cu.dimensions = "3D"
    sp = cu.splines.new("POLY")
    sp.points.add(len(ruta) - 1)
    for i, p in enumerate(ruta):
        sp.points[i].co = (p.x, p.y, 1.2, 1)
    cu.bevel_depth = 2.2
    cu.bevel_resolution = 3
    cu.use_fill_caps = True
    cu.bevel_factor_mapping_end = "SPLINE"
    ruta_o = bpy.data.objects.new("ruta", cu)
    bpy.context.scene.collection.objects.link(ruta_o)
    ruta_o.parent = r
    ruta_o.data.materials.append(mat("ruta_dorada", DORADO, rug=0.3, emis=DORADO, fuerza=1.2, coat=0.6))
    # luces
    # "sol" del mapa: luz de área enorme sobre el barrio (un sol de verdad iluminaría también los otros escenarios)
    lado = 1400.0
    luz_area("mapa_sol", o + centro + Vector((-260, -180, 420)), o + centro, c["sol_color"], c["sol"] * lado * lado,
             lado)
    # cielo propio del mapa: una cúpula que emite (el color de mundo se anima por toma)
    cielo = esfera("mapa_cielo", 1500, o + centro, material=mat_emision("mapa_cielo_m", hx(c["mundo"]), c["mundo_f"]),
                   padre=None, seg=32, anillos=16)
    for pl in cielo.data.polygons:
        pl.flip() if False else None
    bpy.ops.object.select_all(action="DESELECT")
    cielo.data.flip_normals() if hasattr(cielo.data, "flip_normals") else None
    if c["faroles"]:
        random.seed(7)
        for i, p in enumerate(ruta[::2]):
            luz_punto(f"farol_mapa{i}", o + p + Vector((6, 6, 10)), (1.0, 0.72, 0.45), 9000, 0.5, sombra=False)
    return {"raiz": r, "ruta": ruta, "ruta_obj": ruta_o, "pin": pin, "local": centro_local, "frente": frente,
            "normal": normal, "centro": centro, "datos": datos, "mundo": (hx(c["mundo"]), c["mundo_f"])}


def largo_ruta(ruta):
    return sum((b - a).length for a, b in zip(ruta, ruta[1:]))


def punto_en_ruta(ruta, s):
    """Punto y dirección a s metros del inicio de la ruta."""
    acum = 0.0
    for a, b in zip(ruta, ruta[1:]):
        l = (b - a).length
        if acum + l >= s:
            k = (s - acum) / l if l else 0
            return a.lerp(b, k), (b - a).normalized()
        acum += l
    return ruta[-1], (ruta[-1] - ruta[-2]).normalized()


# ===================================================================== PATIO (video PARLANTE)
PATIO = Vector((300, 0, 0))


def patio():
    """Patio de barrio de noche: baldosas, medianeras de ladrillo, guirnalda de lucecitas, parrilla humeando.
    La juntada baila alrededor del origen; la parrilla queda al fondo (+Y)."""
    o = PATIO
    r = vacio("patio", o)
    caja("patio_piso", (14, 14, 0.1), (0, 0, -0.05), mat_baldosa("baldosa_patio", "#B85A3A", "#D8C8A8", 10, 0.5), r)
    ladr = mat("medianera_patio", hx("#A85A38"), 0.9)
    revoque = mat("revoque_patio", hx("#E2C8A0"), 0.9)
    caja("patio_med_fondo", (14, 0.25, 3.0), (0, 3.6, 1.5), ladr, r)
    caja("patio_med_izq", (0.25, 14, 3.0), (-3.8, 0, 1.5), ladr, r)
    caja("patio_med_der", (0.25, 14, 2.6), (3.8, 0, 1.3), revoque, r)
    # hiladas de ladrillo sugeridas con listones finos
    junta = mat("junta", hx("#D8B890"), 0.9)
    for k in range(12):
        caja(f"junta_f{k}", (14, 0.02, 0.012), (0, 3.47, 0.2 + k * 0.24), junta, r)
        caja(f"junta_i{k}", (0.02, 14, 0.012), (-3.67, 0, 0.2 + k * 0.24), junta, r)
    # cielo de noche y luna
    plano("patio_cielo", 30, 10, (0, 9.0, 4.0), mat_emision("cielo_noche", hx("#1C2250"), 0.8), r,
          rot=(math.radians(90), 0, 0))
    esfera("patio_luna", 0.5, (3.5, 8.8, 5.8), material=mat_emision("luna", hx("#FFF4D8"), 4), padre=r)
    # parrilla de ladrillo con brasas y humito
    caja("parrilla_base", (1.6, 0.7, 0.9), (1.6, 3.1, 0.45), ladr, r, bisel=0.02)
    caja("parrilla_brasero", (1.3, 0.55, 0.05), (1.6, 3.05, 0.93), mat_emision("brasas", hx("#FF5A1A"), 3.0), r)
    parr = mat("parrilla_hierro", hx("#2A2A2A"), 0.4, metal=0.8)
    for i in range(14):
        cilindro(f"parrilla_varilla{i}", 0.008, 0.55, (1.0 + i * 0.09, 3.05, 1.02), material=parr, padre=r,
                 rot=(math.radians(90), 0, 0), seg=8)
    caja("parrilla_chimenea", (0.5, 0.4, 1.6), (1.6, 3.3, 1.7), ladr, r)
    for i in range(4):
        capsula(f"chori{i}", 0.03, 0.14, material=mat("chorizo", hx("#8A2E1A"), 0.4, coat=0.5), padre=r,
                pos=(1.2 + i * 0.2, 3.0, 1.06), rot=(0, math.radians(90), 0))
    luz_punto("brasas_luz", o + Vector((1.6, 2.8, 1.1)), (1.0, 0.45, 0.15), 60, 0.3)
    # mesa con vasos y una jarra (genéricos)
    caja("patio_mesa", (1.2, 0.7, 0.05), (-2.3, 2.3, 0.75), mat("mesa_patio", hx("#E8E2D8"), 0.5), r, bisel=0.01)
    for x, y in ((-2.75, 2.05), (-1.85, 2.05), (-2.75, 2.55), (-1.85, 2.55)):
        cilindro(f"mesa_pata{x}{y}", 0.02, 0.75, (x, y, 0.375), material=parr, padre=r, seg=8)
    vaso = mat("vaso_patio", hx("#EAF4FF"), 0.03, alfa=0.35, coat=1)
    for i in range(5):
        cilindro(f"vaso{i}", 0.035, 0.1, (-2.7 + i * 0.18, 2.2 + (i % 2) * 0.15, 0.83), r2=0.03, material=vaso, padre=r)
    cilindro("jarra", 0.07, 0.22, (-2.0, 2.45, 0.89), material=mat("jugo", hx("#F2A229"), 0.1, alfa=0.8, coat=1),
             padre=r)
    # macetas
    for i, (x, y) in enumerate(((-3.3, 3.1), (3.3, 3.0), (-3.3, -1.5))):
        cilindro(f"maceta{i}", 0.25, 0.4, (x, y, 0.2), r2=0.18, material=mat("maceta", hx("#B8562E"), 0.8), padre=r)
        for k in range(5):
            esfera(f"planta{i}_{k}", 0.2, (x + math.cos(k) * 0.12, y + math.sin(k) * 0.12, 0.55 + k * 0.06),
                   material=mat("planta", hx("#3E8A3A"), 0.7), padre=r)
    # guirnalda de lucecitas en zigzag (catenarias)
    colores = ["#FF5A5A", "#FFD23F", "#5AD0FF", "#7CF05A", "#FF8AE0", "#FFA040"]
    focos = []
    random.seed(5)
    tramos = [((-3.6, 3.4, 2.7), (3.6, 1.0, 2.6)), ((3.6, 1.0, 2.6), (-3.6, -1.4, 2.7)),
              ((-3.6, 3.4, 2.7), (3.6, 3.4, 2.8))]
    cable = mat("cable_guirnalda", hx("#1A1A1A"), 0.6)
    k = 0
    for a, b in tramos:
        a, b = Vector(a), Vector(b)
        n = int((b - a).length / 0.35)
        prev = None
        for i in range(n + 1):
            u = i / n
            p = a.lerp(b, u) + Vector((0, 0, -0.45 * 4 * u * (1 - u)))
            if prev is not None:
                d = p - prev
                c = cilindro(f"guir_cable{k}", 0.006, d.length, (prev + p) / 2, material=cable, padre=r, seg=6)
                c.rotation_mode = "QUATERNION"
                c.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d.normalized())
            col = colores[k % len(colores)]
            f = esfera(f"guir_foco{k}", 0.04, p + Vector((0, 0, -0.05)), escala=(1, 1, 1.3),
                       material=mat_emision("foco_" + col, hx(col), 7), padre=r, seg=12, anillos=8)
            focos.append(f)
            prev = p
            k += 1
    for i, x in enumerate((-2.4, 0.0, 2.4)):
        luz_punto(f"guir_luz{i}", o + Vector((x, 1.2, 2.3)), (1.0, 0.78, 0.55), 70, 0.4)
    luz_area("patio_key", o + Vector((-2.0, -3.5, 3.2)), o + Vector((0, 0.3, 1.0)), (1.0, 0.82, 0.62), 180, 2.5)
    luz_area("patio_rim", o + Vector((1.5, 3.0, 3.0)), o + Vector((0, 0, 1.2)), (0.6, 0.65, 1.0), 220, 2.0)
    luz_area("patio_relleno", o + Vector((3.0, -2.5, 1.6)), o + Vector((0, 0, 1.0)), (0.8, 0.6, 1.0), 80, 2.0)
    return {"raiz": r, "focos": focos, "humo_pos": o + Vector((1.6, 3.3, 2.6))}


# ===================================================================== COMEDOR y DORMITORIO (video LUNCH)
COMEDOR = Vector((400, 0, 0))
DORMITORIO = Vector((450, 0, 0))


def silla(nombre, padre, pos_, rz):
    r = vacio(nombre, pos_, padre)
    r.rotation_euler.z = rz
    m = mat("silla_madera", hx("#7A4A28"), 0.5, coat=0.2)
    caja(nombre + "_asiento", (0.42, 0.42, 0.05), (0, 0, 0.455), m, r, bisel=0.012)
    caja(nombre + "_respaldo", (0.42, 0.05, 0.5), (0, 0.19, 0.73), m, r, bisel=0.012)
    for x in (-0.18, 0.18):
        for y in (-0.18, 0.18):
            caja(nombre + f"_pata{x}{y}", (0.04, 0.04, 0.45), (x, y, 0.225), m, r)
    return r


def comedor():
    """Comedor del 31: mesa larga con mantel navideño, platos vacíos y, en el centro, un paquete de galletitas.
    La mesa va a lo largo de X, centrada en el origen; Norma en la cabecera (-X) mirando a +X."""
    o = COMEDOR
    r = vacio("comedor", o)
    caja("com_piso", (10, 10, 0.1), (0, 0, -0.05), mat_madera("piso_comedor", "#8A5430", 5), r)
    pared = mat("pared_comedor", hx("#E8D2A8"), 0.9)
    caja("com_pared_fondo", (10, 0.15, 3.0), (0, 2.4, 1.5), pared, r)
    caja("com_pared_izq", (0.15, 10, 3.0), (-3.4, 0, 1.5), pared, r)
    caja("com_pared_der", (0.15, 10, 3.0), (3.4, 0, 1.5), pared, r)
    caja("com_techo", (10, 10, 0.1), (0, 0, 3.0), mat("techo", hx("#F4EADA"), rug=0.9), r)
    # mesa larga y mantel navideño
    madera = mat("mesa_comedor", hx("#6A3E20"), 0.4, coat=0.3)
    caja("com_mesa", (3.4, 1.1, 0.05), (0, 0, 0.75), madera, r)
    for x in (-1.6, 1.6):
        for y in (-0.48, 0.48):
            caja(f"com_mesa_pata{x}{y}", (0.07, 0.07, 0.75), (x, y, 0.375), madera, r)
    caja("com_mantel", (3.5, 1.2, 0.012), (0, 0, 0.782), mat_baldosa("mantel", "#C42A2A", "#E8443A", 14, 0.8), r)
    for y in (-0.6, 0.6):
        caja(f"com_mantel_caida{y}", (3.5, 0.012, 0.22), (0, y, 0.68), mat("mantel_borde", hx("#C42A2A"), 0.8), r)
    caja("com_camino", (3.0, 0.32, 0.014), (0, 0, 0.79), mat("camino_mesa", hx("#2E7A3A"), 0.8, sheen=0.5), r)
    # platos y copas vacías para siete
    plato = mat("plato", hx("#FAFAF6"), 0.2, coat=0.6)
    vidrio = mat("copa_vidrio", hx("#EAF4FF"), 0.02, alfa=0.3, coat=1)
    lugares = [(-1.25, -0.35), (-0.45, -0.35), (0.35, -0.35), (1.15, -0.35), (-1.25, 0.35), (-0.45, 0.35),
               (0.35, 0.35), (1.15, 0.35), (-1.5, 0.0)]
    for i, (x, y) in enumerate(lugares):
        cilindro(f"plato{i}", 0.13, 0.015, (x, y, 0.8), r2=0.1, material=plato, padre=r)
        cilindro(f"copa{i}", 0.035, 0.1, (x + 0.16, y * 1.25, 0.88), r2=0.03, material=vidrio, padre=r, tapa=False)
        cilindro(f"copa_tallo{i}", 0.005, 0.08, (x + 0.16, y * 1.25, 0.83), material=vidrio, padre=r)
    # el paquete de galletitas genérico, solito en el centro
    paq = vacio("galletitas", (0, 0, 0.797), r)
    caja("galle_caja", (0.24, 0.07, 0.11), (0, 0, 0.055), mat("galle_paquete", hx("#F2C230"), 0.4, coat=0.5), paq,
         bisel=0.012)
    caja("galle_franja", (0.242, 0.072, 0.03), (0, 0, 0.05), mat("galle_franja", hx("#2E6AC4"), 0.4, coat=0.5), paq,
         bisel=0.008)
    texto("galle_txt", "galletitas", 0.026, (0, -0.037, 0.08), mat("galle_letra", hx("#7A2A10"), 0.5), paq,
          rot=(math.radians(90), 0, 0), extrusion=0.002)
    # sidra genérica sin etiqueta de marca
    verde = mat("sidra_vidrio", hx("#2E6A3A"), 0.1, coat=1, alfa=0.9)
    cilindro("sidra", 0.045, 0.26, (0.55, 0.05, 0.92), material=verde, padre=r)
    cilindro("sidra_cuello", 0.016, 0.09, (0.55, 0.05, 1.09), r2=0.014, material=verde, padre=r)
    cilindro("sidra_papel", 0.019, 0.06, (0.55, 0.05, 1.12), material=mat("papel_dorado", hx("#E8B54A"), 0.3, 0.8),
             padre=r)
    # arbolito y guirnalda
    cilindro("arbol", 0.55, 1.6, (2.6, 1.7, 0.85), r2=0.02, material=mat("pino", hx("#2E7A3A"), 0.7), padre=r)
    random.seed(8)
    for i in range(14):
        a = random.uniform(0, 6.28)
        h = random.uniform(0.2, 1.4)
        rr = 0.55 * (1 - (h - 0.05) / 1.6) + 0.02
        col = random.choice(["#E2231A", "#F2A229", "#2E7FD0", "#FFFFFF"])
        esfera(f"bola{i}", 0.05, (2.6 + math.cos(a) * rr, 1.7 + math.sin(a) * rr, 0.05 + h),
               material=mat_emision("bola_" + col, hx(col), 2.5), padre=r, seg=12, anillos=8)
    esfera("estrella", 0.09, (2.6, 1.7, 1.72), material=mat_emision("estrella", hx("#FFD23F"), 6), padre=r)
    for i in range(18):
        x = -3.0 + i * 0.34
        z = 2.55 - 0.18 * math.sin(math.pi * ((i % 6) / 6))
        col = ["#E2231A", "#F2A229", "#2EC45A"][i % 3]
        esfera(f"guir_com{i}", 0.035, (x, 2.3, z), material=mat_emision("gc_" + col, hx(col), 6), padre=r, seg=12,
               anillos=8)
    # sillas
    for i, (x, y) in enumerate(lugares[:8]):
        silla(f"silla{i}", r, (x, y * 1.85, 0), math.pi if y < 0 else 0)
    silla("silla_cabecera", r, (-2.0, 0, 0), math.radians(90))
    # luces: lámpara colgante cálida sobre la mesa y relleno
    esfera("com_lampara", 0.12, (0, 0, 2.2), material=mat_emision("com_foco", hx("#FFD49A"), 8), padre=r)
    luz_punto("com_luz_mesa", o + Vector((0, 0, 2.1)), (1.0, 0.8, 0.55), 260, 0.3)
    luz_area("com_key", o + Vector((-1.5, -3.0, 2.6)), o + Vector((0, 0, 0.9)), (1.0, 0.85, 0.7), 160, 2.5)
    luz_area("com_rim", o + Vector((1.5, 2.0, 2.5)), o + Vector((0, 0, 1.0)), (0.9, 0.7, 1.0), 120, 2.0)
    return {"raiz": r, "galletitas": paq, "lugares": lugares}


def dormitorio():
    """Dormitorio de Lucía a la mañana: cama a lo largo de Y (almohada en +Y), mesita de luz a la derecha."""
    o = DORMITORIO
    r = vacio("dormitorio", o)
    caja("dor_piso", (8, 8, 0.1), (0, 0, -0.05), mat_madera("piso_dor", "#A06A3A", 6), r)
    pared = mat("pared_dor", hx("#BFD8E8"), 0.9)
    caja("dor_pared_fondo", (8, 0.15, 3.0), (0, 1.5, 1.5), pared, r)
    caja("dor_pared_izq", (0.15, 8, 3.0), (-2.2, 0, 1.5), pared, r)
    caja("dor_pared_der", (0.15, 8, 3.0), (2.4, 0, 1.5), pared, r)
    # ventana con luz de mañana
    plano("dor_ventana", 1.0, 1.0, (-2.12, 0.2, 1.7), mat_emision("dor_ventana", hx("#FFF0C8"), 3.5), r,
          rot=(math.radians(90), 0, math.radians(90)))
    marco = mat("marco_ventana", hx("#F2F2EE"), rug=0.4)
    for nn, tam, p in (("s", (0.08, 1.1, 0.06), (-2.1, 0.2, 2.22)), ("i", (0.08, 1.1, 0.06), (-2.1, 0.2, 1.18)),
                       ("m", (0.06, 0.04, 1.0), (-2.1, 0.2, 1.7))):
        caja("dor_marco_" + nn, tam, p, marco, r)
    # cama
    madera = mat("cama_madera", hx("#8A5A30"), 0.45, coat=0.2)
    caja("cama_base", (1.5, 2.1, 0.35), (0, 0.0, 0.2), madera, r, bisel=0.02)
    caja("cama_respaldo", (1.55, 0.08, 1.0), (0, 1.06, 0.5), madera, r, bisel=0.02)
    caja("cama_colchon", (1.42, 2.0, 0.2), (0, 0.0, 0.47), mat("colchon", hx("#F4F0E8"), 0.8), r, bisel=0.06)
    caja("cama_almohada", (0.6, 0.32, 0.14), (-0.3, 0.78, 0.63), mat("almohada", hx("#FFFFFF"), 0.9, sheen=0.5), r,
         bisel=0.06)
    caja("cama_almohada2", (0.6, 0.32, 0.14), (0.32, 0.78, 0.63), mat("almohada", hx("#FFFFFF"), 0.9, sheen=0.5), r,
         bisel=0.06)
    acolchado = caja("cama_acolchado", (1.46, 1.3, 0.12), (0, -0.32, 0.6),
                     mat("acolchado", hx("#E89AB8"), 0.9, sheen=0.7), r, bisel=0.05)
    # mesita de luz con lámpara
    caja("mesita_luz", (0.5, 0.45, 0.6), (1.1, 0.75, 0.3), madera, r, bisel=0.02)
    cilindro("velador_pie", 0.06, 0.2, (1.2, 0.85, 0.7), material=mat("velador", hx("#F2A229"), 0.4), padre=r)
    cilindro("velador", 0.13, 0.16, (1.2, 0.85, 0.88), r2=0.08, material=mat("velador_tela", hx("#FBF5E6"), 0.9,
             emis=hx("#FFC070"), fuerza=1.0), padre=r, tapa=False)
    luz_area("dor_sol", o + Vector((-2.0, 0.2, 1.8)), o + Vector((0.2, 0.0, 0.7)), (1.0, 0.88, 0.7), 260, 1.2)
    luz_area("dor_key", o + Vector((1.0, -2.5, 2.4)), o + Vector((0, 0.3, 0.9)), (1.0, 0.92, 0.85), 150, 2.5)
    luz_area("dor_rim", o + Vector((1.2, 1.4, 2.4)), o + Vector((0, 0.3, 1.0)), (0.8, 0.85, 1.0), 90, 1.5)
    return {"raiz": r, "acolchado": acolchado, "mesita_top": o + Vector((1.05, 0.7, 0.6))}
