"""Objetos de los videos 2 a 4 (AIRE, PARLANTE, LUNCH). Todo genérico, sin marcas."""
import math
import random

from mathutils import Vector

from base import caja, capsula, cilindro, clave, esfera, hx, mat, mat_emision, pos, rot, esc, texto, toro, vacio


# ------------------------------------------------------------------ AIRE
def termometro(nombre, padre=None, posicion=(0, 0, 0), rot_z=0.0):
    """Termómetro de pared de madera. Devuelve raiz, mercurio (escala z 0..1) y tapón (sale volando)."""
    r = vacio(nombre, posicion, padre)
    r.rotation_euler.z = rot_z
    caja(nombre + "_tabla", (0.16, 0.025, 0.62), (0, 0, 0), mat("termo_madera", hx("#B8743A"), 0.5, coat=0.4), r,
         bisel=0.02)
    vidrio = mat("termo_vidrio", hx("#EEF6FF"), 0.03, alfa=0.35, coat=1.0)
    cilindro(nombre + "_tubo", 0.018, 0.46, (0, -0.03, 0.02), material=vidrio, padre=r)
    esfera(nombre + "_bulbo", 0.034, (0, -0.03, -0.23), material=mat("mercurio", hx("#E2231A"), 0.2, coat=1.0,
           emis=hx("#E2231A"), fuerza=0.3), padre=r)
    piv = vacio(nombre + "_merc_piv", (0, -0.03, -0.21), r)
    cilindro(nombre + "_merc", 0.011, 0.44, (0, 0, 0.22), material=mat("mercurio", hx("#E2231A"), 0.2), padre=piv)
    piv.scale = (1, 1, 0.3)
    tapon = vacio(nombre + "_tapon_piv", (0, -0.03, 0.255), r)
    cilindro(nombre + "_tapon", 0.022, 0.03, (0, 0, 0), material=mat("corcho", hx("#C89A5A"), 0.9), padre=tapon)
    blanco = mat("termo_rayita", hx("#FBF5E6"), 0.6)
    for i in range(9):
        caja(nombre + f"_ray{i}", (0.04 if i % 2 == 0 else 0.025, 0.004, 0.006), (0.045, -0.014, -0.17 + i * 0.045),
             blanco, r)
    texto(nombre + "_c", "°C", 0.05, (0.0, -0.014, 0.27), mat("termo_txt", hx("#FBF5E6"), 0.6), r,
          rot=(math.radians(90), 0, 0), extrusion=0.002)
    return {"raiz": r, "mercurio": piv, "tapon": tapon}


