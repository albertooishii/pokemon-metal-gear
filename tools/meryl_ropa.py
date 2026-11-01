#!/usr/bin/env python3
"""Meryl vestida (charset meryl, el aprobado) con su ropa de MGS1: el pantalon verde militar (GREEN; gris, como en la de PS1), las botas
negras y guantes en las manos; los brazos, al aire (de espaldas, el sprite de Gemini los traia con mangas verdes). Recolorea los pixeles del sprite (mismo dibujo y sombreado).
Lo mismo para las fuentes de sus vistas en la celda del B1 (work/gemini/b1/*_gris.png, que usa tools/meryl_cell_views.py).
Salida: work/capturas/meryl_ropa.png (antes y despues) y, con --install, Graphics/Characters/meryl.png (copia del de antes en
work/backup_sprites/meryl_verde.png).
Uso: python3 tools/meryl_ropa.py [--install]"""
import os, shutil, sys, colorsys
from PIL import Image
sys.path.insert(0, "tools/gemini")
from side_head import steady_head                                             # (de lado, la cabeza del quieto en los cuatro pasos)
def kind(r, g, b):
    h, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
    if v < 0.14: return "line"
    if 0.15 < h < 0.30 and s > 0.25: return "olive"                           # el verde militar del pantalon
    if r > 150 and g > 90 and r > g > b and r - b > 40: return "skin"
    if r >= g >= b and v < 0.40 and s < 0.55: return "brown"                  # las botas (marron apagado)
    return "other"

GREEN = True                                                                 # el pantalon: verde (como en los artworks y en The Twin Snakes) o gris (PS1)

