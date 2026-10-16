#!/usr/bin/env python3
"""Huellas en la nieve (las del kit Essentials-BW, footset de Klein Footprints): engordadas un pixel de arte a lo ancho y hundidas, con la
luz de arriba (como B/N): el fondo de la huella en gris azulado de nieve en sombra, su borde de arriba mas oscuro (la pared que no da la
luz) y el de abajo, claro (la que si). 4 fotogramas de 32x32 (abajo, arriba, derecha, izquierda), como el footset.
Salida: work/capturas/huellas.png y, con --install, Graphics/Pictures/footprints.png.
Uso: python3 tools/huellas.py [--install]"""
import sys
import numpy as np
from PIL import Image
SRC = "referencias/essentials_bw/repo/Graphics/Pictures/footset.png"
a = np.asarray(Image.open(SRC).convert("RGBA"))[..., 3] > 0                  # (a pixeles de arte de 2x2)
m = a[::2, ::2]
fat = m.copy()
for i in range(4):                                                             # engordar a lo ancho (en las verticales) o a lo alto
    fr = m[:, i * 16:(i + 1) * 16]
    g = fr | (np.roll(fr, 1, 1) if i < 2 else np.roll(fr, 1, 0))
    fat[:, i * 16:(i + 1) * 16] = g
CORE, TOP, LIP = (124, 140, 168, 150), (88, 104, 134, 190), (236, 242, 250, 170)
out = np.zeros(fat.shape + (4,), np.uint8)
out[fat] = CORE
top = fat & ~np.roll(fat, 1, 0); out[top] = TOP                                # (el borde de arriba, en sombra)
lip = np.roll(fat, 1, 0) & ~fat; out[lip] = LIP                                # (el labio de abajo, con luz)
img = Image.fromarray(out).resize((128, 32), Image.NEAREST)
if "--install" in sys.argv: img.save("game/Graphics/Pictures/footprints.png")
# vista: sobre la nieve del helipuerto
bg = Image.open("work/blocks/heli_preview.png").convert("RGBA").crop((36 * 32, 10 * 32, 44 * 32, 16 * 32))
def frame(d): i = {2: 0, 8: 1, 6: 2, 4: 3}[d]; return img.crop((i * 32, 0, i * 32 + 32, 32))
im = bg.copy()
for k, (x, y, d) in enumerate([(3, 0, 2), (3, 1, 2), (4, 1, 6), (5, 1, 6), (6, 1, 6), (7, 1, 6)]):
    f = frame(d).copy(); al = np.asarray(f)[..., 3].astype(float) * (0.4 + 0.6 * k / 6); f.putalpha(Image.fromarray(al.astype(np.uint8)))
    im.alpha_composite(f, (x * 32, y * 32))
o = Image.new("RGBA", (bg.width * 2 + 10, bg.height)); o.paste(bg, (0, 0)); o.paste(im, (bg.width + 10, 0))
o.resize((o.width * 2, o.height * 2), Image.NEAREST).save("work/capturas/huellas.png")
print("huellas listas")
