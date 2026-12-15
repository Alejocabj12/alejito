"""Personajes 3D tipo dibujito: cabeza grande y redonda, rasgos simples, expresiones exageradas.

personaje(nombre, cfg) arma uno parado en el origen, mirando hacia -Y, y devuelve un dict con sus
partes animables (vacíos de articulaciones, ojos, cejas, boca con shape keys).
"""
import math
import random

import bmesh
import bpy
from mathutils import Vector

from base import (_fcurves, caja, capsula, cilindro, clave, esfera, hx, mat, pos, rot, esc, texto, toro, vacio,
                  FUENTE_GRUESA)

PIEL = {"clara": hx("#F2C6A0"), "media": hx("#D9A27A"), "morena": hx("#B07850"), "trigueña": hx("#C98E62")}

R_CABEZA = 0.25
Z_CABEZA = 1.36


def _piel(cfg):
    c = PIEL.get(cfg.get("piel", "media"), PIEL["media"])
    return mat("piel_" + cfg.get("piel", "media"), c, rug=0.45, sss=0.25)


def _en_cabeza(az, el, r=R_CABEZA, extra=0.0):
    """Punto sobre la cabeza: az 0 = frente (-Y), positivo hacia la izquierda del personaje (+X)."""
    a, e = math.radians(az), math.radians(el)
    rr = r + extra
    return Vector((math.sin(a) * math.cos(e) * rr, -math.cos(a) * math.cos(e) * rr, math.sin(e) * rr))


def _casquete(nombre, r, material, padre, quitar, escala=(1, 1, 1), pos_=(0, 0, 0)):
    """Esfera a la que se le borran los vértices donde quitar(x, y, z) es verdadero (pelo, gorro)."""
    me = bpy.data.meshes.new(nombre)
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=48, v_segments=32, radius=r)
    borrar = [v for v in bm.verts if quitar(v.co.x / r, v.co.y / r, v.co.z / r)]
    bmesh.ops.delete(bm, geom=borrar, context="VERTS")
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(nombre, me)
    bpy.context.scene.collection.objects.link(o)
    o.data.materials.append(material)
    for p in o.data.polygons:
        p.use_smooth = True
    o.parent = padre
    o.location = pos_
    o.scale = escala
    s = o.modifiers.new("Grosor", "SOLIDIFY")
    s.thickness = 0.02
    s.offset = 1
    return o


def _boca(nombre, padre, piel):
    """Boca: elipsoide oscuro con shape keys abierta / sonrisa / triste / o. Lengua adentro."""
    rx, ry, rz = 0.075, 0.03, 0.022
    me = bpy.data.meshes.new(nombre)
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=40, v_segments=20, radius=1)
    bm.to_mesh(me)
    bm.free()
    for v in me.vertices:
        v.co = Vector((v.co.x * rx, v.co.y * ry, v.co.z * rz))
    o = bpy.data.objects.new(nombre, me)
    bpy.context.scene.collection.objects.link(o)
    o.data.materials.append(mat("boca", hx("#4A0E14"), rug=0.4))
    for p in o.data.polygons:
        p.use_smooth = True
    o.parent = padre
    o.shape_key_add(name="Base")
    base = [v.co.copy() for v in me.vertices]

    def forma(nombre_k, f):
        k = o.shape_key_add(name=nombre_k)
        for i, b in enumerate(base):
            k.data[i].co = f(b)

    forma("abierta", lambda b: Vector((b.x * 0.92, b.y, b.z * (1 + 3.2 * (1 - (b.x / rx) ** 2)) - 0.012)))
    forma("sonrisa", lambda b: Vector((b.x * 1.18, b.y, b.z * 0.8 + 0.032 * (b.x / rx) ** 2 - 0.01)))
    forma("triste", lambda b: Vector((b.x * 0.95, b.y, b.z * 0.8 - 0.03 * (b.x / rx) ** 2 + 0.01)))
    forma("o", lambda b: Vector((b.x * 0.5, b.y, b.z * 2.4)))
    # dientes de arriba (asoman cuando se abre o sonríe)
    d = esfera(nombre + "_dientes", 1, pos=(0, -0.012, 0.012), escala=(rx * 0.8, 0.012, 0.012),
               material=mat("dientes", hx("#FFF8EE"), rug=0.3), padre=o)
    lengua = esfera(nombre + "_lengua", 1, pos=(0, 0.012, -0.01), escala=(0.036, 0.036, 0.014),
                    material=mat("lengua", hx("#D9606A"), rug=0.35), padre=o)
    _ = d
    return o, lengua


