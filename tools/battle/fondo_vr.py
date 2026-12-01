#!/usr/bin/env python3
"""El fondo de combate de las VR Missions (el autor: el de Gemini, work/gemini/fondo_vr/2 y base_vr/1, perdia sus lineas de neon al
reducirlo), redibujado en pixeles de arte limpios con su misma composicion: el vacio oscuro, el horizonte que brilla, dos haces de luz,
cubos de rejilla flotando y el suelo de rejilla en perspectiva; y sus plataformas, con sus tres anillos de luz. 256x192 de arte, a x2.
Salida: work/fondo_vr/vr_bg_B.png, vr_base0_B.png, vr_base1_B.png; --install: Graphics/Battlebacks/vr_bg, vr_base0 y vr_base1 (copia de
los de antes en work/backup_sprites/battlebacks/).
Uso: PYTHONPATH=tools/pilfix python3 tools/battle/fondo_vr.py [--install]"""
import os, shutil, sys
import numpy as np
from PIL import Image

W, H, HZ = 256, 192, 96                                                         # (el arte; el horizonte, a media altura como en el original)
hexc = lambda c: np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)], float)
SKY_TOP, SKY_LOW, FLOOR = hexc("#090e1a"), hexc("#16324a"), hexc("#0d1726")
LINE, LINE_HI, GLOW = hexc("#58d6e6"), hexc("#b8f6fc"), hexc("#3fb6c8")
BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16

def mix(a, b, t): return a + (b - a) * t
def blend(img, x, y, c, a):                                                     # (un pixel, mezclado: lo de debajo se ve)
    if 0 <= x < W and 0 <= y < H: img[y, x] = mix(img[y, x], c, a)
def line(img, x0, y0, x1, y1, c, a=1.0, fade=None):                             # (Bresenham, de 1 px; fade(y): su luz segun la fila)
    dx, dy = abs(x1 - x0), -abs(y1 - y0); sx, sy = (1 if x0 < x1 else -1), (1 if y0 < y1 else -1); e = dx + dy
    while True:
        blend(img, x0, y0, c, a * (fade(y0) if fade else 1))
        if x0 == x1 and y0 == y1: break
        e2 = 2 * e
        if e2 >= dy: e += dy; x0 += sx
        if e2 <= dx: e += dx; y0 += sy

