"""Texturas dibujadas por código (sin marcas reales) para las escenas de Blender.

python herramientas/texturas.py   → build/tex/*.png
"""
import math
import os
import random

from PIL import Image, ImageDraw, ImageFilter, ImageFont

RAIZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
OUT = os.path.join(RAIZ, "build", "tex")
os.makedirs(OUT, exist_ok=True)
LOGO = os.path.join(RAIZ, "referencias", "logo-milenium.png")
F_BOLD = "C:/Windows/Fonts/arialbd.ttf"
F_REG = "C:/Windows/Fonts/arial.ttf"
F_SLAB = "C:/Windows/Fonts/rockb.ttf" if os.path.exists("C:/Windows/Fonts/rockb.ttf") else F_BOLD


def fuente(ruta, tam):
    return ImageFont.truetype(ruta, tam)


def logo_recortado():
    """Logo sin el margen transparente (el PNG tiene mucho aire alrededor)."""
    im = Image.open(LOGO).convert("RGBA")
    return im.crop(im.getbbox())


def partido():
    W, H = 1920, 1080
    im = Image.new("RGB", (W, H), (40, 120, 50))
    d = ImageDraw.Draw(im)
    # tribuna borrosa arriba
    for y in range(0, 300):
        k = y / 300
        d.line([(0, y), (W, y)], fill=(int(30 + 20 * k), int(30 + 25 * k), int(45 + 10 * k)))
    random.seed(3)
    for _ in range(2500):
        x, y = random.randint(0, W), random.randint(20, 290)
        c = random.choice([(200, 60, 60), (120, 190, 230), (230, 230, 230), (90, 90, 110), (240, 200, 80)])
        d.ellipse([x, y, x + 9, y + 11], fill=c)
    # césped a franjas en perspectiva
    for i in range(14):
        y0 = 300 + i * 60
        d.rectangle([0, y0, W, y0 + 60], fill=(46, 140, 58) if i % 2 else (56, 156, 66))
    d.line([(0, 560), (W, 520)], fill=(235, 235, 235), width=6)  # línea del área chica
    d.line([(300, 1080), (520, 560)], fill=(235, 235, 235), width=6)
    d.line([(1620, 1080), (1400, 540)], fill=(235, 235, 235), width=6)
    # arco con red
    gx0, gx1, gy0, gy1 = 560, 1360, 300, 560
    for x in range(gx0, gx1, 22):
        d.line([(x, gy0), (x + 10, gy1)], fill=(220, 220, 225), width=2)
    for y in range(gy0, gy1, 22):
        d.line([(gx0, y), (gx1, y)], fill=(220, 220, 225), width=2)
    d.rectangle([gx0 - 14, gy0 - 14, gx1 + 14, gy0 + 4], fill=(250, 250, 250))
    d.rectangle([gx0 - 14, gy0 - 14, gx0 + 4, gy1 + 8], fill=(250, 250, 250))
    d.rectangle([gx1 - 4, gy0 - 14, gx1 + 14, gy1 + 8], fill=(250, 250, 250))
    # arquero (camiseta roja lisa, sin escudo), brazos abiertos
    cx, cy = 960, 470
    d.ellipse([cx - 40, cy - 150, cx + 40, cy - 70], fill=(240, 190, 150))
    d.rounded_rectangle([cx - 60, cy - 78, cx + 60, cy + 40], 25, fill=(205, 40, 40))
    d.line([(cx - 55, cy - 60), (cx - 170, cy - 120)], fill=(205, 40, 40), width=34)
    d.line([(cx + 55, cy - 60), (cx + 170, cy - 120)], fill=(205, 40, 40), width=34)
    d.ellipse([cx - 200, cy - 150, cx - 150, cy - 100], fill=(240, 240, 120))
    d.ellipse([cx + 150, cy - 150, cx + 200, cy - 100], fill=(240, 240, 120))
    d.rectangle([cx - 55, cy + 40, cx + 55, cy + 90], fill=(30, 30, 30))
    d.line([(cx - 30, cy + 90), (cx - 60, cy + 170)], fill=(205, 40, 40), width=30)
    d.line([(cx + 30, cy + 90), (cx + 60, cy + 170)], fill=(205, 40, 40), width=30)
    d.ellipse([cx - 25, cy - 125, cx - 10, cy - 110], fill=(30, 30, 30))
    d.ellipse([cx + 10, cy - 125, cx + 25, cy - 110], fill=(30, 30, 30))
    # pateador de espaldas (camiseta celeste lisa con un 9) y pelota
    kx, ky = 640, 900
    d.ellipse([kx - 55, ky - 260, kx + 55, ky - 150], fill=(60, 40, 30))
    d.rounded_rectangle([kx - 85, ky - 160, kx + 85, ky + 20], 30, fill=(120, 190, 235))
    d.text((kx, ky - 70), "9", font=fuente(F_BOLD, 110), fill=(255, 255, 255), anchor="mm")
    d.rectangle([kx - 80, ky + 20, kx + 80, ky + 80], fill=(250, 250, 250))
    d.ellipse([900, 820, 1010, 930], fill=(250, 250, 250))
    for a in range(5):
        ang = a * 72
        x = 955 + 30 * math.cos(math.radians(ang))
        y = 875 + 30 * math.sin(math.radians(ang))
        d.ellipse([x - 13, y - 13, x + 13, y + 13], fill=(40, 40, 40))
    # marcador genérico
    d.rounded_rectangle([60, 50, 700, 150], 16, fill=(20, 22, 30))
    d.rectangle([60, 50, 90, 150], fill=(205, 40, 40))
    d.rectangle([670, 50, 700, 150], fill=(120, 190, 235))
    d.text((380, 100), "LOC 0 - 0 VIS · 90'", font=fuente(F_BOLD, 56), fill=(255, 255, 255), anchor="mm")
    im = im.filter(ImageFilter.GaussianBlur(1.2))
    im.save(os.path.join(OUT, "partido.png"))