def personaje(nombre, cfg):
    random.seed(nombre)
    piel = _piel(cfg)
    ropa = mat(nombre + "_remera", hx(cfg.get("remera", "#2E9B4F")), rug=0.85, sheen=0.4)
    pantalon = mat(nombre + "_pantalon", hx(cfg.get("pantalon_color", "#2F3E5C")), rug=0.85, sheen=0.3)
    pelo_m = mat(nombre + "_pelo", hx(cfg.get("pelo_color", "#3A2A1E")), rug=0.6, sheen=0.3)
    panza = cfg.get("panza", 0.0)
    flaco = cfg.get("flaco", 1.0)

    p = {"nombre": nombre, "cfg": cfg}
    raiz = vacio(nombre)
    p["raiz"] = raiz
    cintura = vacio(nombre + "_cintura", (0, 0, 0.62), raiz)
    p["cintura"] = cintura

    # ---- torso
    ancho = 0.25 * flaco + 0.04 * panza
    torso = esfera(nombre + "_torso", 1, pos=(0, 0, 0.26), escala=(ancho, 0.17 + 0.03 * panza, 0.31), material=ropa,
                   padre=cintura)
    if panza > 0:
        esfera(nombre + "_panza", 1, pos=(0, -0.06 - 0.05 * panza, 0.16), escala=(ancho * 0.9, 0.14 + 0.07 * panza, 0.2 + 0.05 * panza),
               material=ropa, padre=cintura)
    if cfg.get("numero"):
        num = texto(nombre + "_num", cfg["numero"], tam=0.2, pos=(0, -0.2 - 0.11 * panza, 0.3),
                    material=mat("numero_" + nombre, hx(cfg.get("numero_color", "#FBF5E6")), rug=0.7),
                    padre=cintura, rot=(math.radians(90), 0, 0), extrusion=0.004, fuente=FUENTE_GRUESA)
        p["numero"] = num
    p["torso"] = torso
    # cadera / short
    esfera(nombre + "_pelvis", 1, pos=(0, 0, -0.02), escala=(ancho * 0.92, 0.16, 0.14), material=pantalon, padre=cintura)

    # ---- cuello y cabeza
    cuello = vacio(nombre + "_cuello", (0, 0, 0.55), cintura)
    cilindro(nombre + "_cuellom", 0.07, 0.14, pos=(0, 0, 0.04), material=piel, padre=cuello)
    cabeza = vacio(nombre + "_cabeza", (0, 0, Z_CABEZA - 0.66 - 0.55), cuello)
    p["cuello"], p["cabeza"] = cuello, cabeza
    forma_cab = cfg.get("forma_cabeza", (1.0, 0.95, 1.0))
    esfera(nombre + "_craneo", R_CABEZA, escala=forma_cab, material=piel, padre=cabeza, seg=64, anillos=32)
    # orejas
    for lado in (1, -1):
        esfera(nombre + f"_oreja{lado}", 0.06, pos=(lado * R_CABEZA * 0.98 * forma_cab[0], 0.01, -0.01),
               escala=(0.45, 0.75, 1.0), material=piel, padre=cabeza)
    # nariz
    nariz_r = cfg.get("nariz", 0.055)
    nariz_m = mat(nombre + "_nariz", tuple(min(1, c * 1.0 + d) for c, d in zip(PIEL.get(cfg.get("piel", "media")), (0.06, 0.0, 0.0))),
                  rug=0.4, sss=0.25)
    p["nariz"] = esfera(nombre + "_nariz", nariz_r, pos=_en_cabeza(0, -6, extra=nariz_r * 0.35) * 1.0,
                        escala=(1, 0.9, 0.95), material=nariz_m, padre=cabeza)
    # cachetes
    for lado in (1, -1):
        esfera(nombre + f"_cachete{lado}", 0.05, pos=_en_cabeza(lado * 34, -16, extra=-0.022),
               escala=(1, 0.5, 0.7), material=mat("cachete", hx("#E88A7A"), rug=0.5, sss=0.2), padre=cabeza)

    # ---- ojos
    ojo_b = mat("ojo_blanco", hx("#FFFFFF"), rug=0.15, coat=0.6)
    pupila_m = mat("pupila", hx("#1A120E"), rug=0.1, coat=1.0)
    brillo_m = mat("brillo_ojo", (1, 1, 1), emis=(1, 1, 1), fuerza=6.0)
    p["ojos"], p["miradas"], p["cejas"] = [], [], []
    sep = cfg.get("separacion_ojos", 17)
    r_ojo = cfg.get("ojo", 0.06)
    for lado in (1, -1):
        c = _en_cabeza(lado * sep, 9, extra=-r_ojo * 0.55)
        ojo = vacio(nombre + f"_ojo{lado}", c, cabeza)
        esfera(nombre + f"_blanco{lado}", r_ojo, escala=(1, 0.8, 1.18), material=ojo_b, padre=ojo)
        mirada = vacio(nombre + f"_mirada{lado}", (0, 0, 0), ojo)
        pup = esfera(nombre + f"_pupila{lado}", r_ojo * 0.5, pos=(0, -r_ojo * 0.72, 0), escala=(1, 0.5, 1.15),
                     material=pupila_m, padre=mirada)
        esfera(nombre + f"_brillo{lado}", r_ojo * 0.14, pos=(r_ojo * 0.16, -r_ojo * 0.95, r_ojo * 0.2),
               material=brillo_m, padre=mirada)
        p["ojos"].append(ojo)
        p["miradas"].append(mirada)
        p.setdefault("pupilas", []).append(pup)
        # ceja
        cz = _en_cabeza(lado * sep, 24, extra=0.0)
        ceja = vacio(nombre + f"_ceja{lado}", cz, cabeza)
        cm = mat(nombre + "_ceja", hx(cfg.get("ceja_color", cfg.get("pelo_color", "#3A2A1E"))), rug=0.7)
        capsula(nombre + f"_cejam{lado}", cfg.get("ceja_grosor", 0.017), 0.075, material=cm, padre=ceja,
                pos=(0.0375, 0, 0), rot=(0, math.radians(90), 0))
        ceja.rotation_euler = (math.radians(-12), 0, 0)
        p["cejas"].append(ceja)

    # ---- boca
    boca_piv = vacio(nombre + "_bocapiv", _en_cabeza(0, -31, extra=-0.012), cabeza)
    boca_piv.rotation_euler = (math.radians(-28), 0, 0)
    boca, lengua = _boca(nombre + "_boca", boca_piv, piel)
    p["boca"], p["lengua"], p["boca_piv"] = boca, lengua, boca_piv

    # ---- pelo y bigote
    estilo = cfg.get("pelo", "corto")
    if estilo == "canoso":  # pelado arriba, pelo a los costados y atrás
        for i in range(23):  # herradura de pelo de oreja a oreja por atrás
            az = math.radians(-98 + i * 8.9)
            for k, el in enumerate((-0.1, 0.06)):
                d = Vector((math.sin(az) * math.cos(el), math.cos(az) * math.cos(el), math.sin(el)))
                esfera(nombre + f"_mechon{i}_{k}", 0.046 - k * 0.006, pos=d * R_CABEZA * 1.0, material=pelo_m,
                       padre=cabeza, seg=16, anillos=10)
    elif estilo == "corto":
        _casquete(nombre + "_pelo", R_CABEZA * 1.04, pelo_m, cabeza,
                  lambda x, y, z: (y < -0.35 and z < 0.55) or z < -0.3 or (y < 0.2 and z < 0.05))
    elif estilo == "rulos":
        _casquete(nombre + "_pelo", R_CABEZA * 1.02, pelo_m, cabeza,
                  lambda x, y, z: (y < -0.45 and z < 0.5) or z < -0.2)
        for i in range(70):
            a = random.uniform(0, 2 * math.pi)
            e = random.uniform(0.15, 1.45)
            d = Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e)))
            if d.y < -0.5 and d.z < 0.55:
                continue
            esfera(nombre + f"_rulo{i}", random.uniform(0.045, 0.065), pos=d * R_CABEZA * 1.08, material=pelo_m,
                   padre=cabeza, seg=16, anillos=10)
    elif estilo in ("atado", "trenzas", "batido"):
        _casquete(nombre + "_pelo", R_CABEZA * 1.05, pelo_m, cabeza,
                  lambda x, y, z: (y < -0.4 and z < 0.62) or z < -0.25 or (y < 0.1 and z < 0.0))
        if estilo == "atado":
            esfera(nombre + "_rodete", 0.1, pos=(0, 0.2, 0.17), material=pelo_m, padre=cabeza)
            p["broche"] = caja(nombre + "_broche", (0.12, 0.03, 0.035), pos=(0, 0.17, 0.12),
                               material=mat("broche", hx(cfg.get("broche", "#E04A7A")), rug=0.3), padre=cabeza,
                               bisel=0.01, rot=(math.radians(-30), 0, 0))
        elif estilo == "trenzas":
            for lado in (1, -1):
                for k in range(6):
                    esfera(nombre + f"_trenza{lado}{k}", 0.045 - k * 0.003,
                           pos=(lado * 0.2, 0.08, -0.08 - k * 0.07), material=pelo_m, padre=cabeza, seg=20, anillos=12)
        else:  # batido (señora con pelo con volumen)
            for i in range(26):
                a = random.uniform(0, 2 * math.pi)
                e = random.uniform(0.2, 1.4)
                d = Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e)))
                if d.y < -0.45 and d.z < 0.62:
                    continue
                esfera(nombre + f"_bucle{i}", random.uniform(0.07, 0.09), pos=d * R_CABEZA * 1.05,
                       material=pelo_m, padre=cabeza, seg=20, anillos=12)
    if cfg.get("bigote"):
        bm_ = mat(nombre + "_bigote", hx(cfg.get("bigote_color", "#BDB8B0")), rug=0.8, sheen=0.5)
        for lado in (1, -1):
            esfera(nombre + f"_bigote{lado}", 0.052, pos=_en_cabeza(lado * 11, -17, extra=0.01),
                   escala=(1.25, 0.5, 0.48), rot=(0, math.radians(lado * -18), 0), material=bm_, padre=cabeza)

    # ---- brazos
    manga_larga = cfg.get("manga_larga", False)
    for lado, s in (("L", 1), ("R", -1)):
        hombro = vacio(nombre + f"_hombro{lado}", (s * (ancho + 0.02), 0, 0.46), cintura)
        hombro.rotation_euler = (0, math.radians(s * 16), 0)
        capsula(nombre + f"_brazo{lado}", 0.07, 0.2, material=ropa if manga_larga else piel, padre=hombro)
        if not manga_larga:
            capsula(nombre + f"_manga{lado}", 0.088, 0.06, material=ropa, padre=hombro)
        codo = vacio(nombre + f"_codo{lado}", (0, 0, -0.23), hombro)
        capsula(nombre + f"_antebrazo{lado}", 0.062 if not manga_larga else 0.066, 0.19,
                material=ropa if manga_larga else piel, padre=codo)
        mano = vacio(nombre + f"_mano{lado}", (0, 0, -0.24), codo)
        esfera(nombre + f"_palma{lado}", 0.08, escala=(0.75, 0.6, 1.0), material=piel, padre=mano)
        esfera(nombre + f"_pulgar{lado}", 0.03, pos=(-s * 0.04, -0.03, 0.02), escala=(1, 1, 1.4), material=piel,
               padre=mano)
        p["hombro" + lado], p["codo" + lado], p["mano" + lado] = hombro, codo, mano

    # ---- piernas
    calzado = cfg.get("calzado", "ojotas")
    largo = cfg.get("pantalon", "short") in ("largo", "jogging")
    for lado, s in (("L", 1), ("R", -1)):
        cad = vacio(nombre + f"_cadera{lado}", (s * 0.11, 0, 0.58), raiz)
        capsula(nombre + f"_muslo{lado}", 0.088, 0.2, material=pantalon if largo else piel, padre=cad)
        if not largo:
            capsula(nombre + f"_short{lado}", 0.095, 0.12, material=pantalon, padre=cad)
        if cfg.get("pantalon") == "pollera":
            pass
        rod = vacio(nombre + f"_rodilla{lado}", (0, 0, -0.26), cad)
        capsula(nombre + f"_canilla{lado}", 0.072, 0.19, material=pantalon if largo else piel, padre=rod, r2=0.06)
        pie = vacio(nombre + f"_pie{lado}", (0, 0, -0.265), rod)
        if calzado == "ojotas":
            esfera(nombre + f"_patita{lado}", 0.06, pos=(0, -0.05, -0.0), escala=(0.9, 1.5, 0.55), material=piel,
                   padre=pie)
            caja(nombre + f"_suela{lado}", (0.11, 0.25, 0.025), pos=(0, -0.055, -0.035),
                 material=mat("ojota_" + nombre, hx(cfg.get("ojota_color", "#2F7FD0")), rug=0.6), padre=pie, bisel=0.012)
            toro(nombre + f"_tira{lado}", 0.045, 0.009, pos=(0, -0.07, -0.01), rot=(math.radians(90), 0, 0), arco=180,
                 material=mat("tira_ojota", hx("#F2F2F2"), rug=0.5), padre=pie)
        elif calzado == "pantuflas":
            esfera(nombre + f"_pantufla{lado}", 0.08, pos=(0, -0.05, -0.01), escala=(0.9, 1.5, 0.6),
                   material=mat("pantufla_" + nombre, hx(cfg.get("pantufla_color", "#E89AB8")), rug=0.95, sheen=1.0),
                   padre=pie)
            esfera(nombre + f"_pompon{lado}", 0.04, pos=(0, -0.15, 0.03),
                   material=mat("pompon", hx("#FFFFFF"), rug=1.0, sheen=1.0), padre=pie)
        else:  # zapatillas genéricas, sin marca
            esfera(nombre + f"_zapa{lado}", 0.075, pos=(0, -0.05, -0.01), escala=(0.9, 1.6, 0.65),
                   material=mat("zapa_" + nombre, hx(cfg.get("zapa_color", "#EDEDED")), rug=0.6), padre=pie)
            caja(nombre + f"_suelaz{lado}", (0.13, 0.27, 0.03), pos=(0, -0.055, -0.045),
                 material=mat("suela", hx("#FFFFFF"), rug=0.6), padre=pie, bisel=0.012)
        p["cadera" + lado], p["rodilla" + lado], p["pie" + lado] = cad, rod, pie

    _accesorios(p, cfg, cabeza, cintura)
    esc(raiz, 0, cfg.get("altura", 1.0)) if False else None
    raiz.scale = [cfg.get("altura", 1.0)] * 3
    return p


