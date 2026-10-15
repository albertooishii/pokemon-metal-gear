#!/usr/bin/env python3
"""Meryl vestida (charset meryl, el aprobado) con su ropa de MGS1 tras el aseo: el pantalon gris en vez del verde militar, la parte de abajo
(botas) negra y guantes en las manos; los brazos, al aire, como estaban. Recolorea los pixeles del sprite (mismo dibujo y sombreado).
Salida: work/capturas/meryl_ropa.png (antes y despues) y, con --install, Graphics/Characters/meryl.png (copia del de antes en
work/backup_sprites/meryl_verde.png).
Uso: python3 tools/meryl_ropa.py [--install]"""
import os, shutil, sys, colorsys
from PIL import Image
SRC = "work/backup_sprites/meryl_verde.png" if os.path.exists("work/backup_sprites/meryl_verde.png") else "game/Graphics/Characters/meryl.png"
im = Image.open(SRC).convert("RGBA"); px = im.load(); W, H = im.size; fw, fh = W // 4, H // 4

def kind(r, g, b):
    h, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
    if v < 0.14: return "line"
    if 0.15 < h < 0.30 and s > 0.25: return "olive"                           # el verde militar del pantalon
    if r > 150 and g > 90 and r > g > b and r - b > 40: return "skin"
    if r >= g >= b and v < 0.40 and s < 0.55: return "brown"                  # las botas (marron apagado)
    return "other"

SKIN = [(150, 94, 70), (200, 136, 102), (232, 180, 150)]                    # (piel, de sombra a luz: los brazos de espaldas)
out = im.copy(); po = out.load()
for fy in range(4):
    for fx in range(4):
        x0, y0 = fx * fw, fy * fh; cx = x0 + fw // 2
        cells = [(x, y) for y in range(y0, y0 + fh) for x in range(x0, x0 + fw) if px[x, y][3]]
        k_ = {c: kind(*px[c][:3]) for c in cells}
        olive = [c for c in cells if k_[c] == "olive"]
        if not olive: continue
        mid = sorted({y for x, y in olive if abs(x - cx) <= 4})
        hips = mid[-1] if mid else min(y for _, y in olive)                 # donde empieza el pantalon, en el centro del cuerpo (el ultimo
        while hips - 1 in mid: hips -= 1                                     #   tramo seguido de filas; lo de encima es la camiseta)
        col = {}
        for c in olive:                                                      # lo verde por encima de la cadera son mangas (de espaldas): brazos al aire
            if c[1] < hips:
                r, g, b, a = px[c]; L = 0.30 * r + 0.59 * g + 0.11 * b
                col[c] = SKIN[0] if L < 70 else SKIN[1] if L < 110 else SKIN[2]; k_[c] = "skin"
        skin = [y for (x, y), k in k_.items() if k == "skin" and y >= hips - 8]
        hands = max(skin) - (2 if fy < 3 else 1) if skin else 10 ** 6         # (las manos: las filas de abajo de los brazos; de espaldas, dos)
        for c in cells:
            r, g, b, a = px[c]; k = k_[c]
            if c in col: r, g, b = col[c]
            L = 0.30 * r + 0.59 * g + 0.11 * b
            if k == "olive": v = int(min(255, L * 1.08)); po[c] = (v, v, min(255, v + 6), a)            # pantalon gris (con su luz y su sombra)
            elif k == "brown" and c[1] > hips: v = int(28 + L * 0.35); po[c] = (v, v, v + 4, a)       # botas negras (gris muy oscuro: nada negro puro)
            elif k == "skin" and c[1] >= hands and c[1] >= hips - 8: v = int(34 + max(L - 150, 0) * 0.25); po[c] = (v, v, v + 5, a)   # guantes
            elif c in col: po[c] = (r, g, b, a)
if "--install" in sys.argv:
    if not os.path.exists("work/backup_sprites/meryl_verde.png"): shutil.copy("game/Graphics/Characters/meryl.png", "work/backup_sprites/meryl_verde.png")
    out.save("game/Graphics/Characters/meryl.png")
bg = Image.new("RGBA", (W * 2 + 16, H), (70, 84, 88, 255)); bg.alpha_composite(im, (0, 0)); bg.alpha_composite(out, (W + 16, 0))
bg.resize((bg.width * 2, bg.height * 2), Image.NEAREST).save("work/capturas/meryl_ropa.png")
print("meryl lista")