def background():
    img = np.zeros((H, W, 3))
    for y in range(HZ):                                                         # el vacio: de oscuro a la bruma del horizonte, en bandas
        img[y] = mix(SKY_TOP, SKY_LOW, round(((y / HZ) ** 2.2) * 7) / 7)
    img[HZ:] = FLOOR
    near = lambda y: min(1.0, max(0.0, (y - HZ - 2) / 34)) ** 1.4               # (las lineas, se pierden en la bruma junto al horizonte)
    for k in range(-24, 25):                                                    # las de fondo, hacia el punto de fuga (40 px abajo)
        line(img, W // 2, HZ, W // 2 + k * 40, H - 1, LINE, 0.85, near)
    a, n, last = 1.37, 0, None                                                  # las de traves: en perspectiva, cada vez mas juntas
    while True:
        y = HZ + round((H - 1 - HZ) * a / (a + n)); n += 1
        if last is not None and last - y < 5: break
        line(img, 0, y, W - 1, y, LINE, 0.85, near); last = y
    for y in range(HZ - 7, HZ + 3):                                             # el horizonte que brilla
        a_ = {0: 1.0, 1: 0.55, 2: 0.25, -1: 0.7}.get(y - HZ, max(0.0, 0.5 - (HZ - 1 - y) * 0.08))
        for x in range(W): blend(img, x, y, LINE_HI if y == HZ else GLOW, a_)
    for bx in (24, 217):                                                        # dos haces de luz, del suelo hacia arriba
        for y in range(0, HZ):
            v = (y / HZ) ** 1.3
            for dx in range(-5, 6):
                a_ = (0.5, 0.42, 0.34, 0.24, 0.14, 0.07)[abs(dx)] * v
                if a_ > 0.04: blend(img, bx + dx, y, GLOW, a_)
    im = Image.fromarray(img.round().clip(0, 255).astype(np.uint8)).convert("RGBA")
    for cx, cy, r in ((20, 40, 3), (49, 69, 4), (172, 30, 3), (196, 41, 4), (184, 58, 3), (233, 70, 3)):   # cubos de rejilla flotando
        im.alpha_composite(cube(r), (cx - r, cy - r))
    img = np.asarray(im.convert("RGB")).astype(float)
    for x, y in ((12, 14), (70, 22), (95, 47), (120, 9), (141, 33), (160, 60), (209, 15), (240, 28), (60, 50), (150, 80)):
        blend(img, x, y, LINE, 0.7)                                             # (motas de luz)
    return img

def cube(r):                                                                    # cubo flotando, en 3/4 (isometrico): translucido, con aristas de luz
    from PIL import ImageDraw
    im = Image.new("RGBA", (2 * r + 1, 2 * r + 2)); d = ImageDraw.Draw(im); c = r; h = r // 2 + 1
    top = [(c, 0), (2 * r, h), (c, 2 * h), (0, h)]
    left = [(0, h), (c, 2 * h), (c, 2 * r + 1), (0, 2 * r + 1 - h)]
    right = [(c, 2 * h), (2 * r, h), (2 * r, 2 * r + 1 - h), (c, 2 * r + 1)]
    d.polygon(top, fill=(110, 200, 224, 150)); d.polygon(left, fill=(40, 110, 150, 170)); d.polygon(right, fill=(28, 80, 116, 170))
    for poly in (top, left, right): d.line(poly + [poly[0]], fill=(120, 230, 242, 235))
    d.line([(c, 0), (2 * r, h)], fill=(200, 250, 255, 255)); d.line([(0, h), (c, 0)], fill=(200, 250, 255, 255))
    return im

def ring(img, cx, cy, rx, ry, c, y_max=None):                                   # (una elipse de 1 px, continua)
    pts = {(round(cx + rx * np.cos(t)), round(cy + ry * np.sin(t))) for t in np.linspace(0, 2 * np.pi, 2000)}
    for x, y in pts:
        if 0 <= y < img.shape[0] and 0 <= x < img.shape[1] and (y_max is None or y <= y_max): img[y, x] = [*c, 255]

def platform(w, h):                                                             # la plataforma: disco en 3/4 con tres anillos de luz
    img = np.zeros((h + 6, w, 4)); cx, cy, rx, ry = (w - 1) / 2, (h - 1) / 2, (w - 1) / 2, (h - 1) / 2
    yy, xx = np.mgrid[0:h + 6, 0:w]
    ell = lambda dy: ((xx - cx) / rx) ** 2 + ((yy - cy - dy) / ry) ** 2
    img[(ell(4) <= 1) | ((abs(xx - cx) <= rx) & (yy >= cy) & (yy <= cy + 4) & (ell(0) > 1) & ((xx - cx) ** 2 <= rx ** 2))] = [*hexc("#0c1a2c"), 255]   # (su canto)
    ring(img, cx, cy + 4, rx, ry, hexc("#2a7f98"), None)                        # (el borde de abajo del canto)
    img[ell(0) <= 1] = [*hexc("#1b2b46"), 255]                                  # (la tapa)
    ring(img, cx, cy, rx, ry, LINE)                                             # (su borde de luz)
    ring(img, cx, cy, rx, ry, LINE_HI, cy - ry * 0.55)                          # (y su brillo, arriba)
    for k in (0.66, 0.33): ring(img, cx, cy, rx * k, ry * k, LINE)              # (los anillos de dentro)
    return Image.fromarray(img.astype(np.uint8))

def save(arr, path, scale=2):
    im = arr if isinstance(arr, Image.Image) else Image.fromarray(arr.round().clip(0, 255).astype(np.uint8))
    im.resize((im.width * scale, im.height * scale), Image.NEAREST).save(path)

if __name__ == "__main__":
    os.makedirs("work/fondo_vr", exist_ok=True)
    bg = background(); save(bg, "work/fondo_vr/vr_bg_B.png")
    b1 = Image.new("RGBA", (128, 64)); p = platform(106, 22); b1.alpha_composite(p, ((128 - p.width) // 2, 32 - p.height // 2))
    b0 = Image.new("RGBA", (256, 32)); p = platform(196, 24); b0.alpha_composite(p, ((256 - p.width) // 2, 16 - p.height // 2))
    save(b1, "work/fondo_vr/vr_base1_B.png"); save(b0, "work/fondo_vr/vr_base0_B.png")
    if "--install" in sys.argv:
        os.makedirs("work/backup_sprites/battlebacks", exist_ok=True)
        for n in ("vr_bg", "vr_base0", "vr_base1"):
            shutil.copy(f"game/Graphics/Battlebacks/{n}.png", f"work/backup_sprites/battlebacks/{n}_gemini.png")
            shutil.copy(f"work/fondo_vr/{n}_B.png", f"game/Graphics/Battlebacks/{n}.png")
        print("instalado")
    print("listo")
