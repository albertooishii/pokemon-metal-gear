#!/usr/bin/env python3
"""Muelle montado con BLOQUES reutilizables (como un tileset de Pokemon), en vez de un cuadro pintado y cortado.
Mismo plano (layout_dock) y mismo estilo que paint_dock.py, pero:
  capa 1 (suelo): bloques que se repiten - panel de suelo 4x4, roca 4x4, cara del desnivel, pared, escalera...
                  y el agua como autotile (igual que ahora)
  capa 2: piedra de la orilla (autotile nuevo "Dock stone"), charcos (4 calcomanias) y las estructuras de gatear
  capa 3: objetos estampados (contenedores, cajas, bidones, vallas, torre...) con su sombra
Salida en work/blocks/: tileset, autotile de piedra, dock_blocks.json y una vista previa del mapa.
Uso: python3 tools/blocks/dock_blocks.py"""
import sys, json, os, re
sys.path.insert(0, "tools")
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage
from paintlib import dither_levels, rng
from layout_dock import *

OUT = "work/blocks/"; os.makedirs(OUT, exist_ok=True)
A = 16                                                     # px de arte por casilla (x2 en el juego)
def hexc(h): h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
def ramp(*hs): return np.array([hexc(h) for h in hs], dtype=np.uint8)
def periodic(n, seed, sig):                                # ruido suave que se repite cada n px (para bloques que encajan)
    r = rng(seed); v = sum(ndimage.gaussian_filter(r.random((n, n)), s, mode="wrap") * w for s, w in sig)
    return (v - v.min()) / (v.max() - v.min() + 1e-9)

# =============================== BLOQUES DE SUELO ===============================
P = 128                                                    # periodo: 8x8 casillas (menos repeticion a la vista)
def floor_panel(dark=1.0):
    fl = ramp("#33435a", "#3b4d64", "#465b74")[dither_levels(0.25 + periodic(P, 3, ((10, 1.0), (3, 0.3))) * 0.6, 3, 0.55)].copy()
    fl[:, 0] = fl[0, :] = hexc("#222d3a"); fl[1:, 1] = hexc("#3f556d"); fl[1, 1:] = hexc("#3f556d")       # juntas
    for g in (0, 64):                                                                                         # juntas y remaches cada 64 px
        fl[:, g] = hexc("#222d3a"); fl[g, :] = hexc("#222d3a"); fl[1:, g + 1] = hexc("#3f556d"); fl[g + 1, 1:] = hexc("#3f556d")
    for gx in (0, 64):
        for gy in (0, 64):
            for ox, oy in ((5, 5), (57, 5), (5, 57), (57, 57)):
                fl[gy + oy:gy + oy + 2, gx + ox:gx + ox + 2] = hexc("#7c95ab"); fl[gy + oy + 1, gx + ox + 1] = hexc("#3f556d")
    r = rng(21)
    for _ in range(26):                                                                                       # rayones
        x, y = int(r.integers(3, P - 6)), int(r.integers(3, P - 3)); fl[y, x:x + int(r.integers(2, 4))] = hexc("#2b394a")
    return (fl * dark).astype(np.uint8)
ROCK = ramp("#141b25", "#1c2531", "#26313f", "#33425a")[dither_levels(periodic(P, 1, ((9, 0.75), (2.5, 0.25))), 4, 0.8)]
FLOOR = floor_panel()
def solid(c): t = np.zeros((A, A, 3), np.uint8); t[:] = hexc(c); return t
fy = np.mgrid[0:A, 0:A][0]; fx = np.mgrid[0:A, 0:A][1]
FACE = solid("#2c3a4a"); FACE[fy < 2] = hexc("#5b7186"); FACE[fy > A - 3] = hexc("#141b23"); FACE[(fy % 6) == 3] = hexc("#243140")
def backwall(x0):
    t = solid("#3d4b5c"); t[fy < 3] = hexc("#56677a"); t[fy > A - 4] = hexc("#1b232d"); t[((fx + x0) % 32) == 0] = hexc("#2c3846"); t[fy == 8] = hexc("#34414f")
    t[0:2] = (t[0:2] * 0.6).astype(np.uint8); return t                                                       # sombra de la roca de arriba