def _accesorios(p, cfg, cabeza, cintura):
    n = p["nombre"]
    acc = cfg.get("accesorios", [])
    if "anteojos" in acc:
        marco = mat("marco_" + n, hx(cfg.get("marco", "#7A3B6E")), rug=0.3)
        vidrio = mat("vidrio", hx("#DDEEFF"), rug=0.02, alfa=0.25)
        for lado in (1, -1):
            c = _en_cabeza(lado * 17, 9, extra=0.03)
            toro(n + f"_lente{lado}", 0.075, 0.011, pos=c, rot=(math.radians(90), 0, 0), material=marco, padre=cabeza)
            cilindro(n + f"_vidrio{lado}", 0.072, 0.004, pos=c, rot=(math.radians(90), 0, 0), material=vidrio,
                     padre=cabeza)
        caja(n + "_puente", (0.05, 0.012, 0.012), pos=_en_cabeza(0, 11, extra=0.03), material=marco, padre=cabeza)
        if "cadenita" in acc:
            for lado in (1, -1):
                for k in range(9):
                    esfera(n + f"_cad{lado}{k}", 0.009,
                           pos=(lado * (0.25 - k * 0.005), 0.02 - k * 0.012, -0.0 - k * 0.04),
                           material=mat("oro", hx("#E8B54A"), rug=0.25, metal=1.0), padre=cabeza, seg=8, anillos=6)
    if "gorrito_noel" in acc:
        rojo = mat("noel_rojo", hx("#D42A2A"), rug=0.9, sheen=0.8)
        blanco = mat("noel_blanco", hx("#FFFFFF"), rug=1.0, sheen=1.0)
        toro(n + "_noel_borde", 0.245, 0.045, pos=(0, 0.02, 0.15), material=blanco, padre=cabeza)
        g = cilindro(n + "_noel", 0.25, 0.42, pos=(0, 0.08, 0.36), r2=0.03, material=rojo, padre=cabeza,
                     rot=(math.radians(30), 0, 0))
        esfera(n + "_noel_pompon", 0.06, pos=(0, 0.26, 0.48), material=blanco, padre=cabeza)
        _ = g
    if "gorrita" in acc:
        gm = mat("gorrita_" + n, hx(cfg.get("gorrita", "#C4372E")), rug=0.8)
        _casquete(n + "_gorra", R_CABEZA * 1.08, gm, cabeza, lambda x, y, z: z < 0.25)
        caja(n + "_visera", (0.26, 0.2, 0.02), pos=(0, -0.26, 0.1), rot=(math.radians(-10), 0, 0), material=gm,
             padre=cabeza, bisel=0.008)
    if "toalla" in acc:
        tm = mat("toalla", hx("#5BC0C8"), rug=1.0, sheen=1.0)
        toro(n + "_toalla", 0.17, 0.05, pos=(0, 0, 0.55), material=tm, padre=cintura, rot=(math.radians(8), 0, 0))
        for lado in (1, -1):
            caja(n + f"_toallap{lado}", (0.1, 0.035, 0.25), pos=(lado * 0.12, -0.2, 0.42), material=tm, padre=cintura,
                 bisel=0.015)
    if "musculosa" in acc:
        pass
    if "delantal" in acc:
        dm = mat("delantal", hx("#FBF5E6"), rug=0.9, sheen=0.5)
        caja(n + "_delantal", (0.4, 0.03, 0.62), pos=(0, -0.21, 0.1), material=dm, padre=cintura, bisel=0.02)
    if "gorro_panadero" in acc:
        gm = mat("gorro_pan", hx("#FFFFFF"), rug=0.9, sheen=0.6)
        cilindro(n + "_gorro_base", 0.23, 0.12, pos=(0, 0.0, 0.2), material=gm, padre=cabeza)
        for i, (x, y) in enumerate([(0, 0), (0.1, 0.05), (-0.1, 0.05), (0, -0.08)]):
            esfera(n + f"_gorro{i}", 0.14, pos=(x, y, 0.33), material=gm, padre=cabeza)


