#!/usr/bin/env python3
"""Soldado Genoma dormido sentado contra la pared (charset genome_sleep.png): diseno de Gemini (opcion C,
work/gemini/genome_dormido_gemini.png, pasado a pixeles exactos con grid_sample; su primera postura). Fotogramas
de 32x44 de arte (apoyado abajo): respiracion (cabeza y hombros bajan 1 px) con las Zzz subiendo; igual en las
cuatro filas.
Uso: python3 tools/genome_sleep_sprite.py [salida]"""
import sys
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage
FW, FH = 32, 44
a = np.asarray(Image.open("work/gemini/genome_dormido_px.png").convert("RGBA")).copy()
rgb = a[..., :3].astype(int)
a[(a[..., 3] > 0) & (rgb[..., 0] > rgb[..., 1] + 60) & (rgb[..., 2] > rgb[..., 1] + 60)] = (1, 3, 4, 255)   # restos del fondo
lab, _ = ndimage.label(a[..., 3] > 0)
objs = sorted([o for o in ndimage.find_objects(lab) if (o[0].stop - o[0].start) * (o[1].stop - o[1].start) > 100], key=lambda o: o[1].start)
pose = Image.fromarray(a[objs[0]])
def zz(d, x, y, n, col):
    d.line((x, y, x + n, y), fill=col); d.line((x + n, y, x, y + n), fill=col); d.line((x, y + n, x + n, y + n), fill=col)
def frame(k):
    im = Image.new("RGBA", (FW, FH), (0, 0, 0, 0))
    x0, y0 = FW // 2 - pose.width // 2, FH - pose.height
    cut = pose.height * 11 // 20                                  # cabeza y hombros (lo de arriba) respiran
    im.alpha_composite(pose.crop((0, cut, pose.width, pose.height)), (x0, y0 + cut))
    im.alpha_composite(pose.crop((0, 0, pose.width, cut)), (x0, y0 + (k % 2)))
    d = ImageDraw.Draw(im)
    sizes = ((3, (235, 245, 255, 255)), (3, (215, 230, 250, 255)), (4, (190, 210, 240, 255)))
    for i in range(3):                                            # las Zzz salen una tras otra
        if i > k: continue
        n, col = sizes[i]; zz(d, x0 + pose.width - 8 + i * 4, y0 - 3 - i * 5, n, col)
    return im
out = sys.argv[1] if len(sys.argv) > 1 else "game/Graphics/Characters/genome_sleep.png"
sheet = Image.new("RGBA", (FW * 4, FH * 4))
for r in range(4):
    for c in range(4): sheet.alpha_composite(frame(c), (c * FW, r * FH))
sheet.resize((sheet.width * 2, sheet.height * 2), Image.NEAREST).save(out); print("guardia dormido listo:", out)
