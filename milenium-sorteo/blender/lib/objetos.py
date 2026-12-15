"""Objetos genéricos (sin marcas) para las escenas."""
import math
import os
import random

import bmesh
import bpy
from mathutils import Vector

from base import (RAIZ, _obj, caja, capsula, cilindro, clave, esfera, hx, lineal, mat, mat_emision, mat_imagen, plano,
                  pos, rot, esc, texto, toro, vacio, ciclo, FUENTE_GRUESA, MARRON, DORADO, CREMA)

TEX = os.path.join(RAIZ, "build", "tex")


def tex(n):
    return os.path.join(TEX, n)


# ------------------------------------------------------------------ pantallas
def mat_pantalla(nombre, imagen, fuerza=2.2):
    """Pantalla: imagen que brilla, con zoom animable (mapping) y apagado tipo tubo (se cierra en un punto).
    Devuelve (material, controles) con controles: sx, sy (tamaño visible 0..1), brillo, mapping."""
    m = bpy.data.materials.new(nombre)
    m.use_nodes = True
    nt = m.node_tree
    n = nt.nodes
    L = nt.links
    n.clear()
    out = n.new("ShaderNodeOutputMaterial")
    coord = n.new("ShaderNodeTexCoord")
    mp = n.new("ShaderNodeMapping")
    mp.vector_type = "POINT"
    img = n.new("ShaderNodeTexImage")
    img.image = bpy.data.images.load(imagen, check_existing=True)
    img.extension = "EXTEND"
    L.new(coord.outputs["UV"], mp.inputs["Vector"])
    L.new(mp.outputs["Vector"], img.inputs["Vector"])
    # máscara: |x-0.5| < sx/2 y |y-0.5| < sy/2
    sep = n.new("ShaderNodeSeparateXYZ")
    L.new(coord.outputs["UV"], sep.inputs[0])
    vals = {}
    for k, v in (("sx", 1.0), ("sy", 1.0), ("brillo", fuerza)):
        val = n.new("ShaderNodeValue")
        val.name = val.label = k
        val.outputs[0].default_value = v
        vals[k] = val

    def dentro(eje, valor):
        a = n.new("ShaderNodeMath")
        a.operation = "SUBTRACT"
        L.new(sep.outputs[eje], a.inputs[0])
        a.inputs[1].default_value = 0.5
        ab = n.new("ShaderNodeMath")
        ab.operation = "ABSOLUTE"
        L.new(a.outputs[0], ab.inputs[0])
        h = n.new("ShaderNodeMath")
        h.operation = "MULTIPLY"
        L.new(valor.outputs[0], h.inputs[0])
        h.inputs[1].default_value = 0.5
        lt = n.new("ShaderNodeMath")
        lt.operation = "LESS_THAN"
        L.new(ab.outputs[0], lt.inputs[0])
        L.new(h.outputs[0], lt.inputs[1])
        return lt

    mx = n.new("ShaderNodeMath")
    mx.operation = "MULTIPLY"
    L.new(dentro(0, vals["sx"]).outputs[0], mx.inputs[0])
    L.new(dentro(1, vals["sy"]).outputs[0], mx.inputs[1])
    # cuando se achica, el puntito queda blanco y brillante
    blanco = n.new("ShaderNodeMix")
    blanco.data_type = "RGBA"
    achica = n.new("ShaderNodeMath")
    achica.operation = "SUBTRACT"
    achica.inputs[0].default_value = 1.0
    L.new(vals["sy"].outputs[0], achica.inputs[1])
    L.new(achica.outputs[0], blanco.inputs["Factor"])
    L.new(img.outputs["Color"], blanco.inputs[6])
    blanco.inputs[7].default_value = (1, 1, 1, 1)
    em = n.new("ShaderNodeEmission")
    L.new(blanco.outputs[2], em.inputs["Color"])
    fz = n.new("ShaderNodeMath")
    fz.operation = "MULTIPLY"
    L.new(vals["brillo"].outputs[0], fz.inputs[0])
    L.new(mx.outputs[0], fz.inputs[1])
    L.new(fz.outputs[0], em.inputs["Strength"])
    negro = n.new("ShaderNodeBsdfPrincipled")
    negro.inputs["Base Color"].default_value = (0.004, 0.004, 0.005, 1)
    negro.inputs["Roughness"].default_value = 0.06
    negro.inputs["Coat Weight"].default_value = 1.0
    suma = n.new("ShaderNodeAddShader")
    L.new(negro.outputs[0], suma.inputs[0])
    L.new(em.outputs[0], suma.inputs[1])
    L.new(suma.outputs[0], out.inputs["Surface"])
    return m, {"sx": vals["sx"].outputs[0], "sy": vals["sy"].outputs[0], "brillo": vals["brillo"].outputs[0],
               "mapping": mp, "nodos": nt}


