#!/usr/bin/env python3
"""Interior del almacen del Helipuerto (estanterias y cajas; ahi estan las granadas aturdidoras). Pixel art 16 px x2.
Salida: game/Graphics/Tilesets/Shadow Moses Store.png, tools/baked/store.json, work/store_paint.png"""
import sys, json
sys.path.insert(0, "tools")
import numpy as np
from PIL import Image, ImageDraw
from paintlib import fbm, dither_levels, slice_unique
W, H, A = 11, 9, 16
ROOM = (1, 2, 9, 7)                                  # suelo (x0, y0, x1, y1); filas 0-1 = pared del fondo
EXIT = (5, 8)
SHELVES = [(1, 2, 3, 1), (6, 2, 4, 1)]               # estanterias contra la pared del fondo (x, y, ancho, alto)
CRATES = [(1, 5, 2, 2), (8, 5, 2, 1), (8, 6, 1, 1)]
cls = [["void"] * W for _ in range(H)]
for y in range(0, 8):
    for x in range(0, W): cls[y][x] = "wall"
for y in range(ROOM[1], ROOM[3] + 1):
    for x in range(ROOM[0], ROOM[2] + 1): cls[y][x] = "floor"
cls[EXIT[1]][EXIT[0]] = "floor"
blocked = {(x + i, y + j) for x, y, w, h in SHELVES + CRATES for i in range(w) for j in range(h)}

def hexc(h): h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
def ramp(*hs): return np.array([hexc(h) for h in hs], dtype=np.uint8)
AW, AH = W * A, H * A
img = Image.new("RGB", (AW, AH), (4, 5, 8)); d = ImageDraw.Draw(img)
R = lambda x0, y0, x1, y1, c: d.rectangle((x0, y0, x1 - 1, y1 - 1), fill=hexc(c))
a = np.asarray(img).copy()
wall = ramp("#4b5463", "#545e6e", "#5e6879")[dither_levels(fbm(AH, AW, 71, 14, 3), 3, 0.5)]
floor = ramp("#3a3f48", "#424852", "#4b525d")[dither_levels(fbm(AH, AW, 72, 10, 3), 3, 0.5)]
for y in range(H):
    for x in range(W):
        sl = (slice(y * A, (y + 1) * A), slice(x * A, (x + 1) * A))
        if cls[y][x] == "wall": a[sl] = wall[sl]
        elif cls[y][x] == "floor": a[sl] = floor[sl]
img = Image.fromarray(a); d = ImageDraw.Draw(img)
R(0, 2 * A - 3, AW, 2 * A, "#2b313c")                                            # zocalo de la pared del fondo
for x in range(0, AW, 32): d.line((x, 0, x, 2 * A - 4), fill=hexc("#434c5a"))
for x0 in (0, AW - 4): R(x0, 2 * A, x0 + 4, 8 * A, "#2b313c")                    # paredes laterales
for x in range(ROOM[0] * A, (ROOM[2] + 1) * A, 32): d.line((x, 2 * A, x, 8 * A - 1), fill=hexc("#383d46"))
for x, y, w, h in SHELVES:                                                      # estanterias metalicas con cajas
    px, py, pw = x * A, y * A, w * A
    R(px, py - 18, px + pw, py + A, "#2a2f38")
    for k in range(3):
        sy = py - 16 + k * 11; R(px + 1, sy + 8, px + pw - 1, sy + 10, "#8d9aae")
        for bx in range(px + 3, px + pw - 6, 9): R(bx, sy + 2, bx + 7, sy + 8, ["#a7804e", "#6b7550", "#7f8c99"][(bx // 9 + k) % 3])
    R(px, py - 18, px + 2, py + A, "#5f6a7a"); R(px + pw - 2, py - 18, px + pw, py + A, "#5f6a7a")
for x, y, w, h in CRATES:
    px, py, pw, ph = x * A, y * A, w * A, h * A
    R(px + 1, py + 1, px + pw - 1, py + 6, "#c9a06a"); R(px + 1, py + 6, px + pw - 1, py + ph - 1, "#a7804e")
    d.rectangle((px + 1, py + 1, px + pw - 2, py + ph - 2), outline=hexc("#3b2a17")); d.line((px + 2, py + 7, px + pw - 3, py + ph - 3), fill=hexc("#8c6a3e"))
R(EXIT[0] * A, 8 * A - 3, (EXIT[0] + 1) * A, 8 * A, "#e0b830")                   # umbral de la puerta
big = img.resize((AW * 2, AH * 2), Image.NEAREST)
attr = [[(0, 0, 0) if cls[y][x] == "floor" and (x, y) not in blocked else (15, 0, 0) for x in range(W)] for y in range(H)]
atlas, grid, attrs = slice_unique(np.asarray(big).astype(float), attr, W, H)
atlas.save("game/Graphics/Tilesets/Shadow Moses Store.png"); big.save("work/store_paint.png")
json.dump({"w": W, "h": H, "grid": grid, "attrs": attrs, "tileset": "Shadow Moses Store", "tiles": len(attrs)}, open("tools/baked/store.json", "w"))
print("almacen:", len(attrs), "tiles")
