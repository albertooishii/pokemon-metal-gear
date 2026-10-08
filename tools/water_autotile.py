#!/usr/bin/env python3
"""Autotiles animados 'Dock water' y 'Dock deep water' (8 fotogramas, formato RMXP 96x128 por fotograma) en pixel art 16px x2.
Agua poco profunda: se camina por encima (terrain tag Puddle), pero se anima como agua."""
import numpy as np
from PIL import Image

def hexc(h): h = h.lstrip("#"); return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], dtype=np.uint8)
PALETTES = {"Dock water":      ("#2d7483", "#24606f", "#79c9cf", "#c8f2f2", "#16414d", "#5aaab3"),   # poco profunda (se camina)
            "Dock deep water": ("#173f4d", "#12333f", "#3d7f8c", "#5f9ea8", "#0a1f27", "#2b6370")}   # honda (por donde llega Snake buceando)
BASE = DEEP = CREST = FOAM = SHADE = EDGE = None
FRAMES = 8
# patron de 16x16 (arte) tileable: 0 base, 1 hondo, 2 cresta
PAT = [
  "0000000000000000", "0002222000000000", "0000000000000000", "1100000000011111",
  "0000000000000000", "0000000000222200", "0000000000000000", "0000011110000000",
  "0000000000000000", "2220000000000022", "0000000000000000", "0011111000000000",
  "0000000000000000", "0000000222200000", "0000000000000000", "1000000000000111"]
PAT = np.array([[int(c) for c in row] for row in PAT])

def base_tile(f):
    t = np.empty((16, 16, 3), np.uint8)
    for y in range(16):
        row = np.roll(PAT[y], (f * 2 if y % 4 < 2 else -f * 2))    # filas alternas en sentidos opuestos
        t[y] = np.where(row[:, None] == 2, CREST, np.where(row[:, None] == 1, DEEP, BASE))
    return t

def edged(f, top=False, bottom=False, left=False, right=False, ic=()):
    t = base_tile(f).copy()
    if top: t[0:3] = SHADE; t[3] = EDGE
    if left: t[:, 0:2] = SHADE; t[:, 2] = np.where(top, t[:, 2], EDGE) if False else t[:, 2]
    if right: t[:, 15] = FOAM
    if bottom: t[15] = FOAM
    if top and left: t[0:3, 0:3] = SHADE
    for c in ic:
        if c == "tl": t[0:3, 0:2] = SHADE
        if c == "tr": t[0:3, 14:16] = SHADE
        if c == "bl": t[15, 0:2] = FOAM
        if c == "br": t[15, 15] = FOAM
    return t

def frame(f):
    sheet = np.zeros((64, 48, 3), np.uint8)
    sheet[0:16, 0:16] = edged(f, True, True, True, True)
    sheet[0:16, 16:32] = base_tile(f)
    sheet[0:16, 32:48] = edged(f, ic=("tl", "tr", "bl", "br"))
    for r, (t, b) in enumerate([(True, False), (False, False), (False, True)]):
        for c, (l, rr) in enumerate([(True, False), (False, False), (False, True)]):
            sheet[16 + r * 16:32 + r * 16, c * 16:c * 16 + 16] = edged(f, t, b, l, rr)
    return sheet

for name, pal in PALETTES.items():
    BASE, DEEP, CREST, FOAM, SHADE, EDGE = (hexc(c) for c in pal)
    strip = np.concatenate([frame(f) for f in range(FRAMES)], axis=1)
    Image.fromarray(strip).resize((strip.shape[1] * 2, strip.shape[0] * 2), Image.NEAREST).save(f"game/Graphics/Autotiles/{name}.png")
    print(name + ":", FRAMES, "fotogramas")
