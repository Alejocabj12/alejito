"""Base para las escenas de Blender (EEVEE + GPU) del sorteo de Milenium.

Todo se arma por código: escena, materiales, luces, cámaras y animación con curvas suaves.
Se corre en segundo plano con:
  blender -b --factory-startup -P blender/<video>.py -- --salida build/<video>/fondo [--tomas S1,S2] [--fotos 10,40]
"""
import argparse
import math
import os
import sys

import bmesh
import bpy
from mathutils import Euler, Vector

FPS = 30
ANCHO, ALTO = 1080, 1920
RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
LOGO = os.path.join(RAIZ, "referencias", "logo-milenium.png")


# ---------------------------------------------------------------- argumentos y escena
def argumentos():
    p = argparse.ArgumentParser()
    p.add_argument("--salida", required=True)
    p.add_argument("--tomas", default=None, help="solo estas tomas, ej. S1,S3")
    p.add_argument("--fotos", default=None, help="solo estos fotogramas globales, ej. 10,40")
    p.add_argument("--muestras", type=int, default=24)
    p.add_argument("--escala", type=int, default=100)
    p.add_argument("--blend", default=None)
    p.add_argument("--sin-blur", action="store_true")
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    return p.parse_args(argv)


def escena_base(muestras=24, escala=100, blur=True):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.engine = "BLENDER_EEVEE"
    s.render.resolution_x, s.render.resolution_y = ANCHO, ALTO
    s.render.resolution_percentage = escala
    s.render.fps = FPS
    s.eevee.taa_render_samples = muestras
    s.eevee.use_raytracing = True
    s.eevee.ray_tracing_options.resolution_scale = "2"
    s.eevee.use_shadows = True
    s.eevee.shadow_ray_count = 2
    s.eevee.use_fast_gi = True
    s.render.use_motion_blur = blur
    s.render.motion_blur_shutter = 0.5
    try:
        s.eevee.motion_blur_steps = 2
    except AttributeError:
        pass
    s.view_settings.view_transform = "AgX"
    s.view_settings.look = "AgX - Punchy"
    s.render.image_settings.file_format = "PNG"
    s.render.image_settings.color_mode = "RGB"
    s.render.image_settings.color_depth = "8"
    s.render.image_settings.compression = 15
    s.render.film_transparent = False
    mundo = bpy.data.worlds.new("Mundo")
    s.world = mundo
    mundo.use_nodes = True
    mundo.node_tree.nodes["Background"].inputs["Color"].default_value = (0.05, 0.04, 0.05, 1)
    mundo.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.4
    return s


def color_mundo(rgb, fuerza=0.5):
    bg = bpy.context.scene.world.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value = (*rgb, 1)
    bg.inputs["Strength"].default_value = fuerza


def bloom(umbral=1.0, fuerza=0.35, tamano=0.55):
    s = bpy.context.scene
    g = bpy.data.node_groups.new("Compositor", "CompositorNodeTree")
    s.compositing_node_group = g
    g.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    capa = g.nodes.new("CompositorNodeRLayers")
    glare = g.nodes.new("CompositorNodeGlare")
    glare.inputs["Type"].default_value = "Bloom"
    glare.inputs["Quality"].default_value = "High"
    glare.inputs["Threshold"].default_value = umbral
    glare.inputs["Strength"].default_value = fuerza
    glare.inputs["Size"].default_value = tamano
    out = g.nodes.new("NodeGroupOutput")
    g.links.new(capa.outputs["Image"], glare.inputs["Image"])
    g.links.new(glare.outputs["Image"], out.inputs[0])


# ---------------------------------------------------------------- colores y materiales
def hx(h):
    """'#F2A229' → color lineal."""
    h = h.lstrip("#")
    srgb = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in srgb)


MARRON, MARRON_MEDIO = hx("#2A1408"), hx("#5A3216")
DORADO, NARANJA, CREMA = hx("#F2A229"), hx("#F7A25A"), hx("#FBF5E6")
_cache = {}


