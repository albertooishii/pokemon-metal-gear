#!/usr/bin/env python3
"""Interior del camion del Helipuerto (caja de carga con lona), pixel art 16 px x2. Se entra por la trasera abierta (abajo).
Salida: game/Graphics/Tilesets/Shadow Moses Truck.png, tools/baked/truck.json, work/truck_paint.png"""
import sys, json
sys.path.insert(0, "tools")
import numpy as np
from PIL import Image, ImageDraw
from paintlib import fbm, dither_levels, slice_unique
W, H, A = 9, 11, 16
BED = (2, 1, 6, 9)                                   # suelo de la caja (x0, y0, x1, y1)
EXIT = (4, 10)                                       # trasera: unica casilla de salida
CRATES = [(2, 1, 2, 2), (5, 1, 2, 1), (6, 5, 1, 2), (2, 7, 1, 2)]
cls = [["void"] * W for _ in range(H)]
for y in range(0, 10):
    for x in range(1, 8): cls[y][x] = "wall"
for y in range(BED[1], BED[3] + 1):
    for x in range(BED[0], BED[2] + 1): cls[y][x] = "floor"
for x in range(2, 7): cls[10][x] = "gate"
cls[EXIT[1]][EXIT[0]] = "floor"
blocked = {(x + i, y + j) for x, y, w, h in CRATES for i in range(w) for j in range(h)}

def hexc(h): h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
def ramp(*hs): return np.array([hexc(h) for h in hs], dtype=np.uint8)
AW, AH = W * A, H * A
img = Image.new("RGB", (AW, AH), (4, 5, 8)); d = ImageDraw.Draw(img)
R = lambda x0, y0, x1, y1, c: d.rectangle((x0, y0, x1 - 1, y1 - 1), fill=hexc(c))
# lona (paredes) con costillas
a = np.asarray(img).copy()
canvas = ramp("#2c3320", "#353d27", "#3f482e")[dither_levels(fbm(AH, AW, 61, 10, 3), 3, 0.6)]
m = np.zeros((AH, AW), bool)
for y in range(H):
    for x in range(W):
        if cls[y][x] == "wall": m[y * A:(y + 1) * A, x * A:(x + 1) * A] = True
a[m] = canvas[m]; img = Image.fromarray(a); d = ImageDraw.Draw(img)
for y in range(4, 10 * A, 22): R(A, y, 8 * A, y + 3, "#1d2216")                # costillas del toldo
# suelo de tablones
X0, Y0, X1, Y1 = BED[0] * A, BED[1] * A, (BED[2] + 1) * A, (BED[3] + 1) * A
a = np.asarray(img).copy()
wood = ramp("#4a3622", "#5a4229", "#6b4f31")[dither_levels(fbm(AH, AW, 62, 6, 2), 3, 0.5)]
a[Y0:Y1, X0:X1] = wood[Y0:Y1, X0:X1]; img = Image.fromarray(a); d = ImageDraw.Draw(img)
for x in range(X0, X1, 10): d.line((x, Y0, x, Y1 - 1), fill=hexc("#33251a"))
R(EXIT[0] * A, EXIT[1] * A, (EXIT[0] + 1) * A, (EXIT[1] + 1) * A, "#5a4229")     # salida
for x in range(2, 7):                                                             # portón abierto y nieve fuera
    if (x, 10) != EXIT: R(x * A, 10 * A, (x + 1) * A, 10 * A + 6, "#2a2f24"); R(x * A, 10 * A + 6, (x + 1) * A, 11 * A, "#0b0d10")
for k in range(10):                                                               # luz que entra por detras
    a = np.asarray(img).astype(float); g = np.zeros((AH, AW)); g[Y1 - (k + 1) * 10:Y1 - k * 10, X0:X1] = 1
    a += g[..., None] * np.array([40, 46, 56]) * (1 - k / 10) * 0.35; img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(img)
for x, y, w, h in CRATES:                                                         # cajas de municion
    px, py, pw, ph = x * A, y * A, w * A, h * A
    R(px + 1, py + 1, px + pw - 1, py + 6, "#7b8a5a"); R(px + 1, py + 6, px + pw - 1, py + ph - 1, "#5d6b42")
    d.rectangle((px + 1, py + 1, px + pw - 2, py + ph - 2), outline=hexc("#1c2114"))
    R(px + pw // 2 - 3, py + 9, px + pw // 2 + 3, py + 12, "#e0c040")
    d.line((px + 2, py + ph - 3, px + pw - 3, py + ph - 3), fill=hexc("#3e4a2c"))
big = img.resize((AW * 2, AH * 2), Image.NEAREST)
attr = [[(0, 0, 0) if cls[y][x] == "floor" and (x, y) not in blocked else (15, 0, 0) for x in range(W)] for y in range(H)]
atlas, grid, attrs = slice_unique(np.asarray(big).astype(float), attr, W, H)
atlas.save("game/Graphics/Tilesets/Shadow Moses Truck.png"); big.save("work/truck_paint.png")
json.dump({"w": W, "h": H, "grid": grid, "attrs": attrs, "tileset": "Shadow Moses Truck", "tiles": len(attrs)}, open("tools/baked/truck.json", "w"))
print("camion:", len(attrs), "tiles")
