#!/usr/bin/env python3
"""El tejado de la Torre A (MGS1, cap. 18), al aire libre, de noche y nevado (las texturas de fuera: nieve.py): el tejado de la torre sobre
el vacio, rodeado de su barandilla, con una columna de celosia en cada esquina; la caseta a la izquierda, las chapas y las dos zonas de
rejilla en medio, las tuberias y la caja metalica contra la barandilla del norte; detras, entre las torres, el puente a la Torre B (sale
por arriba del mapa) y la antena gigante en su mastil. Se llega por la escotilla (abajo a la derecha), y se baja haciendo rapel desde
la barandilla del norte, a la derecha de la caja (MGS1: su punto de rapel).
Los misiles del Hind destrozan el puente y la antena: el mapa se guarda intacto y lo destrozado, en sus baldosas aparte (MGTiles; la escena,
MGRoof, torre.rb, las pone por tramos). El plato, ademas, en Graphics/Pictures/antena.png (cae en la escena).
Salida en work/blocks/torrea_tejado_*. Uso: python3 tools/blocks/tejado_blocks.py [--install]"""
import sys, os, json, math
sys.path.insert(0, "tools/blocks"); sys.path.insert(0, "tools")
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage
from sotano import Floor, OUT, A, hexc, cells, lerp, ramp
from paintlib import dither_levels
from hangar_rooms import Room, GRATE
from nieve import VOID, SNOW, periodic, panel_wall
import barandilla

W, H = 20, 22
NORTH = 8                                                                       # la primera fila del tejado
ROOF = cells(2, NORTH, 16, 19)
BRIDGE = cells(5, 0, 7, NORTH - 1)                                              # el puente a la Torre B
STUMP = cells(5, NORTH - 2, 7, NORTH - 1)                                       # lo que queda de el: la cornisa (se pisa)
HUT, BOX, PIPES = (3, 11, 6, 16), (12, 8, 13, 10), (9, 8, 11, 9)                # caseta, caja metalica y tuberias (x0, y0, x1, y1)
HATCH, LEDGE = (13, 18), (6, NORTH - 2)                                         # la escotilla (llegada) y a donde corre Snake
ROPE = (3, 9)                                                                   # la caja de la cuerda, detras de la caseta

F = Floor(W, H); R = F.R; d = F.d
F.G[:] = F.tiled(VOID); F.paint(ROOF, SNOW)
X0, X1, Y0, Y1 = 2 * A, 17 * A, NORTH * A, 20 * A
for k, yy in enumerate(range(Y1, Y1 + 2 * A)):                                  # la cara de delante de la torre: se pierde en lo oscuro
    F.G[yy, X0:X1] = lerp("#5d6676", "#0b0e14", min(1, k / (1.6 * A)))
F.G[Y1:Y1 + 2, X0:X1] = hexc("#e9eff6")                                         # el canto nevado
for xx in range(X0 + 24, X1, 48): F.G[Y1 + 2:Y1 + 20, xx] = hexc("#3c4452")    # juntas de la cara
for x, y in BRIDGE: F.G[y * A:(y + 1) * A, x * A:(x + 1) * A] = GRATE[(y * A) % 64:(y * A) % 64 + A, (x * A) % 64:(x * A) % 64 + A]

# el suelo (MGS1): losas de hormigon con las chapas y las dos zonas de rejilla, cada una en su marco de acero; la nieve se amontona contra
# la barandilla (mas al este, como en MGS1), con el borde redondeado y su filo de luz
def mask(cs):
    m = np.zeros((F.AH, F.AW), bool)
    for x, y in cs: m[y * A:(y + 1) * A, x * A:(x + 1) * A] = True
    return m