def mat(nombre, color, rug=0.5, metal=0.0, sss=0.0, emis=None, fuerza=0.0, alfa=1.0, sheen=0.0, coat=0.0,
        transmision=0.0):
    clave = (nombre, color, rug, metal, sss, emis, fuerza, alfa, sheen, coat, transmision)
    if clave in _cache:
        return _cache[clave]
    m = bpy.data.materials.new(nombre)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Roughness"].default_value = rug
    b.inputs["Metallic"].default_value = metal
    if sss:
        b.inputs["Subsurface Weight"].default_value = sss
        b.inputs["Subsurface Radius"].default_value = (1.0, 0.35, 0.2)
        b.inputs["Subsurface Scale"].default_value = 0.03
    if emis:
        b.inputs["Emission Color"].default_value = (*emis, 1)
        b.inputs["Emission Strength"].default_value = fuerza
    if sheen:
        b.inputs["Sheen Weight"].default_value = sheen
    if coat:
        b.inputs["Coat Weight"].default_value = coat
    if transmision:
        b.inputs["Transmission Weight"].default_value = transmision
    if alfa < 1:
        b.inputs["Alpha"].default_value = alfa
        m.surface_render_method = "BLENDED"
    _cache[clave] = m
    return m


def mat_emision(nombre, color, fuerza=3.0):
    m = bpy.data.materials.new(nombre)
    m.use_nodes = True
    n = m.node_tree.nodes
    n.clear()
    e = n.new("ShaderNodeEmission")
    e.inputs["Color"].default_value = (*color, 1)
    e.inputs["Strength"].default_value = fuerza
    o = n.new("ShaderNodeOutputMaterial")
    m.node_tree.links.new(e.outputs[0], o.inputs["Surface"])
    return m


def mat_imagen(nombre, ruta, emision=0.0, rug=0.5, alfa=True, extension="CLIP"):
    """Material con una imagen (con transparencia si la tiene). emision > 0 = pantalla que brilla."""
    m = bpy.data.materials.new(nombre)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(ruta, check_existing=True)
    tex.extension = extension
    tex.interpolation = "Cubic"
    nt.links.new(tex.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = rug
    if alfa:
        nt.links.new(tex.outputs["Alpha"], b.inputs["Alpha"])
        m.surface_render_method = "DITHERED"
    if emision:
        nt.links.new(tex.outputs["Color"], b.inputs["Emission Color"])
        b.inputs["Emission Strength"].default_value = emision
    return m, tex


# ---------------------------------------------------------------- mallas
def _obj(nombre, malla, padre=None, material=None, liso=True):
    o = bpy.data.objects.new(nombre, malla)
    bpy.context.scene.collection.objects.link(o)
    if material:
        o.data.materials.append(material)
    if liso:
        for p in o.data.polygons:
            p.use_smooth = True
    if padre:
        o.parent = padre
    return o


def vacio(nombre, pos=(0, 0, 0), padre=None, rot=(0, 0, 0)):
    o = bpy.data.objects.new(nombre, None)
    bpy.context.scene.collection.objects.link(o)
    o.empty_display_size = 0.1
    o.parent = padre
    o.location = pos
    o.rotation_euler = rot
    return o


def esfera(nombre, r=1.0, pos=(0, 0, 0), escala=(1, 1, 1), material=None, padre=None, seg=48, anillos=24, rot=(0, 0, 0)):
    me = bpy.data.meshes.new(nombre)
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=anillos, radius=r)
    bm.to_mesh(me)
    bm.free()
    o = _obj(nombre, me, padre, material)
    o.location, o.scale, o.rotation_euler = pos, escala, rot
    return o