def ventilador(nombre, padre=None, posicion=(0, 0, 0), rot_z=0.0):
    """Ventilador de pie viejito con una cinta de colores atada a la reja. Sopla hacia -Y local."""
    r = vacio(nombre, posicion, padre)
    r.rotation_euler.z = rot_z
    crema = mat("vent_crema", hx("#E8E0C8"), 0.45, coat=0.3)
    metal = mat("vent_metal", hx("#B8B8BC"), 0.3, metal=0.9)
    cilindro(nombre + "_base", 0.2, 0.05, (0, 0, 0.025), material=crema, padre=r, bisel=0.015)
    cilindro(nombre + "_palo", 0.018, 0.95, (0, 0, 0.5), material=metal, padre=r)
    cab = vacio(nombre + "_cabezal", (0, 0, 1.0), r)
    esfera(nombre + "_motor", 0.09, (0, 0.1, 0), escala=(1, 1.4, 1), material=crema, padre=cab)
    reja = mat("vent_reja", hx("#D8D8DA"), 0.3, metal=0.8)
    for k, rr in enumerate((0.27, 0.19, 0.11)):
        toro(nombre + f"_aro{k}", rr, 0.006, (0, -0.02, 0), rot=(math.radians(90), 0, 0), material=reja, padre=cab,
             seg2=8)
    for k in range(16):
        a = 2 * math.pi * k / 16
        caja(nombre + f"_rayo{k}", (0.005, 0.005, 0.27), (math.cos(a) * 0.135, -0.025, math.sin(a) * 0.135), reja, cab,
             rot=(0, -a + math.pi / 2, 0))
    toro(nombre + "_aro_atras", 0.27, 0.006, (0, 0.06, 0), rot=(math.radians(90), 0, 0), material=reja, padre=cab,
         seg2=8)
    helice = vacio(nombre + "_helice", (0, 0.02, 0), cab)
    aspa = mat("vent_aspa", hx("#7FC6E8"), 0.3, alfa=0.85, coat=0.5)
    for k in range(3):
        a = 2 * math.pi * k / 3
        p = vacio(nombre + f"_aspa_piv{k}", (0, 0, 0), helice, rot=(0, a, 0))
        esfera(nombre + f"_aspa{k}", 0.12, (0.13, 0, 0), escala=(1, 0.08, 0.55), material=aspa, padre=p,
               rot=(math.radians(18), 0, 0))
    esfera(nombre + "_tapa", 0.04, (0, -0.04, 0), escala=(1, 0.6, 1), material=crema, padre=helice)
    # cinta de colores: tres tiras que flamean
    cintas = []
    for k, c in enumerate(("#E2231A", "#F2A229", "#2E7FD0")):
        piv = vacio(nombre + f"_cinta_piv{k}", (-0.06 + k * 0.06, -0.035, 0.26), cab)
        caja(nombre + f"_cinta{k}", (0.025, 0.003, 0.22), (0, 0, -0.11), mat(f"cinta{k}", hx(c), 0.7, sheen=0.5), piv)
        cintas.append(piv)
    return {"raiz": r, "cabezal": cab, "helice": helice, "cintas": cintas}


def animar_ventilador(v, f0, f1, vel_ini, vel_fin, curva=1.6):
    """Gira la hélice con velocidad (vueltas/segundo) que va de vel_ini a vel_fin; las cintas flamean según el viento."""
    ang = 0.0
    for f in range(f0, f1 + 1):
        u = (f - f0) / max(1, f1 - f0)
        vel = vel_ini + (vel_fin - vel_ini) * (u ** (1 / curva))
        ang += vel * 2 * math.pi / 30
        if (f - f0) % 2 == 0 or f == f1:
            clave(v["helice"], "rotation_euler", f, (0, ang, 0), interp="LINEAR")
        viento = min(1.0, vel / 6.0)
        if (f - f0) % 2 == 0:
            for k, c in enumerate(v["cintas"]):
                flamea = math.sin(f * 1.7 + k * 1.3) * 18 * viento
                rot(c, f, (-80 * viento + flamea, 0, math.sin(f * 1.1 + k) * 12 * viento), "LINEAR")
    return ang


