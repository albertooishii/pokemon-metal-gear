#!/usr/bin/env python3
"""Pinta el Helipuerto en pixel art (16 px por tile, x2) y lo corta en tiles unicos (como paint_dock.py).
Salida: game/Graphics/Tilesets/Shadow Moses Heliport.png, tools/baked/heli.json, work/heli_paint.png"""
import sys, json
sys.path.insert(0, "tools")
import numpy as np
from PIL import Image, ImageDraw
from paintlib import fbm, dither_levels, slice_unique, rng
from layout_heli import *

A = 16
AW, AH = W * A, H * A
def hexc(h): h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
def ramp(*hs): return np.array([hexc(h) for h in hs], dtype=np.uint8)
img = Image.new("RGB", (AW, AH)); d = ImageDraw.Draw(img)
def R(x0, y0, x1, y1, c): d.rectangle((x0, y0, x1 - 1, y1 - 1), fill=hexc(c))
def O(x0, y0, x1, y1, c): d.rectangle((x0, y0, x1 - 1, y1 - 1), outline=hexc(c))
def L(x0, y0, x1, y1, c, w=1): d.line((x0, y0, x1, y1), fill=hexc(c), width=w)
def P(x, y, c): d.point((x, y), fill=hexc(c))
def cellmask(cl):
    m = np.zeros((AH, AW), bool)
    for x, y in cl: m[y * A:(y + 1) * A, x * A:(x + 1) * A] = True
    return m
def cells(*names): return cellmask([(x, y) for y in range(H) for x in range(W) if cls[y][x] in names])
def paint(mask, arr):
    global img, d
    a = np.asarray(img).copy(); a[mask] = arr[mask]; img = Image.fromarray(a); d = ImageDraw.Draw(img)
def darken(mask, k):
    global img, d
    a = np.asarray(img).astype(float); a[mask] *= k; img = Image.fromarray(a.astype("uint8")); d = ImageDraw.Draw(img)
def tex(seed, pal, base=24, k=0.7): return pal[dither_levels(fbm(AH, AW, seed, base, 3), len(pal), k)]

# ---------- fondo: montana y abismo ----------
paint(np.ones((AH, AW), bool), tex(1, ramp("#0b0f18", "#111827", "#18213a", "#202c48"), 20, 0.8))
# ---------- nieve ----------
snow = cells("snow")
paint(snow, tex(2, ramp("#aebdd2", "#c4d1e2", "#d7e1ee", "#e9f0f8"), 26, 0.6))
r_ = rng(5); a = np.asarray(img).copy()
for _ in range(500):                                        # destellos y huellas sueltas
    x, y = int(r_.integers(0, AW)), int(r_.integers(0, AH))
    if snow[y, x]: a[y, x] = hexc("#ffffff") if r_.random() < 0.6 else hexc("#9fb0c8")
img = Image.fromarray(a); d = ImageDraw.Draw(img)
# borde del acantilado: el borde de la nieve se erosiona (no escalonado) y debajo cae una pared de roca nevada
void = cells("void")
yy, xx = np.mgrid[0:AH, 0:AW]
near = np.zeros((AH, AW), bool)                                  # banda de 10 px junto al abismo
for k in range(1, 11):
    for dy_, dx_ in ((k, 0), (-k, 0), (0, k), (0, -k)): near |= np.roll(np.roll(void, dy_, 0), dx_, 1)
bite = snow & near & (fbm(AH, AW, 31, 6, 2) > 0.55)             # mordiscos irregulares en el borde
bite &= ~cellmask([(x, y) for y in range(H) for x in range(W) if cls[y][x] == "snow" and y < 33 and 4 <= x <= 39])
vis_snow = snow & ~bite
face = np.zeros((AH, AW), bool); depth = np.zeros((AH, AW), int)
for k in range(1, 40):                                           # pared bajo los bordes sur (hasta 40 px)
    m = np.roll(vis_snow, k, 0) & ~vis_snow & ~face & (cells("void") | bite); face |= m; depth[m] = k
side = np.zeros((AH, AW), bool)
for k in range(1, 7):
    for sx in (1, -1): side |= np.roll(vis_snow, sx * k, 1) & ~vis_snow & (cells("void") | bite)