def capsula(nombre, r, largo, material=None, padre=None, pos=(0, 0, 0), rot=(0, 0, 0), abajo=True, seg=32, r2=None):
    """Cápsula a lo largo de -Z (cuelga desde el origen) o +Z (abajo=False). r2 = radio del otro extremo."""
    me = bpy.data.meshes.new(nombre)
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=16, radius=r)
    r2 = r if r2 is None else r2
    for v in bm.verts:
        if v.co.z < 0:  # mitad de abajo → se estira y cambia de radio
            k = r2 / r
            v.co.x *= k
            v.co.y *= k
            v.co.z = v.co.z * k - largo
    for v in bm.verts:
        v.co.z += 0  # el origen queda en el centro de la esfera de arriba
        if not abajo:
            v.co.z = -v.co.z
    if not abajo:
        bmesh.ops.reverse_faces(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    o = _obj(nombre, me, padre, material)
    o.location, o.rotation_euler = pos, rot
    return o


def caja(nombre, tam=(1, 1, 1), pos=(0, 0, 0), material=None, padre=None, bisel=0.0, rot=(0, 0, 0), seg_bisel=3):
    me = bpy.data.meshes.new(nombre)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co.x *= tam[0]
        v.co.y *= tam[1]
        v.co.z *= tam[2]
    bm.to_mesh(me)
    bm.free()
    o = _obj(nombre, me, padre, material, liso=False)
    o.location, o.rotation_euler = pos, rot
    if bisel:
        m = o.modifiers.new("Bisel", "BEVEL")
        m.width = bisel
        m.segments = seg_bisel
        m.limit_method = "NONE"
        m.harden_normals = False
        for p in o.data.polygons:
            p.use_smooth = True
        o.modifiers.new("Normales", "WEIGHTED_NORMAL")
    return o


def cilindro(nombre, r, alto, pos=(0, 0, 0), material=None, padre=None, rot=(0, 0, 0), seg=40, r2=None, tapa=True,
             bisel=0.0):
    me = bpy.data.meshes.new(nombre)
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=tapa, segments=seg, radius1=r, radius2=r if r2 is None else r2, depth=alto)
    bm.to_mesh(me)
    bm.free()
    o = _obj(nombre, me, padre, material)
    o.location, o.rotation_euler = pos, rot
    if bisel:
        m = o.modifiers.new("Bisel", "BEVEL")
        m.width = bisel
        m.segments = 3
        m.limit_method = "ANGLE"
        o.modifiers.new("Normales", "WEIGHTED_NORMAL")
    return o


def toro(nombre, R, r, pos=(0, 0, 0), material=None, padre=None, rot=(0, 0, 0), arco=360, seg=48, seg2=16):
    """Toro (o un arco de toro si arco < 360) en el plano XY."""
    me = bpy.data.meshes.new(nombre)
    verts, caras = [], []
    cerrado = arco >= 360
    n = seg if cerrado else seg + 1
    for i in range(n):
        a = math.radians(arco) * i / seg - (0 if cerrado else math.radians(arco) / 2)
        c = Vector((math.cos(a), math.sin(a), 0))
        for j in range(seg2):
            b = 2 * math.pi * j / seg2
            p = c * (R + r * math.cos(b)) + Vector((0, 0, r * math.sin(b)))
            verts.append(p)
    for i in range(seg if cerrado else seg):
        i2 = (i + 1) % n
        for j in range(seg2):
            j2 = (j + 1) % seg2
            caras.append((i * seg2 + j, i2 * seg2 + j, i2 * seg2 + j2, i * seg2 + j2))
    me.from_pydata(verts, [], caras)
    o = _obj(nombre, me, padre, material)
    o.location, o.rotation_euler = pos, rot
    return o


def plano(nombre, ancho, alto, pos=(0, 0, 0), material=None, padre=None, rot=(0, 0, 0)):
    me = bpy.data.meshes.new(nombre)
    w, h = ancho / 2, alto / 2
    me.from_pydata([(-w, -h, 0), (w, -h, 0), (w, h, 0), (-w, h, 0)], [], [(0, 1, 2, 3)])
    me.uv_layers.new(name="UV")
    uv = me.uv_layers[0].data
    for i, c in enumerate([(0, 0), (1, 0), (1, 1), (0, 1)]):
        uv[i].uv = c
    o = _obj(nombre, me, padre, material, liso=False)
    o.location, o.rotation_euler = pos, rot
    return o


def texto(nombre, contenido, tam=0.2, pos=(0, 0, 0), material=None, padre=None, rot=(0, 0, 0), extrusion=0.01,
          fuente=None, alinear="CENTER"):
    cu = bpy.data.curves.new(nombre, "FONT")
    cu.body = contenido
    cu.size = tam
    cu.extrude = extrusion
    cu.align_x = alinear
    cu.align_y = "CENTER"
    if fuente:
        cu.font = bpy.data.fonts.load(fuente, check_existing=True)
    o = bpy.data.objects.new(nombre, cu)
    bpy.context.scene.collection.objects.link(o)
    if material:
        o.data.materials.append(material)
    o.parent = padre
    o.location, o.rotation_euler = pos, rot
    return o


FUENTE_GRUESA = "C:/Windows/Fonts/arialbd.ttf"


