#!/usr/bin/env python3
"""Icono del Vial: jeringa (24x24 de arte, x2 = 48x48, en diagonal de 45 grados como los iconos de Pokemon), llena
(VIAL, con cargas) y vacia (VIAL_EMPTY, sin cargas; la elige el plugin vial.rb). Uso: python3 tools/vial_icon.py"""
from PIL import Image
OL = (0x1a, 0x14, 0x10, 255)
def hx(h): return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5)) + (255,)
def syringe(full):
    OX, OY = 3, 20                                   # s: a lo largo (sube a la derecha), t: de traves (+ abajo-derecha)
    def part(s, t):
        a = abs(t)
        if 30 <= s <= 39 and t == 0: return "needle"
        if 28 <= s <= 29 and a <= 1: return "hub"
        if 9 <= s <= 27 and a <= 3:
            if a == 3: return "glass_edge"
            if full: return "stopper" if s <= 10 else "liquid"
            if 24 <= s <= 25: return "stopper"
            if s < 24 and a <= 1: return "rod"
            return "glass"
        if 7 <= s <= 8 and a <= 6: return "flange"
        p0 = 0 if full else 3
        if p0 <= s <= p0 + 1 and a <= 4: return "pad"
        if p0 + 2 <= s <= 6 and a <= 1: return "rod"
        return None
    im = Image.new("RGBA", (24, 24), (0, 0, 0, 0)); px = im.load(); grid = {}
    for y in range(24):
        for x in range(24):
            s, t = (x - OX) - (y - OY), (x - OX) + (y - OY); p = part(s, t)
            if p: grid[(x, y)] = (p, s, t)
    COL = {"needle": ("#e4eaf0", "#a9b3bf"), "hub": ("#a3adb8", "#6f7884"), "glass_edge": ("#e2ebef", "#8fa2ab"),
           "glass": ("#d6e2e7", "#b7c7ce"), "liquid": ("#8fd4a6", "#5fa77a"), "stopper": ("#5c636e", "#3d434c"),
           "rod": ("#b7c0ca", "#86909c"), "flange": ("#c3ccd6", "#7d8794"), "pad": ("#c9d1dc", "#87919e")}
    for (x, y), (p, s, t) in grid.items():
        lite, dark = COL[p]; px[x, y] = hx(lite if t < 0 or (t == 0 and p == "needle") else dark)
        if p == "liquid" and t == -2 and 13 <= s <= 25: px[x, y] = hx("#c4ecd0")    # brillo del liquido
        if p == "glass" and t == -2: px[x, y] = hx("#f2f7f9")                          # brillo del cristal
    for k in (14, 18, 22):                                                                # marcas de dosis
        for (x, y), (p, s, t) in grid.items():
            if s == k and t == 2 and p in ("liquid", "glass"): px[x, y] = hx("#4f6a72")
    for y in range(24):                                                                   # contorno exterior
        for x in range(24):
            if (x, y) in grid: continue
            if any((x + dx, y + dy) in grid and grid[(x + dx, y + dy)][0] != "needle" for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))): px[x, y] = OL
    return im
for full, name in ((True, "VIAL"), (False, "VIAL_EMPTY")):
    syringe(full).resize((48, 48), Image.NEAREST).save(f"game/Graphics/Items/{name}.png")
print("iconos del Vial listos")