SLABS = ramp("#7d8695", "#858e9d", "#8d96a5")[dither_levels(0.3 + periodic(128, 76, ((12, 1.0), (3, 0.3))) * 0.4, 3, 0.25)]
SLABS = np.tile(SLABS, (F.AH // 128 + 1, F.AW // 128 + 1, 1))[:F.AH, :F.AW].copy()
for xx in range(X0, X1, 3 * A): SLABS[:, xx] = hexc("#5d6676"); SLABS[:, xx + 1] = hexc("#9aa4b3")   # juntas de las losas
for yy in range(Y0, Y1, 3 * A): SLABS[yy, :] = hexc("#5d6676"); SLABS[yy + 1, :] = hexc("#9aa4b3")
snow = F.G.copy(); roof = mask(ROOF)
F.G[roof] = SLABS[roof]
def panel(x0, y0, x1, y1, tex):                                                  # chapa o rejilla, con su marco: luz arriba, sombra abajo
    PX, PY, QX, QY = x0 * A, y0 * A, (x1 + 1) * A, (y1 + 1) * A
    F.G[PY:QY, PX:QX] = tex[PY:QY, PX:QX]
    F.G[PY, PX:QX] = hexc("#3f4652"); F.G[PY + 1, PX:QX] = hexc("#a9b4c3"); F.G[QY - 1, PX:QX] = hexc("#3f4652")
    F.G[PY:QY, PX] = hexc("#565f6d"); F.G[PY:QY, QX - 1] = hexc("#3f4652")
PLATE = np.tile(ramp("#6c675f", "#736e65", "#7a756b")[dither_levels(0.3 + periodic(128, 78, ((10, 1.0), (3, 0.3))) * 0.4, 3, 0.2)], (F.AH // 128 + 1, F.AW // 128 + 1, 1))[:F.AH, :F.AW].copy()
for xx in range(0, F.AW, 2 * A): PLATE[:, xx] = hexc("#55514a")
GR = (F.tiled(GRATE) * 0.86).astype(np.uint8)
for x0, y0, x1, y1 in ((10, 10, 11, 12), (12, 11, 13, 12), (8, 14, 9, 16)): panel(x0, y0, x1, y1, PLATE)
for x0, y0, x1, y1 in ((8, 11, 9, 13), (10, 13, 13, 17)): panel(x0, y0, x1, y1, GR)
noise = np.tile(periodic(128, 77, ((9, 1.0), (4, 0.3))), (F.AH // 128 + 1, F.AW // 128 + 1))[:F.AH, :F.AW]
dist = ndimage.distance_transform_edt(roof)
east = ((np.mgrid[0:F.AH, 0:F.AW][1] - 11 * A) / (5.0 * A)).clip(0, 1)            # (hacia el este, mas nieve)
drift = roof & (ndimage.gaussian_filter((dist < 10 + noise * 22 + east * 44).astype(float), 3.0) > 0.5)   # (redondeada: sin picos)
F.G[drift] = snow[drift]
shade = ~drift & np.roll(drift, 2, axis=0) & roof; F.G[shade] = (F.G[shade] * 0.72).astype(np.uint8)   # (arriba, la nieve sombrea lo limpio)
lip = drift & ~np.roll(drift, -1, axis=0) & roof; F.G[lip] = hexc("#eef3f9")     # (abajo, su filo de luz)
F.prints |= {(x, y) for x, y in ROOF if drift[y * A:(y + 1) * A, x * A:(x + 1) * A].mean() > 0.6}   # (deja huellas)
for k in range(4): F.G[Y0 + k, X0:X1] = (F.G[Y0 + k, X0:X1] * (0.8 + 0.05 * k)).astype(np.uint8)   # (la barandilla de atras sombrea el borde)

# la antena: el mastil de celosia y el plato crema de MGS1, mirando al cielo (concavo: lo de dentro, mas oscuro arriba a la izquierda; el
# aro de acero con sus celdas; el alimentador en sus tres brazos), en su capa: al caer, el plugin usa el plato
DCX, DCY, DRX, DRY = 15 * A - 4, 3 * A + 2, 52, 44                              # el plato: centro y radios
MX0, MX1 = DCX - 18, DCX + 16                                                    # las patas del mastil
def mast(top):
    for bx in (MX0, MX1 - 5):
        R(bx, top, bx + 5, Y0, "#4a535f"); R(bx, top, bx + 1, Y0, "#76808e"); R(bx + 4, top, bx + 5, Y0, "#262c34")
    for yy in range(top + 2, Y0 - 6, 10):
        d.line((MX0 + 5, yy + 8, MX1 - 6, yy), fill=F.C("#3f4852")); d.line((MX1 - 6, yy + 8, MX0 + 5, yy), fill=F.C("#3f4852"))
def dish():
    L = Image.new("RGBA", (F.AW, F.AH), (0, 0, 0, 0)); D = ImageDraw.Draw(L)
    cx, cy, rx, ry = DCX, DCY, DRX, DRY
    def E(a, b, c, e, col): D.ellipse((cx - rx + a, cy - ry + b, cx + rx - c, cy + ry - e), fill=hexc(col) + (255,))
    E(0, 0, 0, 0, "#343a46"); E(1, 1, 1, 1, "#4a5260")                          # el aro de acero
    for a_ in range(0, 360, 15):                                                # (sus celdas)
        t = math.radians(a_); D.line((cx + (rx - 4) * math.cos(t), cy + (ry - 4) * math.sin(t), cx + (rx - 1) * math.cos(t), cy + (ry - 1) * math.sin(t)), fill=hexc("#2a303a") + (255,))
    E(4, 4, 4, 4, "#74765f"); E(9, 8, 5, 5, "#94947a"); E(18, 15, 7, 6, "#b0ae8e"); E(32, 25, 10, 8, "#c6c3a2")   # lo de dentro, en medias lunas
    for r_ in (0.42, 0.72): D.arc((cx - rx * r_, cy - ry * r_, cx + rx * r_, cy + ry * r_), 0, 360, fill=hexc("#8a8a70") + (255,))   # juntas de los paneles
    for a_ in range(22, 382, 45):
        t = math.radians(a_); D.line((cx + rx * 0.2 * math.cos(t), cy + ry * 0.2 * math.sin(t), cx + (rx - 5) * math.cos(t), cy + (ry - 5) * math.sin(t)), fill=hexc("#8a8a70") + (255,))
    fx, fy = cx + 6, cy - 4                                                     # el alimentador
    for ex, ey in ((cx - rx + 8, cy - 6), (cx + rx - 8, cy - 14), (cx + 6, cy + ry - 5)):
        D.line((ex, ey, fx, fy), fill=hexc("#2c323c") + (255,), width=3); D.line((ex, ey, fx, fy), fill=hexc("#5c6470") + (255,))
    D.ellipse((fx - 7, fy - 6, fx + 7, fy + 6), fill=hexc("#3a404a") + (255,)); D.ellipse((fx - 5, fy - 5, fx + 5, fy + 3), fill=hexc("#78808a") + (255,))
    D.arc((cx - rx, cy - ry, cx + rx, cy + ry), 195, 345, fill=hexc("#f0f5fa") + (255,), width=2)   # nieve en el canto de arriba
    return L
mast(DCY)
PLATO = dish(); F.obj.alpha_composite(PLATO)

# las cuatro columnas de las esquinas (MGS1: acero en celosia, tapa de hormigon nevada)
def pillar(cx, foot, h):
    Y_, top, _ = F.lattice_pillar(cx, foot, w=20, h=h, foot=("#5d6676", "#3a414d", "#46505c", "#76808e", "#2f3540"))
    R(cx - 10, Y_, cx + 10, top, "#e3eaf3"); R(cx - 10, Y_, cx + 10, Y_ + 1, "#f4f8fc"); R(cx - 10, top - 1, cx + 10, top, "#a9b5c4")
PX0, PX1 = X0 - 10, X1 + 10
# barandillas: alrededor del tejado (con el hueco del puente) y a los lados del puente
FR = lambda x0, y0, x1, y1, c: ImageDraw.Draw(F.front).rectangle((x0, y0, x1 - 1, y1 - 1), fill=F.C(c))
XL, XR = X0, X1 - 5
BL, BR = 5 * A - 1, 8 * A - 4                                                   # (los laterales del puente)
barandilla.rail_h_px(R, XL + 1, BL + 4, Y0, False, False); barandilla.rail_h_px(R, BR + 1, XR + 4, Y0, False, False)
barandilla.rail_h_px(FR, XL + 1, XR + 4, Y1, False, False)
for X, side in ((XL, "r"), (XR, "l")):
    barandilla.rail_v_px(R, X, Y0, Y1 - 11, Y1 - 5, False, False)
    barandilla.rail_v_px(R, X, Y0 - 13, Y0, Y0, False, False); barandilla.corner_fix(R, X, Y0, "top", side)
    barandilla.corner_fix(FR, X, Y1, "bot", side)
for X, side in ((BL, "l"), (BR, "r")):
    barandilla.rail_v_px(R, X, 0, Y0, Y0, False, False); barandilla.corner_fix(R, X, Y0, "top", side)
pillar(PX0, Y0 + 6, 3 * A); pillar(PX1, Y0 + 6, 3 * A)
pillar(PX0, Y1 + 2 * A + 12, 3 * A + 16); pillar(PX1, Y1 + 2 * A + 12, 3 * A + 16)
fade = np.array(F.obj)                                                           # (las de delante se pierden en lo oscuro, como la cara de la torre)
for k, yy in enumerate(range(F.AH - A, F.AH)):
    for X_ in (PX0, PX1): fade[yy, X_ - 12:X_ + 12, 3] = (fade[yy, X_ - 12:X_ + 12, 3] * (1 - k / (A - 1))).astype(np.uint8)
F.obj.paste(Image.fromarray(fade))

# la caseta (MGS1): tapa nevada con su reborde, frente de paneles con su rejilla de ventilacion
hx0, hy0, hx1, hy1 = HUT; HX0, HY0, HX1, HY1 = hx0 * A + 1, hy0 * A + 2, (hx1 + 1) * A - 1, (hy1 + 1) * A - 2
FT = HY0 + 4 * A - 6
snow = np.dstack([np.tile(SNOW, (2, 2, 1))[:FT - HY0, :HX1 - HX0], np.full((FT - HY0, HX1 - HX0), 255, np.uint8)])
F.obj.paste(Image.fromarray(snow), (HX0, HY0))
for k, c in enumerate(("#c4cdda", "#9aa5b5", "#7c8797")):                       # el reborde de hormigon (el de arriba, a la luz; dentro, la nieve en sombra)
    F.O(HX0 + k, HY0 + k, HX1 - k, FT - k, c)
R(HX0 + 3, HY0 + 3, HX1 - 3, HY0 + 5, "#8f9db2"); R(HX0, FT - 2, HX1, FT, "#dfe6ef")
panel_wall(R, HX0, FT, HX1, HY1, "#4f5866", "#667080", "#333a46", 22)
for k, yy in enumerate(range(FT + 4, HY1)):                                     # (la pared, mas oscura hacia abajo)
    ov = Image.new("RGBA", (HX1 - HX0, 1), (10, 14, 24, int(90 * k / (HY1 - FT - 4)))); F.obj.alpha_composite(ov, (HX0, yy))
vx0, vy0 = HX1 - 24, FT + 8
R(vx0, vy0, vx0 + 18, vy0 + 13, "#262c34"); R(vx0 + 1, vy0 + 1, vx0 + 17, vy0 + 12, "#3a414d")
for yy in range(vy0 + 2, vy0 + 12, 2): R(vx0 + 2, yy, vx0 + 16, yy + 1, "#667080")
F.O(HX0, HY0, HX1, HY1, "#2a303a"); F.shadow(HX0, HY1, HX1)
F.block(hx0, hy0, hx1 - hx0 + 1, hy1 - hy0 + 1)

# las tuberias (MGS1: acero rojizo apagado), en L desde la barandilla del norte hasta meterse en el suelo
px0, py0, px1, py1 = PIPES
def pipe_h(x0, x1, y):
    for k, c in enumerate(("#9a7a6c", "#8a6a5e", "#7b5a4e", "#6b4c42", "#5c4037", "#4c342c", "#3e2a24", "#322220")): R(x0, y + k, x1, y + k + 1, c)
def pipe_v(x, y0, y1):
    for k, c in enumerate(("#5c4037", "#7b5a4e", "#9a7a6c", "#8a6a5e", "#7b5a4e", "#6b4c42", "#5c4037", "#4c342c")): R(x + k, y0, x + k + 1, y1, c)
VX, HY_ = (px1 + 1) * A - 10, (py1 + 1) * A - 13
F.shadow(px0 * A + 2, HY_ + 8, VX + 8, 5)
pipe_v(VX, Y0 - 5, HY_ + 4); pipe_h(px0 * A + 6, VX + 8, HY_)
R(VX - 2, Y0 - 5, VX + 10, Y0 - 2, "#b08e80"); R(VX - 2, Y0 - 2, VX + 10, Y0 - 1, "#4c342c")    # (la brida de arriba)
R(VX - 1, HY_ - 2, VX + 9, HY_ + 9, "#6b4c42"); R(VX - 1, HY_ - 2, VX + 9, HY_ - 1, "#b08e80"); R(VX - 1, HY_ + 8, VX + 9, HY_ + 9, "#322220")   # el codo
R(px0 * A + 3, HY_ - 2, px0 * A + 7, HY_ + 10, "#5c4037"); R(px0 * A + 3, HY_ - 2, px0 * A + 7, HY_ - 1, "#b08e80"); R(px0 * A + 3, HY_ + 9, px0 * A + 7, HY_ + 10, "#322220")   # donde se mete en el suelo
for k in range(0, 12, 3): R(px0 * A + 10 + 3 * k, HY_, px0 * A + 12 + 3 * k + (k % 2), HY_ + 1, "#f2f6fb")      # (algo de nieve encima)
F.block(px0, py0, px1 - px0 + 1, py1 - py0 + 1)

# la caja metalica (MGS1), de pie contra la barandilla: tapa nevada, frente con su marco y sus refuerzos
bx0, by0, bx1, by1 = BOX; BX0, BY0, BX1, BY1 = bx0 * A + 3, by0 * A - 9, (bx1 + 1) * A - 3, (by1 + 1) * A - 2
fr = Room.box3q(F, BX0, BY0, BX1, BY1, 11, "#dfe7f1", "#5e5a6c", "#3e3a4a", "#a29eb2", "#2b2836")
R(BX0, BY0, BX1, BY0 + 2, "#f2f6fb")
for bx in (BX0 + 1, BX1 - 4, (BX0 + BX1) // 2 - 1): R(bx, fr, bx + 3, BY1 - 1, "#6f6a80")
R(BX0 + 1, fr + 12, BX1 - 1, fr + 15, "#6f6a80"); R(BX0 + 1, fr, BX1 - 1, fr + 2, "#7d788e"); R(BX0 + 1, BY1 - 3, BX1 - 1, BY1 - 1, "#4c485a")
F.block(bx0, by0, bx1 - bx0 + 1, by1 - by0 + 1)

# la escotilla, del ancho de la escalerilla del piso 5 (la del Hangar): su boca en el suelo con el marco de acero (nieve en el canto de
# arriba); dentro, los peldanos bajan pegados a la pared de enfrente hasta perderse en lo negro; los largueros asoman por encima, con su
# sombra en la nieve
hx, hy = HATCH; HX0, HX1 = hx * A - 2, (hx + 1) * A + 2; HY0, HY1 = hy * A + 2, (hy + 1) * A - 1
R(HX0 - 2, HY0 - 2, HX1 + 2, HY1 + 1, "#3a414d"); R(HX0 - 2, HY0 - 2, HX1 + 2, HY0 - 1, "#e9eff6"); R(HX0 - 2, HY1, HX1 + 2, HY1 + 1, "#5d6676")   # el marco
for k, yy in enumerate(range(HY0, HY1)): R(HX0, yy, HX1, yy + 1, lerp("#262c34", "#000000", k / (HY1 - HY0 - 1)))   # el hueco, hasta el negro
for k, yy in enumerate(range(HY0 + 2, HY1 - 2, 3)):                                # los peldanos, bajando
    f = k / 3; R(HX0 + 3, yy, HX1 - 3, yy + 1, lerp("#9aa6b0", "#14181d", f))
ov = Image.new("RGBA", (F.AW, F.AH), (0, 0, 0, 0)); ImageDraw.Draw(ov).rectangle((HX0 + 2, HY0 - 8, HX1 + 3, HY0 + 1), fill=(8, 12, 22, 90))
F.obj.alpha_composite(ov)                                                       # (la sombra de los largueros en la nieve)
for xx in (HX0, HX1 - 3):                                                         # los largueros: asoman por encima de la boca y bajan
    for yy in range(HY0 - 9, HY1):                                              #   hasta abajo del todo, oscureciendose dentro
        f = max(0, (yy - HY0) / (HY1 - HY0 - 1))
        for i, c in enumerate(("#a3afb8", "#7c8892", "#3a444a")): R(xx + i, yy, xx + i + 1, yy + 1, lerp(c, "#000000", f))
    R(xx, HY0 - 10, xx + 3, HY0 - 9, "#56626a")

F.shadow((ROPE[0] + 1) * A - 15, (ROPE[1] + 1) * A - 1, (ROPE[0] + 1) * A + 15, 6)   # (la sombra de la caja de la cuerda)
WALK = (ROOF | STUMP) - F.blocked
RAILS = [[x, NORTH - 1] for x in range(BOX[2] + 1, 17)]                         # donde se ata la cuerda: la barandilla, a la derecha de la caja (MGS1)
ground = mask(WALK | BRIDGE)
barandilla.cast(lambda: F.obj, ground)
G0, O0 = F.G.copy(), F.obj.copy()

# ------------------------------- lo destrozado -------------------------------
# el puente: de el queda la cornisa, con el borde arrancado, la rejilla quemada, los perfiles asomando y las barandillas cortadas y
# dobladas; hollin y cascotes en la nieve; del mastil, los dos munones; la columna del noreste, partida
r = np.random.default_rng(30)
VOIDS = F.tiled(VOID)
LIP = (NORTH - 2) * A + 4                                                        # por donde se ha partido el puente
BX0, BX1 = BL + 1, BR + 4
jag = np.round((ndimage.gaussian_filter1d(r.random(BX1 - BX0), 2.0, mode="wrap") - 0.5) * 34).astype(int)
obj = np.array(F.obj)
for i, xx in enumerate(range(BX0, BX1)):
    yc = LIP + jag[i]
    F.G[:yc, xx] = VOIDS[:yc, xx]; obj[:yc, xx] = 0
    for dy in range(9): F.G[yc + dy, xx] = (F.G[yc + dy, xx] * (0.42 + 0.58 * dy / 9)).astype(np.uint8)   # (quemado hacia el corte)
    if F.G[yc, xx].sum() > 0: F.G[yc, xx] = hexc("#7c8892")
obj[:Y0, BL - 1:BL + 7] = np.where(np.arange(Y0)[:, None, None] < (NORTH - 1) * A + 1, 0, obj[:Y0, BL - 1:BL + 7])    # (las barandillas: mas corta la izquierda)
obj[:Y0, BR - 2:BR + 6] = np.where(np.arange(Y0)[:, None, None] < LIP + 7, 0, obj[:Y0, BR - 2:BR + 6])
PL = np.array(PLATO)[..., 3] > 0; obj[PL] = 0                                    # la antena: fuera el plato y lo alto del mastil
obj[:Y0 - 13, MX0 - 1:MX1 + 1] = 0
PCUT = Y0 - 2 * A + 6; obj[:PCUT, PX1 - 12:PX1 + 12] = 0                         # la columna del noreste, partida
Fo = Image.fromarray(obj); dd = ImageDraw.Draw(Fo)
def bent(pts, lite="#a9b4c3", dark="#3a414d"):
    dd.line(pts, fill=F.C(dark), width=3); dd.line(pts, fill=F.C(lite))
bent([(BL + 2, (NORTH - 1) * A + 4), (BL + 1, (NORTH - 1) * A - 3), (BL - 4, (NORTH - 1) * A - 8), (BL - 8, (NORTH - 1) * A - 7)])   # las barandillas, dobladas hacia fuera
bent([(BR + 2, LIP + 10), (BR + 3, LIP + 3), (BR + 8, LIP - 2)])
for x_, y_, L in ((BX0 + 9, LIP + 2, 7), (BX0 + 30, LIP + 3, 6)):               # los perfiles del puente, asomando
    bent([(x_, y_, ), (x_ + 2, y_ - L)], "#5c6470", "#2c323c")
for bx, top in ((MX0, Y0 - 30), (MX1 - 5, Y0 - 23)):                             # los munones del mastil, retorcidos
    for yy in range(top, Y0 - 13):
        dd.line((bx, yy, bx + 4, yy), fill=F.C("#4a535f")); dd.point((bx, yy), fill=F.C("#76808e")); dd.point((bx + 4, yy), fill=F.C("#262c34"))
    bent([(bx + 2, top + 1), (bx - 1, top - 6)], "#76808e", "#3a414d")
for x_, h_ in ((PX1 - 8, 9), (PX1 + 7, 5)):                                      # los montantes de la columna, retorcidos
    s_ = -3 if x_ < PX1 else 3; dd.line((x_, PCUT + 2, x_ + s_, PCUT - h_), fill=F.C("#3a414d"), width=4); dd.line((x_, PCUT + 2, x_ + s_, PCUT - h_), fill=F.C("#99a5ab"))
yy2, xx2 = np.mgrid[0:F.AH, 0:F.AW]                                              # hollin en la boca del puente y cascotes alrededor
sm = (1 - ((xx2 - 6.5 * A) / 34.0) ** 2 - ((yy2 - (NORTH + 0.2) * A) / 16.0) ** 2) + (noise - 0.5) * 0.7
for lo_, f_ in ((0.1, 0.8), (0.45, 0.66), (0.8, 0.5)):
    m = (sm > lo_) & (mask(ROOF) | mask(STUMP) & (F.G.sum(-1) > 0)) & (yy2 > LIP + 6); F.G[m] = (F.G[m] * f_).astype(np.uint8)
for _ in range(14):
    cx_, cy_ = int(r.integers(4 * A, 9 * A)), int(r.integers(Y0 + 3, Y0 + 2 * A)); s_ = int(r.integers(1, 4))
    dd.rectangle((cx_, cy_, cx_ + s_, cy_ + 1), fill=F.C("#7c8892")); dd.rectangle((cx_, cy_ + 2, cx_ + s_, cy_ + 2), fill=F.C("#2a303a"))
DMG_G, DMG_O = F.G.copy(), np.array(Fo)

# las casillas que cambian, por tramos (para la escena), y las baldosas de cada una
O0A = np.array(O0)
def tile(a, x, y): return a[y * A:(y + 1) * A, x * A:(x + 1) * A]
changed = [(x, y) for y in range(H) for x in range(W) if (tile(G0, x, y) != tile(DMG_G, x, y)).any() or (tile(O0A, x, y) != tile(DMG_O, x, y)).any()]
gsw = {f"roto_{x}_{y}_g": (x, y, tile(DMG_G, x, y).copy()) for x, y in changed}
osw = {f"roto_{x}_{y}_o": (x, y, Image.fromarray(tile(DMG_O, x, y).copy())) for x, y in changed}
PREV = Image.fromarray(DMG_G).convert("RGBA"); PREV.alpha_composite(Image.fromarray(DMG_O)); PREV.alpha_composite(F.front)
F.G[:] = G0; F.obj.paste(O0)
n = F.save("torrea_tejado", "Shadow Moses Torre A Tejado", WALK, swaps=osw, gswaps=gsw)
ex = json.load(open(OUT + "torrea_tejado_blocks.json"))["extra"]
down = [[x, y, ex[f"roto_{x}_{y}_g"], None, ex[f"roto_{x}_{y}_o"]] for x, y in changed]
json.dump({"hatch": list(HATCH), "rails": RAILS, "ledge": list(LEDGE), "rope": list(ROPE), "north": NORTH, "down": down}, open(OUT + "torrea_tejado_points.json", "w"))
PREV.resize((F.AW * 2, F.AH * 2), Image.NEAREST).save(OUT + "torrea_tejado_roto_preview.png")
if "--install" in sys.argv:                                                      # (el plato, para la escena; y el vacio, para fuera del mapa)
    os.makedirs("game/Graphics/Panoramas", exist_ok=True)
    Image.fromarray(VOID).resize((256, 256), Image.NEAREST).save("game/Graphics/Panoramas/vacio_noche.png")
    PLATO.crop((DCX - DRX, DCY - DRY, DCX + DRX + 1, DCY + DRY + 1)).resize(((2 * DRX + 1) * 2, (2 * DRY + 1) * 2), Image.NEAREST).save("game/Graphics/Pictures/antena.png")
print(f"torrea_tejado: {n} tiles, {len(WALK)} casillas transitables, {len(changed)} destrozadas")
seen, todo = {(HATCH[0], HATCH[1] + 1)}, [(HATCH[0], HATCH[1] + 1)]                # (comprobacion: se llega a todo lo que se usa)
while todo:
    x, y = todo.pop()
    for c in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
        if c in WALK and c not in seen: seen.add(c); todo.append(c)
goals = {"cornisa": LEDGE, "caja": (ROPE[0], ROPE[1] + 1), "caja2": (ROPE[0] + 1, ROPE[1] + 1), **{f"barandilla {x}": (x, y + 1) for x, y in RAILS}}
print("  " + ", ".join(f"{k}: {'si' if c in seen else 'NO SE LLEGA'}" for k, c in goals.items()) + f"; sin llegar: {sorted(WALK - seen)}")