def perro(nombre, padre=None, posicion=(0, 0, 0)):
    """Perro salchicha de dibujito, mirando a -Y. Devuelve dict con raiz, cuerpo, cabeza, patas, cola, ojos, orejas."""
    r = vacio(nombre, posicion, padre)
    pelo = mat("perro_pelo", hx("#9A5222"), 0.75, sheen=0.6)
    oscuro = mat("perro_oscuro", hx("#5A2C10"), 0.7, sheen=0.6)
    cuerpo = vacio(nombre + "_cuerpo", (0, 0, 0.14), r)
    esfera(nombre + "_tronco", 0.09, (0, 0.03, 0), escala=(0.95, 2.7, 0.92), material=pelo, padre=cuerpo)
    esfera(nombre + "_panza", 0.07, (0, 0.03, -0.03), escala=(0.9, 2.6, 0.75),
           material=mat("perro_panza", hx("#C27A40"), 0.8, sheen=0.5), padre=cuerpo)
    cuello = vacio(nombre + "_cuello", (0, -0.2, 0.05), cuerpo)
    cabeza = vacio(nombre + "_cabeza", (0, -0.04, 0.08), cuello)
    esfera(nombre + "_craneo", 0.09, (0, 0, 0), escala=(0.95, 1.05, 0.95), material=pelo, padre=cabeza)
    esfera(nombre + "_hocico", 0.055, (0, -0.1, -0.025), escala=(0.85, 1.4, 0.8), material=pelo, padre=cabeza)
    esfera(nombre + "_trufa", 0.022, (0, -0.175, -0.01), material=mat("trufa", hx("#1A1A1A"), 0.2, coat=1), padre=cabeza)
    ojos = []
    for lado in (1, -1):
        o = vacio(nombre + f"_ojo_piv{lado}", (lado * 0.042, -0.075, 0.035), cabeza)
        esfera(nombre + f"_ojo{lado}", 0.028, (0, 0, 0), material=mat("ojo_blanco", hx("#FFFFFF"), 0.2), padre=o)
        esfera(nombre + f"_pupila{lado}", 0.016, (0, -0.019, 0), material=mat("pupila", hx("#111111"), 0.1, coat=1),
               padre=o)
        esfera(nombre + f"_brillo{lado}", 0.005, (0.006, -0.033, 0.007), material=mat_emision("brillo_ojo", (1, 1, 1), 4),
               padre=o)
        ojos.append(o)
    orejas = []
    for lado in (1, -1):
        piv = vacio(nombre + f"_oreja_piv{lado}", (lado * 0.075, 0.0, 0.05), cabeza)
        esfera(nombre + f"_oreja{lado}", 0.05, (lado * 0.02, 0, -0.07), escala=(0.35, 0.9, 1.6), material=oscuro, padre=piv)
        orejas.append(piv)
    patas = []
    for k, (x, y) in enumerate(((0.05, -0.15), (-0.05, -0.15), (0.05, 0.17), (-0.05, 0.17))):
        piv = vacio(nombre + f"_pata_piv{k}", (x, y, -0.05), cuerpo)
        cilindro(nombre + f"_pata{k}", 0.026, 0.08, (0, 0, -0.04), material=pelo, padre=piv)
        esfera(nombre + f"_pie{k}", 0.03, (0, -0.012, -0.09), escala=(1, 1.3, 0.6), material=oscuro, padre=piv)
        patas.append(piv)
    cola = vacio(nombre + "_cola_piv", (0, 0.26, 0.04), cuerpo)
    capsula(nombre + "_cola", 0.018, 0.14, pelo, cola, rot=(math.radians(-60), 0, 0), pos=(0, 0, 0))
    return {"raiz": r, "cuerpo": cuerpo, "cuello": cuello, "cabeza": cabeza, "ojos": ojos, "orejas": orejas,
            "patas": patas, "cola": cola}


def perro_camina(d, f0, f1, periodo=8):
    for f in range(f0, f1 + 1, 2):
        fase = math.sin(2 * math.pi * (f - f0) / periodo)
        for k, p in enumerate(d["patas"]):
            s = 1 if k in (0, 3) else -1
            rot(p, f, (28 * fase * s, 0, 0), "LINEAR")
        rot(d["cola"], f, (0, math.sin(f * 0.9) * 30, 0), "LINEAR")
        clave(d["cuerpo"], "location", f, (0, 0, 0.14 + 0.012 * abs(fase)), interp="LINEAR")
    for k, p in enumerate(d["patas"]):
        rot(p, f1 + 2, (0, 0, 0))


def perro_echado(d, f):
    """Se tira panza abajo, patas abiertas."""
    clave(d["cuerpo"], "location", f, (0, 0, 0.085))
    for k, p in enumerate(d["patas"]):
        rot(p, f, ((-70 if k < 2 else 70), 0, 0))