def clave_nodo(nt, socket, frame, valor, interp="BEZIER"):
    socket.default_value = valor
    socket.keyframe_insert("default_value", frame=frame)
    if nt.animation_data and nt.animation_data.action:
        from base import _fcurves
        for fc in _fcurves(nt.animation_data.action):
            for k in fc.keyframe_points:
                if abs(k.co.x - frame) < 1e-3:
                    k.interpolation = interp


def tele(nombre, ancho=1.1, imagen=None, pie=True, padre=None, posicion=(0, 0, 0)):
    """Tele plana genérica (sin logo). La pantalla mira a -Y."""
    alto = ancho * 9 / 16
    r = vacio(nombre, posicion, padre)
    marco = mat("tele_marco", hx("#1B1B1E"), rug=0.35, coat=0.3)
    caja(nombre + "_cuerpo", (ancho + 0.04, 0.05, alto + 0.04), (0, 0.02, 0), marco, r, bisel=0.012)
    caja(nombre + "_lomo", (ancho * 0.6, 0.08, alto * 0.6), (0, 0.07, 0), marco, r, bisel=0.02)
    m, ctl = mat_pantalla(nombre + "_pantalla_m", imagen or tex("partido.png"))
    pant = plano(nombre + "_pantalla", ancho, alto, (0, -0.006, 0), m, r, rot=(math.radians(90), 0, 0))
    if pie:
        caja(nombre + "_pie", (0.04, 0.04, 0.12), (0, 0.03, -alto / 2 - 0.06), marco, r)
        caja(nombre + "_base", (0.34, 0.2, 0.02), (0, 0.03, -alto / 2 - 0.12), marco, r, bisel=0.006)
    return {"raiz": r, "pantalla": pant, "ctl": ctl, "alto": alto, "ancho": ancho}


def humo(nombre, origen, f0, dur=40, n=7, padre=None, color="#8A8A8A"):
    """Humito: bolitas grises que suben, crecen y se desvanecen."""
    random.seed(nombre)
    m = mat(nombre + "_m", hx(color), rug=1.0, alfa=0.55)
    bolas = []
    for i in range(n):
        b = esfera(f"{nombre}{i}", 0.05, pos=origen, material=m, padre=padre, seg=16, anillos=10)
        d = f0 + i * 3
        esc(b, 0, 0.001)
        esc(b, d, 0.001)
        esc(b, d + 6, 0.6 + random.random() * 0.4)
        esc(b, d + dur, 2.2 + random.random())
        esc(b, d + dur + 4, 0.001)
        pos(b, d, origen)
        pos(b, d + dur, (origen[0] + random.uniform(-0.15, 0.15), origen[1] + random.uniform(-0.1, 0.1),
                         origen[2] + 0.45 + random.random() * 0.25))
        bolas.append(b)
    return bolas


