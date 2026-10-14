#!/usr/bin/env python3
"""Vista previa de un mapa con cuadricula (columnas en letras, filas en numeros, como en una hoja de calculo) para que el autor diga donde mover
cosas; con --paso FICHERO (filas de '#' bloqueado y '.' libre, p. ej. el mg_test.log de una prueba), las casillas bloqueadas en rojo.
Uso: python3 tools/blocks/cuadricula.py VISTA_PREVIA SALIDA [--paso FICHERO]"""
import sys
from PIL import Image, ImageDraw, ImageFont
S, M = 32, 36
src, out = sys.argv[1], sys.argv[2]
im = Image.open(src).convert("RGBA"); W, H = im.width // S, im.height // S
f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 14)
def col(i):
    s = ""; i += 1
    while i: i, r = divmod(i - 1, 26); s = chr(65 + r) + s
    return s
o = Image.new("RGBA", (im.width + 2 * M, im.height + 2 * M), (255, 255, 255, 255)); o.alpha_composite(im, (M, M))
ov = Image.new("RGBA", o.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
if "--paso" in sys.argv:
    for y, row in enumerate(open(sys.argv[sys.argv.index("--paso") + 1]).read().split("\n")):
        for x, c in enumerate(row):
            if c == "#": d.rectangle((M + x * S, M + y * S, M + x * S + S - 1, M + y * S + S - 1), fill=(220, 40, 40, 70))
for x in range(W + 1): d.line((M + x * S, M, M + x * S, M + H * S), fill=(255, 255, 255, 70))
for y in range(H + 1): d.line((M, M + y * S, M + W * S, M + y * S), fill=(255, 255, 255, 70))
o.alpha_composite(ov); d = ImageDraw.Draw(o)
for x in range(W):
    t = col(x); w = d.textlength(t, font=f)
    for yy in (10, M + H * S + 10): d.text((M + x * S + (S - w) / 2, yy), t, fill=(0, 0, 0), font=f)
for y in range(H):
    t = str(y); w = d.textlength(t, font=f)
    for xx in ((M - w) / 2, M + W * S + (M - w) / 2): d.text((xx, M + y * S + 8), t, fill=(0, 0, 0), font=f)
o.convert("RGB").save(out)