def recolor(im, cols, rows, back_rows):                                     # (cols x rows vinetas; back_rows: las filas de espaldas)
    px = im.load(); W, H = im.size; fw, fh = W // cols, H // rows; band = max(2, fw // 16)
    SKIN = [(150, 94, 70), (200, 136, 102), (232, 180, 150)]                    # (piel, de sombra a luz: los brazos de espaldas)
    out = im.copy(); po = out.load()
    for fy in range(rows):
        for fx in range(cols):
            x0, y0 = fx * fw, fy * fh; cx = x0 + fw // 2
            cells = [(x, y) for y in range(y0, y0 + fh) for x in range(x0, x0 + fw) if px[x, y][3]]
            k_ = {c: kind(*px[c][:3]) for c in cells}
            olive = [c for c in cells if k_[c] == "olive"]
            if not olive: continue
            mid = sorted({y for x, y in olive if abs(x - cx) <= band})
            hips = mid[-1] if mid else min(y for _, y in olive)                 # donde empieza el pantalon, en el centro del cuerpo (el ultimo
            while hips - 1 in mid: hips -= 1                                     #   tramo seguido de filas; lo de encima es la camiseta)
            boots = max(y for _, y in olive) - 1                                 # (las botas: lo marron de debajo del pantalon; no sus sombras)
            col = {}
            for c in olive:                                                      # lo verde por encima de la cadera son mangas (de espaldas): brazos al aire
                if c[1] < hips:
                    r, g, b, a = px[c]; L = 0.30 * r + 0.59 * g + 0.11 * b
                    col[c] = SKIN[0] if L < 70 else SKIN[1] if L < 110 else SKIN[2]; k_[c] = "skin"
            # los guantes: cada brazo (mancha de piel por debajo de la cara; si dos se tocan por el escote, se parten por el medio del cuerpo)
            # acaba en la mano, su punta mas lejana del hombro (el pixel de arriba de la mancha): esa punta y las casillas pegadas a ella
            reach = 2.0 * fw / 64                                                  # (un pixel de arte y lo que toca: el sprite va a x2)
            glove, todo = set(), {c for c, k in k_.items() if k == "skin" and c[1] >= y0 + fh // 2}
            while todo:
                comp, st = set(), [todo.pop()]
                while st:
                    c = st.pop(); comp.add(c)
                    for n in ((c[0] + 1, c[1]), (c[0] - 1, c[1]), (c[0], c[1] + 1), (c[0], c[1] - 1)):
                        if n in todo: todo.discard(n); st.append(n)
                for part in ([{c for c in comp if c[0] < cx}, {c for c in comp if c[0] >= cx}] if len(comp) > fw // 2 else [comp]):
                    if len(part) < fw // 4: continue                                   # (un trozo de brazo por detras del cuerpo: sin mano a la vista)
                    top = min(part, key=lambda c: (c[1], c[0]))
                    tip = max(part, key=lambda c: (c[0] - top[0]) ** 2 + (c[1] - top[1]) ** 2)
                    if abs(tip[0] - cx) <= fw // 8 and tip[1] < hips - fh // 8: continue   # (el escote, en medio del pecho: no es una mano)
                    glove |= {c for c in part if (c[0] - tip[0]) ** 2 + (c[1] - tip[1]) ** 2 <= reach ** 2}
            for c in cells:
                r, g, b, a = px[c]; k = k_[c]
                if c in col: r, g, b = col[c]
                L = 0.30 * r + 0.59 * g + 0.11 * b
                if k == "olive" and not GREEN: v = int(min(255, L * 1.08)); po[c] = (v, v, min(255, v + 6), a)   # pantalon gris (con su luz y su sombra)
                elif k == "brown" and c[1] >= boots: v = int(28 + L * 0.35); po[c] = (v, v, v + 4, a)     # botas negras (gris muy oscuro: nada negro puro)
                elif c in glove: v = int(34 + max(L - 150, 0) * 0.25); po[c] = (v, v, v + 5, a)   # guantes
                elif c in col: po[c] = (r, g, b, a)
    return out

def ball(im):                                                                # (de espaldas, en el ultimo paso faltaba la Poke Ball de la cadera:
    px = im.load()                                                           #   la de la vineta de quieta, en su sitio)
    for y in range(46, 50):
        for x in range(34, 38):
            r, g, b, a = px[x, 192 + y]
            if a and ((r > 170 and g < 90 and b < 90) or min(r, g, b) > 200): px[192 + x, 192 + y] = (r, g, b, a)
    return im

# el charset de Meryl (64x64 por vineta, de espaldas la fila de abajo) y las fuentes de sus vistas en la celda del B1 (tools/meryl_cell_views.py:
# el catre de frente, 32x32, y las flexiones de espaldas)
JOBS = [("game/Graphics/Characters/meryl.png", "work/backup_sprites/meryl_verde.png", None, 4, 4, {3}),
        ("work/gemini/b1/meryl_normal.png", None, "work/gemini/b1/meryl_normal_gris.png", 4, 4, {3}),
        ("work/gemini/b1/meryl_back_little.png", None, "work/gemini/b1/meryl_back_little_gris.png", 1, 1, {0}),
        ("work/gemini/b1/meryl_back_half.png", None, "work/gemini/b1/meryl_back_half_gris.png", 1, 1, {0})]
prev = []
for dst, keep, out_path, c_, r_, back in JOBS:
    src = keep if keep and os.path.exists(keep) else dst
    im = Image.open(src).convert("RGBA")
    out = recolor(ball(im.copy()) if dst.endswith("Characters/meryl.png") else im, c_, r_, back)
    if dst.endswith("Characters/meryl.png"): out = steady_head(out)
    if out_path: out.save(out_path)                                          # (las fuentes de la celda: aparte, las usa meryl_cell_views.py)
    elif "--install" in sys.argv:
        if not os.path.exists(keep): shutil.copy(dst, keep)
        out.save(dst)
    prev.append((im, out))
im, out = prev[0]; W, H = im.size
bg = Image.new("RGBA", (W * 2 + 16, H), (70, 84, 88, 255)); bg.alpha_composite(im, (0, 0)); bg.alpha_composite(out, (W + 16, 0))
bg.resize((bg.width * 2, bg.height * 2), Image.NEAREST).save("work/capturas/meryl_ropa.png")
print("meryl lista")
