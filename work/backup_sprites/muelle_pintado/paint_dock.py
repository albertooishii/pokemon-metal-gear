#!/usr/bin/env python3
"""Pinta el Muelle en PIXEL ART (16 px por tile, escalado x2 nearest = pixel gordo como los sprites de Pokemon) y lo corta en
tiles unicos de 32 px. El agua NO va aqui: es un autotile animado (tools/water_autotile.py).
Salida: game/Graphics/Tilesets/Shadow Moses Dock.png, tools/baked/dock.json, work/dock_paint.png"""
import sys, json
sys.path.insert(0, "tools")
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from paintlib import fbm, voronoi_full, dither_levels, slice_unique, rng, blur
from layout_dock import *

A = 16                                   # px de arte por tile
AW, AH = W * A, H * A
def hexc(h): h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
def ramp(*hs): return np.array([hexc(h) for h in hs], dtype=np.uint8)
img = Image.new("RGB", (AW, AH), (0, 0, 0)); d = ImageDraw.Draw(img)
def R(x0, y0, x1, y1, c): d.rectangle((x0, y0, x1 - 1, y1 - 1), fill=hexc(c) if isinstance(c, str) else c)
def O(x0, y0, x1, y1, c): d.rectangle((x0, y0, x1 - 1, y1 - 1), outline=hexc(c))
def L(x0, y0, x1, y1, c, w=1): d.line((x0, y0, x1, y1), fill=hexc(c), width=w)
def P(x, y, c): d.point((x, y), fill=hexc(c))
def cellmask(cells):
    m = np.zeros((AH, AW), bool)
    for x, y in cells: m[y * A:(y + 1) * A, x * A:(x + 1) * A] = True
    return m
def paint_arr(mask, arr): a = np.asarray(img).copy(); a[mask] = arr[mask]; return Image.fromarray(a)
def darken(mask, k):
    global img, d
    a = np.asarray(img).astype(float); a[mask] *= k; img = Image.fromarray(a.astype("uint8")); d = ImageDraw.Draw(img)
def cells(name): return cellmask([(x, y) for y in range(H) for x in range(W) if cls[y][x] == name])

# ---------- roca de fondo (4 tonos con dither) ----------
ROCK = ramp("#141b25", "#1c2531", "#26313f", "#33425a")
v = fbm(AH, AW, 1, 22, 3) * 0.75 + fbm(AH, AW, 2, 6, 2) * 0.25
img = Image.fromarray(ROCK[dither_levels(v, 4, 0.8)]); d = ImageDraw.Draw(img)

# ---------- suelo metalico ----------
FLOOR = ramp("#33435a", "#3b4d64", "#465b74")
fm = cells("floor"); v = fbm(AH, AW, 3, 40, 3)
fl = FLOOR[dither_levels(0.25 + v * 0.6, 3, 0.55)]
img = paint_arr(fm, fl); d = ImageDraw.Draw(img)
PAN = 64; SEAM, SEAMH = "#222d3a", "#56708a"
mask_seam = np.zeros((AH, AW), int)
for gx in range(0, AW, PAN): mask_seam[:, gx] = 1; mask_seam[:, min(gx + 1, AW - 1)] = 2
for gy in range(0, AH, PAN): mask_seam[gy, :] = 1; mask_seam[min(gy + 1, AH - 1), :] = 2
a = np.asarray(img).copy(); a[(mask_seam == 1) & fm] = hexc(SEAM); a[(mask_seam == 2) & fm] = hexc("#3f556d"); img = Image.fromarray(a); d = ImageDraw.Draw(img)
r_ = rng(21)
for gx in range(0, AW, PAN):                                 # remaches
    for gy in range(0, AH, PAN):
        for ox, oy in ((5, 5), (PAN - 7, 5), (5, PAN - 7), (PAN - 7, PAN - 7)):
            x, y = gx + ox, gy + oy
            if x + 2 < AW and y + 2 < AH and fm[y, x]: R(x, y, x + 2, y + 2, "#7c95ab"); P(x + 1, y + 1, "#3f556d")
for _ in range(90):                                           # rayones
    x, y = int(r_.integers(0, AW - 4)), int(r_.integers(0, AH - 2))
    if fm[y, x]: L(x, y, x + int(r_.integers(1, 4)), y, "#2b394a")
