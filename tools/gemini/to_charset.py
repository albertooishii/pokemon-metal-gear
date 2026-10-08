#!/usr/bin/env python3
"""Convierte una hoja generada (4x4 vinetas, fondo magenta) en un charset del juego: cada vineta se reduce a
32x32 pixeles de arte (color mayoritario de cada bloque), se ajusta a una paleta, el magenta pasa a transparente
y su sombra (magenta oscuro) a sombra semitransparente; luego x2. Uso: to_charset.py hoja.png salida.png paleta.png"""
import sys
from collections import Counter
from PIL import Image
src, dst, palsrc = sys.argv[1:4]
im = Image.open(src).convert("RGB"); cw, ch = im.width // 4, im.height // 4
pal = sorted({c for c, n in Counter(Image.open(palsrc).convert("RGBA").getdata()).items() if c[3] == 255 and n > 3})
pal = [c[:3] for c in pal] + [(16, 16, 24)]
def near(c): return min(pal, key=lambda p: sum((a - b) ** 2 for a, b in zip(c, p)))
def kind(c):
    r, g, b = c
    if r > 180 and b > 180 and g < 110: return "bg"
    if r > 90 and b > 90 and g < 70 and abs(r - b) < 70: return "shadow"
    return "px"
out = Image.new("RGBA", (128, 128), (0, 0, 0, 0)); px = out.load()
for row in range(4):
    for col in range(4):
        cell = im.crop((col * cw, row * ch, (col + 1) * cw, (row + 1) * ch)); bs = cw / 32
        for y in range(32):
            for x in range(32):
                blk = cell.crop((int(x * bs + bs * 0.25), int(y * bs + bs * 0.25), int((x + 1) * bs - bs * 0.25), int((y + 1) * bs - bs * 0.25)))
                c = Counter(blk.getdata()).most_common(1)[0][0]; k = kind(c)
                if k == "bg": continue
                px[col * 32 + x, row * 32 + y] = (0, 0, 0, 60) if k == "shadow" else near(c) + (255,)
out.resize((256, 256), Image.NEAREST).save(dst)
print("charset:", dst)