def chispas(nombre, origen, f0, n=18, padre=None, alcance=0.6):
    random.seed(nombre)
    m = mat_emision(nombre + "_m", (1.0, 0.85, 0.4), 30)
    out = []
    for i in range(n):
        c = esfera(f"{nombre}{i}", 0.012, pos=origen, escala=(1, 1, 3), material=m, padre=padre, seg=8, anillos=6)
        d = Vector((random.uniform(-1, 1), random.uniform(-1, 1), random.uniform(0.2, 1.2))).normalized() * alcance * random.uniform(0.5, 1.0)
        esc(c, 0, 0.001)
        esc(c, f0 - 1, 0.001)
        esc(c, f0, 1)
        pos(c, f0, origen)
        pos(c, f0 + 10, (origen[0] + d.x, origen[1] + d.y, origen[2] + d.z - 0.1))
        esc(c, f0 + 10, 0.4)
        esc(c, f0 + 14, 0.001)
        out.append(c)
    return out


# ------------------------------------------------------------------ living
def sillon(nombre, padre=None, posicion=(0, 0, 0), color="#9A5A2E"):
    r = vacio(nombre, posicion, padre)
    tela = mat("sillon_tela", hx(color), rug=0.95, sheen=0.8)
    oscura = mat("sillon_tela2", tuple(c * 0.7 for c in hx(color)), rug=0.95, sheen=0.8)
    caja(nombre + "_base", (1.0, 0.9, 0.32), (0, 0, 0.22), oscura, r, bisel=0.06)
    caja(nombre + "_asiento", (0.72, 0.78, 0.16), (0, -0.04, 0.45), tela, r, bisel=0.07)
    caja(nombre + "_respaldo", (0.86, 0.24, 0.7), (0, 0.36, 0.72), tela, r, bisel=0.09)
    for s in (1, -1):
        caja(nombre + f"_brazo{s}", (0.17, 0.86, 0.3), (s * 0.44, 0.0, 0.52), tela, r, bisel=0.075)
    # parche gastado
    caja(nombre + "_parche", (0.2, 0.01, 0.16), (0.2, 0.235, 0.8), mat("parche", hx("#6E8A3A"), rug=1.0, sheen=1), r,
         bisel=0.004)
    return r


def almohadon(nombre, padre=None, posicion=(0, 0, 0), color="#D9B24A"):
    r = vacio(nombre, posicion, padre)
    m = mat("almohadon", hx(color), rug=0.95, sheen=1.0)
    caja(nombre + "_cuerpo", (0.34, 0.1, 0.3), (0, 0, 0), m, r, bisel=0.045)
    fm = mat("flecos", hx("#B88A2A"), rug=1.0, sheen=1.0)
    for i in range(12):
        x = -0.15 + i * 0.0273
        for z in (0.16, -0.16):
            capsula(f"{nombre}_fleco{i}{z}", 0.007, 0.04, material=fm, padre=r, pos=(x, 0, z),
                    rot=(0, 0, 0) if z < 0 else (math.pi, 0, 0), seg=8)
    return r


def mate(nombre, padre=None, posicion=(0, 0, 0)):
    r = vacio(nombre, posicion, padre)
    calabaza = mat("mate", hx("#6B3E1E"), rug=0.5, coat=0.4)
    esfera(nombre + "_cuerpo", 0.06, (0, 0, 0.05), escala=(1, 1, 1.05), material=calabaza, padre=r)
    toro(nombre + "_borde", 0.042, 0.009, (0, 0, 0.1), material=mat("virola", hx("#C9C2B8"), rug=0.25, metal=1.0),
         padre=r)
    cilindro(nombre + "_yerba", 0.04, 0.01, (0, 0, 0.1), material=mat("yerba", hx("#5E7A2A"), rug=1.0), padre=r)
    cilindro(nombre + "_bombilla", 0.005, 0.18, (0.015, 0, 0.16), material=mat("bombilla", hx("#D8D8DC"), rug=0.2,
             metal=1.0), padre=r, rot=(0, math.radians(14), 0), seg=12)
    return r