def cuadro():
    """Cuadro genérico de la pared: paisaje de campo al atardecer."""
    W, H = 800, 600
    im = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(im)
    for y in range(H):
        k = y / H
        d.line([(0, y), (W, y)], fill=(int(250 - 40 * k), int(180 - 60 * k), int(110 - 20 * k)))
    d.ellipse([500, 160, 640, 300], fill=(255, 230, 150))
    d.polygon([(0, 380), (250, 300), (500, 360), (800, 290), (800, 600), (0, 600)], fill=(110, 140, 70))
    d.polygon([(0, 460), (400, 400), (800, 450), (800, 600), (0, 600)], fill=(80, 115, 55))
    d.rectangle([120, 330, 135, 420], fill=(70, 45, 30))
    d.ellipse([75, 250, 180, 350], fill=(60, 100, 45))
    im.filter(ImageFilter.GaussianBlur(2)).save(os.path.join(OUT, "cuadro.png"))


def cupon():
    W, H = 1000, 620
    im = Image.new("RGBA", (W, H), (251, 245, 230, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W - 1, H - 1], outline=(90, 50, 22), width=10)
    d.rectangle([0, 0, W, 140], fill=(42, 20, 8))
    lg = logo_recortado().resize((120, 120))
    im.alpha_composite(lg, (20, 10))
    d.text((170, 48), "MILENIUM", font=fuente(F_SLAB, 56), fill=(251, 245, 230), anchor="lm")
    d.text((172, 108), "CUPÓN · SORTEO DE FIN DE AÑO", font=fuente(F_BOLD, 30), fill=(242, 162, 41), anchor="lm")
    for i, campo in enumerate(["Nombre", "DNI", "Teléfono"]):
        y = 220 + i * 120
        d.text((50, y), campo, font=fuente(F_BOLD, 40), fill=(90, 50, 22), anchor="lm")
        d.line([(260, y + 22), (W - 60, y + 22)], fill=(90, 50, 22), width=4)
    d.text((W // 2, H - 50), "Sábado 26 · 18:30 · Presencial con DNI", font=fuente(F_BOLD, 34), fill=(90, 50, 22),
           anchor="mm")
    im.save(os.path.join(OUT, "cupon.png"))
    # versión completada (garabatos de birome)
    d = ImageDraw.Draw(im)
    random.seed(9)
    for i in range(3):
        y = 225 + i * 120
        x = 280
        pts = []
        largo = [520, 380, 430][i]
        while x < 280 + largo:
            pts.append((x, y + random.randint(-14, 12)))
            x += random.randint(10, 22)
        d.line(pts, fill=(30, 50, 140), width=6, joint="curve")
    im.save(os.path.join(OUT, "cupon-lleno.png"))


def bolsa():
    """Etiqueta de la bolsa de papel: logo sobre papel madera."""
    W, H = 600, 700
    im = Image.new("RGBA", (W, H), (196, 150, 100, 255))
    random.seed(4)
    d = ImageDraw.Draw(im)
    for _ in range(4000):
        x, y = random.randint(0, W), random.randint(0, H)
        c = random.randint(-14, 14)
        d.point((x, y), fill=(196 + c, 150 + c, 100 + c, 255))
    lg = logo_recortado().resize((380, 380))
    im.alpha_composite(lg, (110, 170))
    im.save(os.path.join(OUT, "bolsa.png"))


def urna():
    W, H = 600, 300
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, W - 1, H - 1], 30, fill=(42, 20, 8, 255))
    lg = logo_recortado().resize((240, 240))
    im.alpha_composite(lg, (20, 30))
    d.text((420, 120), "SORTEO", font=fuente(F_SLAB, 58), fill=(242, 162, 41), anchor="mm")
    d.text((420, 190), "FIN DE AÑO", font=fuente(F_BOLD, 40), fill=(251, 245, 230), anchor="mm")
    im.save(os.path.join(OUT, "urna.png"))