# ------------------------------------------------------------------ poses y animación
ARTIC = ["cintura", "cuello", "cabeza", "hombroL", "hombroR", "codoL", "codoR", "manoL", "manoR",
         "caderaL", "caderaR", "rodillaL", "rodillaR", "pieL", "pieR"]


def pose(p, frame, angulos, interp="BEZIER"):
    """angulos: {"hombroL": (x, y, z) en grados, ...}. Pone clave solo en lo que se pasa."""
    for k, v in angulos.items():
        rot(p[k], frame, v, interp)


def parado(p, frame):
    pose(p, frame, {"cintura": (0, 0, 0), "cuello": (0, 0, 0), "cabeza": (0, 0, 0),
                    "hombroL": (0, 16, 0), "hombroR": (0, -16, 0), "codoL": (-10, 0, 0), "codoR": (-10, 0, 0),
                    "caderaL": (0, 0, 0), "caderaR": (0, 0, 0), "rodillaL": (0, 0, 0), "rodillaR": (0, 0, 0),
                    "pieL": (0, 0, 0), "pieR": (0, 0, 0)})


def sentado(p, frame, abiertas=8):
    pose(p, frame, {"caderaL": (-90, 0, abiertas), "caderaR": (-90, 0, -abiertas), "rodillaL": (90, 0, 0),
                    "rodillaR": (90, 0, 0), "pieL": (0, 0, 0), "pieR": (0, 0, 0)})