side &= ~face
rock = ramp("#3b4a69", "#4b5d82", "#5d719a", "#7488b0")[dither_levels(fbm(AH, AW, 33, 8, 3), 4, 0.8)]
streak = (fbm(AH, AW, 34, 4, 2) > 0.62)                          # vetas de nieve en la roca
rock[streak] = hexc("#b7c5d9")
shade = np.clip(1.0 - depth / 55.0, 0.35, 1.0)[..., None]
paint(face | side, (rock * np.where(side[..., None], 0.8, shade)).astype(np.uint8))
lip = vis_snow & (np.roll(face | side, -1, 0) | np.roll(face | side, 1, 1) | np.roll(face | side, -1, 1))
a = np.asarray(img).copy(); a[lip] = hexc("#f6f9fd"); img = Image.fromarray(a); d = ImageDraw.Draw(img)
# ---------- hierba alta nevada (zona de captura) ----------
# Mancha redondeada de hierba alta del kit Pokemon Essentials BW (referencias/essentials_bw/Outdoor_winter.png,
# bloque 3x3 en (128,128): esquinas, bordes y centro; pixeles al doble -> a escala de arte), con nieve en las puntas:
# los tonos claros de cada mata pasan a nieve y el verde se enfria.
kit = np.asarray(Image.open("referencias/essentials_bw/Outdoor_winter.png").convert("RGBA")).astype(float)[128:224:2, 128:224:2]
lum = kit[..., :3] @ [0.3, 0.59, 0.11]; solid = kit[..., 3] > 250
cut = np.quantile(lum[solid], [0.22, 0.5, 0.78, 0.92])                  # 5 tonos por luminosidad: solo los mas claros, nieve
WINTER = np.array([hexc(h)[:3] for h in ("#1d4a43", "#2c6a5c", "#3f8c74", "#68b092", "#eef4fb")], float)
snowy = kit.copy(); snowy[solid, :3] = WINTER[np.searchsorted(cut, lum[solid])]
a = np.asarray(img).astype(float)
for x, y in SNOWGRASS:
    col = 0 if (x - 1, y) not in SNOWGRASS else 2 if (x + 1, y) not in SNOWGRASS else 1
    row = 0 if (x, y - 1) not in SNOWGRASS else 2 if (x, y + 1) not in SNOWGRASS else 1
    t = snowy[row * A:(row + 1) * A, col * A:(col + 1) * A]; al = t[..., 3:4] / 255.0
    dst = a[y * A:(y + 1) * A, x * A:(x + 1) * A, :3]
    a[y * A:(y + 1) * A, x * A:(x + 1) * A, :3] = dst * (1 - al) + t[..., :3] * al
