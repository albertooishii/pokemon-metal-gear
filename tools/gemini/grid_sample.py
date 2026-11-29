#!/usr/bin/env python3
"""Pixel art de Gemini dibujado con bloques grandes -> sus pixeles reales, sin emborronar: se busca el tamano de
bloque (o se da) y el desfase de la rejilla, y se toma el color del centro de cada bloque. Fondo magenta o verde -> transparente.
Uso: grid_sample.py entrada.png salida.png [bloque] [--bg magenta|green]"""
import sys, numpy as np
from collections import Counter
from PIL import Image

def block_size(a):
    d = np.abs(np.diff(a, axis=1)).sum(2) > 60; runs = Counter()
    for row in d[::7]:
        idx = np.where(row)[0]
        runs.update(r for r in np.diff(idx) if 5 <= r <= 40)
    return float(runs.most_common(1)[0][0])

def sample(src, block=None, bg="magenta"):
    a = np.asarray(Image.open(src).convert("RGB")).astype(int)
    b = block or block_size(a)
    best = None
    for oy in np.arange(0, b, 1):                          # desfase de la rejilla: el que deja los bloques mas uniformes
        for ox in np.arange(0, b, 1):
            ys = (oy + b / 2 + np.arange(0, (a.shape[0] - oy) / b - 1) * b).astype(int)
            xs = (ox + b / 2 + np.arange(0, (a.shape[1] - ox) / b - 1) * b).astype(int)
            c = a[ys][:, xs]; c2 = a[np.clip(ys + int(b / 4), 0, a.shape[0] - 1)][:, np.clip(xs + int(b / 4), 0, a.shape[1] - 1)]
            err = np.abs(c - c2).mean()
            if best is None or err < best[0]: best = (err, c)
    c = best[1]; r, g, bl = c[..., 0], c[..., 1], c[..., 2]
    out = np.dstack([c, np.full(r.shape, 255)]).astype(np.uint8)
    if bg == "green":
        out[(g > 140) & (g - np.maximum(r, bl) > 35), 3] = 0
    else:
        out[(r > 150) & (bl > 150) & (g < 120), 3] = 0                                   # fondo
        tint = (r - g > 20) & (bl - g > 20) & (abs(r - bl) < 40)
        out[tint & (np.maximum(r, bl) < 110), :3] = (20, 20, 28); out[tint & (np.maximum(r, bl) >= 110), 3] = 0
    return Image.fromarray(out), b

if __name__ == "__main__":
    args = sys.argv[1:]; bg = "magenta"
    if "--bg" in args: i = args.index("--bg"); bg = args[i + 1]; del args[i:i + 2]
    im, b = sample(args[0], float(args[2]) if len(args) > 2 else None, bg=bg)
    im.save(args[1]); print("bloque", b, "->", im.size)