def celular(nombre, padre=None, posicion=(0, 0, 0), imagen=None, fuerza=1.0):
    r = vacio(nombre, posicion, padre)
    caja(nombre + "_cuerpo", (0.075, 0.155, 0.009), (0, 0, 0), mat("celu", hx("#1E1E24"), rug=0.3, coat=0.6), r,
         bisel=0.006)
    m, _ = mat_imagen(nombre + "_pant_m", imagen or tex("celu.png"), emision=fuerza, rug=0.1, alfa=False)
    pant = plano(nombre + "_pantalla", 0.068, 0.145, (0, 0, 0.0047), m, r)
    return {"raiz": r, "pantalla": pant, "material": m}


def mueble_tv(nombre, padre=None, posicion=(0, 0, 0)):
    r = vacio(nombre, posicion, padre)
    madera = mat("madera_mueble", hx("#7A4A28"), rug=0.45, coat=0.2)
    caja(nombre + "_cuerpo", (1.5, 0.45, 0.5), (0, 0, 0.25), madera, r, bisel=0.015)
    for s in (1, -1):
        caja(nombre + f"_puerta{s}", (0.7, 0.01, 0.4), (s * 0.37, -0.226, 0.26),
             mat("madera_puerta", hx("#6A3E20"), rug=0.5), r, bisel=0.005)
        esfera(nombre + f"_tirador{s}", 0.015, (s * 0.06, -0.24, 0.3), material=mat("bronce", hx("#C9A050"), 0.3, 1.0),
               padre=r)
    # carpetita al crochet
    cilindro(nombre + "_carpetita", 0.2, 0.004, (0.5, 0, 0.502), material=mat("crochet", hx("#F4EEDC"), rug=1.0),
             padre=r, seg=12)
    return r


def cuadro(nombre, padre=None, posicion=(0, 0, 0), ancho=0.7, alto=0.52):
    r = vacio(nombre, posicion, padre)
    caja(nombre + "_marco", (ancho + 0.08, 0.04, alto + 0.08), (0, 0, 0), mat("marco_cuadro", hx("#C9A050"), 0.35, 0.6),
         r, bisel=0.01)
    m, _ = mat_imagen(nombre + "_tela", tex("cuadro.png"), alfa=False, rug=0.7)
    plano(nombre + "_imagen", ancho, alto, (0, -0.021, 0), m, r, rot=(math.radians(90), 0, 0))
    return r


def lluvia(nombre, centro, tam=(4, 4, 4), n=500, padre=None, velocidad=9.0, largo=0.14, color=(0.75, 0.8, 0.95),
           fuerza=1.5):
    """Lluvia: una malla con muchas gotas alargadas que cae en bucle (dos copias encimadas)."""
    random.seed(nombre)
    m = mat(nombre + "_m", color, rug=0.1, emis=color, fuerza=fuerza, alfa=0.6)
    copias = []
    for c in range(2):
        me = bpy.data.meshes.new(f"{nombre}{c}")
        bm = bmesh.new()
        for i in range(n):
            x = random.uniform(-tam[0] / 2, tam[0] / 2)
            y = random.uniform(-tam[1] / 2, tam[1] / 2)
            z = random.uniform(0, tam[2])
            w = 0.004
            v = [bm.verts.new((x - w, y, z)), bm.verts.new((x + w, y, z)), bm.verts.new((x + w, y, z + largo)),
                 bm.verts.new((x - w, y, z + largo))]
            bm.faces.new(v)
            v2 = [bm.verts.new((x, y - w, z)), bm.verts.new((x, y + w, z)), bm.verts.new((x, y + w, z + largo)),
                  bm.verts.new((x, y - w, z + largo))]
            bm.faces.new(v2)
        bm.to_mesh(me)
        bm.free()
        o = _obj(f"{nombre}{c}", me, padre, m, liso=False)
        base = Vector(centro) + Vector((0, 0, c * tam[2] - tam[2] / 2))
        frames = int(tam[2] / velocidad * 30)
        pos(o, 1, base)
        pos(o, 1 + frames, base - Vector((0, 0, tam[2])))
        lineal(o)
        # bucle: al llegar abajo vuelve arriba
        ciclo(o)
        copias.append(o)
    # la copia de abajo arranca desfasada para que siempre haya gotas
    return copias