def unir(objetos, nombre):
    """Une varias mallas en una (menos objetos = escena más liviana)."""
    bpy.ops.object.select_all(action="DESELECT")
    for o in objetos:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objetos[0]
    bpy.ops.object.join()
    objetos[0].name = nombre
    return objetos[0]


# ---------------------------------------------------------------- luces y cámara
def luz_area(nombre, pos, mira_a, color=(1, 0.85, 0.7), energia=200, tam=2.0, tam_y=None, sombra=True):
    l = bpy.data.lights.new(nombre, "AREA")
    l.energy = energia
    l.color = color
    l.shape = "RECTANGLE" if tam_y else "SQUARE"
    l.size = tam
    if tam_y:
        l.size_y = tam_y
    l.use_shadow = sombra
    o = bpy.data.objects.new(nombre, l)
    bpy.context.scene.collection.objects.link(o)
    o.location = pos
    mirar(o, mira_a)
    return o


def luz_punto(nombre, pos, color=(1, 0.8, 0.6), energia=100, radio=0.1, sombra=True):
    l = bpy.data.lights.new(nombre, "POINT")
    l.energy, l.color, l.shadow_soft_size, l.use_shadow = energia, color, radio, sombra
    o = bpy.data.objects.new(nombre, l)
    bpy.context.scene.collection.objects.link(o)
    o.location = pos
    return o


def luz_sol(nombre, rot, color=(1, 0.9, 0.8), energia=3.0, angulo=3.0):
    l = bpy.data.lights.new(nombre, "SUN")
    l.energy, l.color, l.angle = energia, color, math.radians(angulo)
    o = bpy.data.objects.new(nombre, l)
    bpy.context.scene.collection.objects.link(o)
    o.rotation_euler = [math.radians(a) for a in rot]
    return o


def mirar(o, objetivo):
    d = Vector(objetivo) - Vector(o.location)
    o.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()


def camara(nombre, lente=35, dof=None, apertura=2.8):
    c = bpy.data.cameras.new(nombre)
    c.lens = lente
    c.sensor_width = 36
    c.clip_start = 0.02
    c.clip_end = 3000
    o = bpy.data.objects.new(nombre, c)
    bpy.context.scene.collection.objects.link(o)
    if dof is not None:
        c.dof.use_dof = True
        c.dof.focus_object = dof if not isinstance(dof, (int, float)) else None
        if isinstance(dof, (int, float)):
            c.dof.focus_distance = dof
        c.dof.aperture_fstop = apertura
    return o


def recorrido_camara(cam, claves, objetivo=None):
    """claves: [(frame, pos, mira_a)], con curvas suaves. La rotación sale de mirar al punto."""
    previa = None
    for f, pos, mira in claves:
        cam.location = pos
        d = Vector(mira) - Vector(pos)
        q = d.to_track_quat("-Z", "Y")
        cam.rotation_euler = q.to_euler("XYZ", previa) if previa is not None else q.to_euler()
        previa = cam.rotation_euler.copy()
        cam.keyframe_insert("location", frame=f)
        cam.keyframe_insert("rotation_euler", frame=f)
    suavizar(cam)


# ---------------------------------------------------------------- animación
def suavizar(o, tipo="AUTO_CLAMPED"):
    ad = o.animation_data
    if not ad or not ad.action:
        return
    for fc in _fcurves(ad.action):
        for k in fc.keyframe_points:
            k.interpolation = "BEZIER"
            k.handle_left_type = tipo
            k.handle_right_type = tipo


def _fcurves(action):
    """F-curves de una acción (Blender 5 usa capas y ranuras)."""
    try:
        return list(action.fcurves)
    except AttributeError:
        out = []
        for capa in action.layers:
            for tira in capa.strips:
                for bolsa in tira.channelbags:
                    out.extend(bolsa.fcurves)
        return out


