"""Hoja de contacto: python herramientas/hoja.py <carpeta_o_lista_de_png> <salida.jpg> [columnas] [ancho_celda]"""
import glob
import os
import sys

from PIL import Image, ImageDraw, ImageFont

entrada, salida = sys.argv[1], sys.argv[2]
cols = int(sys.argv[3]) if len(sys.argv) > 3 else 7
ancho = int(sys.argv[4]) if len(sys.argv) > 4 else 270
archivos = sorted(glob.glob(os.path.join(entrada, "*.png"))) if os.path.isdir(entrada) else entrada.split(",")
ims = [Image.open(a).convert("RGB") for a in archivos]
alto = int(ancho * ims[0].height / ims[0].width)
filas = (len(ims) + cols - 1) // cols
hoja = Image.new("RGB", (cols * ancho, filas * (alto + 26)), (30, 30, 30))
d = ImageDraw.Draw(hoja)
f = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 18)
for i, (a, im) in enumerate(zip(archivos, ims)):
    x, y = (i % cols) * ancho, (i // cols) * (alto + 26)
    hoja.paste(im.resize((ancho, alto), Image.LANCZOS), (x, y + 26))
    d.text((x + 6, y + 3), os.path.basename(a), font=f, fill=(255, 220, 120))
hoja.save(salida, quality=90)
print(salida)