def rayo(nombre, de, a, padre=None, segmentos=9, ancho=0.08):
    """Rayo en zigzag (tubo emisivo)."""
    random.seed(nombre)
    de, a = Vector(de), Vector(a)
    pts = [de]
    for i in range(1, segmentos):
        k = i / segmentos
        p = de.lerp(a, k) + Vector((random.uniform(-1, 1), random.uniform(-1, 1), 0)) * (a - de).length * 0.06
        pts.append(p)
    pts.append(a)
    cu = bpy.data.curves.new(nombre, "CURVE")
    cu.dimensions = "3D"
    sp = cu.splines.new("POLY")
    sp.points.add(len(pts) - 1)
    for i, p in enumerate(pts):
        sp.points[i].co = (*p, 1)
    cu.bevel_depth = ancho
    cu.bevel_resolution = 2
    o = bpy.data.objects.new(nombre, cu)
    bpy.context.scene.collection.objects.link(o)
    o.data.materials.append(mat_emision(nombre + "_m", (0.85, 0.9, 1.0), 60))
    o.parent = padre
    return o


def paraguas(nombre, padre=None, posicion=(0, 0, 0), color="#D23A3A", abierto=True):
    r = vacio(nombre, posicion, padre)
    tela = mat("paraguas_" + color, hx(color), rug=0.6, sheen=0.3)
    cilindro(nombre + "_palo", 0.012, 0.9, (0, 0, 0.0), material=mat("palo", hx("#2A2A2A"), 0.3, 0.8), padre=r, seg=12)
    toro(nombre + "_mango", 0.05, 0.014, (0.05, 0, -0.45), rot=(math.radians(90), 0, 0), arco=180,
         material=mat("mango", hx("#5A3216"), 0.4), padre=r)
    if abierto:
        me = bpy.data.meshes.new(nombre + "_tela")
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=8, v_segments=12, radius=0.62)
        borrar = [v for v in bm.verts if v.co.z < 0.18]
        bmesh.ops.delete(bm, geom=borrar, context="VERTS")
        bm.to_mesh(me)
        bm.free()
        t = _obj(nombre + "_tela", me, r, tela, liso=False)
        t.location = (0, 0, 0.0)
        s = t.modifiers.new("g", "SOLIDIFY")
        s.thickness = 0.01
    return r


# ------------------------------------------------------------------ panadería
def medialuna(nombre, padre=None, posicion=(0, 0, 0), escala=1.0, rotz=0):
    """Medialuna: arco de toro con radio que se afina hacia las puntas, dorada y brillante."""
    me = bpy.data.meshes.new(nombre)
    verts, caras = [], []
    seg, seg2 = 28, 14
    for i in range(seg + 1):
        k = i / seg
        a = math.radians(-120 + 240 * k)
        rr = 0.035 * (0.35 + 0.65 * math.sin(math.pi * k))
        c = Vector((math.cos(a) * 0.07, math.sin(a) * 0.07, 0))
        for j in range(seg2):
            b = 2 * math.pi * j / seg2
            p = c * (1 + rr * math.cos(b) / 0.07) + Vector((0, 0, rr * math.sin(b) * 0.8))
            p.z += 0.01 * math.sin(k * math.pi * 7) * math.cos(b) * 0  # sin capas, liso
            verts.append(p)
    for i in range(seg):
        for j in range(seg2):
            j2 = (j + 1) % seg2
            caras.append((i * seg2 + j, (i + 1) * seg2 + j, (i + 1) * seg2 + j2, i * seg2 + j2))
    me.from_pydata(verts, [], caras)
    o = _obj(nombre, me, padre, mat("medialuna", hx("#D08A30"), rug=0.3, coat=0.8, sss=0.1))
    o.location = posicion
    o.scale = (escala, escala, escala)
    o.rotation_euler = (0, 0, rotz)
    return o