def clave(o, ruta, frame, valor, interp="BEZIER", indice=-1):
    """Pone un valor y lo fija como clave. valor puede ser escalar o tupla."""
    obj = o
    atributo = ruta
    if "." in ruta:
        partes = ruta.split(".")
        for p in partes[:-1]:
            obj = getattr(obj, p)
        atributo = partes[-1]
    if indice >= 0:
        v = list(getattr(obj, atributo))
        v[indice] = valor
        setattr(obj, atributo, v)
    else:
        setattr(obj, atributo, valor)
    obj.keyframe_insert(atributo, frame=frame, index=indice)
    dueño = o if hasattr(o, "animation_data") else None
    if dueño and dueño.animation_data and dueño.animation_data.action:
        for fc in _fcurves(dueño.animation_data.action):
            for k in fc.keyframe_points:
                if abs(k.co.x - frame) < 1e-3:
                    k.interpolation = interp
                    if interp == "BEZIER":
                        k.handle_left_type = k.handle_right_type = "AUTO_CLAMPED"


def rot(o, frame, grados, interp="BEZIER"):
    clave(o, "rotation_euler", frame, Euler([math.radians(g) for g in grados]), interp)


def pos(o, frame, p, interp="BEZIER"):
    clave(o, "location", frame, Vector(p), interp)


def esc(o, frame, s, interp="BEZIER"):
    if isinstance(s, (int, float)):
        s = (s, s, s)
    clave(o, "scale", frame, Vector(s), interp)


def visible(o, frame_desde, frame_hasta=None):
    """Oculta el objeto (y sus hijos) fuera del rango de frames."""
    for x in [o] + list(o.children_recursive):
        for prop in ("hide_render", "hide_viewport"):
            setattr(x, prop, True)
            x.keyframe_insert(prop, frame=0)
            setattr(x, prop, False)
            x.keyframe_insert(prop, frame=frame_desde)
            if frame_hasta is not None:
                setattr(x, prop, True)
                x.keyframe_insert(prop, frame=frame_hasta)
        if x.animation_data and x.animation_data.action:
            for fc in _fcurves(x.animation_data.action):
                if fc.data_path.startswith("hide"):
                    for k in fc.keyframe_points:
                        k.interpolation = "CONSTANT"


def ciclo(o):
    """Repite la animación del objeto para siempre (modificador Cycles en cada curva)."""
    for fc in _fcurves(o.animation_data.action):
        fc.modifiers.new("CYCLES")


def lineal(o):
    for fc in _fcurves(o.animation_data.action):
        for k in fc.keyframe_points:
            k.interpolation = "LINEAR"


def ruido(o, ruta, indice, fuerza, escala=4.0, fase=0.0):
    """Agrega ruido a una curva ya animada (temblor, titileo)."""
    for fc in _fcurves(o.animation_data.action):
        if fc.data_path == ruta and fc.array_index == indice:
            m = fc.modifiers.new("NOISE")
            m.strength = fuerza
            m.scale = escala
            m.phase = fase
            return m


def s2f(seg):
    """Segundos del audio final → frame (las tomas arrancan en el frame 1)."""
    return int(round(seg * FPS)) + 1


# ---------------------------------------------------------------- render por tomas
OBTURADOR = {}  # nombre de toma → obturador del motion blur (si no está, 0.5)


def renderizar(tomas, args):
    """tomas: lista de (nombre, frame_ini, frame_fin, camara). Todas a la misma carpeta con frame global."""
    s = bpy.context.scene
    os.makedirs(args.salida, exist_ok=True)
    if args.blend:
        bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(args.blend))
    elegidas = set(args.tomas.split(",")) if args.tomas else None
    fotos = [int(x) for x in args.fotos.split(",")] if args.fotos else None
    s.render.use_file_extension = True
    s.render.use_overwrite = False  # si se corta, al relanzar sigue desde donde quedó
    for nombre, f0, f1, cam in tomas:
        if elegidas and nombre not in elegidas:
            continue
        s.camera = cam
        s.render.motion_blur_shutter = OBTURADOR.get(nombre, 0.5)
        if fotos is not None:
            for f in fotos:
                if f0 <= f <= f1:
                    s.frame_set(f)
                    s.render.filepath = os.path.join(os.path.abspath(args.salida), f"{f:04d}")
                    bpy.ops.render.render(write_still=True)
            continue
        s.frame_start, s.frame_end = f0, f1
        s.render.filepath = os.path.join(os.path.abspath(args.salida), "")
        print(f"TOMA {nombre}: {f0}-{f1}", flush=True)
        bpy.ops.render.render(animation=True)
    try:
        import gpu
        print("GPU:", gpu.platform.renderer_get(), gpu.platform.backend_type_get())
    except Exception as e:  # noqa: BLE001
        print("GPU: sin info", e)