def charco(nombre, padre=None, posicion=(0, 0, 0), piel="#E8B48A"):
    """Charquito de Gustavo: agua con un tinte de piel, dos ojos que aparecen (escala 0 al principio)."""
    r = vacio(nombre, posicion, padre)
    agua = mat("charco_agua", hx("#A8D8EC"), 0.06, coat=1.0, sss=0.2, emis=hx(piel), fuerza=0.05)
    random.seed(nombre)
    cuerpo = vacio(nombre + "_cuerpo", (0, 0, 0), r)
    esfera(nombre + "_c0", 0.42, (0, 0, 0.0), escala=(1, 0.8, 0.07), material=agua, padre=cuerpo, seg=64, anillos=32)
    for k in range(7):
        a = 2 * math.pi * k / 7 + random.uniform(-0.3, 0.3)
        d = random.uniform(0.3, 0.42)
        esfera(nombre + f"_c{k + 1}", random.uniform(0.1, 0.17), (math.cos(a) * d, math.sin(a) * d * 0.85, 0),
               escala=(1, 1, 0.25), material=agua, padre=cuerpo, seg=40, anillos=20)
    ojos = vacio(nombre + "_ojos", (0, -0.05, 0.02), r)
    pupilas = []
    for lado in (1, -1):
        o = vacio(nombre + f"_ojo_piv{lado}", (lado * 0.07, 0, 0.04), ojos)
        esfera(nombre + f"_ojo{lado}", 0.055, (0, 0, 0), escala=(1, 0.9, 1.2), material=mat("ojo_blanco", hx("#FFFFFF"),
               0.2), padre=o)
        pu = vacio(nombre + f"_mirada{lado}", (0, -0.045, 0.005), o)
        esfera(nombre + f"_pupila{lado}", 0.026, (0, 0, 0), escala=(1, 0.5, 1), material=mat("pupila", hx("#111111"),
               0.1, coat=1), padre=pu)
        esfera(nombre + f"_brillo{lado}", 0.008, (0.01, -0.012, 0.012), material=mat_emision("brillo_ojo", (1, 1, 1), 4),
               padre=pu)
        pupilas.append(pu)
    ojos.scale = (0.001, 0.001, 0.001)
    return {"raiz": r, "cuerpo": cuerpo, "ojos": ojos, "pupilas": pupilas}


def ojota(nombre, padre=None, posicion=(0, 0, 0), color="#E0C020", rz=0.0):
    r = vacio(nombre, posicion, padre)
    r.rotation_euler.z = rz
    m = mat("ojota_" + color, hx(color), 0.6)
    esfera(nombre + "_suela", 0.07, (0, 0, 0.01), escala=(0.55, 1.4, 0.13), material=m, padre=r)
    toro(nombre + "_tira", 0.035, 0.007, (0, -0.02, 0.02), rot=(0, 0, 0), arco=180, material=mat("tira", hx("#2E7FD0"),
         0.5), padre=r).rotation_euler = (math.radians(90), 0, 0)
    return r


def toalla_piso(nombre, padre=None, posicion=(0, 0, 0)):
    r = vacio(nombre, posicion, padre)
    tm = mat("toalla", hx("#5BC0C8"), rug=1.0, sheen=1.0)
    caja(nombre + "_t", (0.34, 0.2, 0.02), (0, 0, 0.01), tm, r, bisel=0.008, rot=(0, 0, math.radians(20)))
    caja(nombre + "_t2", (0.2, 0.12, 0.02), (0.12, -0.08, 0.025), tm, r, bisel=0.008, rot=(0, 0, math.radians(-30)))
    return r


def gotas(nombre, padre, origen, f0, f1, cada=5, caida=0.6, r=0.02, color="#9FD6E8"):
    """Gotas que caen de un punto (sudor o agua) entre f0 y f1."""
    m = mat("gota_" + color, hx(color), 0.05, coat=1.0, alfa=0.8)
    random.seed(nombre)
    for k, f in enumerate(range(f0, f1, cada)):
        dx, dy = random.uniform(-0.05, 0.05), random.uniform(-0.05, 0.05)
        g = esfera(f"{nombre}{k}", r, Vector(origen) + Vector((dx, dy, 0)), escala=(0.8, 0.8, 1.3), material=m,
                   padre=padre, seg=12, anillos=8)
        esc(g, 0, 0.001)
        esc(g, f, 0.001)
        esc(g, f + 1, 1.0)
        pos(g, f + 1, Vector(origen) + Vector((dx, dy, 0)))
        pos(g, f + 10, Vector(origen) + Vector((dx, dy, -caida)))
        esc(g, f + 10, 1.0)
        esc(g, f + 11, 0.001)