def factura(nombre, padre=None, posicion=(0, 0, 0), tipo=0):
    """Facturas genéricas: bola de fraile con azúcar o vigilante con dulce."""
    if tipo == 0:
        o = esfera(nombre, 0.05, posicion, escala=(1, 1, 0.75), material=mat("fraile", hx("#C88A40"), 0.55, sss=0.1),
                   padre=padre, seg=24, anillos=12)
        esfera(nombre + "_crema", 0.02, (0, -0.045, 0.01), material=mat("crema", hx("#F6E8C8"), 0.4), padre=o)
    else:
        o = capsula(nombre, 0.025, 0.1, material=mat("vigilante", hx("#C07A30"), 0.4, coat=0.6), padre=padre,
                    pos=posicion, rot=(0, math.radians(90), 0), seg=16)
        capsula(nombre + "_dulce", 0.014, 0.08, material=mat("dulce", hx("#A0301E"), 0.3, coat=0.8), padre=o,
                pos=(0.018, 0, -0.01), seg=12)
    return o


def torta(nombre, padre=None, posicion=(0, 0, 0), r=0.16):
    t = vacio(nombre, posicion, padre)
    cilindro(nombre + "_base", r, 0.12, (0, 0, 0.06), material=mat("bizcocho", hx("#F3E2C0"), 0.6), padre=t, bisel=0.02)
    cilindro(nombre + "_cobertura", r * 1.02, 0.03, (0, 0, 0.13), material=mat("chocolate", hx("#5A2E16"), 0.3, coat=0.8),
             padre=t, bisel=0.012)
    for i in range(10):
        a = 2 * math.pi * i / 10
        esfera(nombre + f"_copo{i}", 0.022, (math.cos(a) * r * 0.82, math.sin(a) * r * 0.82, 0.155),
               material=mat("merengue", hx("#FFF8EE"), 0.5), padre=t, seg=12, anillos=8)
        esfera(nombre + f"_frutilla{i}", 0.014, (math.cos(a + 0.3) * r * 0.55, math.sin(a + 0.3) * r * 0.55, 0.15),
               material=mat("frutilla", hx("#D42A3A"), 0.3, coat=0.8), padre=t, seg=12, anillos=8)
    return t


def bolsa(nombre, padre=None, posicion=(0, 0, 0)):
    b = vacio(nombre, posicion, padre)
    papel = mat("papel_madera", hx("#C49664"), rug=0.9)
    caja(nombre + "_cuerpo", (0.22, 0.13, 0.28), (0, 0, 0.14), papel, b, bisel=0.008)
    m, _ = mat_imagen(nombre + "_etiqueta_m", tex("bolsa.png"), alfa=False, rug=0.9)
    plano(nombre + "_etiqueta", 0.2, 0.233, (0, -0.0655, 0.14), m, b, rot=(math.radians(90), 0, 0))
    caja(nombre + "_doblez", (0.22, 0.13, 0.03), (0, 0, 0.29), mat("papel2", hx("#B08050"), rug=0.9), b, bisel=0.008)
    return b


def cupon(nombre, padre=None, posicion=(0, 0, 0), lleno=False):
    m, _ = mat_imagen(nombre + "_m", tex("cupon-lleno.png" if lleno else "cupon.png"), alfa=False, rug=0.85)
    return plano(nombre, 0.2, 0.124, posicion, m, padre)


