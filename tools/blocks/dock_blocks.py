#!/usr/bin/env python3
"""VERSION 2 (estilo de los escenarios de B/N: suelo limpio, objetos con volumen y color, sombras suaves).
Muelle montado con BLOQUES reutilizables (como un tileset de Pokemon), en vez de un cuadro pintado y cortado.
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
sys.path.insert(0, "tools/blocks"); import barandilla

OUT = "work/blocks/"; os.makedirs(OUT, exist_ok=True)
A = 16                                                     # px de arte por casilla (x2 en el juego)
def hexc(h): h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
def ramp(*hs): return np.array([hexc(h) for h in hs], dtype=np.uint8)
def periodic(n, seed, sig):                                # ruido suave que se repite cada n px (para bloques que encajan)
    r = rng(seed); v = sum(ndimage.gaussian_filter(r.random((n, n)), s, mode="wrap") * w for s, w in sig)
    return (v - v.min()) / (v.max() - v.min() + 1e-9)

# =============================== BLOQUES DE SUELO ===============================
P = 128                                                    # periodo: 8x8 casillas (menos repeticion a la vista)
def floor_panel(dark=1.0):                                 # casi liso, como el asfalto de B/N: moteado suave, juntas y alguna grieta
    v = periodic(P, 3, ((16, 1.0), (5, 0.2)))
    fl = ramp("#394a61", "#3d4f67", "#42556e")[dither_levels(0.25 + v * 0.5, 3, 0.2)].copy()
    r = rng(5); sp = r.random((P, P))
    fl[sp < 0.018] = hexc("#34445a"); fl[sp > 0.985] = hexc("#4a5e78")                                     # moteado
    for g in (0, 64):                                                                                         # juntas suaves
        fl[:, g] = hexc("#2c3a4b"); fl[g, :] = hexc("#2c3a4b"); fl[1:, g + 1] = hexc("#475b74"); fl[g + 1, 1:] = hexc("#475b74")
    for gx in (0, 64):
        for gy in (0, 64):
            for ox, oy in ((4, 4), (58, 4), (4, 58), (58, 58)):
                fl[gy + oy, gx + ox] = hexc("#6a829b"); fl[gy + oy + 1, gx + ox] = hexc("#2c3a4b")
    for k in range(5):                                                                                        # grietas ramificadas
        x, y = int(r.integers(10, P - 10)), int(r.integers(10, P - 10)); dx = 1 if r.random() < .5 else -1
        for st in range(int(r.integers(5, 9))):
            fl[y % P, x % P] = hexc("#2a3747"); fl[(y + 1) % P, x % P] = hexc("#4a5e78")
            x += dx; y += int(r.integers(-1, 2))
            if st == 3: fl[(y - 1) % P, (x + 1) % P] = hexc("#2a3747")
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
CRAWLF = solid("#161d27"); CRAWLF[(fx % 4 == 0) | (fy % 4 == 0)] = hexc("#222c38")   # rejilla en sombra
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
shadow_of([(x, y) for x0, w, rt, ft, fb in CONT for x in range(x0, x0 + w) for y in range(rt, fb + 1)], (1, 7))
shadow_of([(x, y) for x0, y0, x1, y1 in BULKHEADS for x in range(x0, x1 + 1) for y in range(y0, y1 + 1)], (1, 7))
shadow_of([(JBOX[0] + i, JBOX[1] + j) for i in range(JBOX[2]) for j in range(JBOX[3])], (1, 4))
shadow_of([(x + i, y + j) for x, y, w, h in CRATES for i in range(w) for j in range(h)], (1, 5))
shadow_of([(x + i, y + j) for x, y, w, h in RACKS for i in range(w) for j in range(h)], (1, 6))   # campanas y tubos: sombra hacia abajo
# (las barandillas llevan su sombra, con la luz pasando entre las barras: barandilla.py)
sh_img = Image.new("L", (AW, AH), 0); sd = ImageDraw.Draw(sh_img)
sd.rounded_rectangle((FORKLIFT[0] * A + 9, FORKLIFT[1] * A + 8, (FORKLIFT[0] + FORKLIFT[2]) * A - 8, (FORKLIFT[1] + FORKLIFT[3]) * A + 3), 4, fill=255)   # carretilla
for x, y, w, h, _ in DRUMS: sd.ellipse((x * A + 3, (y + h) * A - 7, (x + w) * A + 1, (y + h) * A + 2), fill=255)
shadow |= np.asarray(sh_img) > 0
water_m = cellmask([(x, y) for y in range(H) for x in range(W) if cls[y][x] in ("water", "stone")])
shadow &= ~water_m
fringe = ndimage.binary_dilation(shadow, iterations=1) & ~shadow & ~water_m
fringe &= ~cellmask([(x, y) for y in range(H) for x in range(W) if (x, y) in blocked_obj])
a = np.asarray(obj).copy(); a[shadow] = (6, 10, 20, 125); a[fringe] = (6, 10, 20, 60); obj = Image.fromarray(a); d = ImageDraw.Draw(obj)

# contenedores como en MGS1 (horizontales, todos iguales: techo 64x32, dos de alto) con la luz de B/N:
# caras de arriba iluminadas, caras que miran hacia abajo en sombra
ROOF, ROOF_L, ROOF_R, ROOF_D = "#2d3947", "#435669", "#27313d", "#18202a"   # techo oscuro y frente claro, como en MGS1 (aprobado)
OUTL = "#0e131a"
def container(x0, y0, w, rh, fh):
    px, py, wp = x0 * A, y0 * A, w * A; fy_ = (y0 + rh) * A; fp = fh * A
    for cy in range(py, fy_, 32):                                                           # cada contenedor (de atras a delante)
        for cx in range(px, px + wp, 64):
            R(cx, cy, cx + 64, cy + 32, ROOF)
            for xx in range(cx + 3, cx + 62, 3): R(xx, cy + 3, xx + 1, cy + 28, ROOF_R)       # chapa
            R(cx, cy, cx + 64, cy + 2, ROOF_L); R(cx, cy, cx + 1, cy + 32, ROOF_L)            # canto iluminado arriba/izquierda
            R(cx, cy + 28, cx + 64, cy + 32, ROOF_D)                                         # canto de abajo en sombra
            O(cx, cy, cx + 64, cy + 32, OUTL)
    TIERS = (("#7d95a5", "#6a8292", "#91a9b8"), ("#5c7282", "#4d6271", "#6d8494"))         # frente: arriba claro, abajo en sombra
    for t, (base, rib, hi) in enumerate(TIERS):
        ty0 = fy_ + t * fp // 2; ty1 = ty0 + fp // 2
        R(px, ty0, px + wp, ty1, base); R(px, ty0, px + wp, ty0 + 1, hi)
        for xx in range(px + 2, px + wp - 1, 3): R(xx, ty0 + 2, xx + 1, ty1 - 2, rib)
        for cx in range(px, px + wp, 64):
            if t == 0: R(cx + 6, ty0 + 4, cx + 15, ty0 + 8, "#b9c7cf"); O(cx + 6, ty0 + 4, cx + 15, ty0 + 8, "#4d6373")   # placa
            R(cx + 63, ty0, cx + 64, ty1, "#4d6373")
        R(px, ty1 - 1, px + wp, ty1, "#4d6373")
    R(px, fy_ + fp - 3, px + wp, fy_ + fp, "#3a4b5a")                                        # base en sombra
    O(px, py, px + wp, fy_ + fp, OUTL)
for x0, w, rt, ft, fb in CONT: container(x0, rt, w, ft - rt, fb - ft + 1)
# carretilla elevadora (crema, como en MGS1), vista desde arriba: cabina atras, palas hacia abajo
fx_, fy2, fw, fh2 = FORKLIFT[0] * A, FORKLIFT[1] * A, FORKLIFT[2] * A, FORKLIFT[3] * A
CRM, CRM_L, CRM_D, CRM_DD, CRM_O = "#d9cfac", "#efe7c8", "#b3a984", "#8f8566", "#4a4433"
bx0, bx1 = fx_ + 8, fx_ + fw - 9; by0, by1 = fy2 + 2, fy2 + fh2 - 16
for wy in (fy2 + 12, fy2 + 52):                                                             # ruedas
    for wx in (bx0 - 4, bx1 - 1): R(wx, wy, wx + 5, wy + 14, "#15181c"); R(wx + 1, wy + 1, wx + 2, wy + 13, "#33373d")
d.rounded_rectangle((bx0, by0, bx1, by1), 3, fill=C(CRM), outline=C(CRM_O))
R(bx0 + 1, by0 + 1, bx1, by0 + 3, CRM_L); R(bx0 + 1, by0 + 1, bx0 + 3, by1 - 1, CRM_L)       # luz arriba/izquierda
O(bx0 + 3, by0 + 5, bx1 - 3, by0 + 36, CRM_O)                                                # techo protector de la cabina: lamas
for xx in range(bx0 + 6, bx1 - 4, 4): R(xx, by0 + 6, xx + 2, by0 + 35, CRM_L); R(xx + 2, by0 + 6, xx + 3, by0 + 35, CRM_DD)
R(bx0 + 2, by0 + 37, bx1 - 1, by0 + 56, CRM_O)                                              # cabina: luna delantera (cara que mira hacia abajo)
R(bx0 + 4, by0 + 39, bx1 - 3, by0 + 54, "#2c4256"); R(bx0 + 4, by0 + 47, bx1 - 3, by0 + 54, "#203243")   # cristal, mas oscuro abajo
for k in range(6): od_ = d.point((bx0 + 7 + k, by0 + 45 - k), fill=C("#7fa3be")); d.point((bx0 + 10 + k, by0 + 45 - k), fill=C("#58798f"))   # reflejo
R(bx0 + 4, by0 + 39, bx1 - 3, by0 + 40, "#5d7a92")
for ry_ in range(by0 + 60, by1 - 8, 3): R(bx0 + 4, ry_, bx1 - 4, ry_ + 1, CRM_DD)           # capo con rejilla
R(bx0 + 1, by1 - 7, bx1, by1, CRM_D); R(bx0 + 1, by1 - 2, bx1, by1, CRM_DD)                   # frente en sombra
R(fx_ + 5, by1 + 1, fx_ + fw - 5, by1 + 5, "#4b5058"); R(fx_ + 5, by1 + 1, fx_ + fw - 5, by1 + 2, "#7a828c")   # mastil
for kx in (fx_ + 14, fx_ + fw - 18): R(kx, by1 + 5, kx + 4, fy2 + fh2 - 1, "#8b929b"); R(kx, by1 + 5, kx + 1, fy2 + fh2 - 1, "#b6bdc4")   # palas
for x, y, w, h in CRATES:                                   # caja metalica: tapa (techo, con luz) / canto / frente (pared, en sombra)
    px, py, pw, ph = x * A + 1, y * A + 1, x * A + w * A - 1, y * A + h * A - 1
    top = int((ph - py) * 0.45); fr = py + top
    R(px, py, pw, fr, "#a3b2aa"); R(px + 2, py + 2, pw - 2, py + 3, "#c3d1c8"); O(px + 3, py + 4, pw - 3, fr - 2, "#8d9d94")
    R(px, fr, pw, fr + 2, "#c7d3cc")
    for k, yy in enumerate(range(fr + 2, ph)):
        f = k / max(1, ph - fr - 3); R(px, yy, pw, yy + 1, tuple(int(a * (1 - f) + b * f) for a, b in zip(hexc("#6e7f76"), hexc("#46534c"))) + (255,))
    for xx in range(px + 3, pw - 2, 4): R(xx, fr + 3, xx + 1, ph - 3, "#5a6861")
    cx = (px + pw) // 2; R(cx - 5, fr + 5, cx + 5, fr + 9, "#a9b6ae"); R(cx - 5, fr + 9, cx + 5, fr + 10, "#2e3632")
    R(px, ph - 2, pw, ph, "#2e3632"); O(px, py, pw, ph, "#252d29")
DR = {"green": ("#6f8679", "#a9bdb1", "#55695e", "#26302b"), "red": ("#6f8679", "#a9bdb1", "#55695e", "#26302b")}   # bidones quimicos gris verdoso (MGS1)
for x, y, w, h, colr in DRUMS:                              # cuerpo en sombra (mira hacia abajo), mas oscuro abajo; tapa con luz
    x0, x1 = x * A + 2, (x + w) * A - 3; top, bot = y * A + 4, (y + h) * A - 2; eh = max(6, (x1 - x0) // 3)
    yb0, yb1 = top + eh // 2, bot - eh // 2
    d.ellipse((x0, bot - eh, x1, bot), fill=C("#38463f"))
    for yy in range(yb0, yb1 + 1):
        k = (yy - yb0) / max(1, yb1 - yb0); c = "#62786b" if k < 0.3 else "#55695e" if k < 0.65 else "#46574e"
        d.line((x0, yy, x1, yy), fill=C(c))
    d.rectangle((x0 + 2, yb0, x0 + 3, yb1 - 2), fill=C("#71877a")); d.rectangle((x1 - 4, yb0, x1, yb1), fill=C("#3f4d45"))   # luz izq., sombra der.
    for k in (1, 2):                                                                    # bandas (tambien en sombra)
        yy_ = yb0 + (bot - top - eh) * k // 3; d.arc((x0, yy_ - eh // 2, x1, yy_ + eh // 2), 0, 180, fill=C("#7a9083" if k == 1 else "#64796d"))
    d.line((x0, yb0, x0, yb1), fill=C("#26302b")); d.line((x1, yb0, x1, yb1), fill=C("#26302b"))
    d.arc((x0, bot - eh, x1, bot), 0, 180, fill=C("#26302b")); d.ellipse((x0, top, x1, top + eh), fill=C("#a9bdb1"), outline=C("#26302b"))
    d.ellipse((x0 + 5, top + 2, x0 + 11, top + eh - 2), fill=C("#7f9588")); d.ellipse((x1 - 9, top + 3, x1 - 5, top + eh - 3), fill=C("#d6ddd2"))
# barandillas: la del resto del juego (tools/blocks/barandilla.py), con sus esquinas rematadas como en el Helipuerto
def RA(x0, y0, x1, y1, c):                                                              # (lo semitransparente se mezcla)
    c = C(c); c = c + (255,) if len(c) == 3 else c
    if c[3] == 255: d.rectangle((x0, y0, x1 - 1, y1 - 1), fill=c)
    else: obj.alpha_composite(Image.new("RGBA", (x1 - x0, y1 - y0), c), (x0, y0))
h_cells = [(x, y) for x0, x1, y in FENCE_H for x in range(x0, x1 + 1)]
VX = {x: x * A + 6 for x, _, _ in FENCE_V}
for x, ya, yb in FENCE_V:
    top, bot = (x, ya) in h_cells, (x, yb) in h_cells
    Y1, YK = (yb * A + A - 11, yb * A + A - 5) if bot else ((yb + 1) * A, (yb + 1) * A)
    barandilla.rail_v_px(RA, VX[x], (ya + 1) * A if top else ya * A, Y1, YK, not top, not bot)
for x0, x1, y in FENCE_H:
    l = VX[x0] if x0 in VX else x0 * A; r = VX[x1] + 4 if x1 in VX else (x1 + 1) * A
    barandilla.rail_h_px(RA, l, r, (y + 1) * A, x0 not in VX, x1 not in VX)
for x, ya, yb in FENCE_V:                                                               # esquinas
    side = "l" if x == max(VX) else "r"
    if (x, ya) in h_cells:
        Yb = (ya + 1) * A; barandilla.rail_v_px(RA, VX[x], Yb - 13, Yb, Yb, False, False); barandilla.corner_fix(RA, VX[x], Yb, "top", side)
    if (x, yb) in h_cells: barandilla.corner_fix(RA, VX[x], (yb + 1) * A, "bot", side)
barandilla.cast(lambda: obj)                                                           # sombras (abajo a la derecha, solo en el suelo)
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
    px0, py0, px1, py1 = x0 * A, y0 * A, (x1 + 1) * A, (y1 + 1) * A; fy0 = py1 - A
    R(px0, py0, px1, fy0, "#5d6c7f"); R(px0, py0, px1, py0 + 3, "#8293a7"); R(px0, fy0 - 4, px1, fy0, "#4a5768")
    for xx in range(px0 + 4, px1 - 2, 4): R(xx, py0 + 3, xx + 1, fy0 - 4, "#4a5768"); R(xx + 1, py0 + 3, xx + 2, fy0 - 4, "#7385a0")
    R(px0, fy0, px1, fy0 + 2, "#8293a7"); R(px0, fy0 + 2, px1, py1, "#2d3643")
    R(px0, fy0 + 2, px1, fy0 + 5, "#d07a34"); R(px0, fy0 + 5, px1, fy0 + 6, "#6b3a18")
    for yy in range(fy0 + 8, py1 - 2, 2): R(px0 + 2, yy, px1 - 2, yy + 1, "#222a34")             # persiana
    R(px0, py1 - 2, px1, py1, "#232b36"); O(px0, py0, px1, py1, "#141a22")
if JBOX[2]:
    jx, jy, jw, jh = JBOX[0] * A, JBOX[1] * A, JBOX[2] * A, JBOX[3] * A
    R(jx + 2, jy, jx + jw - 2, jy + 10, "#5b7186"); R(jx + 2, jy + 10, jx + jw - 2, jy + jh - 2, "#2f3d4c"); O(jx + 2, jy, jx + jw - 2, jy + jh - 2, "#0e131a")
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
for lx in LAMPS:
    PR(lx * A + 2, 8, lx * A + 14, 12, "#c2f8f4"); pd_.rectangle((lx * A + 2, 8, lx * A + 13, 11), outline=hexc("#3a4c5c"))
    for gx in range(lx * A - 2, lx * A + 18):
        for gy2 in range(6, 15):
            if (gx + gy2) % 2 == 0 and not (lx * A + 2 <= gx < lx * A + 14 and 8 <= gy2 < 12): pd_.point((gx, gy2), fill=hexc("#3c7a86"))
POOLA = np.asarray(POOL)

# estructuras de gatear (capa 2, con prioridad por fila)
ov = Image.new("RGBA", (AW, AH), (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
def P_(x, y, c): od.point((x, y), fill=hexc(c) + (255,))
def ORect(x0, y0, x1, y1, c): od.rectangle((x0, y0, x1, y1), fill=hexc(c) + (255,))
def hood(rk):                                               # campana de ventilacion como en MGS1: embudo cuadrado hundido
    rx, ry, rw, rh = rk[0] * A, rk[1] * A, rk[2] * A, rk[3] * A                          # arriba y, debajo, su cara frontal con remaches
    base = ry + rh - 7                                                                      # dos alturas: la base (donde entra el tubo)
    x0, x1 = rx, rx + rw - 1; y1 = base - 20; y0 = y1 - int(rw * 0.7)                      # y encima la campana, que sobresale por arriba
    ORect(x0, y0, x1, y1, "#4b5b6c")                                                       # marco
    ORect(x0, y0, x1, y0 + 1, "#7d91a6"); ORect(x0, y0, x0 + 1, y1, "#61758a")              # luz arriba/izquierda
    for k, c in enumerate(("#2f3a46", "#36424f", "#3e4b59")): ORect(x0, y1 - k, x1, y1 - k, c)   # canto de abajo en sombra
    ix0, iy0, ix1, iy1 = x0 + 3, y0 + 3, x1 - 3, y1 - 4; cx_, cy_ = (ix0 + ix1) / 2, (iy0 + iy1) / 2; hw, hh = (ix1 - ix0) / 2, (iy1 - iy0) / 2
    for yy in range(iy0, iy1 + 1):                                                         # embudo hundido: la luz viene de arriba,
        for xx in range(ix0, ix1 + 1):                                                     # asi que la cara interior de arriba (mira
            u, v = (xx - cx_) / hw, (yy - cy_) / hh                                        # hacia abajo) va en sombra
            m = max(abs(u), abs(v))
            if m < 0.34: c = "#1f2731" if m > 0.2 else "#3d4a57"                           # boca con su rejilla
            elif abs(v) >= abs(u): c = "#4a5a6b" if v < 0 else "#2e3945"
            else: c = "#3f4d5c" if u < 0 else "#36434f"
            P_(xx, yy, c)
    od.rectangle((ix0, iy0, ix1, iy1), outline=hexc("#262f3a") + (255,))
    od.rectangle((x0, y0, x1, y1), outline=hexc("#1f2731") + (255,))
    fy0, fy1 = y1 + 1, base                                                                 # base: su cara mira hacia abajo, en sombra,
    ORect(x0, fy0, x1, fy1, "#232c36")                                                     # y arriba la sombra que le hace la campana
    for k, c in enumerate(("#1b222b", "#1e252e", "#202831")): ORect(x0, fy0 + k, x1, fy0 + k, c)
    for sx in (x0, x1 - 3):                                                                 # cantos con remaches
        ORect(sx, fy0 + 3, sx + 3, fy1, "#29333e")
        for by in range(fy0 + 4, fy1, 4): P_(sx + 1, by, "#52637a"); P_(sx + 2, by + 1, "#1a2129")
    ORect(x0, fy1 - 2, x1, fy1, "#2b3642"); ORect(x0, fy1 - 2, x1, fy1 - 2, "#3a4856")      # barra inferior
    ORect(x0, fy1 + 1, x1, fy1 + 1, "#151b22")
    od.line((x0, fy0, x0, fy1), fill=hexc("#1a222b") + (255,)); od.line((x1, fy0, x1, fy1), fill=hexc("#1a222b") + (255,))
for rk in HOODS: hood(rk)
# tuberias: cilindros sombreados con la luz de arriba a la izquierda, codos redondeados, bridas en las uniones y collarin
# donde entran en la campana. pipe(): el camino (esquinas en angulo recto, que se redondean), su radio y donde van las
# bridas (distancia desde el principio); fade: el tramo final que se pierde en la oscuridad del vacio
PIPE_RAMP = np.array([hexc(c) for c in ("#a3b6c8", "#8197ab", "#687d91", "#53667a", "#425264", "#33404e", "#252e38")], float)
LDIR = np.array([-0.45, -0.89])
from scipy.spatial import cKDTree
def path_samples(pts, bend):
    out, s = [], 0.0
    def seg(p, q):
        nonlocal s
        p, q = np.array(p, float), np.array(q, float); n = max(1, int(np.linalg.norm(q - p) * 4))
        for k in range(n):
            t = k / n; out.append((*(p + (q - p) * t), s)); s += np.linalg.norm(q - p) / n
    cur = pts[0]
    for i in range(1, len(pts) - 1):
        p, c, q = map(lambda v: np.array(v, float), (pts[i - 1], pts[i], pts[i + 1]))
        d1, d2 = (c - p) / np.linalg.norm(c - p), (q - c) / np.linalg.norm(q - c)
        A_, B_ = c - d1 * bend, c + d2 * bend; C_ = A_ + d2 * bend
        seg(cur, A_)
        a0 = np.arctan2(*(A_ - C_)[::-1]); a1 = np.arctan2(*(B_ - C_)[::-1]); da = (a1 - a0 + np.pi) % (2 * np.pi) - np.pi
        n = int(abs(da) * bend * 4) + 1
        for k in range(n):
            ang = a0 + da * k / n; out.append((C_[0] + bend * np.cos(ang), C_[1] + bend * np.sin(ang), s)); s += abs(da) * bend / n
        cur = B_
    seg(cur, pts[-1]); out.append((*np.array(pts[-1], float), s))
    return np.array(out)
def pipe(pts, r=6, bend=9, flanges=(), fade=None):
    global ov, od
    S = path_samples(pts, bend); tree = cKDTree(S[:, :2])
    x0, y0 = int(S[:, 0].min()) - r - 6, int(S[:, 1].min()) - r - 6; x1, y1 = int(S[:, 0].max()) + r + 8, int(S[:, 1].max()) + r + 8
    ys, xs = np.mgrid[y0:y1, x0:x1]; P = np.stack([xs.ravel() + 0.5, ys.ravel() + 0.5], 1)
    a_ = np.asarray(ov).copy()
    dsh, _ = tree.query(P - np.array([2.0, 5.0]))                                           # sombra al suelo (abajo)
    dd, ii = tree.query(P); near = S[ii]
    fl = np.zeros(len(P), bool)
    for f in flanges: fl |= np.abs(near[:, 2] - f) < 1.6
    rad = np.where(fl, r + 1.5, r)
    inside = dd <= rad
    for j, sgn in ((0, 1), (len(S) - 1, -1)):                                               # extremos planos (cortados, no redondos)
        t = S[min(j + sgn * 4, len(S) - 1) if sgn > 0 else max(j - 4, 0), :2] - S[j, :2]; t = t / np.linalg.norm(t)
        inside &= ~((ii == j) & (((P - S[j, :2]) @ t) < 0))
    for k in np.where((dsh <= r) & ~inside)[0]:
        X, Y = int(P[k, 0]), int(P[k, 1])
        if fade and Y > fade[0]: continue                                                  # (sobre el vacio no hay sombra)
        if 0 <= X < AW and 0 <= Y < AH and a_[Y, X, 3] == 0: a_[Y, X] = (8, 12, 22, 95)
    nrm = (P - near[:, :2]) / np.maximum(dd, 1e-6)[:, None]
    lum = (nrm @ LDIR) * np.clip(dd / rad, 0, 1)                                            # en el centro, tono medio
    idx = np.clip(((1 - (lum + 1) / 2) * (len(PIPE_RAMP) - 1)).round().astype(int), 0, len(PIPE_RAMP) - 1)
    idx = np.where(fl, np.maximum(idx - 1, 0), idx)                                         # las bridas, un punto mas claras
    idx = np.where(dd > rad - 1, len(PIPE_RAMP) - 1, idx)                                   # contorno: el tono oscuro del tubo
    for k in np.where(inside)[0]:
        X, Y = int(P[k, 0]), int(P[k, 1])
        if not (0 <= X < AW and 0 <= Y < AH): continue
        c = PIPE_RAMP[idx[k]]; a = 255
        if fade and Y > fade[0]:                                                            # se pierde en la oscuridad (se mezcla)
            f = min(1, (Y - fade[0]) / (fade[1] - fade[0])); c = c * (1 - 0.5 * f); a = int(255 * (1 - f))
        if a: a_[Y, X] = (*c.astype(int), a)
    ov = Image.fromarray(a_); od = ImageDraw.Draw(ov)
# izquierda: sale de la campana por la base, va a la izquierda y baja al vacio por el borde
ycl = (HOODS[0][1] + HOODS[0][3]) * A - 16; exl = RACKS[2][0] * A - 10; hl = RACKS[0][0] * A
pipe([(hl, ycl), (exl, ycl), (exl, ycl + 3 * A)], flanges=(1.5, 20), fade=(ycl + 2 * A, ycl + 3 * A))   # (collarin en la campana)
# derecha: un tramo sale de la campana hacia la balsa y se mete en el agua; otro sale por la derecha y baja al vacio
yc = (HOODS[1][1] + HOODS[1][3]) * A - 16; hx0 = HOODS[1][0] * A; hx1 = (HOODS[1][0] + HOODS[1][2]) * A - 1; exr = hx1 + 22
xw = RACKS[1][0] * A - 10                                                                    # (ya sobre el agua)
pipe([(hx0, yc), (xw, yc), (xw, yc + 26)], flanges=(1.5, 22), fade=(yc + 8, yc + 26))
pipe([(hx1 + 1, yc), (exr, yc), (exr, yc + 2 * A)], flanges=(1.5,), fade=(yc + A, yc + 2 * A))
runs = []                                                                       # barandilla de la balsa: la de todo el juego (barandilla.py),
for x in POOL_RAIL:                                                             #   con su pintura naranja, en el borde (la fila de encima de
    if runs and runs[-1][1] == x: runs[-1][1] = x + 1                           #   la pared), por tramos: el hueco del salto la corta. En esta
    else: runs.append([x, x + 1])                                               #   capa (con prioridad) tapa a Snake si pasa por detras
for x0, x1 in runs:
    barandilla.rail_h_px(lambda a, b, c, d, col: ORect(a, b, c - 1, d - 1, col), x0 * A, x1 * A, POOLWALL[2] * A, True, True,
                         pal=("#e39a52", "#d07a34", "#a85e28"), shadow=False)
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
        elif (x, y) in GRATE_WALK + GRATE_PIPE: layers[0][y][x] = add(CRAWLF, at)         # (la misma rejilla, de pie)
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
WSH = np.zeros((A, A, 4), np.uint8)
for k in range(14): WSH[k, :] = (4, 14, 22, int(190 * (1 - k / 14) ** 0.8))
for y in range(1, H):
    for x in range(W):
        if cls[y][x] == "water" and cls[y - 1][x] not in ("water", "stone"):
            under = layers[1][y][x]
            t = WSH if not (isinstance(under, int) and under >= 0) else np.asarray(Image.alpha_composite(Image.fromarray(tiles[under]), Image.fromarray(WSH)))
            layers[1][y][x] = add(t, cell_attr(x, y))
# donde el suelo acaba sobre el vacio por abajo: su cara (mira hacia abajo, en sombra) que cae y se pierde en la oscuridad
def put1(x, y, t):
    under = layers[1][y][x]
    if isinstance(under, int) and under >= 0: t = np.asarray(Image.alpha_composite(Image.fromarray(tiles[under]), Image.fromarray(t)))
    layers[1][y][x] = add(t, cell_attr(x, y))
def cliff(x, y):                                            # la cara es del mismo suelo, en sombra, cada vez mas oscura hasta perderse
    src = FLOOR[(y % 8) * A:(y % 8 + 1) * A, (x % 8) * A:(x % 8 + 1) * A].astype(float)
    t = np.zeros((A, A, 4), np.uint8)
    for k in range(A):
        f = 0.62 * (1 - k / A) ** 1.4 + 0.05
        t[k, :, :3] = (src[k] * f + np.array([6, 10, 18]) * (1 - f)).clip(0, 255)
        t[k, :, 3] = int(255 * min(1, (A - k) / 6))
    t[0, :, :3] = hexc("#566b82")                                                              # canto
    return t
for y in range(H - 1):
    for x in range(W):
        if cls[y][x] == "floor" and cls[y + 1][x] == "rock" and (x, y) not in blocked_obj: put1(x, y + 1, cliff(x, y + 1))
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
            under = layers[1][y][x]; g = layers[0][y][x]
            if isinstance(under, int) and under >= 0:
                if isinstance(g, int) and g >= 0:                                           # charco/sombra: se funde con el suelo (capa 1), asi
                    layers[0][y][x] = add(np.asarray(Image.alpha_composite(Image.fromarray(tiles[g]), Image.fromarray(tiles[under]))), attrs[g])   # no sube de prioridad
                else:                                                                       # sobre agua animada: se mezcla con la estructura
                    t = np.asarray(Image.alpha_composite(Image.fromarray(tiles[under]), Image.fromarray(np.ascontiguousarray(t))))
            layers[1][y][x] = add(t, (0 if cls[y][x] == "water" and (x, y) not in blocked_obj else ca[0], pr, 16 if cls[y][x] == "water" else (18 if (x, y) in CRAWL else ca[2])))   # (en el agua, pasable salvo lo bloqueado: el tubo)
        t = OBJ[y * A:(y + 1) * A, x * A:(x + 1) * A]
        if t[..., 3].any(): layers[2][y][x] = add(t, cell_attr(x, y))
n_block = len(tiles)
# foso del ascensor (eventos 20-25): pared trasera que baja a oscuras
def lift_frame(dd, ox, oy):                                          # fondo comun (los railes van solo por encima, en la torre)
    w, h = gx1 - gx0, 2 * A
    dd.rectangle((ox, oy, ox + w - 1, oy + h - 1), fill=hexc("#0a0e13"))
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

pit_img = Image.new("RGBA", (gx1 - gx0 + 6, 2 * A), (0, 0, 0, 0)); lift_pit(ImageDraw.Draw(pit_img), 3, 0)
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