def pantalla_celu():
    """Pantalla de celular genérica encendida (fondo cálido). La notificación la pone Remotion."""
    W, H = 600, 1200
    im = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(im)
    for y in range(H):
        k = y / H
        d.line([(0, y), (W, y)], fill=(int(60 + 120 * k), int(40 + 60 * k), int(90 - 30 * k)))
    d.text((W // 2, 200), "21:48", font=fuente(F_BOLD, 130), fill=(255, 255, 255), anchor="mm")
    d.rounded_rectangle([40, 420, W - 40, 600], 36, fill=(250, 246, 238))
    lg = logo_recortado().resize((120, 120))
    im.paste(lg, (60, 450), lg)
    d.text((200, 480), "MEGA SORTEO", font=fuente(F_BOLD, 44), fill=(42, 20, 8), anchor="lm")
    d.text((200, 540), "EN MILENIUM", font=fuente(F_BOLD, 44), fill=(42, 20, 8), anchor="lm")
    im.save(os.path.join(OUT, "celu.png"))


def pantalla_tv_premio():
    """Imagen genérica de una tele nueva encendida: atardecer de colores, sin marcas."""
    W, H = 1920, 1080
    im = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(im)
    for y in range(H):
        k = y / H
        d.line([(0, y), (W, y)], fill=(int(255 - 60 * k), int(150 - 70 * k), int(80 + 90 * k)))
    d.ellipse([1180, 260, 1520, 600], fill=(255, 225, 140))
    d.polygon([(0, 700), (500, 520), (900, 650), (1400, 480), (1920, 640), (1920, 1080), (0, 1080)], fill=(90, 50, 110))
    d.polygon([(0, 860), (700, 720), (1300, 820), (1920, 740), (1920, 1080), (0, 1080)], fill=(50, 30, 70))
    im.filter(ImageFilter.GaussianBlur(1.5)).save(os.path.join(OUT, "tv-premio.png"))


def vidriera():
    """Cartel del frente del local: logo grande sobre marrón."""
    W, H = 1600, 400
    im = Image.new("RGBA", (W, H), (42, 20, 8, 255))
    d = ImageDraw.Draw(im)
    lg = logo_recortado().resize((340, 340))
    im.alpha_composite(lg, (30, 30))
    d.text((420, 150), "MILENIUM", font=fuente(F_SLAB, 150), fill=(251, 245, 230), anchor="lm")
    d.text((428, 290), "PANADERÍA & CONFITERÍA", font=fuente(F_BOLD, 62), fill=(242, 162, 41), anchor="lm")
    im.save(os.path.join(OUT, "cartel.png"))


def logo_disco():
    lg = logo_recortado()
    lado = max(lg.size)
    im = Image.new("RGBA", (lado, lado), (0, 0, 0, 0))
    im.alpha_composite(lg, ((lado - lg.size[0]) // 2, (lado - lg.size[1]) // 2))
    im.resize((1024, 1024), Image.LANCZOS).save(os.path.join(OUT, "logo.png"))


if __name__ == "__main__":
    for f in (partido, cuadro, cupon, bolsa, urna, pantalla_celu, pantalla_tv_premio, vidriera, logo_disco):
        f()
    print("texturas listas en", OUT)