def caminar(p, f0, f1, periodo=16, amp=28, brazos=24, rebote=0.03, base_z=0.62):
    """Ciclo de caminata con claves (no ciclo infinito, para poder mezclar con otras poses)."""
    f = f0
    paso = periodo / 4
    i = 0
    while f <= f1:
        fase = (i % 4)
        s = [1, 0, -1, 0][fase]
        piernas = {"caderaL": (-amp * s, 0, 0), "caderaR": (amp * s, 0, 0),
                   "rodillaL": (max(0, s) * amp * 1.3 if fase != 1 else amp * 0.9, 0, 0),
                   "rodillaR": (max(0, -s) * amp * 1.3 if fase != 3 else amp * 0.9, 0, 0)}
        if brazos is not None:  # None: los brazos quedan libres (ej. manos en los hombros del de adelante)
            piernas.update({"hombroL": (brazos * s, 0, 8), "hombroR": (-brazos * s, 0, -8),
                            "codoL": (-25, 0, 0), "codoR": (-25, 0, 0)})
        pose(p, f, piernas)
        clave(p["cintura"], "location", int(f), (0, 0, base_z + (rebote if fase in (1, 3) else 0)))
        f += paso
        i += 1


def parpadeos(p, f0, f1, cada=(55, 110), apertura=1.0):
    random.seed(p["nombre"] + str(f0))
    f = f0 + random.randint(10, 40)
    while f < f1 - 6:
        for ojo in p["ojos"]:
            esc(ojo, f, (1, 1, apertura))
            esc(ojo, f + 2, (1, 1, 0.08))
            esc(ojo, f + 5, (1, 1, apertura))
        f += random.randint(*cada)


