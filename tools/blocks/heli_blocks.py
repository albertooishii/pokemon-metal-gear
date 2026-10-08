#!/usr/bin/env python3
"""Helipuerto montado con BLOQUES (mismo estilo que el Muelle: luz de arriba, caras que miran hacia abajo en sombra,
sombras al suelo, colores apagados de MGS). Plano: tools/layout_heli.py (fiel al mapa de VGCartography).
  capa 1: suelo (nieve, asfalto, hormigon del helipuerto, vacio) y la cara de los acantilados
  capa 2: hierba alta nevada (kit Essentials-BW), marcas del helipuerto y sombras
  capa 3: objetos (fachada, edificio escalonado, almacen, camion, cajas, barandillas, luces, ascensor)
Salida en work/blocks/: tileset, heli_blocks.json y vista previa. Uso: python3 tools/blocks/heli_blocks.py"""
import sys, json, os
sys.path.insert(0, "tools")
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage
from paintlib import dither_levels, rng
from layout_heli import *

OUT = "work/blocks/"; os.makedirs(OUT, exist_ok=True)
A = 16; AW, AH = W * A, H * A
def hexc(h): h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
def ramp(*hs): return np.array([hexc(h) for h in hs], dtype=np.uint8)
def periodic(n, seed, sig):
    r = rng(seed); v = sum(ndimage.gaussian_filter(r.random((n, n)), s, mode="wrap") * w for s, w in sig)
    return (v - v.min()) / (v.max() - v.min() + 1e-9)
P = 128
def tile_of(tex, x, y): return tex[(y % 8) * A:(y % 8 + 1) * A, (x % 8) * A:(x % 8 + 1) * A]
def cellmask(cl):
    m = np.zeros((AH, AW), bool)
    for x, y in cl: m[y * A:(y + 1) * A, x * A:(x + 1) * A] = True
    return m
def cm(*names): return cellmask([(x, y) for y in range(H) for x in range(W) if cls[y][x] in names])

# =============================== TEXTURAS QUE SE REPITEN (cada 8x8 casillas) ===============================
VOID = ramp("#090c14", "#0d121c", "#121a28", "#182235")[dither_levels(periodic(P, 1, ((10, 0.8), (3, 0.2))), 4, 0.7)]
SNOW = ramp("#b4c1d6", "#c2cee0", "#cfd9e8", "#dbe3ef")[dither_levels(0.2 + periodic(P, 2, ((14, 1.0), (4, 0.25))) * 0.6, 4, 0.35)].copy()
sp = rng(3).random((P, P)); SNOW[sp > 0.993] = hexc("#f2f6fb"); SNOW[sp < 0.006] = hexc("#a3b1c8")   # destellos
ASPH = ramp("#2c313b", "#30353f", "#343a45")[dither_levels(0.3 + periodic(P, 4, ((12, 1.0), (3, 0.3))) * 0.4, 3, 0.25)].copy()
sp = rng(5).random((P, P)); ASPH[sp > 0.985] = hexc("#3f4652"); ASPH[sp < 0.012] = hexc("#262a33")
CONC = ramp("#454c59", "#4a5260", "#4f5766")[dither_levels(0.3 + periodic(P, 6, ((12, 1.0), (3, 0.3))) * 0.4, 3, 0.25)].copy()
CONC_FLAT = CONC.copy()                                                            # el mismo hormigon, sin juntas (rampa)
for g in (0, 64):                                                                   # losas del helipuerto
    CONC[:, g] = hexc("#353b46"); CONC[g, :] = hexc("#353b46"); CONC[1:, g + 1] = hexc("#596273"); CONC[g + 1, 1:] = hexc("#596273")