img = Image.fromarray(a.astype(np.uint8)); d = ImageDraw.Draw(img)
# ---------- asfalto ----------
road = cells("asphalt")
paint(road, tex(11, ramp("#2e333d", "#353b47", "#3d4452"), 18, 0.6))
x0, y0, x1, y1 = ROAD
for y in range(y0 * A + 6, (y1 + 1) * A, 22): R((x0 + x1 + 1) * A // 2 - 1, y, (x0 + x1 + 1) * A // 2 + 1, y + 12, "#b8a24a")   # linea central
drift = road & (fbm(AH, AW, 12, 10, 3) > 0.74)                                      # ventisca sobre el asfalto
a = np.asarray(img).copy(); a[drift] = hexc("#8f9db2"); a[drift & (fbm(AH, AW, 14, 6, 2) > 0.5)] = hexc("#b9c6d8"); img = Image.fromarray(a); d = ImageDraw.Draw(img)
# ---------- fachada del hangar ----------
wall = cells("wall"); paint(wall, tex(13, ramp("#5c6676", "#677284", "#717d90"), 30, 0.5))
ux0, uy0, ux1, uy1 = UPPER
for x in range(ux0 * A, (ux1 + 1) * A, 32):                 # paneles del 2F con ventanucos
    L(x, 0, x, (uy1 + 1) * A - 1, "#4a5362")
    R(x + 8, 18, x + 24, 26, "#2a3140"); R(x + 9, 19, x + 23, 21, "#52627a")
R(ux0 * A, (uy1 + 1) * A - 4, (ux1 + 1) * A, (uy1 + 1) * A, "#3d4554")
cx0, cy, cx1, _ = CATWALK                                   # pasarela del 2F: rejilla y barandilla
R(cx0 * A, cy * A, (cx1 + 1) * A, (cy + 1) * A, "#4b5566")
for x in range(cx0 * A, (cx1 + 1) * A, 3): L(x, cy * A + 2, x, cy * A + 12, "#3c4452")
R(cx0 * A, cy * A + 12, (cx1 + 1) * A, cy * A + 14, "#9aa8bb"); R(cx0 * A, cy * A + 14, (cx1 + 1) * A, cy * A + 16, "#2b313c")
for x in range(cx0 * A, (cx1 + 1) * A, 12): R(x, cy * A + 8, x + 2, cy * A + 14, "#9aa8bb")
fx0, fy0, fx1, fy1 = FACADE
for x in range(fx0 * A, (fx1 + 1) * A, 48): L(x, fy0 * A, x, (fy1 + 1) * A - 1, "#4a5362")
R(fx0 * A, (fy1 + 1) * A - 3, (fx1 + 1) * A, (fy1 + 1) * A, "#2e3440")            # zocalo
dx0, dy0, dx1, dy1 = DOOR                                   # persiana de la puerta principal
R(dx0 * A - 4, dy0 * A - 6, (dx1 + 1) * A + 4, (dy1 + 1) * A, "#2a303b")
R(dx0 * A, dy0 * A, (dx1 + 1) * A, (dy1 + 1) * A, "#7c8798")
for y in range(dy0 * A + 2, (dy1 + 1) * A, 4): L(dx0 * A, y, (dx1 + 1) * A - 1, y, "#5d6778")
for xx in range(dx0 * A - 4, (dx1 + 1) * A + 4):
    for yy in range(dy0 * A - 6, dy0 * A - 2): P(xx, yy, "#e0b830" if ((xx + yy) // 4) % 2 == 0 else "#171b21")
for (x, y) in (DUCT_LOW, DUCT_2F):                          # rejillas de ventilacion
    px, py = x * A, y * A
    R(px + 1, py + 5, px + 15, py + 15, "#20262f"); O(px + 1, py + 5, px + 15, py + 15, "#a6b3c4")
    for k in range(py + 7, py + 14, 2): L(px + 3, k, px + 12, k, "#56606e")
for (x, y) in LAMPS:                                        # focos
    px, py = x * A, y * A
    R(px + 2, py + 2, px + 14, py + 10, "#22272f"); R(px + 4, py + 4, px + 12, py + 9, "#f4f0c8"); R(px + 7, py + 10, px + 9, py + 15, "#3a404b")
sx0, sy0, sx1, sy1 = STAIRS                                 # escalera exterior
R(sx0 * A, sy0 * A, (sx1 + 1) * A, (sy1 + 1) * A, "#3b4250")
for y in range(sy0 * A, (sy1 + 1) * A, 5): R(sx0 * A + 2, y, (sx1 + 1) * A - 2, y + 3, "#8d9aae")
L(sx0 * A, sy0 * A, sx0 * A, (sy1 + 1) * A, "#c4cfdc"); L((sx1 + 1) * A - 1, sy0 * A, (sx1 + 1) * A - 1, (sy1 + 1) * A, "#c4cfdc")
# ---------- helipuerto ----------
padm = cells("pad"); paint(padm, tex(15, ramp("#4a5160", "#535b6b", "#5c6576"), 22, 0.5))
px0, py0, px1, py1 = PAD
X0, Y0, X1, Y1 = px0 * A, py0 * A, (px1 + 1) * A, (py1 + 1) * A
O(X0 + 6, Y0 + 6, X1 - 6, Y1 - 6, "#cfd6df")
ccx, ccy, rr = (X0 + X1) // 2, (Y0 + Y1) // 2, 56
d.ellipse((ccx - rr, ccy - rr, ccx + rr, ccy + rr), outline=hexc("#d8c25a"), width=3)
R(ccx - 26, ccy - 30, ccx - 16, ccy + 30, "#e8e8e0"); R(ccx + 16, ccy - 30, ccx + 26, ccy + 30, "#e8e8e0"); R(ccx - 16, ccy - 5, ccx + 16, ccy + 5, "#e8e8e0")
pf = cells("padface"); fy = np.mgrid[0:AH, 0:AW][0] % A
fc = np.zeros((AH, AW, 3), np.uint8); fc[:] = hexc("#3a4150"); fc[fy < 2] = hexc("#7a8496"); fc[fy > A - 3] = hexc("#1c2029")
paint(pf, fc)
for (x, y) in PAD_STEPS:
    for k in range(0, A, 4): R(x * A, y * A + k, (x + 1) * A, y * A + k + 2, "#8d9aae")
RL, RD = "#b9c6d4", "#4f5b6b"                               # barandillas
for x, ya, yb in RAILS_V:
    for y in range(ya, yb + 1):
        if (x, y) in PAD_GAPS: continue
        L(x * A + 7, y * A, x * A + 7, (y + 1) * A - 1, RL); L(x * A + 8, y * A, x * A + 8, (y + 1) * A - 1, RD)
        R(x * A + 5, y * A + 6, x * A + 11, y * A + 9, "#7d8a9a")
for x in range(RAIL_H[0], RAIL_H[1] + 1):
    if (x, PAD_FACE) in PAD_STEPS: continue
    y = RAIL_H[2]; L(x * A, y * A + 9, (x + 1) * A - 1, y * A + 9, RL); L(x * A, y * A + 10, (x + 1) * A - 1, y * A + 10, RD)
    R(x * A + 6, y * A + 5, x * A + 9, y * A + 12, "#7d8a9a")
# ---------- sombras planas ----------
def shadow_of(cl, off):
    m = cellmask(cl); s = np.roll(np.roll(m, off[1], 0), off[0], 1) & ~m
    darken(s & cells("snow", "asphalt", "pad"), 0.68)
shadow_of([(x, y) for y in range(H) for x in range(W) if cls[y][x] in ("wall", "door")], (3, 6))
shadow_of([(x + i, y + j) for x, y, w, h in CRATES + [TRUCK] for i in range(w) for j in range(h)], (3, 4))
shadow_of([(x, y) for x in range(STORE[0], STORE[2] + 1) for y in range(STORE[1], STORE[4] + 1)], (3, 4))
# ---------- camion ----------
tx, ty, tw, th = TRUCK; X0, Y0, X1, Y1 = tx * A, ty * A, (tx + tw) * A, (ty + th) * A
R(X0 + 2, Y0 + 2, X1 - 2, Y0 + 2 * A, "#4f5a3a"); O(X0 + 2, Y0 + 2, X1 - 2, Y0 + 2 * A, "#1c2114")       # cabina
R(X0 + 6, Y0 + 6, X1 - 6, Y0 + 14, "#7fa4b8"); R(X0 + 7, Y0 + 7, X1 - 7, Y0 + 9, "#c8e0ea")              # parabrisas
R(X0 + 4, Y0 + 18, X1 - 4, Y0 + 2 * A - 2, "#5e6b45")
R(X0 + 1, Y0 + 2 * A, X1 - 1, Y1 - 1, "#6b7550"); O(X0 + 1, Y0 + 2 * A, X1 - 1, Y1 - 1, "#1c2114")      # caja con lona
for y in range(Y0 + 2 * A + 6, Y1 - 2, 8): L(X0 + 2, y, X1 - 3, y, "#566040")
R(X0 + 3, Y1 - 5, X1 - 3, Y1 - 1, "#262b1c")                                                            # trasera abierta
R(X0 + 4, Y0 + 2 * A + 1, X1 - 4, Y0 + 2 * A + 5, "#e8eef4")                                             # nieve en el techo
# ---------- almacen ----------
gx0, gy0, gx1, gf0, gf1 = STORE; X0, X1 = gx0 * A, (gx1 + 1) * A
R(X0, gy0 * A, X1, gf0 * A, "#4b5463"); O(X0, gy0 * A, X1, gf0 * A, "#1c2029")
R(X0 + 2, gy0 * A + 2, X1 - 2, gy0 * A + 10, "#e6edf5")                                                  # nieve en el tejado
for x in range(X0 + 16, X1, 16): L(x, gy0 * A + 10, x, gf0 * A - 2, "#3e4655")
R(X0, gf0 * A, X1, (gf1 + 1) * A, "#6d7686"); O(X0, gf0 * A, X1, (gf1 + 1) * A, "#1c2029")
R(X0 + 24, gf0 * A + 10, X1 - 24, (gf1 + 1) * A, "#4a5262")                                              # puerta enrollable
for y in range(gf0 * A + 12, (gf1 + 1) * A, 4): L(X0 + 24, y, X1 - 25, y, "#3a414e")
# ---------- cajas (con nieve encima) ----------
for x, y, w, h in CRATES:
    X0, Y0, X1, Y1 = x * A, y * A, (x + w) * A, (y + h) * A; top = 10
    R(X0 + 1, Y0 + 1, X1 - 1, Y0 + top, "#eef3f9"); R(X0 + 1, Y0 + top, X1 - 1, Y1 - 1, "#a7804e")
    for lx in range(X0 + 6, X1 - 3, 6): R(lx, Y0 + top + 1, lx + 1, Y1 - 2, "#7d5b33")
    L(X0 + 2, Y0 + top + 2, X1 - 3, Y1 - 3, "#8c6a3e"); L(X1 - 3, Y0 + top + 2, X0 + 2, Y1 - 3, "#8c6a3e")
    O(X0 + 1, Y0 + 1, X1 - 1, Y1 - 1, "#3b2a17")
# ---------- ascensor: plataforma y torre ----------
lx0, ly0, lx1, ly1 = LIFT; X0, Y0, X1, Y1 = lx0 * A, ly0 * A, (lx1 + 1) * A, (ly1 + 1) * A
R(X0 - 3, Y0, X1 + 3, Y1, "#0a0e13"); R(X0, Y0 + 2, X1, Y1, "#56687a")
for k in range(Y0 + 4, Y1 - 4, 3): L(X0 + 1, k, X1 - 2, k, "#43525f")
for xx in range(X0, X1):
    for yy in range(Y1 - 4, Y1): P(xx, yy, "#e0b830" if ((xx + yy) // 4) % 2 == 0 else "#171b21")
for bx in (X0 - 3, X1 - 1): R(bx, Y0, bx + 3, Y1, "#3d4b5a"); L(bx + 1, Y0, bx + 1, Y1 - 1, "#8ea3b4")
tx0, ty0, tx1, ty1 = LATTICE; X0, X1 = tx0 * A, (tx1 + 1) * A
R(X0, ty0 * A, X1, AH, "#06090e")
for bx in (X0, X1 - 6): R(bx, ty0 * A, bx + 6, AH, "#3d4b5a"); R(bx + 1, ty0 * A, bx + 2, AH, "#7e93a5")
cw = (X1 - X0 - 12) // 3
for row in range(ty0, H):
    for k in range(3):
        xa = X0 + 6 + k * cw; L(xa, row * A, xa + cw, (row + 1) * A, "#7b8fa1", 2); L(xa + cw, row * A, xa, (row + 1) * A, "#5f7386", 2)
    L(X0 + 6, row * A, X1 - 6, row * A, "#98adbd", 2)
px_, py_ = PANEL[0] * A, PANEL[1] * A
R(px_ + 4, py_ + 3, px_ + 12, py_ + 13, "#26323e"); O(px_ + 4, py_ + 3, px_ + 12, py_ + 13, "#93a9ba"); R(px_ + 6, py_ + 5, px_ + 10, py_ + 8, "#46e084"); R(px_ + 6, py_ + 10, px_ + 10, py_ + 12, "#e35548")

# ---------- escalar x2 y cortar ----------
big = img.resize((AW * 2, AH * 2), Image.NEAREST); img.save("work/heli_paint_1x.png")
attr = [[((0x40, 0, 2) if (x, y) in SNOWGRASS else (0, 0, 0)) if cls[y][x] in WALKABLE and (x, y) not in blocked_obj else (15, 0, 0) for x in range(W)] for y in range(H)]
atlas, grid, attrs = slice_unique(np.asarray(big).astype(float), attr, W, H)
atlas.save("game/Graphics/Tilesets/Shadow Moses Heliport.png")
json.dump({"w": W, "h": H, "grid": grid, "attrs": attrs, "tileset": "Shadow Moses Heliport", "tiles": len(attrs)}, open("tools/baked/heli.json", "w"))
big.save("work/heli_paint.png")
print("tiles unicos:", len(attrs), "de", W * H)