HAZ = np.where((((fx + fy) // 4) % 2 == 0)[..., None], np.array(hexc("#e0b830"), np.uint8), np.array(hexc("#171b21"), np.uint8))
def stairs(first):
    t = np.zeros((A, A, 3), np.uint8)
    for k in range(4):
        c = ["#8aa1b3", "#6f8699", "#566c80", "#40556a"][k] if first else ["#40556a", "#34495c", "#2a3e50", "#20323f"][k]
        t[k * 4:k * 4 + 4] = hexc(c); t[k * 4] = hexc("#b7cad8" if first else "#566c80")
    return t
def stairs_side(t, left):
    t = t.copy()
    if left: t[:, 0:2] = hexc("#b7cad8")
    else: t[:, A - 2:] = hexc("#26323e")
    return t
CRAWLF = solid("#161d27")
# charcos: 4 calcomanias (manchas pixeladas con brillo), transparentes alrededor
def puddle(seed, q):
    r = rng(seed); v = ndimage.gaussian_filter(r.random((A, A)), 1.6)
    yy, xx = np.mgrid[0:A, 0:A]; cx, cy = r.uniform(6, 10, 2)
    v = v - 0.010 * ((xx - cx) ** 2 + (yy - cy) ** 2) / 4
    m = v > np.quantile(v, q); m = ndimage.binary_opening(m, iterations=1)
    t = np.zeros((A, A, 4), np.uint8); t[m] = hexc("#1d4658") + (255,)
    hi = m & ~np.roll(np.roll(m, 1, 0), 1, 1); t[hi] = hexc("#3d8296") + (255,)
    ys, xs = np.where(hi)
    if len(xs): t[ys[len(ys) // 2], xs[len(xs) // 2]] = hexc("#9fdfe6") + (255,)
    return t
PUDDLES = [puddle(s, q) for s, q in ((101, .80), (202, .72), (303, .86), (404, .76), (505, .9), (606, .7), (707, .83), (808, .78))]

# =============================== AUTOTILE DE PIEDRA ===============================
d1 = None
def stone_tex():                                           # adoquines que se repiten cada 16 px (cada cuarto de autotile encaja)
    n = A; r = rng(11); pts = r.random((3, 2)) * n
    yy, xx = np.mgrid[0:n, 0:n].astype(float); best = np.full((n, n), 1e9); sec = np.full((n, n), 1e9); idx = np.zeros((n, n), int)
    for i, (px, py) in enumerate(pts):
        for ox in (-n, 0, n):
            for oy in (-n, 0, n):
                dd = np.hypot(xx - px - ox, yy - py - oy); b = dd < best
                sec = np.where(b, best, np.minimum(sec, dd)); idx = np.where(b, i, idx); best = np.where(b, dd, best)
    STONE = ramp("#3b564e", "#4c6b61", "#5f8175", "#75998c")
    t = STONE[np.array([1, 2, 3])[idx]].copy(); t[(sec - best) < 1.3] = hexc("#1e2c28"); return t
STEX = stone_tex()
def stone_tile(shape):                                     # shape: mascara 16x16 de piedra -> RGBA con canto, labio, sombra y espuma
    t = np.zeros((A, A, 4), np.uint8); m = shape
    t[m, :3] = STEX[m]; t[m, 3] = 255
    up = np.roll(m, 1, 0); up[0] = True; dn = np.roll(m, -1, 0); dn[-1] = True
    lf = np.roll(m, 1, 1); lf[:, 0] = True
    t[m & ~up, :3] = hexc("#8db0a2")                                                   # canto iluminado
    t[m & ~lf, :3] = np.minimum(t[m & ~lf, :3], hexc("#6e9184"))
    lip = m & ~np.roll(dn, -1, 0); t[lip, :3] = hexc("#2a3d37"); t[m & ~dn, :3] = hexc("#172320")
    cast = (np.roll(m, 1, 0) | np.roll(m, 2, 0)) & ~m; cast[0:2] &= False
    t[cast] = (12, 40, 50, 120)
    ring = (np.roll(m, 1, 1) | np.roll(m, -1, 1) | np.roll(m, -1, 0)) & ~m & ~cast
    ring[:, 0] &= ~np.roll(m, -1, 1)[:, 0]; ring[:, -1] &= ~np.roll(m, 1, 1)[:, -1]
    t[ring] = (200, 242, 242, 190)
    return t
def rr_mask(x0, y0, x1, y1, rad):                          # rectangulo redondeado (incluye x1, y1)
    im = Image.new("L", (A * 3, A * 4), 0); ImageDraw.Draw(im).rounded_rectangle((x0, y0, x1, y1), rad, fill=255); return np.asarray(im) > 0
def stone_sheet():
    sh = np.zeros((A * 4, A * 3, 4), np.uint8)
    # bloque 3x3 (filas 1-3): forma con margen arriba/izq./der. de 1 px y abajo de 4 (labio + sombra)
    m = rr_mask(1, A + 1, 3 * A - 2, 4 * A - 5, 5)
    for r in range(3):
        for c in range(3):
            s = m[A + r * A:2 * A + r * A, c * A:c * A + A]
            # la sombra y la espuma se calculan por casilla: hay que ver los bordes de las casillas vecinas del bloque
            big = m[A:4 * A, 0:3 * A]
            tt = stone_tile_big(big)[r * A:r * A + A, c * A:c * A + A]
            sh[A + r * A:2 * A + r * A, c * A:c * A + A] = tt
    single = rr_mask(1, 1, A - 2, A - 5, 5)[0:A, 0:A]; sh[0:A, 0:A] = stone_tile(single)
    full = np.ones((A, A), bool); sh[0:A, A:2 * A] = stone_tile_big(np.ones((3 * A, 3 * A), bool))[A:2 * A, A:2 * A]
    sh[0:A, 2 * A:3 * A] = sh[0:A, A:2 * A]                                             # esquinas interiores: piedra entera
    return sh
def stone_tile_big(m):                                     # stone_tile sobre una mascara grande (sin envolver en los bordes)
    H_, W_ = m.shape; t = np.zeros((H_, W_, 4), np.uint8)
    pad = np.pad(m, 3, constant_values=False)
    tex = np.tile(STEX, (H_ // A + 1, W_ // A + 1, 1))[:H_, :W_]
    t[m, :3] = tex[m]; t[m, 3] = 255
    up = pad[2:-4, 3:-3]; dn = pad[4:-2, 3:-3]; dn2 = pad[5:-1, 3:-3]; lf = pad[3:-3, 2:-4]; rt = pad[3:-3, 4:-2]
    if H_ == W_ == 3 * A and m.all(): up = dn = dn2 = lf = rt = np.ones_like(m)       # interior puro
    t[m & ~up, :3] = hexc("#8db0a2")
    sel = m & ~lf; t[sel, :3] = np.minimum(t[sel, :3], hexc("#6e9184"))
    t[m & ~dn2, :3] = hexc("#2a3d37"); t[m & ~dn, :3] = hexc("#172320")
    cast = (pad[2:-4, 3:-3] | pad[1:-5, 3:-3]) & ~m
    if H_ == W_ == 3 * A and m.all(): cast[:] = False
    t[cast] = (12, 40, 50, 120)
    ring = (lf | rt | dn) & ~m & ~cast
    t[ring] = (200, 242, 242, 190)
    return t
STONE_SHEET = stone_sheet()

# =============================== OBJETOS (capa de arriba, RGBA) ===============================
AW, AH = W * A, H * A
obj = Image.new("RGBA", (AW, AH), (0, 0, 0, 0)); d = ImageDraw.Draw(obj)
def C(c): return (hexc(c) + (255,)) if isinstance(c, str) else c
def R(x0, y0, x1, y1, c): d.rectangle((x0, y0, x1 - 1, y1 - 1), fill=C(c))
def O(x0, y0, x1, y1, c): d.rectangle((x0, y0, x1 - 1, y1 - 1), outline=C(c))
def L(x0, y0, x1, y1, c, w=1): d.line((x0, y0, x1, y1), fill=C(c), width=w)
def Pt(x, y, c): d.point((x, y), fill=C(c))
def cellmask(cl):
    m = np.zeros((AH, AW), bool)
    for x, y in cl: m[y * A:(y + 1) * A, x * A:(x + 1) * A] = True
    return m
# sombras (se pintan antes que los objetos, solo donde no habra objeto)
shadow = np.zeros((AH, AW), bool)
def shadow_of(cl, off):
    global shadow
    m = cellmask(cl); shadow |= np.roll(np.roll(m, off[1], 0), off[0], 1) & ~m
shadow_of([(x, y) for x0, w, rt, ft, fb in CONT for x in range(x0, x0 + w) for y in range(rt, fb + 1)], (3, 4))
shadow_of([(x, y) for x0, y0, x1, y1 in BULKHEADS for x in range(x0, x1 + 1) for y in range(y0, y1 + 1)], (3, 4))
shadow_of([(JBOX[0] + i, JBOX[1] + j) for i in range(JBOX[2]) for j in range(JBOX[3])], (2, 3))
shadow_of([(x + i, y + j) for x, y, w, h in CRATES for i in range(w) for j in range(h)], (3, 4))
shadow_of([(x, y) for x0, x1, y in FENCE_H for x in range(x0, x1 + 1)], (1, 4)); shadow_of([(x, y) for x, y0, y1 in FENCE_V for y in range(y0, y1 + 1)], (3, 0))
sh_img = Image.new("L", (AW, AH), 0); sd = ImageDraw.Draw(sh_img)
for x, y, w, h, _ in DRUMS: sd.ellipse((x * A + 3, (y + h) * A - 7, (x + w) * A + 1, (y + h) * A + 2), fill=255)
shadow |= np.asarray(sh_img) > 0
water_m = cellmask([(x, y) for y in range(H) for x in range(W) if cls[y][x] in ("water", "stone")])
shadow &= ~water_m
a = np.asarray(obj).copy(); a[shadow] = (0, 0, 0, 97); obj = Image.fromarray(a); d = ImageDraw.Draw(obj)

def container(x0, y0, w, rh, fh):
    px, py, wp = x0 * A, y0 * A, w * A
    R(px, py, px + wp, py + rh * A, "#1d2632"); O(px, py, px + wp, py + rh * A, "#0e131a")
    R(px + 1, py + 1, px + wp - 1, py + 2, "#33465b"); R(px + 1, py + 1, px + 2, py + rh * A - 1, "#2a3a4c")
    for sx in range(px + 32, px + wp, 32): R(sx, py + 2, sx + 1, py + rh * A - 2, "#121922")
    R(px + 4, py + 6, px + 12, py + 8, "#141b24"); R(px + wp - 12, py + 6, px + wp - 4, py + 8, "#141b24")
    fy_ = py + rh * A
    R(px, fy_, px + wp, fy_ + 2, "#6d8598"); R(px, fy_ + 2, px + wp, fy_ + fh * A, "#9ab3c2")
    for xx in range(px, px + wp, 2): R(xx, fy_ + 2, xx + 1, fy_ + fh * A - 1, "#87a0b0")
    for row in range(fh):
        ry = fy_ + row * A
        for cx in range(px, px + wp - 31, 32):                     # paneles alineados a la rejilla (pares de casillas que se repiten)
            R(cx + 2, ry + 3 if row == 0 else ry + 2, cx + 30, ry + A - 2, "#a7bfce"); O(cx + 2, ry + 3 if row == 0 else ry + 2, cx + 30, ry + A - 2, "#4a5f70")
            R(cx + 15, ry + 3 if row == 0 else ry + 2, cx + 17, ry + A - 2, "#5a7183")
            for rx in (cx + 6, cx + 10, cx + 21, cx + 25): R(rx, ry + 4 if row == 0 else ry + 3, rx + 1, ry + A - 3, "#3c4e5d")
            R(cx + 13, ry + 7, cx + 14, ry + 9, "#22303b"); R(cx + 18, ry + 7, cx + 19, ry + 9, "#22303b")
        R(px, ry + A - 1, px + wp, ry + A, "#4d6373")
    R(px, fy_ + fh * A - 2, px + wp, fy_ + fh * A, "#26333e"); R(px + wp - 1, fy_, px + wp, fy_ + fh * A, "#5f7789")
    O(px, py, px + wp, fy_ + fh * A, "#0e131a")
for x0, w, rt, ft, fb in CONT: container(x0, rt, w, ft - rt, fb - ft + 1)
for x, y, w, h in CRATES + [FORKLIFT]:
    px, py, pw, ph = x * A, y * A, w * A, h * A; top = max(6, ph // 4)
    R(px + 1, py + 1, px + pw - 1, py + top, "#dcb07a"); R(px + 1, py + top, px + pw - 1, py + ph - 1, "#b98b54")
    L(px + 1, py + top, px + pw - 2, py + top, "#f0cc96"); R(px + 1, py + top, px + 3, py + ph - 1, "#d1a06a"); R(px + pw - 4, py + top, px + pw - 1, py + ph - 1, "#94683a")
    for lx in range(px + 7, px + pw - 4, 7): R(lx, py + top + 1, lx + 1, py + ph - 2, "#8a6338")
    for ly in (py + top + (ph - top) // 3, py + top + 2 * (ph - top) // 3): R(px + 1, ly, px + pw - 1, ly + 1, "#8a6338")
    L(px + 2, py + top + 2, px + pw - 3, py + ph - 3, "#9c7444"); L(px + pw - 3, py + top + 2, px + 2, py + ph - 3, "#9c7444")
    for lx in range(px + 5, px + pw - 3, 8): R(lx, py + 3, lx + 1, py + top - 1, "#c29562")
    O(px + 1, py + 1, px + pw - 1, py + ph - 1, "#4d341d")
DR = {"green": ("#4f7c47", "#72a862", "#345a33", "#223a25"), "red": ("#b04836", "#d8664e", "#7d2e24", "#4a1a14")}
for x, y, w, h, colr in DRUMS:
    b, hl, sh, ol = (C(c) for c in DR[colr])
    x0, x1 = x * A + 2, (x + w) * A - 3; top, bot = y * A + 4, (y + h) * A - 2; eh = max(6, (x1 - x0) // 3)
    d.ellipse((x0, bot - eh, x1, bot), fill=b); d.rectangle((x0, top + eh // 2, x1, bot - eh // 2), fill=b)
    d.rectangle((x0 + 2, top + eh // 2, x0 + 5, bot - 2), fill=hl); d.rectangle((x1 - 4, top + eh // 2, x1, bot - eh // 2), fill=sh)
    for k in (1, 2): yy_ = top + eh // 2 + (bot - top - eh) * k // 3; d.arc((x0, yy_ - eh // 2, x1, yy_ + eh // 2), 0, 180, fill=sh)
    d.line((x0, top + eh // 2, x0, bot - eh // 2), fill=ol); d.line((x1, top + eh // 2, x1, bot - eh // 2), fill=ol)
    d.arc((x0, bot - eh, x1, bot), 0, 180, fill=ol); d.ellipse((x0, top, x1, top + eh), fill=hl, outline=ol)
    d.ellipse((x0 + 5, top + 2, x0 + 11, top + eh - 2), fill=sh); d.ellipse((x1 - 9, top + 3, x1 - 5, top + eh - 3), fill=(230, 230, 210, 255))
RL, RD = "#b9cfdc", "#4f6577"
for x0, x1, y in FENCE_H:
    for rr in (7, 11): L(x0 * A, y * A + rr, (x1 + 1) * A - 1, y * A + rr, RL); L(x0 * A, y * A + rr + 1, (x1 + 1) * A - 1, y * A + rr + 1, RD)
    for px in range(x0 * A + 1, (x1 + 1) * A, A): R(px, y * A + 5, px + 2, y * A + 13, "#7d94a5"); Pt(px, y * A + 4, RL); Pt(px + 1, y * A + 4, RL)
for x, y0, y1 in FENCE_V:
    for cc in (6, 10): L(x * A + cc, y0 * A, x * A + cc, (y1 + 1) * A - 1, RL); L(x * A + cc + 1, y0 * A, x * A + cc + 1, (y1 + 1) * A - 1, RD)
    for py in range(y0 * A + 1, (y1 + 1) * A, A): R(x * A + 5, py, x * A + 12, py + 2, "#7d94a5")
# torre de celosia y railes del ascensor
lx0, ly0, lx1, ly1 = LATTICE; LX0, LX1, LH = lx0 * A, (lx1 + 1) * A, (ly1 + 1) * A
R(LX0, 0, LX1, LH, "#06090e")
for bx in (LX0, LX1 - 6): R(bx, 0, bx + 6, LH, "#3d4b5a"); R(bx + 1, 0, bx + 2, LH, "#7e93a5"); R(bx + 5, 0, bx + 6, LH, "#222c37")
ncol = (lx1 - lx0 + 1) - 1; cw = (LX1 - LX0 - 12) // ncol
for row in range(ly1 + 1):
    for k in range(ncol):
        x0 = LX0 + 6 + k * cw; y0 = row * A
        L(x0, y0, x0 + cw, y0 + A, "#7b8fa1", 2); L(x0 + cw, y0, x0, y0 + A, "#5f7386", 2)
    L(LX0 + 6, row * A, LX1 - 6, row * A, "#98adbd", 2)
gx0, gx1, gy = GATE[0] * A, (GATE[1] + 1) * A, GATE[2] * A
for bx in (gx0 + 1, gx0 + (gx1 - gx0) - 5):
    R(bx, 0, bx + 4, gy, "#3d4b5a"); L(bx + 1, 0, bx + 1, gy - 1, "#8ea3b4"); L(bx + 3, 0, bx + 3, gy - 1, "#1c242d")
    for yy in range(4, gy, 12): R(bx - 1, yy, bx + 5, yy + 2, "#56677a")
px_, py_ = PANEL[0] * A, PANEL[1] * A
R(px_ + 4, py_ + 3, px_ + 12, py_ + 13, "#26323e"); O(px_ + 4, py_ + 3, px_ + 12, py_ + 13, "#93a9ba"); R(px_ + 6, py_ + 5, px_ + 10, py_ + 8, "#46e084"); R(px_ + 6, py_ + 10, px_ + 10, py_ + 12, "#e35548")
for x0, y0, x1, y1 in BULKHEADS:
    px0, py0, px1, py1 = x0 * A, y0 * A, (x1 + 1) * A, (y1 + 1) * A
    R(px0, py0, px1, py1 - A, "#3b4a5c"); R(px0, py0, px1, py0 + 2, "#6d8296")
    for k in range(px0 + 8, px1, 16): R(k, py0 + 3, k + 1, py1 - A - 2, "#2c3848")        # nervios cada casilla (se repite)
    R(px0, py1 - A, px1, py1, "#26303d"); R(px0, py1 - A, px1, py1 - A + 3, "#d07a34"); R(px0, py1 - A + 3, px1, py1 - A + 4, "#6b3a18")
    for k in range(px0 + 3, px1 - 4, 8): R(k, py1 - A + 7, k + 5, py1 - 3, "#1b232d")
    O(px0, py0, px1, py1, "#0e131a")
tx0, tx1, ty = PIPE[0] * A, (PIPE[1] + 1) * A, PIPE[2] * A
R(tx0, ty + 3, tx1, ty + 13, "#6c7f90"); R(tx0, ty + 3, tx1, ty + 5, "#a5b8c6"); R(tx0, ty + 11, tx1, ty + 13, "#36424f")
for k in range(tx0 + 6, tx1, 16): R(k, ty + 2, k + 3, ty + 14, "#4d5d6c")
if JBOX[2]:
    jx, jy, jw, jh = JBOX[0] * A, JBOX[1] * A, JBOX[2] * A, JBOX[3] * A
    R(jx + 2, jy, jx + jw - 2, jy + 10, "#5b7186"); R(jx + 2, jy + 10, jx + jw - 2, jy + jh - 2, "#3e4f63"); O(jx + 2, jy, jx + jw - 2, jy + jh - 2, "#0e131a")
    L(jx + 3, jy + 1, jx + jw - 4, jy + 1, "#8ea5ba")
    for k in range(3): R(jx + 6, jy + 16 + k * 8, jx + jw - 6, jy + 19 + k * 8, "#2a3644")
    R(jx + jw - 10, jy + 14, jx + jw - 6, jy + 17, "#e0b830"); Pt(jx + 6, jy + 13, "#46e084")
OBJ = np.asarray(obj)

# pared de la balsa (bloques de suelo: liso, poste, lampara izq./der., hueco de salto)
POOL = Image.new("RGB", (W * A, A), (0, 0, 0)); pd_ = ImageDraw.Draw(POOL)
def PR(x0, y0, x1, y1, c): pd_.rectangle((x0, y0, x1 - 1, y1 - 1), fill=hexc(c))
for x in range(POOLWALL[0], POOLWALL[1] + 1):
    px = x * A
    if (x, POOLWALL[2]) in LEDGE:
        PR(px, 0, px + A, A, "#3b4d64"); PR(px, A - 5, px + A, A, "#1a222c")
        for k in range(px, px + A, 4): PR(k, A - 7, k + 2, A - 5, "#e0b830")
        continue
    PR(px, 0, px + A, A, "#2a3644"); PR(px, A - 3, px + A, A, "#141b23")
    PR(px, 1, px + A, 2, "#d07a34"); PR(px, 5, px + A, 6, "#d07a34"); PR(px, 2, px + A, 3, "#6b3a18")
    if x % 3 == 0 or (x + 1, POOLWALL[2]) in LEDGE or (x - 1, POOLWALL[2]) in LEDGE: PR(px + 7, 0, px + 9, 8, "#a85e28")
for lx in LAMPS:
    PR(lx * A + 2, 8, lx * A + 14, 12, "#c2f8f4"); pd_.rectangle((lx * A + 2, 8, lx * A + 13, 11), outline=hexc("#3a4c5c"))
    for gx in range(lx * A - 2, lx * A + 18):
        for gy2 in range(6, 15):
            if (gx + gy2) % 2 == 0 and not (lx * A + 2 <= gx < lx * A + 14 and 8 <= gy2 < 12): pd_.point((gx, gy2), fill=hexc("#3c7a86"))
POOLA = np.asarray(POOL)

# estructuras de gatear (capa 2, con prioridad por fila)
ov = Image.new("RGBA", (AW, AH), (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
for rk in RACKS:
    rx, ry, rw, rh = rk[0] * A, rk[1] * A, rk[2] * A, rk[3] * A
    od.rectangle((rx, ry - 4, rx + rw - 1, ry + rh - 10), fill=hexc("#465a70") + (255,))
    od.line((rx, ry - 4, rx + rw - 1, ry - 4), fill=hexc("#8ea5ba") + (255,)); od.line((rx, ry - 3, rx, ry + rh - 10), fill=hexc("#6d8296") + (255,))
    for k in range(rx + 6, rx + rw - 4, 8): od.line((k, ry, k, ry + rh - 12), fill=hexc("#34455a") + (255,))
    od.rectangle((rx, ry + rh - 10, rx + rw - 1, ry + rh - 6), fill=hexc("#26323e") + (255,))
    for lx_ in (rx, rx + rw // 2 - 1, rx + rw - 3): od.rectangle((lx_, ry + rh - 10, lx_ + 2, ry + rh - 1), fill=hexc("#34455a") + (255,))
OV = np.asarray(ov)

# =============================== ATRIBUTOS POR CASILLA (igual que el muelle actual) ===============================
def cell_attr(x, y):
    c = cls[y][x]
    if (x, y) in CRAWL: return (0, 0, 18)
    if c == "ledge": return (0x01, 0, 1)
    if (x, y) in blocked_obj or c not in ("floor", "gate", "water", "stairs"): return (15, 0, 0)
    if c == "water": return (15, 0, 16) if y >= 56 else (0, 0, 16)       # agua honda: no se pisa (tampoco bajo la orilla)
    bits = 0
    if c == "floor":
        for dx, dy, bit in ((0, 1, 0x01), (-1, 0, 0x02), (1, 0, 0x04), (0, -1, 0x08)):
            nx, ny = x + dx, y + dy
            if 0 <= nx < W and 0 <= ny < H and cls[ny][nx] == "water": bits |= bit
    return (bits, 0, 0)

# =============================== TILESET: paleta de bloques + estampas ===============================
tiles, attrs, index = [], [], {}
def add(t, at):                                            # t: 16x16 RGB o RGBA de arte -> indice de tile (deduplicado)
    if t.shape[2] == 3: t = np.dstack([t, np.full((A, A), 255, np.uint8)])
    if not t[..., 3].any(): return -1
    k = (t.tobytes(), tuple(at))
    if k not in index: index[k] = len(tiles); tiles.append(t); attrs.append(tuple(at))
    return index[k]
# paleta ordenada para el editor: suelo 4x4 | roca 4x4, luego el resto
for r in range(8):
    for c in range(8): add(FLOOR[r * A:(r + 1) * A, c * A:(c + 1) * A], (0, 0, 0))
for r in range(8):
    for c in range(8): add(ROCK[r * A:(r + 1) * A, c * A:(c + 1) * A], (15, 0, 0))
BLOCK = {"face": add(FACE, (15, 0, 0)), "wall0": add(backwall(0), (15, 0, 0)), "wall1": add(backwall(16), (15, 0, 0)),
         "haz": add(HAZ, (0, 0, 0)), "crawl": add(CRAWLF, (0, 0, 18)), "gate": add(solid("#0a0e13"), (0, 0, 0)),
         "gatetop": add(solid("#0a0e13"), (15, 0, 0))}
for i, p in enumerate(PUDDLES): BLOCK[f"pud{i}"] = add(p, (0, 0, 0))

layers = [[[-1] * W for _ in range(H)] for _ in range(3)]  # -1 vacio; >=0 tile del tileset; ("w"/"dw"/"st", patron) autotile
def is_water(x, y): return not (0 <= x < W and 0 <= y < H) or cls[y][x] in ("water", "stone")
for y in range(H):
    for x in range(W):
        c = cls[y][x]; at = cell_attr(x, y)
        if c in ("water", "stone"): layers[0][y][x] = ("dw" if y >= 56 else "w", None)
        elif c == "rock" or c == "lattice": layers[0][y][x] = add(ROCK[(y % 8) * A:(y % 8 + 1) * A, (x % 8) * A:(x % 8 + 1) * A], (15, 0, 0))
        elif (x, y) in CRAWL: layers[0][y][x] = BLOCK["crawl"]
        elif (x, y) in HAZARD: layers[0][y][x] = add(HAZ, at)
        elif c in ("floor", "bulk"):
            layers[0][y][x] = add(FLOOR[(y % 8) * A:(y % 8 + 1) * A, (x % 8) * A:(x % 8 + 1) * A], at)
        elif c in ("backwall", "panel"): layers[0][y][x] = BLOCK["wall%d" % (x % 2)]
        elif c == "face": layers[0][y][x] = BLOCK["face"]
        elif c == "gate": layers[0][y][x] = BLOCK["gate"]
        elif c == "gate_top": layers[0][y][x] = BLOCK["gatetop"]
        elif c == "stairs":
            first = y == min(yy for _, yy in STAIRS); t = stairs(first)
            if x == min(xx for xx, _ in STAIRS): t = stairs_side(t, True)
            if x == max(xx for xx, _ in STAIRS): t = stairs_side(t, False)
            layers[0][y][x] = add(t, at)
        elif c in ("poolwall", "ledge"): layers[0][y][x] = add(POOLA[:, x * A:(x + 1) * A], at)
# piedra de la orilla: textura de cantos que se repite cada 64 px; el borde irregular invade el agua y la roca
def pvoronoi(n, cells_, seed):
    r = rng(seed); k = n / cells_
    pts = [((i + 0.15 + r.random() * 0.7) * k, (j + 0.15 + r.random() * 0.7) * k) for i in range(cells_) for j in range(cells_)]
    yy, xx = np.mgrid[0:n, 0:n].astype(float); d1_ = np.full((n, n), 1e9); d2_ = np.full((n, n), 1e9); sid = np.zeros((n, n)); bx = np.zeros((n, n)); by = np.zeros((n, n))
    for i, (px, py) in enumerate(pts):
        for ox in (-n, 0, n):
            for oy in (-n, 0, n):
                dd = np.hypot(xx - px - ox, yy - py - oy); b = dd < d1_
                d2_ = np.where(b, d1_, np.minimum(d2_, dd)); sid = np.where(b, i, sid); bx = np.where(b, px + ox, bx); by = np.where(b, py + oy, by); d1_ = np.where(b, dd, d1_)
    return d1_, d2_, sid, bx, by
v1, v2, sid, bx, by = pvoronoi(64, 6, 9)
hsh = (np.sin(sid * 12.9898) * 43758.5453) % 1.0
rel = (np.arange(64)[None, :] - bx) + (np.arange(64)[:, None] - by)
st64 = ramp("#3b564e", "#4c6b61", "#5f8175", "#75998c")[np.where(rel < -3.0, 3, np.where(rel > 3.5, 0, np.where(hsh < 0.5, 1, 2)))]
st64[(v2 - v1) < 1.3] = hexc("#1e2c28")
STT = np.tile(st64, (AH // 64 + 1, AW // 64 + 1, 1))[:AH, :AW]
def cm(names): return cellmask([(x, y) for y in range(H) for x in range(W) if cls[y][x] in names])
S = cm(("stone",)).astype(float); nz = np.tile(periodic(64, 31, ((2.5, 1.0),)), (AH // 64 + 1, AW // 64 + 1))[:AH, :AW]
Sb = S > 0.5; into_soft = cm(("water", "rock"))
gb = lambda m, r: ndimage.gaussian_filter(m, r)
ragged = Sb | (((gb(S, 3.5) + (nz - 0.5) * 0.45) > 0.24) & into_soft)
ragged = ndimage.median_filter(ragged.astype(np.uint8), 5).astype(bool) | Sb
below = np.roll(ragged, -1, 0); above = np.roll(ragged, 1, 0)
st = STT.copy()
st[ragged & ~np.roll(ragged, -2, 0)] = hexc("#2a3d37"); st[ragged & ~below] = hexc("#172320")
st[ragged & ~above] = hexc("#8db0a2")
lft = ragged & ~np.roll(ragged, 1, 1); st[lft] = np.minimum(st[lft], hexc("#6e9184"))
cast = (np.roll(ragged, 3, 0) | np.roll(np.roll(ragged, 2, 0), 1, 1)) & ~ragged
wat = cm(("water",)); ring = (np.roll(ragged, 1, 1) | np.roll(ragged, -1, 1) | np.roll(ragged, -1, 0)) & ~ragged & ~cast & wat
STL = np.zeros((AH, AW, 4), np.uint8); STL[ragged, :3] = st[ragged]; STL[ragged, 3] = 255
STL[cast & wat] = (12, 40, 50, 120); STL[cast & ~wat & ~ragged & cm(("rock",))] = (0, 0, 0, 97); STL[ring] = (200, 242, 242, 190)
for y in range(H):
    for x in range(W):
        t = STL[y * A:(y + 1) * A, x * A:(x + 1) * A]
        if t[..., 3].any(): layers[1][y][x] = add(t, cell_attr(x, y))
# charcos: donde el ruido de siempre deja charco (y la casilla no tiene nada encima ni limita con agua)
from paintlib import fbm
pm = fbm(AH, AW, 7, 16, 3) > 0.78
cov = pm.reshape(H, A, W, A).mean(axis=(1, 3))
puddles = []
for y in range(H):
    for x in range(W):
        if cov[y, x] >= 0.06 and cls[y][x] == "floor" and (x, y) not in blocked_obj and (x, y) not in CRAWL and (x, y) not in HAZARD \
           and cell_attr(x, y) == (0, 0, 0) and not OBJ[y * A:(y + 1) * A, x * A:(x + 1) * A, 3].any():
            layers[1][y][x] = add(PUDDLES[(x * 7 + y * 13) % len(PUDDLES)], (0, 0, 0)); puddles.append([x, y])
# estampas: estructuras de gatear (capa 2, prioridad por fila) y objetos (capa 3)
for y in range(H):
    for x in range(W):
        t = OV[y * A:(y + 1) * A, x * A:(x + 1) * A]
        if t[..., 3].any():
            pr = 1
            for rk in RACKS:
                if rk[0] <= x < rk[0] + rk[2] and rk[1] - 1 <= y < rk[1] + rk[3]: pr = rk[1] + rk[3] - y
            ca = cell_attr(x, y)
            layers[1][y][x] = add(t, (0 if cls[y][x] == "water" else ca[0], pr, 16 if cls[y][x] == "water" else (18 if (x, y) in CRAWL else ca[2])))
        t = OBJ[y * A:(y + 1) * A, x * A:(x + 1) * A]
        if t[..., 3].any(): layers[2][y][x] = add(t, cell_attr(x, y))
n_block = len(tiles)
# foso del ascensor (eventos): mismo dibujo que paint_dock (se importa la funcion pintando en una imagen aparte)
src = open("tools/paint_dock.py").read()
pit_src = src[src.index("def lift_frame"):src.index("def lift_rails")]
ns = {"hexc": hexc, "gx0": gx0, "gx1": gx1, "A": A}; exec(pit_src, ns)
pit_img = Image.new("RGBA", (gx1 - gx0 + 6, 2 * A), (0, 0, 0, 0)); ns["lift_pit"](ImageDraw.Draw(pit_img), 3, 0)
pa = np.asarray(pit_img.crop((3, 0, 3 + gx1 - gx0, 2 * A)))
pit = []
for j in range(2):
    for i in range(GATE[1] - GATE[0] + 1):
        t = pa[j * A:(j + 1) * A, i * A:(i + 1) * A]; tiles.append(t); attrs.append((15, 0, 0)); pit.append([GATE[0] + i, GATE[2] + j, len(tiles) - 1])

# =============================== GUARDAR ===============================
cols = 8; rows = (len(tiles) + cols - 1) // cols
ts = Image.new("RGBA", (cols * A, rows * A), (0, 0, 0, 0))
for i, t in enumerate(tiles): ts.paste(Image.fromarray(t, "RGBA"), ((i % cols) * A, (i // cols) * A))
ts = ts.resize((ts.width * 2, ts.height * 2), Image.NEAREST); ts.save(OUT + "Shadow Moses Dock Blocks.png")
Image.fromarray(STONE_SHEET).resize((96, 128), Image.NEAREST).save(OUT + "Dock stone.png")
enc = lambda v: v if isinstance(v, int) else v[0]
json.dump({"w": W, "h": H, "layers": [[[enc(v) for v in row] for row in L_] for L_ in layers], "attrs": attrs, "tiles": len(tiles),
           "pit": pit, "puddles": puddles, "tileset": "Shadow Moses Dock Blocks"}, open(OUT + "dock_blocks.json", "w"))

# =============================== VISTA PREVIA (16 px de arte; se amplia x2) ===============================
AUT = [list(map(int, re.findall(r"\d+", q))) for q in re.findall(r"\[\s*\d+,\s*\d+,\s*\d+,\s*\d+\]", open("tools/autotile.rb").read().split("QCLASS")[0])]
QC = {}
for c_, l in {"O": [1, 2, 7, 8, 13, 18, 43, 48], "C": [5, 6, 11, 12], "T": [14, 15, 16, 17], "L": [19, 25, 31, 37], "R": [24, 30, 36, 42], "B": [44, 45, 46, 47]}.items():
    for q in l: QC[q] = c_
for q in range(1, 49): QC.setdefault(q, "I")
def pattern(same):
    def k(a, b, dg, e, f): return ("I" if dg else "C") if a and b else e if a else f if b else "O"
    want = [k(same(-1, 0), same(0, -1), same(-1, -1), "T", "L"), k(same(1, 0), same(0, -1), same(1, -1), "T", "R"),
            k(same(-1, 0), same(0, 1), same(-1, 1), "B", "L"), k(same(1, 0), same(0, 1), same(1, 1), "B", "R")]
    return next(i for i, q in enumerate(AUT) if [QC[v] for v in q] == want)
def auto_tile(sheet, pat):                                 # sheet en arte (64x48 RGBA); cuartos de 8 px
    out = np.zeros((A, A, 4), np.uint8)
    for j, q in enumerate(AUT[pat]):
        q -= 1; sx, sy = (q % 6) * 8, (q // 6) * 8
        out[(j // 2) * 8:(j // 2) * 8 + 8, (j % 2) * 8:(j % 2) * 8 + 8] = sheet[sy:sy + 8, sx:sx + 8]
    return out
def load_auto(name):
    im = np.asarray(Image.open(f"game/Graphics/Autotiles/{name}.png").convert("RGBA"))[:128, :96]
    return im[::2, ::2]
WS, DWS = load_auto("Dock water"), load_auto("Dock deep water")
def stone_same(x, y): return not (0 <= x < W and 0 <= y < H) or cls[y][x] != "water"
prev = np.zeros((AH, AW, 4), np.uint8); prev[..., 3] = 255
def blit(t, x, y):
    dst = prev[y * A:(y + 1) * A, x * A:(x + 1) * A]; al = t[..., 3:4] / 255.0
    dst[..., :3] = (t[..., :3] * al + dst[..., :3] * (1 - al)).astype(np.uint8)
for li in range(3):
    for y in range(H):
        for x in range(W):
            v = layers[li][y][x]
            if v == -1: continue
            if isinstance(v, tuple):
                if v[0] in ("w", "dw"): blit(auto_tile(DWS if v[0] == "dw" else WS, pattern(lambda dx, dy: is_water(x + dx, y + dy))), x, y)
                else: blit(auto_tile(STONE_SHEET, pattern(lambda dx, dy: stone_same(x + dx, y + dy))), x, y)
            else: blit(tiles[v], x, y)
for x, y, t in pit: blit(tiles[t], x, y)
Image.fromarray(prev).resize((AW * 2, AH * 2), Image.NEAREST).save(OUT + "preview.png")
print(f"bloques: {n_block} tiles (+{len(pit)} del foso) frente a 1382 del muelle pintado; charcos: {len(puddles)}")