def birome(nombre, padre=None, posicion=(0, 0, 0)):
    b = vacio(nombre, posicion, padre)
    cilindro(nombre + "_cuerpo", 0.006, 0.14, (0, 0, 0.07), material=mat("birome", hx("#F4F4F4"), 0.3), padre=b, seg=12)
    cilindro(nombre + "_tapa", 0.0065, 0.03, (0, 0, 0.13), material=mat("birome_tapa", hx("#2040A0"), 0.3), padre=b,
             seg=12)
    cilindro(nombre + "_punta", 0.006, 0.015, (0, 0, -0.007), r2=0.001, material=mat("punta", hx("#C0C0C0"), 0.2, 1.0),
             padre=b, seg=12)
    return b


def urna(nombre, padre=None, posicion=(0, 0, 0)):
    u = vacio(nombre, posicion, padre)
    acrilico = mat("acrilico", hx("#E8F2FF"), rug=0.03, alfa=0.22, coat=1.0)
    caja(nombre + "_caja", (0.36, 0.3, 0.36), (0, 0, 0.18), acrilico, u, bisel=0.01)
    caja(nombre + "_tapa", (0.37, 0.31, 0.02), (0, 0, 0.36), mat("tapa_urna", hx("#2A1408"), 0.4), u, bisel=0.005)
    caja(nombre + "_ranura", (0.16, 0.02, 0.025), (0, 0, 0.365), mat("ranura", hx("#050505"), 0.8), u)
    m, _ = mat_imagen(nombre + "_cartel_m", tex("urna.png"), alfa=True, rug=0.5)
    plano(nombre + "_cartel", 0.3, 0.15, (0, -0.152, 0.2), m, u, rot=(math.radians(90), 0, 0))
    random.seed(5)
    for i in range(14):  # cupones ya adentro
        plano(f"{nombre}_cup{i}", 0.1, 0.062, (random.uniform(-0.12, 0.12), random.uniform(-0.1, 0.1),
              0.01 + i * 0.006), mat("cupon_adentro", hx("#FBF5E6"), 0.9), u,
              rot=(random.uniform(-0.2, 0.2), random.uniform(-0.2, 0.2), random.uniform(0, 3)))
    return u


def pin_logo(nombre, padre=None, posicion=(0, 0, 0), tam=1.0):
    """Pin propio de Milenium: gota dorada con el logo redondo al frente (mira a -Y)."""
    p = vacio(nombre, posicion, padre)
    dor = mat("pin_dorado", DORADO, rug=0.35, coat=0.6)
    esfera(nombre + "_cabeza", 1.0 * tam, (0, 0, 2.2 * tam), escala=(1, 0.45, 1), material=dor, padre=p)
    cilindro(nombre + "_punta", 0.7 * tam, 1.6 * tam, (0, 0, 1.0 * tam), r2=0.02 * tam, material=dor, padre=p,
             rot=(math.pi, 0, 0))
    m, _ = mat_imagen(nombre + "_logo_m", tex("logo.png"), alfa=True, rug=0.4)
    plano(nombre + "_logo", 1.62 * tam, 1.62 * tam, (0, -0.47 * tam, 2.2 * tam), m, p, rot=(math.radians(90), 0, 0))
    plano(nombre + "_logo2", 1.62 * tam, 1.62 * tam, (0, 0.47 * tam, 2.2 * tam), m, p, rot=(math.radians(90), 0, math.pi))
    return p


def tele_premio(nombre, padre=None, posicion=(0, 0, 0)):
    """Smart TV grande genérica para el cierre (sin marca)."""
    t = tele(nombre, ancho=1.6, imagen=tex("tv-premio.png"), pie=False, padre=padre, posicion=posicion)
    marco = mat("tele_marco", hx("#1B1B1E"), rug=0.35, coat=0.3)
    for s in (1, -1):
        caja(nombre + f"_pata{s}", (0.04, 0.25, 0.03), (s * 0.62, 0.0, -0.47), marco, t["raiz"], bisel=0.008,
             rot=(0, 0, math.radians(s * 12)))
    return t