def ojos_escala(p, frame, z=1.0, xy=1.0):
    for ojo in p["ojos"]:
        esc(ojo, frame, (xy, xy, z))


def mirar_a(p, frame, x=0.0, z=0.0):
    """Pupilas: x positivo = hacia la izquierda del personaje (grados), z positivo = arriba."""
    for m in p["miradas"]:
        rot(m, frame, (z * -1, 0, x))


def cejas(p, frame, angulo=-12, alto=0.0, asim=0.0):
    """angulo: + enojado (bajan hacia el centro), - triste/preocupado. alto: subirlas (sorpresa)."""
    for i, c in enumerate(p["cejas"]):
        lado = 1 if i == 0 else -1
        base = c.get("z0")
        if base is None:
            c["z0"] = c.location.z
            base = c.location.z
        clave(c, "location", frame, (c.location.x, c.location.y, base + alto + (asim if lado == 1 else 0)))
        rot(c, frame, (-12, lado * angulo, 0))


def boca(p, frame, abierta=0.0, sonrisa=0.0, triste=0.0, o=0.0, interp="BEZIER"):
    kb = p["boca"].data.shape_keys.key_blocks
    for nombre_k, v in (("abierta", abierta), ("sonrisa", sonrisa), ("triste", triste), ("o", o)):
        kb[nombre_k].value = v
        kb[nombre_k].keyframe_insert("value", frame=frame)
    sk = p["boca"].data.shape_keys
    if sk.animation_data and sk.animation_data.action:
        for fc in _fcurves(sk.animation_data.action):
            for k in fc.keyframe_points:
                if abs(k.co.x - frame) < 1e-3:
                    k.interpolation = interp