# =============================== CAPA DE SUELO (pintada entera; luego se corta en bloques) ===============================
G = np.zeros((AH, AW, 3), np.uint8)
def tiled(t): return np.tile(t, (AH // P + 1, AW // P + 1, 1))[:AH, :AW]
G[:] = tiled(VOID)
# nieve con borde irregular hacia el vacio (ruido periodico: se repite)
S = (cellmask([(x, y) for y in range(H) for x in range(W) if cls[y][x] not in ("void", "lattice")])).astype(float)   # todo lo que no es vacio
nz = np.tile(periodic(64, 31, ((3, 1.0),)), (AH // 64 + 1, AW // 64 + 1))[:AH, :AW]
solid = S > 0.5
soft = (ndimage.gaussian_filter(S, 7.0) + (nz - 0.5) * 0.35) > 0.5
snowm = (soft & ndimage.binary_dilation(solid, iterations=10)) | ndimage.binary_erosion(solid, iterations=6)   # esquinas redondeadas (sin escalones)
snowm |= cm("asphalt", "pad", "padface", "stairs", "lift", "ramp").astype(bool)
G[snowm] = tiled(SNOW)[snowm]
# acantilado: bajo cada borde sur de la nieve, una pared de roca nevada en sombra que se pierde en el vacio
ROCKF = ramp("#2a3550", "#334060", "#3c4b6e", "#4a5a80")[dither_levels(np.tile(periodic(64, 33, ((2, 1.0),)), (AH // 64 + 1, AW // 64 + 1))[:AH, :AW], 4, 0.8)]
streak = np.tile(periodic(64, 34, ((1.2, 1.0),)), (AH // 64 + 1, AW // 64 + 1))[:AH, :AW] > 0.66
depth = np.zeros((AH, AW), int); face = np.zeros((AH, AW), bool)
for k in range(1, 30):
    m = np.roll(snowm, k, 0) & ~snowm & ~face; face |= m; depth[m] = k
fcol = ROCKF.astype(float); fcol[streak] = hexc("#8e9cb6")
fk = np.clip(1.0 - depth / 30.0, 0.0, 1.0)[..., None] ** 1.3                       # cada vez mas oscura hacia abajo
G[face] = (fcol * (0.25 + 0.75 * fk) + np.array(hexc("#090c14")) * (1 - fk) * 0.75)[face].clip(0, 255).astype(np.uint8)
side = np.zeros((AH, AW), bool)
for k in range(1, 6):
    for sx in (1, -1): side |= np.roll(snowm, sx * k, 1) & ~snowm & ~face
G[side] = (G[side] * 0.6).astype(np.uint8)                                         # los lados caen en sombra
lip = snowm & ~np.roll(snowm, -1, 0); G[lip] = hexc("#eef3f9")                      # canto nevado
G[snowm & np.roll(face, -2, 0) & ~lip] = hexc("#a9b7cd")
# asfalto con marcas
road = cm("asphalt") > 0; G[road] = tiled(ASPH)[road]
rx0, ry0, rx1, ry1 = ROAD; cxr = (rx0 + rx1 + 1) * A // 2
for y in range(ry0 * A + 6, (ry1 + 1) * A, 24): G[y:y + 12, cxr - 1:cxr + 1] = hexc("#9a8c52")   # linea central (apagada)
for xe in (rx0 * A + 3, (rx1 + 1) * A - 4): G[ry0 * A:(ry1 + 1) * A, xe] = hexc("#6b7380")   # lineas de borde
G[ry0 * A:ry0 * A + 2, rx0 * A:(rx1 + 1) * A] = hexc("#1f232b")                                  # sombra de la fachada
# helipuerto: hormigon y su cara sur
pad = cm("pad") > 0; G[pad] = tiled(CONC)[pad]
pf = cm("padface") > 0; fy = np.mgrid[0:AH, 0:AW][0] % A
pfc = np.zeros((AH, AW, 3), np.uint8); pfc[:] = hexc("#2c323d"); pfc[fy < 2] = hexc("#6a7486"); pfc[fy > A - 4] = hexc("#1a1f27")
G[pf] = pfc[pf]
for x, y in PAD_STEPS:                                                              # escalones
    for k in range(4):
        G[y * A + k * 4:y * A + k * 4 + 4, x * A:(x + 1) * A] = hexc(["#7c879a", "#667185", "#525c6e", "#414a5a"][k]); G[y * A + k * 4, x * A:(x + 1) * A] = hexc("#a3aebf")

# =============================== CAPA DE OBJETOS (RGBA) ===============================
obj = Image.new("RGBA", (AW, AH), (0, 0, 0, 0)); d = ImageDraw.Draw(obj)
def C(c): return (hexc(c) + (255,)) if isinstance(c, str) else c
def R(x0, y0, x1, y1, c):
    c = C(c)
    if len(c) == 3: c = c + (255,)
    if c[3] == 255: d.rectangle((x0, y0, x1 - 1, y1 - 1), fill=c); return
    tmp = Image.new("RGBA", (x1 - x0, y1 - y0), c)                                  # semitransparente: se mezcla, no hace agujero
    obj.alpha_composite(tmp, (x0, y0))
def O(x0, y0, x1, y1, c): d.rectangle((x0, y0, x1 - 1, y1 - 1), outline=C(c))
def L(x0, y0, x1, y1, c, w=1): d.line((x0, y0, x1, y1), fill=C(c), width=w)
def Pt(x, y, c): d.point((x, y), fill=C(c))
# sombras al suelo (hacia abajo)
shadow = np.zeros((AH, AW), bool)
def shadow_of(cl, off): global shadow; m = cellmask(cl); shadow |= np.roll(np.roll(m, off[1], 0), off[0], 1) & ~m
shadow_of([(x, y) for y in range(H) for x in range(W) if cls[y][x] in ("wall", "door")], (1, 8))
shadow_of([(x, y) for x0, y0, x1, y1 in TERRACES for x in range(x0, x1 + 1) for y in range(y0, y1 + 1)], (1, 7))
shadow_of([(x, y) for x in range(STORE[0], STORE[2] + 1) for y in range(STORE[1], STORE[4] + 1)], (1, 7))
shadow_of([(x + i, y + j) for x, y, w, h in CRATES + ROAD_CRATES + LEFT_CRATES for i in range(w) for j in range(h)], (1, 6))
shadow_of(STAIR1 + [(38, 9), (39, 9)], (1, 6))                                                          # la escalera tambien da sombra
sd = ImageDraw.Draw(sh_img := Image.new("L", (AW, AH), 0))
tx, ty, tw, th = TRUCK; sd.rounded_rectangle((tx * A + 3, ty * A + 8, (tx + tw) * A - 1, (ty + th) * A + 5), 4, fill=255)
sd.rounded_rectangle((TENT[0] * A + 2, (TENT[1] + TENT[3]) * A - 2, (TENT[0] + TENT[2]) * A + 1, (TENT[1] + TENT[3]) * A + 6), 3, fill=255)   # carpa
shadow |= np.asarray(sh_img) > 0
ground_ok = cm("snow", "asphalt", "pad") > 0
shadow &= ground_ok
fringe = ndimage.binary_dilation(shadow, iterations=1) & ~shadow & ground_ok
a = np.asarray(obj).copy(); a[shadow] = (8, 12, 26, 110); a[fringe] = (8, 12, 26, 55); obj = Image.fromarray(a); d = ImageDraw.Draw(obj)

# ---- fachada del hangar: hormigon en paneles; la planta baja (cara que mira abajo) mas oscura ----
def panel_wall(x0, y0, x1, y1, base, lite, dark, step):
    R(x0, y0, x1, y1, base)
    for xx in range(x0, x1, step):
        xe = min(xx + step, x1)                                                        # el ultimo panel no se sale del muro
        R(xx, y0, xx + 1, y1, dark); R(xx + 1, y0, xx + 2, y1, lite)                    # juntas
        if xe - xx > 14:
            R(xx + 6, y0 + 6, xe - 6, y1 - 6, lite); R(xx + 7, y0 + 7, xe - 6, y1 - 6, base)   # panel rehundido
            R(xx + 6, y1 - 7, xe - 6, y1 - 6, dark)
    R(x0, y0, x1, y0 + 2, lite); R(x0, y1 - 3, x1, y1, dark)
# muro trasero del hangar: columnas con escalerillas de servicio (como en MGS1), luz arriba
bx0, by0, bx1, by1 = BACK; X0, X1 = bx0 * A, (bx1 + 1) * A
R(X0, 0, X1, 3 * A, "#596272")
for xx in range(X0, X1 - 47, 48):
    R(xx, 0, xx + 6, 3 * A, "#4a5262"); R(xx, 0, xx + 1, 3 * A, "#6b7584"); R(xx + 5, 0, xx + 6, 3 * A, "#363c48")   # columna
    if (xx // 48) % 2 == 0 and not (xx + 6 < (DUCT_2F[0] + 1) * A + 2 and xx + 26 > DUCT_2F[0] * A - 2):   # escalerilla (no encima del conducto)
        R(xx + 12, 0, xx + 13, 3 * A, "#3e4553"); R(xx + 19, 0, xx + 20, 3 * A, "#3e4553")
        for yy in range(2, 3 * A, 5): R(xx + 12, yy, xx + 20, yy + 1, "#7a8494")
    R(xx + 24, 8, xx + 44, 22, "#4f5767"); R(xx + 24, 8, xx + 44, 9, "#6b7584"); R(xx + 24, 21, xx + 44, 22, "#3a414e")   # panel
R(X0, 0, X1, 2, "#6f7a8a")
# pasarela del 2F: rejilla; el muro trasero le hace sombra
def grating(x0, y0, x1, y1):
    R(x0 * A, y0 * A, (x1 + 1) * A, (y1 + 1) * A, "#454d5b")
    for xx in range(x0 * A, (x1 + 1) * A, 3): R(xx, y0 * A + 2, xx + 1, (y1 + 1) * A - 1, "#363d49")
for (x0, y0, x1, y1) in (WALK_C, WALK_L, WALK_R): grating(x0, y0, x1, y1)
for (x0, y0, x1, y1) in (WALK_C, WALK_L, WALK_R): R(x0 * A, y0 * A, (x1 + 1) * A, y0 * A + 4, (8, 12, 22, 120))   # sombra del muro
R(WALK_L[0] * A, WALK_L[1] * A, (WALK_L[2] + 1) * A, WALK_L[1] * A + 4, (8, 12, 22, 120))
# planta baja: centro metido (debajo de la pasarela central) y alas que salen; caras en sombra hacia abajo
panel_wall(FAC_C[0] * A, FAC_C[1] * A, (FAC_C[2] + 1) * A, (FAC_C[3] + 1) * A, "#4b5361", "#5a6372", "#323844", 48)
R(FAC_C[0] * A, (FAC_C[3] + 1) * A - 4, (FAC_C[2] + 1) * A, (FAC_C[3] + 1) * A, "#262b34")
for r in (FAC_L, FAC_R):
    panel_wall(r[0] * A, r[1] * A, (r[2] + 1) * A, (r[3] + 1) * A, "#515a68", "#626b7b", "#363c48", 48)
    R(r[0] * A, (r[3] + 1) * A - 4, (r[2] + 1) * A, (r[3] + 1) * A, "#272c35")
R(FAC_L[2] * A + A - 3, FAC_L[1] * A, (FAC_L[2] + 1) * A, (FAC_L[3] + 1) * A, "#363c48")   # canto del ala izquierda (lado)
R(FAC_R[0] * A, FAC_R[1] * A, FAC_R[0] * A + 3, (FAC_R[3] + 1) * A, "#6b7584")              # canto del ala derecha (con luz)
panel_wall(40 * A, 5 * A, 42 * A, 6 * A, "#4b5361", "#5a6372", "#323844", 32)           # cara del ala sobre el descanso (mas baja)
R(40 * A, 6 * A - 3, 42 * A, 6 * A, "#262b34")
dx0, dy0, dx1, dy1 = DOOR                                                          # puerta del hangar: dos hojas con aspas
X0, Y0, X1, Y1 = dx0 * A, dy0 * A, (dx1 + 1) * A, (dy1 + 1) * A
R(X0 - 4, Y0 - 4, X1 + 4, Y1, "#2a303a"); R(X0, Y0, X1, Y1, "#3f4755")
for hx0, hx1 in ((X0, (X0 + X1) // 2), ((X0 + X1) // 2, X1)):
    L(hx0 + 2, Y0 + 2, hx1 - 3, Y1 - 4, "#5a6474", 2); L(hx1 - 3, Y0 + 2, hx0 + 2, Y1 - 4, "#5a6474", 2)
    O(hx0 + 1, Y0 + 1, hx1 - 1, Y1 - 2, "#596373")
R((X0 + X1) // 2 - 1, Y0, (X0 + X1) // 2 + 1, Y1, "#232830")
for xx in range(X0 - 4, X1 + 4):
    for yy in range(Y0 - 4, Y0): Pt(xx, yy, "#c9a83a" if ((xx + yy) // 4) % 2 == 0 else "#1c2027")
R(X0, Y1 - 6, X1, Y1, "#2f3540")
# escalera de la derecha como en Pokemon: los tramos suben hacia arriba (peldanos: huella con luz, contrahuella en sombra),
# el primero a la derecha, un descanso y el segundo a su izquierda hasta la pasarela. Debajo del descanso, su muro en sombra.
def flight_up(x0, x1, y0, y1):                              # tramo que sube hacia arriba (de y1 a y0), 4 peldanos por casilla
    X0, X1, Y0, Y1 = x0 * A, (x1 + 1) * A, y0 * A, (y1 + 1) * A; n = (Y1 - Y0) // 4
    for k in range(n):
        yy = Y0 + k * 4; lit = 1 - k / max(1, n - 1) * 0.35                           # los de arriba, mas claros
        tread = tuple(int(v * lit) for v in hexc("#a6b1c1")); riser = tuple(int(v * lit) for v in hexc("#59636f"))
        R(X0 + 3, yy, X1 - 3, yy + 2, tread); R(X0 + 3, yy + 2, X1 - 3, yy + 4, riser)
    R(X0, Y0, X0 + 3, Y1, "#8692a4"); R(X0, Y0, X0 + 1, Y1, "#b6c1cf")                     # zancas (izquierda con luz)
    R(X1 - 3, Y0, X1, Y1, "#4b5464"); R(X1 - 1, Y0, X1, Y1, "#323844")
    R(X0, Y0 - 1, X1, Y0, "#c3cdd9")
def wall_block(cells):                                      # muro bajo el descanso: cara que mira hacia abajo, en sombra
    for x, y in cells:
        R(x * A, y * A, (x + 1) * A, (y + 1) * A, "#3a414d")
        for yy in range(y * A + 3, (y + 1) * A, 5): R(x * A, yy, (x + 1) * A, yy + 1, "#323844")
panel_wall(38 * A, 7 * A, 40 * A, 10 * A, "#3d4451", "#4b5361", "#2a2f39", 32)        # muro bajo el descanso (en sombra), hasta el pie de la escalera
R(38 * A, 10 * A - 4, 40 * A, 10 * A, "#22262e")
R(38 * A, 7 * A, 40 * A, 7 * A + 2, "#6a7484")                                         # canto del descanso
flight_up(40, 41, 7, 9)
lx0 = min(x for x, _ in LANDING) * A; lx1 = (max(x for x, _ in LANDING) + 1) * A; ly = LANDING[0][1] * A
R(lx0, ly, lx1, ly + A, "#454d5b")                                                      # descanso: rejilla como la pasarela
for xx in range(lx0, lx1, 3): R(xx, ly + 3, xx + 1, ly + A - 2, "#363d49")
R(lx0, ly, lx1, ly + 2, "#2a303a")
flight_up(38, 39, 4, 5)
panel_wall(36 * A, 5 * A, 38 * A, 9 * A, "#454d5b", "#555e6d", "#2f3540", 32)         # cuerpo de la escalera: hormigon como la fachada
R(36 * A, 9 * A - 4, 38 * A, 9 * A, "#262b34")
R(lx1 - 2, ly - A, lx1, (9 + 1) * A, "#b3becd")                                        # barandilla exterior de la escalera
for yy in range(ly - A, (9 + 1) * A, 8): R(lx1 - 4, yy, lx1, yy + 2, "#8894a6")
for (x, y) in (DUCT_LOW, DUCT_2F):                                                 # bocas de los conductos: media puerta (el mismo ancho
    px, py = x * A, (y + 1) * A                                                    # que la del almacen y la mitad de alto), para gatear
    R(px - 2, py - 14, px + A + 2, py, "#6f7a8a"); R(px - 2, py - 14, px + A + 2, py - 13, "#9aa5b4")   # marco
    R(px + 1, py - 11, px + A - 1, py, "#0d1117"); R(px + 1, py - 11, px + A - 1, py - 8, "#1b2129")      # hueco oscuro
    R(px + A - 2, py - 11, px + A - 1, py, "#222831"); R(px + 1, py - 2, px + A - 1, py, "#1b2129")
for (x, y) in LAMPS:                                                               # focos de la fachada
    px, py = x * A, y * A
    R(px + 3, py + 2, px + 13, py + 9, "#22272f"); R(px + 4, py + 3, px + 12, py + 8, "#ece6b8"); R(px + 7, py + 9, px + 9, py + 15, "#3a404b")

# ---- anexo de hormigon de la izquierda (MGS1): grandes bloques de hormigon con nieve, separados por vigas (pasarelas
# con ranuras oscuras) que bajan escalonadas, y a su derecha una columna con ventanucos. Caras de abajo en sombra. ----
def concrete_slab(X0, Y0, X1, Y1):                          # bloque grande: losas con aspas de refuerzo, nieve en el canto de arriba
    R(X0, Y0, X1, Y1, "#6a7383")
    for xx in range(X0, X1, 24):
        xe = min(xx + 24, X1)
        for yy in range(Y0, Y1, 24):
            ye = min(yy + 24, Y1)
            R(xx, yy, xe, yy + 1, "#7d8796"); R(xx, yy, xx + 1, ye, "#7d8796"); R(xe - 1, yy, xe, ye, "#4f5866"); R(xx, ye - 1, xe, ye, "#4f5866")
            L(xx + 3, yy + 3, xe - 4, ye - 4, "#5d6676"); L(xe - 4, yy + 3, xx + 3, ye - 4, "#5d6676")
    R(X0, Y0, X1, Y0 + 4, "#e3eaf3"); R(X0, Y0 + 4, X1, Y0 + 5, "#b9c5d6")
def girder(X0, Y, X1, h=12):                                 # viga-pasarela: canto con luz, ranuras oscuras, cara de abajo en sombra
    R(X0, Y, X1, Y + h, "#59616f"); R(X0, Y, X1, Y + 2, "#9aa5b4")
    for xx in range(X0 + 4, X1 - 8, 14): R(xx, Y + 4, xx + 10, Y + 7, "#1d2229")
    R(X0, Y + h - 3, X1, Y + h, "#353b46")
for i, (x0, y0, x1, y1) in enumerate(TERRACES):           # techo (hormigon con nieve, con luz) / canto / pared (en sombra)
    X0, Y0, X1, Y1 = x0 * A, y0 * A, (x1 + 1) * A, (y1 + 1) * A
    roof = Y0 + int((Y1 - Y0) * 0.55)
    concrete_slab(X0, Y0, X1 - 12, roof)
    R(X0, roof, X1, roof + 3, "#a3aebd")                                                 # canto iluminado del techo
    for k, yy in enumerate(range(roof + 3, Y1)):                                         # pared: hormigon en sombra, mas oscura abajo
        f = k / max(1, Y1 - roof - 4); R(X0, yy, X1 - 12, yy + 1, tuple(int(a * (1 - f) + b * f) for a, b in zip(hexc("#545d6b"), hexc("#363c47"))))
    for xx in range(X0 + 24, X1 - 12, 24): R(xx, roof + 3, xx + 1, Y1 - 3, "#3a414d")    # juntas
    for xx in range(X0 + 6, X1 - 18, 14): R(xx, roof + 8, xx + 8, roof + 11, "#1d2229")  # ranuras
    R(X1 - 12, Y0, X1, roof, "#5d6676"); R(X1 - 12, Y0, X1 - 10, roof, "#7d8796")        # columna: su techo
    R(X1 - 12, roof, X1, Y1, "#3a414d")                                                  # y su pared
    for yy in range(roof + 6, Y1 - 8, 12): R(X1 - 9, yy, X1 - 3, yy + 7, "#171b22")      # ventanucos
    R(X0, Y1 - 3, X1, Y1, "#272c35"); O(X0, Y0, X1, Y1, "#20252d")
# ---- almacen (granadas aturdidoras): un bloque de contenedores apilados, con su puerta ----
gx0, gy0, gx1, gf0, gf1 = STORE; X0, X1 = gx0 * A, (gx1 + 1) * A; Y0, YF, Y1 = gy0 * A, gf0 * A, (gf1 + 1) * A
R(X0, Y0, X1, YF, "#6d7a72")                                                           # techo: una sola superficie de chapa (con luz)
for xx in range(X0 + 3, X1 - 2, 3): R(xx, Y0 + 2, xx + 1, YF - 2, "#626e67")
for cx in range(X0 + 64, X1, 64): R(cx - 1, Y0, cx + 1, YF, "#56625b")                     # juntas suaves entre contenedores
for cy in range(Y0 + 32, YF, 32): R(X0, cy, X1, cy + 1, "#5a665f")
R(X0, Y0, X1, Y0 + 6, "#e3eaf3"); R(X0, Y0 + 6, X1, Y0 + 7, "#b9c5d6")                    # nieve en el borde de atras
R(X0, YF - 3, X1, YF, "#58645d")
R(X0, YF, X1, YF + 3, "#a3aea8")                                                       # canto iluminado entre techo y pared
for t, (base, rib) in enumerate((("#3a433e", "#313935"), ("#2e3632", "#272e2b"))):    # frente: dos contenedores de alto, el de abajo en sombra
    ty0 = YF + 2 + t * (Y1 - YF - 2) // 2; ty1 = YF + 2 + (t + 1) * (Y1 - YF - 2) // 2
    R(X0, ty0, X1, ty1, base)
    for xx in range(X0 + 2, X1 - 1, 3): R(xx, ty0 + 2, xx + 1, ty1 - 2, rib)
    for cx in range(X0, X1, 64): R(min(cx + 63, X1 - 1), ty0, min(cx + 64, X1), ty1, "#232826")
    R(X0, ty1 - 1, X1, ty1, "#232826")
R(X0, Y1 - 3, X1, Y1, "#262b29"); O(X0, Y0, X1, Y1, "#1d211f")   # zocalo y contorno antes de la puerta: el marco llega hasta el suelo
dxp = STORE_DOOR[0] * A; DW = A                                                    # puerta del tamano de Snake: una casilla de ancho
R(dxp - 2, Y1 - 28, dxp + DW + 2, Y1, "#7d8984"); R(dxp - 2, Y1 - 28, dxp + DW + 2, Y1 - 27, "#a3aea9")   # marco
R(dxp + 1, Y1 - 25, dxp + DW - 1, Y1, "#10141a"); R(dxp + 1, Y1 - 25, dxp + DW - 1, Y1 - 21, "#1d232b")    # hueco en sombra
R(dxp + 1, Y1 - 2, dxp + DW - 1, Y1, "#2a3038")
# ---- camion (MGS1): dibujado aparte, a esta escala (tools/blocks/truck_art.py); la caja ocupa TRUCK, el capo asoma por
# arriba y la rampa baja a la fila de debajo, centrada en la entrada ----
from truck_art import truck
tx, ty, tw, th = TRUCK; obj.alpha_composite(truck(), (tx * A, ty * A - 6)); d = ImageDraw.Draw(obj)
# ---- cajas metalicas (como las del Muelle) con nieve encima ----
def metal_crate(x, y, w, h):                                # caja metalica: tapa (techo, con luz y nieve) / canto / frente (pared, en sombra)
    px, py, pw, ph = x * A + 1, y * A + 1, x * A + w * A - 1, y * A + h * A - 1
    top = int((ph - py) * 0.45); fr = py + top
    R(px, py, pw, fr, "#a3afad"); R(px + 2, py + 2, pw - 2, fr - 2, "#e6edf5"); R(px + 2, fr - 3, pw - 2, fr - 2, "#c3cfdc")   # tapa nevada
    R(px, fr, pw, fr + 2, "#c7d1cf")                                                     # canto iluminado
    for k, yy in enumerate(range(fr + 2, ph)):                                           # frente: mas oscuro cuanto mas abajo
        f = k / max(1, ph - fr - 3); R(px, yy, pw, yy + 1, tuple(int(a * (1 - f) + b * f) for a, b in zip(hexc("#6b7674"), hexc("#454e4c"))))
    for xx in range(px + 3, pw - 2, 4): R(xx, fr + 3, xx + 1, ph - 3, (30, 36, 35, 70))  # costillas
    cx = (px + pw) // 2; R(cx - 5, fr + 5, cx + 5, fr + 9, "#9aa5a3"); R(cx - 5, fr + 9, cx + 5, fr + 10, "#2e3534")   # placa
    R(px, ph - 2, pw, ph, "#2e3534"); O(px, py, pw, ph, "#252b2a")
for c in CRATES + ROAD_CRATES + LEFT_CRATES: metal_crate(*c)
# ---- carpa medica (lona verde oliva con la cruz roja sobre blanco): tejado a dos aguas (con luz y nieve en la cumbrera),
# canto, pared de lona en sombra y la entrada con las solapas recogidas. El tejado asoma una fila por arriba. ----
def red_cross(cx, cy, w, h):                                # panel blanco (crema, no blanco puro) con la cruz roja
    R(cx - w // 2 - 1, cy - h // 2 - 1, cx + w // 2 + 1, cy + h // 2 + 1, "#8f9276")
    R(cx - w // 2, cy - h // 2, cx + w // 2, cy + h // 2, "#d9d7c8"); R(cx - w // 2, cy + h // 2 - 1, cx + w // 2, cy + h // 2, "#b9b7a6")
    a, t = min(w, h) - 4, 2 if min(w, h) < 12 else 3
    R(cx - t // 2 - (t > 2), cy - a // 2, cx + t // 2 + 1, cy + a // 2, "#a3423a"); R(cx - a // 2, cy - t // 2 - (t > 2), cx + a // 2, cy + t // 2 + 1, "#a3423a")
    R(cx - t // 2 - (t > 2), cy + a // 2 - 1, cx + t // 2 + 1, cy + a // 2, "#7a2f2a")
tx, ty, tw, th = TENT; X0, X1, Y1 = tx * A, (tx + tw) * A, (ty + th) * A
TOP, EAVE, IN = ty * A - 10, ty * A + 26, 12                  # cumbrera (asoma a la fila de arriba), alero y entrada de los faldones
def lerp(c0, c1, f): return tuple(int(a * (1 - f) + b * f) for a, b in zip(hexc(c0), hexc(c1)))
for yy in range(TOP, EAVE):                                  # tejado: faldon delantero (con luz, mas claro arriba) y los laterales
    f = (yy - TOP) / (EAVE - TOP - 1)
    xl, xr = X0 + round(IN * (1 - f)), X1 - round(IN * (1 - f))           # contorno del tejado
    hl, hr = xl + round(5 * f), xr - round(5 * f)                          # limatesas: los faldones de los lados a media luz
    if hl > xl: R(xl, yy, hl, yy + 1, lerp("#747b5b", "#646a4e", f)); R(hr, yy, xr, yy + 1, lerp("#6a7153", "#5a6046", f))
    R(hl, yy, hr, yy + 1, lerp("#8f9773", "#767d5c", f))
    for sx in (0.25, 0.5, 0.75):                                            # costuras de la lona (convergen hacia la cumbrera)
        xs = round(hl + (hr - hl) * sx); R(xs, yy, xs + 1, yy + 1, lerp("#7a8261", "#666d50", f))
    R(xl, yy, xl + 1, yy + 1, "#2f3324"); R(xr - 1, yy, xr, yy + 1, "#2f3324")
R(X0 + IN, TOP - 1, X1 - IN, TOP, "#2f3324")
R(X0 + IN, TOP, X1 - IN, TOP + 3, "#e3eaf3"); R(X0 + IN + 1, TOP + 3, X1 - IN - 1, TOP + 4, "#b9c5d6")       # nieve en la cumbrera
for sx, sw in ((X0 + 20, 7), (X0 + 44, 5), (X1 - 26, 6)): R(sx, TOP + 4, sx + sw, TOP + 5, "#cfd8e4")
R(X0, EAVE, X1, EAVE + 2, "#a7ae8c"); R(X0, EAVE + 2, X1, EAVE + 3, "#4a5039")                              # canto del alero (con luz)
for k, yy in enumerate(range(EAVE + 3, Y1 - 1)):              # pared de lona en sombra, mas oscura abajo; se abre un poco hacia el suelo
    f = k / (Y1 - EAVE - 5); o = 3 - round(2 * f)
    R(X0 + o, yy, X1 - o, yy + 1, lerp("#5d6449", "#454b35", f))
    for fx in range(X0 + 10, X1 - 8, 16):                                    # pliegues suaves de la lona
        R(fx, yy, fx + 3, yy + 1, lerp("#656c50", "#4b513a", f)); R(fx + 3, yy, fx + 4, yy + 1, lerp("#50563e", "#3d4230", f))
    R(X0 + o, yy, X0 + o + 1, yy + 1, "#2f3324"); R(X1 - o - 1, yy, X1 - o, yy + 1, "#2f3324")
R(X0 + 1, Y1 - 2, X1 - 1, Y1 - 1, "#363b2a"); R(X0 + 1, Y1 - 1, X1 - 1, Y1, "#2f3324")                       # bajo de la lona
for px_ in (X0 + 2, X0 + 40, X1 - 3): R(px_ - 1, EAVE + 1, px_ + 1, EAVE + 3, "#c9bf98")                  # lazos de los postes
red_cross((X0 + X1) // 2, (TOP + EAVE) // 2 + 2, 18, 14)                                 # cruz en el tejado
DX0 = TENT_DOOR[0] * A; DX1 = DX0 + A                                                     # entrada del tamano de Snake
OT = Y1 - 26                                                                               # alto de la entrada: el de Snake (como las demas)
R(DX0 + 1, OT, DX1 - 1, Y1 - 1, "#151a13"); R(DX0 + 1, OT, DX1 - 1, OT + 4, "#232a1f")     # hueco en sombra
for fx, sgn in ((DX0 - 1, 1), (DX1 - 2, -1)):                                             # solapas de los lados, recogidas
    R(fx, OT, fx + 3, Y1 - 1, "#7e8664"); R(fx + (2 if sgn > 0 else 0), OT, fx + (3 if sgn > 0 else 1), Y1 - 1, "#4e543c")
RY = OT - 5                                                                               # lona de la puerta enrollada encima
R(DX0 - 2, RY, DX1 + 2, RY + 5, "#4e543c")                                                # contorno del rollo
R(DX0 - 1, RY + 1, DX1 + 1, RY + 4, "#7e8664"); R(DX0 - 1, RY + 1, DX1 + 1, RY + 2, "#a3aa86")   # rollo (luz arriba)
R(DX0 - 1, RY + 3, DX1 + 1, RY + 4, "#5d6449")
for tx in (DX0 + 2, DX1 - 3):                                                              # cuerdas que lo atan
    R(tx, RY, tx + 1, RY + 5, "#c9bf98"); R(tx, RY + 5, tx + 1, RY + 8, "#b0a682")
R(DX0 + 1, Y1 - 2, DX1 - 1, Y1 - 1, "#2a2f22")
for gx, px_ in ((X0 + 1, X0 - 7), (X1 - 2, X1 + 6)):                                         # vientos: cuerda al piquete
    L(gx, EAVE + 2, px_, Y1 + 2, (201, 191, 152, 200)); R(px_ - 1, Y1 + 1, px_ + 2, Y1 + 4, "#5b5140")
# ---- luces del borde de la carretera ----
for (x, y) in LIGHTS:
    px, py = x * A, y * A
    R(px + 4, py + 4, px + 12, py + 14, "#2a2f38"); R(px + 5, py + 5, px + 11, py + 9, "#e9f1f4"); R(px + 4, py + 11, px + 12, py + 14, "#1d2128")
# ---- barandilla del helipuerto: cuadrada alrededor (verde gris), pasamanos con luz, postes y sombra ----
RL, RM, RD, RP = "#a9b4c3", "#6e7888", "#3a414d", "#5d6777"                       # mismo acero que la barandilla del 2F
def rail_h_px(x0, x1, Yb, cap_l, cap_r):                    # de frente: bordillo de hormigon, postes y pasamanos de acero
    R(x0, Yb - 4, x1, Yb, "#4a5361"); R(x0, Yb - 5, x1, Yb - 4, "#8d98a8")
    R(x0, Yb - 13, x1, Yb - 11, RL); R(x0, Yb - 11, x1, Yb - 10, RD); R(x0, Yb - 8, x1, Yb - 7, RM)
    for px in range(x0, x1 - 1):
        if px % 8 == 3 and x0 + 6 <= px <= x1 - 10: R(px, Yb - 11, px + 2, Yb - 5, RP); R(px, Yb - 11, px + 1, Yb - 5, "#8d98a8")   # (sin postes pegados a esquinas ni extremos)
    for cap, px in ((cap_l, x0), (cap_r, x1 - 3)):         # poste de remate en los extremos sueltos
        if cap: R(px, Yb - 13, px + 3, Yb - 3, RP); R(px, Yb - 13, px + 1, Yb - 3, RL)
def rail_v_px(X, y0, y1, yk, cap_t, cap_b, shadow=True):   # lateral visto en 3/4: una tira seguida (bordillo + pasamanos)
    R(X, y0, X + 5, yk, "#4a5361"); R(X + 1, y0, X + 3, y1, RL); R(X + 3, y0, X + 4, y1, RM)
    if shadow: R(X + 4, y0, X + 7, yk, (6, 10, 18, 90))     # sombra pegada al pasamanos (el bordillo es del color del suelo)
    for cap, yy in ((cap_t, y0), (cap_b, yk - 5)):
        if cap: R(X - 1, yy, X + 6, yy + 5, RP); R(X, yy, X + 4, yy + 1, "#c3ccd8"); R(X - 1, yy + 4, X + 6, yy + 5, RD)
# barandilla alrededor del helipuerto: tramos seguidos; en las esquinas el lateral llega al pasamanos del tramo de frente
# y este acaba justo en el lateral (sin huecos ni piezas sueltas)
h_cells = [(x, RAIL_H[2]) for x in range(RAIL_H[0], RAIL_H[1] + 1) if (x, PAD_FACE) not in PAD_STEPS] + list(RAIL_TOP)
hruns = []
for x, y in sorted(h_cells, key=lambda c: (c[1], c[0])):
    if hruns and hruns[-1][2] == y and hruns[-1][1] == x: hruns[-1][1] = x + 1
    else: hruns.append([x, x + 1, y])
VX = {x: x * A + 6 for x, _, _ in RAILS_V}                 # columna de cada lateral
for x, ya, yb in RAILS_V:
    ys = [y for y in range(ya, yb + 1) if (x, y) not in PAD_GAPS]
    runs = []
    for y in ys:
        if runs and runs[-1][1] == y: runs[-1][1] = y + 1
        else: runs.append([y, y + 1])
    for y0, y1 in runs:
        top = any(c == (x, y0) for c in h_cells); bot = any(c == (x, y1 - 1) for c in h_cells)
        Y0 = (y0 + 1) * A if top else y0 * A                # (el trozo de la esquina se pinta aparte, sin sombra)
        Y1, YK = ((y1) * A - 11, y1 * A - 5) if bot else (y1 * A, y1 * A)
        rail_v_px(VX[x], Y0, Y1, YK, not top, not bot)
for x0, x1, y in hruns:                                     # el tramo de frente va por encima en las esquinas
    Yb = (y + 1) * A
    l = VX[x0] if x0 in VX else x0 * A; r = VX[x1 - 1] + 4 if (x1 - 1) in VX else x1 * A
    rail_h_px(l, r, Yb, x0 not in VX, (x1 - 1) not in VX)
def corner_fix(X, Yb, kind, side):                                          # remate de la esquina en L (X: columna del lateral)
    KD, KL = "#4a5361", "#8d98a8"; outer = X if side == "r" else X + 4; inner = X + 4 if side == "r" else X
    if side == "l": outer = -99                                                 # (a la derecha el canto es la sombra del lateral: no se pinta)
    if kind == "top":                                                           # el lateral baja desde el tramo de atras (y va delante)
        R(outer, Yb - 13, outer + 1, Yb, KD); R(inner, Yb - 11, inner + 1, Yb - 5, KD)      # contorno del poste de la esquina (fuera, recto)
        R(inner, Yb - 11, inner + 1, Yb - 10, RD); R(inner, Yb - 8, inner + 1, Yb - 7, RM)   # los travesanos llegan hasta el poste
        if side == "l": R(X + 4, Yb - 13, X + 5, Yb, (6, 10, 18, 90))           # el canto de fuera es la sombra, como mas abajo
        if side == "r": R(X + 3, Yb - 13, X + 5, Yb - 11, RL)                   # el pasamanos dobla sin costura
        else: R(X, Yb - 13, X + 1, Yb - 11, RL)
        R(inner, Yb - 5, inner + 1, Yb - 4, KL); R(inner, Yb - 4, inner + 1, Yb, KD)   # el bordillo llega hasta el poste
    else:                                                                       # el lateral llega desde atras al tramo de delante
        R(outer, Yb - 13, outer + 1, Yb, KD)                                    # canto de fuera seguido hasta abajo
        R(X + 1, Yb - 11, X + 3, Yb - 5, RL); R(X + 3, Yb - 11, X + 4, Yb - 5, RM)   # poste de la esquina hasta el bordillo
        if side == "l": R(X + 3, Yb - 13, X + 4, Yb - 11, RM); R(X + 3, Yb - 5, X + 4, Yb - 4, RM)   # el lado en sombra del lateral sigue de arriba abajo
for x, ya, yb in RAILS_V:                                   # esquinas: arriba el lateral (que esta delante) arranca del pasamanos
    side = "r" if x == min(VX) else "l"
    if (x, ya) in h_cells and (x, ya) not in PAD_GAPS:
        Yb = (ya + 1) * A; rail_v_px(VX[x], Yb - 13, Yb, Yb, False, False, False); corner_fix(VX[x], Yb, "top", side)
    if (x, yb) in h_cells and (x, yb) not in PAD_GAPS: corner_fix(VX[x], (yb + 1) * A, "bot", side)
# ---- rampa al oeste del helipuerto: baja hacia la nieve (mas clara arriba, junto al helipuerto) ----
rx0r = min(x for x, _ in RAMP); rx1r = max(x for x, _ in RAMP); ry0r = min(y for _, y in RAMP); ry1r = max(y for _, y in RAMP)
X0, X1, Y0, Y1 = rx0r * A, (rx1r + 1) * A, ry0r * A, (ry1r + 1) * A; HR = 10           # altura del helipuerto en la union
CT = tiled(CONC)                                                                      # el mismo hormigon del helipuerto, con sus juntas
nzr = np.tile(periodic(64, 41, ((1.5, 1.0),)), (AH // 64 + 1, AW // 64 + 1))[:AH, :AW]
for xx in range(X0, X1):
    k = (xx - X0) / (X1 - X0); off = int(round(HR * (1 - k)))                        # al este (k=1) casa con el helipuerto; al oeste baja
    for ys in range(Y0, Y1):                                                          # la superficie se desplaza entera: juntas continuas
        c = CT[ys, xx].astype(float) * (0.86 + 0.14 * k)
        if nzr[ys, xx] + k * 1.8 < 0.62: c = np.array(hexc("#dbe3ef" if nzr[ys, xx] + k * 1.8 < 0.5 else "#b9c5d6"), float)   # nieve en el borde bajo
        Pt(xx, ys + off, tuple(int(v) for v in c) + (255,))
    if off < HR: R(xx, Y1 + off, xx + 1, Y1 + HR, "#2c323d"); Pt(xx, Y1 + off, "#6d7789")   # costado sur en sombra
    Pt(xx, Y0 + off, "#7c8697")                                                       # canto norte
# ---- marcas del helipuerto: H descolorida en un circulo ----
px0, py0, px1, py1 = PAD; X0, Y0, X1, Y1 = px0 * A, py0 * A, (px1 + 1) * A, (py1 + 1) * A
ccx, ccy, rr = (X0 + X1) // 2, (Y0 + Y1) // 2, 60
mk = Image.new("RGBA", (AW, AH), (0, 0, 0, 0)); md = ImageDraw.Draw(mk)
md.ellipse((ccx - rr, ccy - rr, ccx + rr, ccy + rr), outline=(196, 202, 208, 150), width=4)
for b in ((ccx - 30, ccy - 34, ccx - 18, ccy + 34), (ccx + 18, ccy - 34, ccx + 30, ccy + 34), (ccx - 18, ccy - 6, ccx + 18, ccy + 6)): md.rectangle(b, fill=(196, 202, 208, 150))
for hx, hy in ((ccx - 32, Y0 + 20), (ccx + 26, Y1 - 30)):                            # tapas de registro
    md.rectangle((hx, hy, hx + 14, hy + 10), fill=(60, 66, 78, 255), outline=(36, 40, 48, 255)); md.line((hx + 2, hy + 2, hx + 12, hy + 2), fill=(96, 104, 118, 255))
MARK = np.asarray(mk)
# ---- ascensor: plataforma y torre de celosia ----
lx0, ly0, lx1, ly1 = LIFT; X0, Y0, X1, Y1 = lx0 * A, ly0 * A, (lx1 + 1) * A, (ly1 + 1) * A
R(X0 - 3, Y0, X1 + 3, Y1, "#0b0f15"); R(X0, Y0 + 2, X1, Y1, "#56677a"); R(X0, Y0 + 2, X1, Y0 + 4, "#7a8ba0")
for k in range(Y0 + 6, Y1 - 5, 3): R(X0 + 1, k, X1 - 1, k + 1, "#475668")
for xx in range(X0, X1):
    for yy in range(Y1 - 5, Y1): Pt(xx, yy, "#c9a83a" if ((xx + yy) // 4) % 2 == 0 else "#1c2027")
for bx in (X0 - 3, X1): R(bx, Y0, bx + 3, Y1, "#3d4b5a"); R(bx + 1, Y0, bx + 2, Y1, "#8ea3b4")
tx0, ty0, tx1, ty1 = LATTICE; X0, X1 = tx0 * A, (tx1 + 1) * A
R(X0, ty0 * A, X1, AH, "#070a10")
for bx in (X0, X1 - 6): R(bx, ty0 * A, bx + 6, AH, "#3a4756"); R(bx + 1, ty0 * A, bx + 2, AH, "#6f8396")
cw = (X1 - X0 - 12) // 3
for row in range(ty0, H):
    for k in range(3):
        xa = X0 + 6 + k * cw; L(xa, row * A, xa + cw, (row + 1) * A, "#6c8092", 2); L(xa + cw, row * A, xa, (row + 1) * A, "#526577", 2)
    L(X0 + 6, row * A, X1 - 6, row * A, "#879cae", 2)
a = np.asarray(obj).copy()                                                          # la torre se pierde en la oscuridad
for yy in range(ty0 * A, AH):
    k = min(1.0, (yy - ty0 * A) / (AH - ty0 * A)); a[yy, X0:X1, :3] = (a[yy, X0:X1, :3] * (1 - 0.75 * k)).astype(np.uint8)
obj = Image.fromarray(a); d = ImageDraw.Draw(obj)
px_, py_ = PANEL[0] * A, PANEL[1] * A
R(px_ + 4, py_ + 3, px_ + 12, py_ + 13, "#26323e"); O(px_ + 4, py_ + 3, px_ + 12, py_ + 13, "#93a9ba"); R(px_ + 6, py_ + 5, px_ + 10, py_ + 8, "#46e084"); R(px_ + 6, py_ + 10, px_ + 10, py_ + 12, "#e35548")
OBJ = np.asarray(obj)
par = Image.new("RGBA", (AW, AH), (0, 0, 0, 0)); pdr = ImageDraw.Draw(par)
def PR_(x0, y0, x1, y1, c): pdr.rectangle((x0, y0, x1 - 1, y1 - 1), fill=(hexc(c) + (255,)) if isinstance(c, str) else c)
def railing(cells):                                        # barandilla del 2F (MGS1): bordillo de hormigon y barras de acero
    for x, y in cells:
        px, py = x * A, (y + 1) * A
        PR_(px, py - 4, px + A, py, "#4a5361"); PR_(px, py - 5, px + A, py - 4, "#8d98a8")          # bordillo
        PR_(px, py - 13, px + A, py - 11, "#a9b4c3"); PR_(px, py - 11, px + A, py - 10, "#3a414d")  # pasamanos
        PR_(px, py - 8, px + A, py - 7, "#6e7888")                                                   # barra media
        for k in (3, 11): PR_(px + k, py - 11, px + k + 2, py - 5, "#5d6777"); PR_(px + k, py - 11, px + k + 1, py - 5, "#8d98a8")
def railing_side(x, y, east):                              # tramo lateral en el quiebro de la pasarela
    px, py = x * A + (A - 3 if east else 0), y * A
    PR_(px, py, px + 3, py + A, "#5d6777"); PR_(px + (0 if east else 2), py, px + (1 if east else 3), py + A, "#a9b4c3")
def wall_parapet(cells):                                    # murete de hormigon del descanso (alto: tapa medio cuerpo)
    for x, y in cells:
        px, py = x * A, (y + 1) * A
        PR_(px, py - 12, px + A, py - 10, "#9aa5b4"); PR_(px, py - 10, px + A, py, "#4e5765"); PR_(px, py - 2, px + A, py, "#353b46")
        if x % 2 == 0: PR_(px, py - 10, px + 1, py - 2, "#3f4652")
railing([(x, WALK_C[3]) for x in range(WALK_C[0], WALK_C[2] + 1)])
vent_cells = {(x, y) for x0, y0, x1, y1 in VENTS for x in range(x0, x1 + 1) for y in range(y0, y1 + 1)}
railing([(x, WALK_L[3]) for x in range(WALK_L[0], WALK_L[2] + 1) if (x, WALK_L[3]) not in vent_cells])
railing([(x, WALK_R[3]) for x in range(WALK_R[0], WALK_R[2] + 1) if (x, WALK_R[3]) not in STAIR2 and (x, WALK_R[3]) not in vent_cells])
for (x0, y0, x1, y1) in VENTS:                              # cajones al borde de la pasarela: tapa nevada, frente con rejilla
    X0, X1, Y1 = x0 * A, (x1 + 1) * A, (y1 + 1) * A; Y0 = y0 * A - 12              # sobresale hacia arriba: tapa a quien pasa detras
    PR_(X0, Y0, X1, Y0 + 13, "#6c7686"); PR_(X0, Y0, X1, Y0 + 5, "#e3eaf3"); PR_(X0, Y0 + 5, X1, Y0 + 6, "#b9c5d6")
    PR_(X0, Y0 + 13, X1, Y1, "#2a303a"); PR_(X0 + 3, Y0 + 16, X1 - 3, Y1 - 3, "#14181e")
    for xx in range(X0 + 4, X1 - 3, 3): PR_(xx, Y0 + 16, xx + 1, Y1 - 3, "#2c333d")
    for yy in range(Y0 + 17, Y1 - 3, 3): PR_(X0 + 3, yy, X1 - 3, yy + 1, "#262c35")
    PR_(X0, Y1 - 2, X1, Y1, "#1d2229"); pdr.rectangle((X0, Y0, X1 - 1, Y1 - 1), outline=hexc("#20252d") + (255,))
    for (xx, yy) in ((X0 - 3, y1 * A), (X1, y1 * A)): PR_(xx, yy + 3, xx + 3, Y1, "#5d6777"); PR_(xx, yy + 3, xx + 3, yy + 4, "#a9b4c3")   # remate de la barandilla
railing_side(37, WALK_R[3], True)                                                  # el tramo 2 corta la pasarela: remates
railing_side(40, WALK_R[3], False)
for y in (WALK_L[1], WALK_L[3]): railing_side(WALK_L[0], y, False)                   # borde izquierdo de la pasarela
for y in (WALK_R[1], WALK_R[3]): railing_side(WALK_R[2], y, True)                    # borde derecho, sobre el vacio
for x, y in [(40, 7), (40, 8), (40, 9)] + [(38, 6)] + [(38, 4), (38, 5)]: railing_side(x, y, False)   # lado izquierdo de tramos y descanso
for x, y in [(39, 4), (39, 5)]: railing_side(x, y, True)
railing_side(WALK_L[2], WALK_L[3], True); railing_side(WALK_R[0], WALK_R[3], False)
railing([(x, y) for x, y in LANDING if (x, y + 1) not in STAIR1])
PAR = np.asarray(par)

# hierba alta nevada del kit (se deja como estaba: aprobada)
kit = np.asarray(Image.open("referencias/essentials_bw/Outdoor_winter.png").convert("RGBA")).astype(float)[128:224:2, 128:224:2]
lum = kit[..., :3] @ [0.3, 0.59, 0.11]; sol = kit[..., 3] > 250
cut = np.quantile(lum[sol], [0.22, 0.5, 0.78, 0.92])
WINTER = np.array([hexc(h)[:3] for h in ("#1d4a43", "#2c6a5c", "#3f8c74", "#68b092", "#eef4fb")], float)
snowy = kit.copy(); snowy[sol, :3] = WINTER[np.searchsorted(cut, lum[sol])]
GRASS = {}
for (x, y) in SNOWGRASS:
    col = 0 if (x - 1, y) not in SNOWGRASS else 2 if (x + 1, y) not in SNOWGRASS else 1
    row = 0 if (x, y - 1) not in SNOWGRASS else 2 if (x, y + 1) not in SNOWGRASS else 1
    GRASS[(x, y)] = snowy[row * A:(row + 1) * A, col * A:(col + 1) * A].clip(0, 255).astype(np.uint8)

# =============================== CORTAR EN BLOQUES ===============================
def cell_attr(x, y):
    if (x, y) in SNOWGRASS: return (0x40, 0, 2)
    return (0, 0, 0) if cls[y][x] in WALKABLE and (x, y) not in blocked_obj else (15, 0, 0)
tiles, attrs, index = [], [], {}
def add(t, at):
    if t.shape[2] == 3: t = np.dstack([t, np.full((A, A), 255, np.uint8)])
    if not t[..., 3].any(): return -1
    k = (t.tobytes(), tuple(at))
    if k not in index: index[k] = len(tiles); tiles.append(t); attrs.append(tuple(at))
    return index[k]
# paleta para el editor: nieve, asfalto, hormigon y vacio de 8x8
for tex, at in ((SNOW, (0, 0, 0)), (ASPH, (0, 0, 0)), (CONC, (0, 0, 0)), (VOID, (15, 0, 0))):
    for r in range(8):
        for c in range(8): add(tex[r * A:(r + 1) * A, c * A:(c + 1) * A], at)
layers = [[[-1] * W for _ in range(H)] for _ in range(3)]
HIGH = {}                                                                           # objetos altos: prioridad para pasar por detras
for x0, y0, x1, y1 in TERRACES + [(STORE[0], STORE[1], STORE[2], STORE[4])]:
    for x in range(x0, x1 + 1): HIGH[(x, y0 - 1)] = 1
for x in range(TRUCK[0], TRUCK[0] + TRUCK[2]): HIGH[(x, TRUCK[1] - 1)] = 1
for x in range(TENT[0], TENT[0] + TENT[2]): HIGH[(x, TENT[1] - 1)] = 1
for x, y, w, h in CRATES + ROAD_CRATES + LEFT_CRATES:
    for i in range(w): HIGH[(x + i, y - 1)] = 1
for y in range(H):
    for x in range(W):
        at = cell_attr(x, y)
        layers[0][y][x] = add(G[y * A:(y + 1) * A, x * A:(x + 1) * A], at if (x, y) not in SNOWGRASS else (0, 0, 0))
        t1 = MARK[y * A:(y + 1) * A, x * A:(x + 1) * A]
        tp = PAR[y * A:(y + 1) * A, x * A:(x + 1) * A]
        if tp[..., 3].any(): layers[1][y][x] = add(tp, (at[0], 1, at[2]))
        if (x, y) in GRASS: layers[1][y][x] = add(GRASS[(x, y)], at)
        elif t1[..., 3].any() and not tp[..., 3].any(): layers[1][y][x] = add(t1, at)
        t2 = OBJ[y * A:(y + 1) * A, x * A:(x + 1) * A]
        if t2[..., 3].any():
            solid_obj = (x, y) in blocked_obj or cls[y][x] not in WALKABLE
            pr = 0 if solid_obj else (1 if (x, y) in HIGH and t2[..., 3].max() == 255 and t2[A - 1, :, 3].max() == 255 else 0)
            if (x, y) in GRASS and not solid_obj:                                   # sombra sobre la hierba: se funde con ella
                layers[1][y][x] = add(np.asarray(Image.alpha_composite(Image.fromarray(GRASS[(x, y)]), Image.fromarray(np.ascontiguousarray(t2)))), at)
            else: layers[2][y][x] = add(t2, (at[0], pr, at[2]))

# =============================== GUARDAR ===============================
cols = 8; rows = (len(tiles) + cols - 1) // cols
ts = Image.new("RGBA", (cols * A, rows * A), (0, 0, 0, 0))
for i, t in enumerate(tiles): ts.paste(Image.fromarray(t, "RGBA"), ((i % cols) * A, (i // cols) * A))
ts.resize((ts.width * 2, ts.height * 2), Image.NEAREST).save(OUT + "Shadow Moses Heliport Blocks.png")
json.dump({"w": W, "h": H, "layers": layers, "attrs": attrs, "tiles": len(tiles), "tileset": "Shadow Moses Heliport Blocks"}, open(OUT + "heli_blocks.json", "w"))
prev = np.zeros((AH, AW, 4), np.uint8); prev[..., 3] = 255
for pri in (False, True):                                    # como en el juego: lo que tiene prioridad se dibuja encima
  for li in range(3):
    for y in range(H):
        for x in range(W):
            v = layers[li][y][x]
            if v < 0 or (attrs[v][1] > 0) != pri: continue
            t = tiles[v]; dst = prev[y * A:(y + 1) * A, x * A:(x + 1) * A]; al = t[..., 3:4] / 255.0
            dst[..., :3] = (t[..., :3] * al + dst[..., :3] * (1 - al)).astype(np.uint8)
Image.fromarray(prev).resize((AW * 2, AH * 2), Image.NEAREST).save(OUT + "heli_preview.png")
print(f"helipuerto con bloques: {len(tiles)} tiles")
