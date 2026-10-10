#!/usr/bin/env python3
"""Hoja 4x4 recuperada con grid_sample.py (32 px de arte por vineta) -> charset: Gemini no respeta del todo la rejilla
(una figura puede empezar una fila antes y cortarse), asi que cada figura se toma entera (su mancha) y se recoloca en su
vineta; cada fila se baja o se sube a la vez (sin perder el balanceo al caminar) para que los pies queden en BASE.
Despues x2 (escala del juego). Uso: sheet_frames.py entrada.png salida.png [BASE]"""
import sys, numpy as np
from PIL import Image
from scipy import ndimage

src, dst = sys.argv[1:3]; BASE = int(sys.argv[3]) if len(sys.argv) > 3 else 29
a = np.asarray(Image.open(src).convert("RGBA"))
lab, n = ndimage.label(a[..., 3] > 0, structure=np.ones((3, 3)))
figs = {}                                                               # (fila, columna) -> la mancha mas grande que cae en ella
for i, sl in enumerate(ndimage.find_objects(lab), 1):
    size = int((lab[sl] == i).sum())
    cell = (((sl[0].start + sl[0].stop) // 2) // 32, ((sl[1].start + sl[1].stop) // 2) // 32)
    if size > figs.get(cell, (0,))[0]: figs[cell] = (size, sl, i)
out = np.zeros((128, 128, 4), np.uint8)
for r in range(4):
    row = [figs[(r, c)] for c in range(4) if (r, c) in figs]
    dy = BASE - max(sl[0].stop - 1 - r * 32 for _, sl, _ in row)
    for c in range(4):
        if (r, c) not in figs: continue
        _, sl, i = figs[(r, c)]
        ys, xs = np.nonzero(lab[sl] == i)
        ty, tx = ys + sl[0].start - r * 32 + dy, xs + sl[1].start - c * 32
        ok = (ty >= 0) & (ty < 32) & (tx >= 0) & (tx < 32)
        out[ty[ok] + r * 32, tx[ok] + c * 32] = a[ys[ok] + sl[0].start, xs[ok] + sl[1].start]
        if not ok.all(): print(f"aviso: vineta {r},{c} se sale ({(~ok).sum()} px)")
Image.fromarray(out).resize((256, 256), Image.NEAREST).save(dst)
print("hecho:", dst)