def hablar(p, palabras, t_desde, t_hasta, s2f, sonrisa=0.3, fuerza=1.0):
    """Mueve la boca con las palabras del audio final entre t_desde y t_hasta (segundos)."""
    random.seed(p["nombre"] + str(t_desde))
    ws = [w for w in palabras if w["inicio"] >= t_desde - 0.01 and w["inicio"] < t_hasta]
    if not ws:
        return
    boca(p, s2f(ws[0]["inicio"]) - 2, 0.0, sonrisa)
    for w in ws:
        a, b = s2f(w["inicio"]), s2f(min(w["fin"], w["inicio"] + 0.6))
        n_sil = max(1, int((b - a) / 5))
        for k in range(n_sil):
            fa = a + (b - a) * k / n_sil
            boca(p, int(fa) + 1, random.uniform(0.55, 1.0) * fuerza, sonrisa * 0.6)
            boca(p, int(fa + (b - a) / n_sil * 0.8) + 1, 0.15, sonrisa)
    boca(p, s2f(ws[-1]["fin"]) + 2, 0.0, sonrisa)


def lengua_afuera(p, frame, afuera=True):
    pos(p["lengua"], frame, (0.03, -0.03, -0.018) if afuera else (0, 0.012, -0.01))


def lagrima(nombre, padre, pos_ini, f0, f1, caida=0.18):
    """Gota (lágrima o sudor) que aparece y resbala."""
    g = esfera(nombre, 0.022, pos=pos_ini, escala=(0.8, 0.6, 1.25),
               material=mat("agua", hx("#9FD6FF"), rug=0.02, transmision=0.6, coat=1.0), padre=padre)
    esc(g, 0, 0.001)
    esc(g, f0, 0.001)
    esc(g, f0 + 6, 1.0)
    pos(g, f0 + 6, pos_ini)
    pos(g, f1, (pos_ini[0], pos_ini[1], pos_ini[2] - caida))
    esc(g, f1, 1.0)
    esc(g, f1 + 3, 0.001)
    return g