def bandeja_facturas(nombre, padre=None, posicion=(0, 0, 0)):
    import objetos as O
    r = vacio(nombre, posicion, padre)
    caja(nombre + "_carton", (0.3, 0.22, 0.02), (0, 0, 0.01), mat("bandeja_carton", hx("#F4EEDC"), 0.8), r, bisel=0.006)
    k = 0
    for x in (-0.08, 0.0, 0.08):
        for y in (-0.05, 0.05):
            O.factura(f"{nombre}_f{k}", r, (x, y, 0.035), tipo=k % 2)
            k += 1
    return r


# ------------------------------------------------------------------ PARLANTE
def parlantito(nombre, padre=None, posicion=(0, 0, 0)):
    """Parlantito redondo del tamaño de un mate, con luz de batería (material emisivo animable)."""
    r = vacio(nombre, posicion, padre)
    cuerpo = mat("parlantito_" + nombre, hx("#3A6AD0"), 0.45, coat=0.4)
    esfera(nombre + "_cuerpo", 0.07, (0, 0, 0.065), escala=(1, 1, 0.95), material=cuerpo, padre=r)
    rejilla = mat("parlantito_rejilla", hx("#1E1E24"), 0.7)
    esfera(nombre + "_rejilla", 0.052, (0, -0.032, 0.065), escala=(1, 0.5, 1), material=rejilla, padre=r)
    cilindro(nombre + "_base", 0.05, 0.012, (0, 0, 0.006), material=rejilla, padre=r)
    led = mat("led_" + nombre, hx("#30FF60"), 0.3, emis=hx("#30FF60"), fuerza=6.0)
    esfera(nombre + "_led", 0.008, (0.035, -0.052, 0.11), material=led, padre=r, seg=12, anillos=8)
    toro(nombre + "_correa", 0.03, 0.006, (0, 0, 0.14), material=rejilla, padre=r, rot=(math.radians(90), 0, 0),
         arco=200)
    return {"raiz": r, "led": led}


def led_estado(led, frame, color, fuerza):
    b = led.node_tree.nodes["Principled BSDF"]
    b.inputs["Emission Color"].default_value = (*hx(color), 1)
    b.inputs["Base Color"].default_value = (*hx(color), 1)
    b.inputs["Emission Strength"].default_value = fuerza
    for k in ("Emission Color", "Base Color", "Emission Strength"):
        b.inputs[k].keyframe_insert("default_value", frame=frame)
    if led.node_tree.animation_data and led.node_tree.animation_data.action:
        import base
        for fc in base._fcurves(led.node_tree.animation_data.action):
            for kp in fc.keyframe_points:
                kp.interpolation = "CONSTANT"


def bandeja_medialunas(nombre, padre=None, posicion=(0, 0, 0)):
    import objetos as O
    r = vacio(nombre, posicion, padre)
    caja(nombre + "_carton", (0.34, 0.24, 0.02), (0, 0, 0.01), mat("bandeja_carton", hx("#F4EEDC"), 0.8), r, bisel=0.006)
    random.seed(nombre)
    for i in range(8):
        O.medialuna(f"{nombre}_ml{i}", r, (-0.12 + (i % 4) * 0.08, -0.05 + (i // 4) * 0.1, 0.03), 0.8,
                    random.uniform(0, 6))
    return r


def hoja_cae(nombre, padre, desde, f0, f1):
    """Una hojita que cae balanceándose (el silencio incómodo)."""
    h = esfera(nombre, 0.05, desde, escala=(0.6, 1, 0.06), material=mat("hoja_seca", hx("#C89A3A"), 0.7), padre=padre,
               seg=16, anillos=8)
    d = Vector(desde)
    for k, f in enumerate(range(f0, f1 + 1, 6)):
        u = (f - f0) / max(1, f1 - f0)
        pos(h, f, d + Vector((0.18 * math.sin(k * 1.6), 0.0, -u * (d.z - 0.02))))
        rot(h, f, (25 * math.sin(k * 1.6), 0, k * 25))
    return h