# charcos en pixel art
pm = (fbm(AH, AW, 7, 16, 3) > 0.78) & fm
blockedm = cellmask(list(blocked_obj)); pm &= ~blockedm
import json                                                   # casillas con charco (>= 1/4 cubierta): hacen ruido al pisarlas
cov = pm.reshape(H, A, W, A).mean(axis=(1, 3))
json.dump({"76": [[int(x), int(y)] for y, x in zip(*np.where(cov >= 0.25))]}, open("game/Data/mg_puddles.json", "w"))
a = np.asarray(img).copy(); a[pm] = hexc("#1d4658")
hi = pm & ~np.roll(np.roll(pm, 1, 0), 1, 1); a[hi] = hexc("#3d8296"); img = Image.fromarray(a); d = ImageDraw.Draw(img)
ys, xs = np.where(hi)
for i in range(0, len(xs), 23): P(int(xs[i]), int(ys[i]), "#9fdfe6")
# franjas de peligro
for x, y in HAZARD:
    for yy in range(y * A, (y + 1) * A):
        for xx in range(x * A, (x + 1) * A): P(xx, yy, "#e0b830" if ((xx + yy) // 4) % 2 == 0 else "#171b21")
# ---------- caras de desnivel (plataforma -> cornisa baja -> agua) ----------
face = cells("face")
fy = np.mgrid[0:AH, 0:AW][0] % A
fc = np.zeros((AH, AW, 3), np.uint8); fc[:] = hexc("#2c3a4a"); fc[fy < 2] = hexc("#5b7186"); fc[fy > A - 3] = hexc("#141b23"); fc[(fy % 6) == 3] = hexc("#243140")
img = paint_arr(face, fc); d = ImageDraw.Draw(img)
# ---------- pared del fondo (hormigon) con la torre empotrada y el panel colgado ----------
bw = cells("backwall") | cells("panel")
wc = np.zeros((AH, AW, 3), np.uint8); wc[:] = hexc("#3d4b5c")
wx = np.mgrid[0:AH, 0:AW][1]
wc[fy < 3] = hexc("#56677a"); wc[fy > A - 4] = hexc("#1b232d"); wc[(wx % 32) == 0] = hexc("#2c3846"); wc[(fy == 8)] = hexc("#34414f")
img = paint_arr(bw, wc); d = ImageDraw.Draw(img)
darken(np.roll(bw, -2, 0) & ~bw & cells("rock"), 0.6)                         # sombra de la roca sobre la pared
# ---------- piedra (borde irregular; lo que invade el agua va a la capa superpuesta) ----------
S = cells("stone").astype(float)
wcell = cells("water")
nz = fbm(AH, AW, 31, 5, 2)
Sb = S > 0.5
def clean(m): return np.asarray(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.MedianFilter(5))) > 127
into_soft = wcell | cells("rock")                                   # hacia el agua/roca: redondea los escalones
into_hard = cells("floor") & ~cellmask(list(blocked_obj))           # hacia el suelo transitable: solo unos px
ragged = Sb | (((blur(S, 7.0) + (nz - 0.5) * 0.45) > 0.24) & into_soft) | (((blur(S, 2.0) + (nz - 0.5) * 0.9) > 0.5) & into_hard)
ragged = clean(ragged) | Sb
d1, d2, sid, sx_, sy_ = voronoi_full(AH, AW, 11, 9)
hsh = (np.sin(sid * 12.9898) * 43758.5453) % 1.0
STONE = ramp("#3b564e", "#4c6b61", "#5f8175", "#75998c")
rel = (np.arange(AW)[None, :] - sx_) + (np.arange(AH)[:, None] - sy_)
tone = np.where(rel < -3.0, 3, np.where(rel > 3.5, 0, np.where(hsh < 0.5, 1, 2)))
st = STONE[tone]; st[(d2 - d1) < 1.3] = hexc("#1e2c28")
below = np.roll(ragged, -1, 0); above = np.roll(ragged, 1, 0)
lip = ragged & ~np.roll(ragged, -2, 0)                              # cara vertical (2 px) en el borde inferior
st[lip] = hexc("#2a3d37"); st[ragged & ~below] = hexc("#172320")
st[ragged & ~above] = hexc("#8db0a2")                               # canto iluminado arriba
st[ragged & ~np.roll(ragged, 1, 1)] = np.minimum(st[ragged & ~np.roll(ragged, 1, 1)], hexc("#6e9184"))
cast = (np.roll(ragged, 3, 0) | np.roll(np.roll(ragged, 2, 0), 1, 1)) & ~ragged   # sombra proyectada abajo
img = paint_arr(ragged & ~wcell, st); d = ImageDraw.Draw(img)
darken(cast & ~wcell, 0.6)
OVER = np.zeros((AH, AW, 4), np.uint8)                              # capa superpuesta sobre el agua animada
m = ragged & wcell; OVER[m, :3] = st[m]; OVER[m, 3] = 255
OVER[cast & wcell] = (12, 40, 50, 120)
ring = (np.roll(ragged, 1, 1) | np.roll(ragged, -1, 1) | np.roll(ragged, -1, 0)) & ~ragged & ~cast & wcell
OVER[ring] = (200, 242, 242, 190)
# ---------- sombras planas ----------
def shadow_of(cellsl, off=(2, 3)):
    m = cellmask(cellsl); s = np.roll(np.roll(m, off[1], 0), off[0], 1) & ~m
    darken(s & (cells("floor") | cells("stone") | cells("rock")), 0.62)
shadow_of([(x, y) for x0, w, rt, ft, fb in CONT for x in range(x0, x0 + w) for y in range(rt, fb + 1)], (3, 4))
shadow_of([(x, y) for x0, y0, x1, y1 in BULKHEADS for x in range(x0, x1 + 1) for y in range(y0, y1 + 1)], (3, 4))
shadow_of([(JBOX[0] + i, JBOX[1] + j) for i in range(JBOX[2]) for j in range(JBOX[3])], (2, 3))
shadow_of([(x + i, y + j) for x, y, w, h in CRATES for i in range(w) for j in range(h)], (3, 4))
sh_img = Image.new("L", (AW, AH), 0); sd = ImageDraw.Draw(sh_img)
for x, y, w, h, _ in DRUMS: sd.ellipse((x * A + 3, (y + h) * A - 7, (x + w) * A + 1, (y + h) * A + 2), fill=255)
darken(np.asarray(sh_img) > 0, 0.62)
shadow_of([(x, y) for x0, x1, y in FENCE_H for x in range(x0, x1 + 1)], (1, 4)); shadow_of([(x, y) for x, y0, y1 in FENCE_V for y in range(y0, y1 + 1)], (3, 0))

# ---------- contenedores ----------
def container(x0, y0, w, rh, fh):
    px, py, wp = x0 * A, y0 * A, w * A
    R(px, py, px + wp, py + rh * A, "#1d2632"); O(px, py, px + wp, py + rh * A, "#0e131a")
    R(px + 1, py + 1, px + wp - 1, py + 2, "#33465b"); R(px + 1, py + 1, px + 2, py + rh * A - 1, "#2a3a4c")
    for sx in range(px + 32, px + wp, 32): R(sx, py + 2, sx + 1, py + rh * A - 2, "#121922")
    R(px + 4, py + 6, px + 12, py + 8, "#141b24"); R(px + wp - 12, py + 6, px + wp - 4, py + 8, "#141b24")
    fy = py + rh * A
    R(px, fy, px + wp, fy + 2, "#6d8598"); R(px, fy + 2, px + wp, fy + fh * A, "#9ab3c2")
    for xx in range(px, px + wp, 2): R(xx, fy + 2, xx + 1, fy + fh * A - 1, "#87a0b0")           # costillas
    for row in range(fh):
        ry = fy + row * A
        for cx in range(px + (wp % 32) // 2, px + wp - 31, 32):                            # solo paneles enteros, centrados
            R(cx + 2, ry + 3 if row == 0 else ry + 2, cx + 30, ry + A - 2, "#a7bfce"); O(cx + 2, ry + 3 if row == 0 else ry + 2, cx + 30, ry + A - 2, "#4a5f70")
            R(cx + 15, ry + 3 if row == 0 else ry + 2, cx + 17, ry + A - 2, "#5a7183")
            for rx in (cx + 6, cx + 10, cx + 21, cx + 25): R(rx, ry + 4 if row == 0 else ry + 3, rx + 1, ry + A - 3, "#3c4e5d")
            R(cx + 13, ry + 7, cx + 14, ry + 9, "#22303b"); R(cx + 18, ry + 7, cx + 19, ry + 9, "#22303b")
        R(px, ry + A - 1, px + wp, ry + A, "#4d6373")
    R(px, fy + fh * A - 2, px + wp, fy + fh * A, "#26333e"); R(px + wp - 1, fy, px + wp, fy + fh * A, "#5f7789")
    O(px, py, px + wp, fy + fh * A, "#0e131a")
for x0, w, rt, ft, fb in CONT: container(x0, rt, w, ft - rt, fb - ft + 1)
# ---------- cajas de madera (grandes, multi-casilla) ----------
for x, y, w, h in CRATES + [FORKLIFT]:                           # el muelle pintado dibuja la carretilla como caja
    px, py, pw, ph = x * A, y * A, w * A, h * A
    top = max(6, ph // 4)
    R(px + 1, py + 1, px + pw - 1, py + top, "#dcb07a"); R(px + 1, py + top, px + pw - 1, py + ph - 1, "#b98b54")
    L(px + 1, py + top, px + pw - 2, py + top, "#f0cc96"); R(px + 1, py + top, px + 3, py + ph - 1, "#d1a06a"); R(px + pw - 4, py + top, px + pw - 1, py + ph - 1, "#94683a")
    for lx in range(px + 7, px + pw - 4, 7): R(lx, py + top + 1, lx + 1, py + ph - 2, "#8a6338")
    for ly in (py + top + (ph - top) // 3, py + top + 2 * (ph - top) // 3): R(px + 1, ly, px + pw - 1, ly + 1, "#8a6338")
    L(px + 2, py + top + 2, px + pw - 3, py + ph - 3, "#9c7444"); L(px + pw - 3, py + top + 2, px + 2, py + ph - 3, "#9c7444")
    for lx in range(px + 5, px + pw - 3, 8): R(lx, py + 3, lx + 1, py + top - 1, "#c29562")
    O(px + 1, py + 1, px + pw - 1, py + ph - 1, "#4d341d")
# ---------- bidones de combustible ----------
DR = {"green": ("#4f7c47", "#72a862", "#345a33", "#223a25"), "red": ("#b04836", "#d8664e", "#7d2e24", "#4a1a14")}
for x, y, w, h, colr in DRUMS:                                       # bidon grande (w x h casillas)
    b, hl, sh, ol = (hexc(c) for c in DR[colr])
    x0, x1 = x * A + 2, (x + w) * A - 3; top, bot = y * A + 4, (y + h) * A - 2; eh = max(6, (x1 - x0) // 3)
    d.ellipse((x0, bot - eh, x1, bot), fill=b)
    d.rectangle((x0, top + eh // 2, x1, bot - eh // 2), fill=b)
    d.rectangle((x0 + 2, top + eh // 2, x0 + 5, bot - 2), fill=hl); d.rectangle((x1 - 4, top + eh // 2, x1, bot - eh // 2), fill=sh)
    for k in (1, 2): yy_ = top + eh // 2 + (bot - top - eh) * k // 3; d.arc((x0, yy_ - eh // 2, x1, yy_ + eh // 2), 0, 180, fill=sh)
    d.line((x0, top + eh // 2, x0, bot - eh // 2), fill=ol); d.line((x1, top + eh // 2, x1, bot - eh // 2), fill=ol)
    d.arc((x0, bot - eh, x1, bot), 0, 180, fill=ol)
    d.ellipse((x0, top, x1, top + eh), fill=hl, outline=ol)
    d.ellipse((x0 + 5, top + 2, x0 + 11, top + eh - 2), fill=sh); d.ellipse((x1 - 9, top + 3, x1 - 5, top + eh - 3), fill=(230, 230, 210))
# ---------- vallas ----------
RL, RD = "#b9cfdc", "#4f6577"
for x0, x1, y in FENCE_H:
    for rr in (7, 11): L(x0 * A, y * A + rr, (x1 + 1) * A - 1, y * A + rr, RL); L(x0 * A, y * A + rr + 1, (x1 + 1) * A - 1, y * A + rr + 1, RD)
    for px in range(x0 * A + 1, (x1 + 1) * A, A): R(px, y * A + 5, px + 2, y * A + 13, "#7d94a5"); P(px, y * A + 4, RL); P(px + 1, y * A + 4, RL)
for x, y0, y1 in FENCE_V:
    for cc in (6, 10): L(x * A + cc, y0 * A, x * A + cc, (y1 + 1) * A - 1, RL); L(x * A + cc + 1, y0 * A, x * A + cc + 1, (y1 + 1) * A - 1, RD)
    for py in range(y0 * A + 1, (y1 + 1) * A, A): R(x * A + 5, py, x * A + 12, py + 2, "#7d94a5")
# ---------- torre de celosia ----------
lx0, ly0, lx1, ly1 = LATTICE; LX0, LX1, LH = lx0 * A, (lx1 + 1) * A, (ly1 + 1) * A
R(LX0, 0, LX1, LH, "#06090e")
for bx in (LX0, LX1 - 6):
    R(bx, 0, bx + 6, LH, "#3d4b5a"); R(bx + 1, 0, bx + 2, LH, "#7e93a5"); R(bx + 5, 0, bx + 6, LH, "#222c37")
ncol = (lx1 - lx0 + 1) - 1; cw = (LX1 - LX0 - 12) // ncol
for row in range(ly1 + 1):
    for k in range(ncol):
        x0 = LX0 + 6 + k * cw; y0 = row * A
        L(x0, y0, x0 + cw, y0 + A, "#7b8fa1", 2); L(x0 + cw, y0, x0, y0 + A, "#5f7386", 2)
    L(LX0 + 6, row * A, LX1 - 6, row * A, "#98adbd", 2)
# ---------- ascensor: montacargas abierto (filas GATE[2] y siguiente). El foso (ascensor arriba) va en PIT, como eventos ----------
gx0, gx1, gy = GATE[0] * A, (GATE[1] + 1) * A, GATE[2] * A
def lift_frame(dd, ox, oy):                                          # fondo comun (los railes van solo por encima, en la torre)
    w, h = gx1 - gx0, 2 * A
    dd.rectangle((ox, oy, ox + w - 1, oy + h - 1), fill=hexc("#0a0e13"))
def lift_platform(dd, ox, oy, frame=True):                           # montacargas visto desde arriba: el mismo de la escena de subida
    w, h = gx1 - gx0, 2 * A
    if frame: lift_frame(dd, ox, oy)
    dd.rectangle((ox + 1, oy + 1, ox + w - 2, oy + h - 1), fill=hexc("#6b7d8f"))
    for yy in range(oy + 8, oy + h - 3, 4):                                                          # chapa estriada
        for xx in range(ox + 5 + (yy // 4 % 2) * 2, ox + w - 5, 4):
            dd.line((xx, yy + 1, xx + 1, yy), fill=hexc("#9fb2c3")); dd.point((xx + 1, yy + 1), fill=hexc("#4f6070"))
    WALL, WALLT, WALLD = "#2f4a50", "#7fb1bb", "#16262a"                                              # murete: atras y a los lados
    gap0, gap1 = ox + w // 2 - 7, ox + w // 2 + 6                                                    # hueco abierto en el murete de atras
    for xa, xb in ((ox + 1, gap0), (gap1, ox + w - 2)):
        dd.rectangle((xa, oy + 1, xb, oy + 6), fill=hexc(WALL)); dd.line((xa, oy + 1, xb, oy + 1), fill=hexc(WALLT))
        dd.line((xa, oy + 6, xb, oy + 6), fill=hexc(WALLD))
    dd.rectangle((gap0 + 1, oy + 1, gap1 - 1, oy + 5), fill=hexc("#56687a"))                         # suelo por el hueco
    for xa in (ox + 1, ox + w - 5):                                                                  # muretes laterales
        dd.rectangle((xa, oy + 1, xa + 3, oy + h - 2), fill=hexc(WALL))
        dd.line((xa + (3 if xa == ox + 1 else 0), oy + 1, xa + (3 if xa == ox + 1 else 0), oy + h - 2), fill=hexc(WALLT))
    dd.rectangle((ox + 5, oy + h - 2, ox + w - 6, oy + h - 1), fill=hexc("#4f6070"))                  # canto delantero (abierto)
def lift_pit(dd, ox, oy):                                            # foso visto desde arriba: pared trasera que baja a oscuras
    w, h = gx1 - gx0, 2 * A
    lift_frame(dd, ox, oy)
    def mix(c, k):                                                   # c hacia negro segun k (0..1)
        c = hexc(c); return tuple(int(v * (1 - k)) for v in c)
    for yy in range(h):                                              # pared trasera: iluminada arriba, se pierde en la oscuridad
        k = min(1.0, yy / (h * 0.8))
        dd.line((ox, oy + yy, ox + w - 1, oy + yy), fill=mix("#3a4a5c", k))
        if yy % 6 == 2 and k < 0.85: dd.line((ox, oy + yy, ox + w - 1, oy + yy), fill=mix("#2c3846", k))   # juntas de la pared
    for yy in range(h):                                              # paredes laterales en sombra
        k = min(1.0, yy / (h * 0.8))
        dd.line((ox, oy + yy, ox + 2, oy + yy), fill=mix("#1c242d", k)); dd.line((ox + w - 3, oy + yy, ox + w - 1, oy + yy), fill=mix("#1c242d", k))
    for bx in (ox + 1, ox + w - 5):                                  # railes: bajan pegados a la pared y se pierden en el fondo
        for yy in range(h - 3):
            k = min(1.0, yy / (h * 0.75))
            dd.line((bx, oy + yy, bx + 3, oy + yy), fill=mix("#3d4b5a", k)); dd.point((bx + 1, oy + yy), fill=mix("#8ea3b4", k))
            if yy % 12 == 4 and k < 0.7: dd.line((bx - 1, oy + yy, bx + 4, oy + yy), fill=mix("#56677a", k))
    dd.line((ox, oy + h - 2, ox + w - 1, oy + h - 2), fill=hexc("#6b7d8f")); dd.line((ox, oy + h - 1, ox + w - 1, oy + h - 1), fill=hexc("#2a3440"))   # canto del borde

def lift_rails(dd, ox, y0, y1):                                      # railes guia (alineados con los muretes laterales)
    for bx in (ox + 1, ox + (gx1 - gx0) - 5):
        dd.rectangle((bx, y0, bx + 3, y1 - 1), fill=hexc("#3d4b5a")); dd.line((bx + 1, y0, bx + 1, y1 - 1), fill=hexc("#8ea3b4"))
        dd.line((bx + 3, y0, bx + 3, y1 - 1), fill=hexc("#1c242d"))
        for yy in range(y0 + 4, y1, 12): dd.rectangle((bx - 1, yy, bx + 4, yy + 1), fill=hexc("#56677a"))   # anclajes
lift_rails(d, gx0, 0, gy)                                            # en la torre; dentro del foso los dibuja lift_pit
# la plataforma tambien como charset (evento que sube y baja por la torre); 4x4 fotogramas iguales de 3x2 casillas
_pl = Image.new("RGBA", (gx1 - gx0 + 6, 2 * A), (0, 0, 0, 0)); lift_platform(ImageDraw.Draw(_pl), 3, 0, frame=False)   # los railes van en el mapa
_pl = _pl.crop((3, 0, 3 + gx1 - gx0, 2 * A))
_sh = Image.new("RGBA", (_pl.width * 4, _pl.height * 4), (0, 0, 0, 0))
for _r in range(4):
    for _c in range(4): _sh.alpha_composite(_pl, (_c * _pl.width, _r * _pl.height))
_sh.resize((_sh.width * 2, _sh.height * 2), Image.NEAREST).save("game/Graphics/Characters/lift_platform.png")
px_, py_ = PANEL[0] * A, PANEL[1] * A
R(px_ + 4, py_ + 3, px_ + 12, py_ + 13, "#26323e"); O(px_ + 4, py_ + 3, px_ + 12, py_ + 13, "#93a9ba"); R(px_ + 6, py_ + 5, px_ + 10, py_ + 8, "#46e084"); R(px_ + 6, py_ + 10, px_ + 10, py_ + 12, "#e35548")
# ---------- pared de la balsa: cara con lamparas, barandilla naranja arriba; el hueco (LEDGE) es borde de salto ----------
wy = POOLWALL[2] * A
for x in range(POOLWALL[0], POOLWALL[1] + 1):
    px = x * A
    if (x, POOLWALL[2]) in LEDGE:
        R(px, wy, px + A, wy + A, "#3b4d64"); R(px, wy + A - 5, px + A, wy + A, "#1a222c")
        for k in range(px, px + A, 4): R(k, wy + A - 7, k + 2, wy + A - 5, "#e0b830")
        continue
    R(px, wy, px + A, wy + A, "#2a3644"); R(px, wy + A - 3, px + A, wy + A, "#141b23")
    R(px, wy + 1, px + A, wy + 2, "#d07a34"); R(px, wy + 5, px + A, wy + 6, "#d07a34"); R(px, wy + 2, px + A, wy + 3, "#6b3a18")
    if x % 3 == 0 or (x + 1, POOLWALL[2]) in LEDGE or (x - 1, POOLWALL[2]) in LEDGE: R(px + 7, wy, px + 9, wy + 8, "#a85e28")
for lx in LAMPS:
    R(lx * A + 2, wy + 8, lx * A + 14, wy + 12, "#c2f8f4"); O(lx * A + 2, wy + 8, lx * A + 14, wy + 12, "#3a4c5c")
    for gx in range(lx * A - 2, lx * A + 18):
        for gy2 in range(wy + 6, wy + 15):
            if (gx + gy2) % 2 == 0 and not (lx * A + 2 <= gx < lx * A + 14 and wy + 8 <= gy2 < wy + 12): P(gx, gy2, "#3c7a86")
# ---------- bloques de pared (arriba-izq., abajo-izq.) ----------
for x0, y0, x1, y1 in BULKHEADS:
    px0, py0, px1, py1 = x0 * A, y0 * A, (x1 + 1) * A, (y1 + 1) * A
    R(px0, py0, px1, py1 - A, "#3b4a5c"); R(px0, py0, px1, py0 + 2, "#6d8296")
    for k in range(px0 + 12, px1, 24): R(k, py0 + 3, k + 1, py1 - A - 2, "#2c3848")
    R(px0, py1 - A, px1, py1, "#26303d"); R(px0, py1 - A, px1, py1 - A + 3, "#d07a34"); R(px0, py1 - A + 3, px1, py1 - A + 4, "#6b3a18")
    for k in range(px0 + 4, px1 - 4, 10): R(k, py1 - A + 7, k + 5, py1 - 3, "#1b232d")
    O(px0, py0, px1, py1, "#0e131a")
# tuberia horizontal sobre el desnivel (a la izquierda del paso tumbado)
tx0, tx1, ty = PIPE[0] * A, (PIPE[1] + 1) * A, PIPE[2] * A
R(tx0, ty + 3, tx1, ty + 13, "#6c7f90"); R(tx0, ty + 3, tx1, ty + 5, "#a5b8c6"); R(tx0, ty + 11, tx1, ty + 13, "#36424f")
for k in range(tx0 + 6, tx1, 16): R(k, ty + 2, k + 3, ty + 14, "#4d5d6c")
# ---------- caja de conexiones (se puede uno esconder detras) ----------
if JBOX[2]:
    jx, jy, jw, jh = JBOX[0] * A, JBOX[1] * A, JBOX[2] * A, JBOX[3] * A
    R(jx + 2, jy, jx + jw - 2, jy + 10, "#5b7186"); R(jx + 2, jy + 10, jx + jw - 2, jy + jh - 2, "#3e4f63"); O(jx + 2, jy, jx + jw - 2, jy + jh - 2, "#0e131a")
    L(jx + 3, jy + 1, jx + jw - 4, jy + 1, "#8ea5ba")
    for k in range(3): R(jx + 6, jy + 16 + k * 8, jx + jw - 6, jy + 19 + k * 8, "#2a3644")
    R(jx + jw - 10, jy + 14, jx + jw - 6, jy + 17, "#e0b830"); P(jx + 6, jy + 13, "#46e084")
# ---------- estanteria de carga: el suelo de debajo en sombra; la estructura va en la capa superior ----------
rx, ry, rw, rh = RACK[0] * A, RACK[1] * A, RACK[2] * A, RACK[3] * A
a_ = np.asarray(img).copy(); a_[cellmask(CRAWL)] = hexc("#161d27"); img = Image.fromarray(a_); d = ImageDraw.Draw(img)   # hueco oscuro
# ---------- escalera de salida del agua (peldanos que bajan hacia el agua) ----------
for x, y in STAIRS:
    px, py = x * A, y * A; first = (y == min(yy for _, yy in STAIRS))
    for k in range(4):
        c = ["#8aa1b3", "#6f8699", "#566c80", "#40556a"][k] if first else ["#40556a", "#34495c", "#2a3e50", "#20323f"][k]
        R(px, py + k * 4, px + A, py + k * 4 + 4, c); R(px, py + k * 4, px + A, py + k * 4 + 1, "#b7cad8" if first else "#566c80")
    if x == min(xx for xx, _ in STAIRS): R(px, py, px + 2, py + A, "#b7cad8")
    if x == max(xx for xx, _ in STAIRS): R(px + A - 2, py, px + A, py + A, "#26323e")

# estructuras del paso tumbado (capa superior; prioridad por fila: tapan a Snake solo cuando esta debajo o detras)
ov = Image.fromarray(OVER, "RGBA"); od = ImageDraw.Draw(ov)
for rk in RACKS:
    rx, ry, rw, rh = rk[0] * A, rk[1] * A, rk[2] * A, rk[3] * A
    od.rectangle((rx, ry - 4, rx + rw - 1, ry + rh - 10), fill=hexc("#465a70") + (255,))                    # tapa del conducto
    od.line((rx, ry - 4, rx + rw - 1, ry - 4), fill=hexc("#8ea5ba") + (255,)); od.line((rx, ry - 3, rx, ry + rh - 10), fill=hexc("#6d8296") + (255,))
    for k in range(rx + 6, rx + rw - 4, 8): od.line((k, ry, k, ry + rh - 12), fill=hexc("#34455a") + (255,))
    od.rectangle((rx, ry + rh - 10, rx + rw - 1, ry + rh - 6), fill=hexc("#26323e") + (255,))              # labio frontal
    for lx_ in (rx, rx + rw // 2 - 1, rx + rw - 3): od.rectangle((lx_, ry + rh - 10, lx_ + 2, ry + rh - 1), fill=hexc("#34455a") + (255,))  # patas
OVER = np.asarray(ov).copy()

# ---------- escalar x2 y cortar ----------
big = img.resize((AW * 2, AH * 2), Image.NEAREST); img.save("work/dock_paint_1x.png")
arr = np.asarray(big).astype(float)
water = [[cls[y][x] == "water" for x in range(W)] for y in range(H)]
attr = []
for y in range(H):
    row = []
    for x in range(W):
        c = cls[y][x]
        if (x, y) in CRAWL: row.append((0, 0, 18))
        elif c == "ledge": row.append((0x01, 0, 1))                      # se salta hacia abajo; desde el agua no se sube
        elif (x, y) in blocked_obj or c not in ("floor", "gate", "water", "stairs"): row.append((15, 0, 0))
        elif c == "water": row.append((0, 0, 16))
        else:
            bits = 0
            if c == "floor":                                                # del agua solo se sale por la escalera
                for dx, dy, bit in ((0, 1, 0x01), (-1, 0, 0x02), (1, 0, 0x04), (0, -1, 0x08)):
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < W and 0 <= ny < H and cls[ny][nx] == "water": bits |= bit
            row.append((bits, 0, 0))
    attr.append(row)
# celdas de agua: el suelo pintado se sustituye por el autotile animado (tile 0 del mapa = vacio); no gastan tiles
for y in range(H):
    for x in range(W):
        if water[y][x]: arr[y * 32:(y + 1) * 32, x * 32:(x + 1) * 32] = 0
atlas, grid, attrs = slice_unique(arr, attr, W, H)
ob = np.asarray(Image.fromarray(OVER, "RGBA").resize((AW * 2, AH * 2), Image.NEAREST))
over, extra, seen, extra_attr = [[-1] * W for _ in range(H)], [], {}, {}
for y in range(H):
    for x in range(W):
        t = ob[y * 32:(y + 1) * 32, x * 32:(x + 1) * 32]
        if t[..., 3].any():
            # prioridad por fila: la fila r con prioridad p tapa a quien este hasta p-1 filas por debajo,
            # asi el conducto tapa a Snake mientras esta debajo o detras, pero no cuando sale por delante
            pr = 1
            for rk in RACKS:
                if rk[0] <= x < rk[0] + rk[2] and rk[1] - 1 <= y < rk[1] + rk[3]: pr = rk[1] + rk[3] - y
            at = (0, 0, 16) if water[y][x] else ((0, pr, 18) if (x, y) in CRAWL else (0, pr, 0))
            k = (t.tobytes(), at)
            if k not in seen: seen[k] = len(attrs) + len(extra); extra_attr[len(extra)] = at; extra.append(t)
            over[y][x] = seen[k]
pit_img = Image.new("RGBA", (gx1 - gx0 + 6, 2 * A), (0, 0, 0, 0)); lift_pit(ImageDraw.Draw(pit_img), 3, 0)
pit_img = pit_img.crop((3, 0, 3 + gx1 - gx0, 2 * A)).resize(((gx1 - gx0) * 2, 4 * A), Image.NEAREST); pa = np.asarray(pit_img)
pit = []
for j in range(2):
    for i in range(GATE[1] - GATE[0] + 1):
        pit.append([GATE[0] + i, GATE[2] + j, len(attrs) + len(extra)]); extra.append(pa[j * 32:(j + 1) * 32, i * 32:(i + 1) * 32]); extra_attr[len(extra) - 1] = (15, 0, 0)
n = len(attrs) + len(extra); rows = (n + 7) // 8
full = Image.new("RGBA", (256, rows * 32), (0, 0, 0, 0)); full.paste(atlas, (0, 0))
for i, t in enumerate(extra):
    j = len(attrs) + i; full.paste(Image.fromarray(t, "RGBA"), ((j % 8) * 32, (j // 8) * 32))
attrs = attrs + [extra_attr[i] for i in range(len(extra))]
full.save("game/Graphics/Tilesets/Shadow Moses Dock.png")
json.dump({"w": W, "h": H, "grid": grid, "over": over, "attrs": attrs, "water": water, "tileset": "Shadow Moses Dock", "tiles": len(attrs), "pit": pit}, open("tools/baked/dock.json", "w"))
big.save("work/dock_paint.png")
print("tiles unicos:", len(attrs), "de", W * H)
