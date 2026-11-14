#!/usr/bin/env python3
"""El tejado de la Torre A (MGS1, cap. 18), al aire libre, de noche y nevado (las texturas de fuera: nieve.py): el tejado de la torre sobre
el vacio, rodeado de su barandilla, con una columna de celosia en cada esquina; la caseta a la izquierda, las chapas y las dos zonas de
rejilla en medio, las tuberias y la caja metalica contra la barandilla del norte; detras, entre las torres, el puente a la Torre B y la antena gigante en su mastil; y arriba, en el mismo mapa, la Torre B (MGS1 se ve a lo lejos): su
fachada, que da a la A, y su azotea (de momento, solo se ve: es la del Hind), con su caseta, la maquina de los hexagonos y sus tuberias. Se llega por la
puerta de nivel 6 de la caseta (MGS1: la escalerilla del piso 5 acaba dentro: torreA_blocks.py), y se baja haciendo rapel desde cualquier punto de la barandilla
del norte o de la cornisa del puente.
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

T = 16                                                                          # las filas que ocupa la Torre B, encima de la A (multiplo de 4: las texturas casan)
W, H = 20, 22 + T
NORTH = 8 + T                                                                   # la primera fila del tejado
B_TOP, B_EDGE = 2, NORTH - 10                                                   # la azotea de la Torre B: su primera fila y donde acaba (ahi empieza su fachada)
ROOF = cells(2, NORTH, 16, 19 + T)
ROOF_B = cells(2, B_TOP, 16, B_EDGE - 1)
BRIDGE = cells(5, B_EDGE, 7, NORTH - 1)                                         # el puente a la Torre B
STUMP = cells(5, NORTH - 2, 7, NORTH - 1)                                       # lo que queda de el: la cornisa (se pisa)
STUMP_B = cells(5, B_EDGE, 7, B_EDGE + 1)                                       # y del lado de la B, hasta donde llega la rejilla (LIP_B)
HUT, BOX, PIPES = (3, 11 + T, 7, 16 + T), (12, 8 + T, 13, 10 + T), (9, 8 + T, 11, 9 + T)   # caseta, caja metalica y tuberias (x0, y0, x1, y1)
HUT_DOOR, LEDGE = (5, 16 + T), (6, NORTH - 2)                                   # la puerta de la caseta (x, pie; la llegada) y a donde corre Snake
HUT_B, UNIT, PIPES_B = (3, 3, 5, 9), (8, 4, 10, 8), (12, 9, 14, 10)             # la Torre B: su caseta (con la puerta), la maquina de los hexagonos y las tuberias
HUT_B_DOOR = (4, 9)                                                             # (su puerta: x, pie; se llega delante, de la escalerilla del +4)
BOX_B, VENTS_B = (14, 2, 15, 4), ((7, 12), (14, 12))                             # su caja metalica, contra la barandilla, y las rejillas del suelo

F = Floor(W, H); R = F.R; d = F.d
VOIDS = F.tiled(VOID); F.G[:] = VOIDS; F.paint(ROOF | ROOF_B, SNOW)
X0, X1, Y0, Y1 = 2 * A, 17 * A, NORTH * A, (20 + T) * A
YT, YB, FH = B_TOP * A, B_EDGE * A, 5 * A                                       # la Torre B: el borde de atras y el de delante de la azotea y lo que se ve de su fachada
for k, yy in enumerate(range(Y1, Y1 + 2 * A)):                                  # la cara de delante de la torre: se pierde en lo oscuro
    F.G[yy, X0:X1] = lerp("#5d6676", "#0b0e14", min(1, k / (1.6 * A)))
F.G[Y1:Y1 + 2, X0:X1] = hexc("#e9eff6")                                         # el canto nevado
for xx in range(X0 + 24, X1, 48): F.G[Y1 + 2:Y1 + 20, xx] = hexc("#3c4452")    # juntas de la cara
# la fachada de la Torre B, la que da a la A (como la de la A por dentro: losas de hormigon, viga de acero y vigas en A), que se pierde en lo oscuro
FW = X1 - X0
PAN = np.tile(ramp("#747e89", "#7c8691", "#848e99", "#8c96a1")[dither_levels(0.25 + periodic(128, 91, ((14, 1.0), (4, 0.3))) * 0.5, 4, 0.3)], (2, FW // 128 + 1, 1))[:FH, :FW].copy()
for xx in range(0, FW, 48): PAN[:, xx] = hexc("#5d6772"); PAN[:, xx + 1] = hexc("#99a3ae")
for yy in (34, 66): PAN[yy, :] = hexc("#5d6772"); PAN[yy + 1, :] = hexc("#99a3ae")
fw = Image.fromarray(PAN); fd = ImageDraw.Draw(fw)
def strut(x0, y0, x1, y1):
    fd.line((x0 + 1, y0 + 2, x1 + 1, y1 + 2), fill=(62, 68, 78), width=6); fd.line((x0, y0, x1, y1), fill=hexc("#59636e"), width=5)
    fd.line((x0, y0 - 2, x1, y1 - 2), fill=hexc("#a9b4bf"), width=2); fd.line((x0, y0 - 3, x1, y1 - 3), fill=hexc("#dfe6ee"))
BEAM = 13                                                                       # (la viga, bajo el borde; de ella bajan las de A)
strut(FW // 2 - 5, BEAM + 9, 18, FH + 20); strut(FW // 2 + 5, BEAM + 9, FW - 18, FH + 20)
for k, c in enumerate(("#e9eff6", "#c4cdd6", "#98a3ae", "#98a3ae", "#5d6772", "#3a424c")): fd.line((0, BEAM + k, FW, BEAM + k), fill=hexc(c))
fd.rectangle((FW // 2 - 12, BEAM + 6, FW // 2 + 11, BEAM + 11), fill=hexc("#6a7480")); fd.line((FW // 2 - 12, BEAM + 6, FW // 2 + 11, BEAM + 6), fill=hexc("#a9b4bf")); fd.line((FW // 2 - 12, BEAM + 11, FW // 2 + 11, BEAM + 11), fill=hexc("#3a424c"))
FA = np.array(fw).astype(float); ff = (np.arange(FH) / (FH - 1))[:, None, None]
shade = np.ones(FH)[:, None, None]; shade[:10] = (0.62 + 0.38 * np.arange(10) / 9)[:, None, None]     # (el borde de la azotea la sombrea)
F.G[YB:YB + FH, X0:X1] = (FA * shade * (1 - ff ** 0.8) + VOIDS[YB:YB + FH, X0:X1] * ff ** 0.8).astype(np.uint8)
F.G[YB:YB + 2, X0:X1] = hexc("#e9eff6"); F.G[YB + 2, X0:X1] = hexc("#a9b5c4")    # (el canto nevado)
UNDER = F.G.copy()                                                              # (lo que queda a la vista sin el puente)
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
for yy in range(0, Y1, 3 * A): SLABS[yy, :] = hexc("#5d6676"); SLABS[yy + 1, :] = hexc("#9aa4b3")
def panel(x0, y0, x1, y1, tex):                                                  # chapa o rejilla, con su marco: luz arriba, sombra abajo
    PX, PY, QX, QY = x0 * A, y0 * A, (x1 + 1) * A, (y1 + 1) * A
    F.G[PY:QY, PX:QX] = tex[PY:QY, PX:QX]
    F.G[PY, PX:QX] = hexc("#3f4652"); F.G[PY + 1, PX:QX] = hexc("#a9b4c3"); F.G[QY - 1, PX:QX] = hexc("#3f4652")
    F.G[PY:QY, PX] = hexc("#565f6d"); F.G[PY:QY, QX - 1] = hexc("#3f4652")
PLATE = np.tile(ramp("#6c675f", "#736e65", "#7a756b")[dither_levels(0.3 + periodic(128, 78, ((10, 1.0), (3, 0.3))) * 0.4, 3, 0.2)], (F.AH // 128 + 1, F.AW // 128 + 1, 1))
for xx in range(0, F.AW, 2 * A): PLATE[:, xx] = hexc("#55514a")
GR = (F.tiled(GRATE) * 0.86).astype(np.uint8)
noise = np.tile(periodic(128, 77, ((9, 1.0), (4, 0.3))), (F.AH // 128 + 1, F.AW // 128 + 1))[:F.AH, :F.AW]
east = ((np.mgrid[0:F.AH, 0:F.AW][1] - 11 * A) / (5.0 * A)).clip(0, 1)            # (hacia el este, mas nieve)
def roof_floor(cs, y0, plates, grates, east_k=44):                               # el suelo de una azotea: sus losas, chapas y rejillas, y la nieve encima
    snow = F.G.copy(); roof = mask(cs)
    F.G[roof] = SLABS[roof]
    for b in plates: panel(*b, PLATE)
    for b in grates: panel(*b, GR)
    dist = ndimage.distance_transform_edt(roof)
    drift = roof & (ndimage.gaussian_filter((dist < 10 + noise * 22 + east * east_k).astype(float), 3.0) > 0.5)   # (redondeada: sin picos)
    F.G[drift] = snow[drift]
    shade = ~drift & np.roll(drift, 2, axis=0) & roof; F.G[shade] = (F.G[shade] * 0.72).astype(np.uint8)   # (arriba, la nieve sombrea lo limpio)
    lip = drift & ~np.roll(drift, -1, axis=0) & roof; F.G[lip] = hexc("#eef3f9")   # (abajo, su filo de luz)
    for k in range(4): F.G[y0 + k, X0:X1] = (F.G[y0 + k, X0:X1] * (0.8 + 0.05 * k)).astype(np.uint8)   # (la barandilla de atras sombrea el borde)
    return drift
drift = roof_floor(ROOF, Y0, [(x0, y0 + T, x1, y1 + T) for x0, y0, x1, y1 in ((10, 10, 11, 12), (12, 11, 13, 12), (8, 14, 9, 16))],
                   [(x0, y0 + T, x1, y1 + T) for x0, y0, x1, y1 in ((8, 11, 9, 13), (10, 13, 13, 17))])
F.prints |= {(x, y) for x, y in ROOF if drift[y * A:(y + 1) * A, x * A:(x + 1) * A].mean() > 0.6}   # (deja huellas)
roof_floor(ROOF_B, YT, ((8, 3, 10, 3), (11, 4, 12, 8), (6, 10, 7, 13), (11, 11, 13, 13), (3, 12, 4, 13)),   # (la de la B, como en MGS1: menos nieve
           ((3, 10, 5, 11), (8, 10, 10, 11), (13, 6, 14, 7), (8, 12, 9, 13)), east_k=14)                     #   al este, que se vea su suelo)

# la antena: el mastil de celosia y el plato crema de MGS1, mirando al cielo (concavo: lo de dentro, mas oscuro arriba a la izquierda; el
# aro de acero con sus celdas; el alimentador en sus tres brazos), en su capa: al caer, el plugin usa el plato
DCX, DCY, DRX, DRY = 15 * A - 4, (3 + T) * A + 2, 52, 44                              # el plato: centro y radios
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
PLATO = dish()

# las cuatro columnas de las esquinas (MGS1: acero en celosia, tapa de hormigon nevada)
def pillar(cx, foot, h):
    Y_, top, _ = F.lattice_pillar(cx, foot, w=20, h=h, foot=("#5d6676", "#3a414d", "#46505c", "#76808e", "#2f3540"))
    R(cx - 10, Y_, cx + 10, top, "#e3eaf3"); R(cx - 10, Y_, cx + 10, Y_ + 1, "#f4f8fc"); R(cx - 10, top - 1, cx + 10, top, "#a9b5c4")
PX0, PX1 = X0 - 10, X1 + 10
# barandillas: alrededor del tejado (con el hueco del puente) y a los lados del puente
FR = lambda x0, y0, x1, y1, c: ImageDraw.Draw(F.front).rectangle((x0, y0, x1 - 1, y1 - 1), fill=F.C(c))
XL, XR = X0, X1 - 5
BL, BR = 5 * A - 1, 8 * A - 4                                                   # (los laterales del puente)
def rails(top, bot, top_gap, bot_gap):                                           # la barandilla de una azotea, con el hueco del puente atras o delante
    rail_gap = lambda RR, y, gap, cap: (barandilla.rail_h_px(RR, XL + 1, BL + 4, y, False, cap), barandilla.rail_h_px(RR, BR + 1, XR + 4, y, cap, False)) if gap else barandilla.rail_h_px(RR, XL + 1, XR + 4, y, False, False)
    rail_gap(R, top, top_gap, False); rail_gap(FR, bot, bot_gap, True)          # (el hueco del puente en la de la B, rematado con un poste a cada lado)
    for X, side in ((XL, "r"), (XR, "l")):
        barandilla.rail_v_px(R, X, top, bot - 11, bot - 5, False, False)
        barandilla.rail_v_px(R, X, top - 13, top, top, False, False); barandilla.corner_fix(R, X, top, "top", side)
        barandilla.corner_fix(FR, X, bot, "bot", side)
rails(Y0, Y1, True, False); rails(YT, YB, False, True)
for X, side in ((BL, "l"), (BR, "r")):
    barandilla.rail_v_px(R, X, YB, Y0, Y0, False, False); barandilla.corner_fix(R, X, Y0, "top", side)
pillar(PX0, Y0 + 6, 3 * A); pillar(PX1, Y0 + 6, 3 * A)
pillar(PX0, Y1 + 2 * A + 12, 3 * A + 16); pillar(PX1, Y1 + 2 * A + 12, 3 * A + 16)
pillar(PX0, YT + 6, 3 * A); pillar(PX1, YT + 6, 3 * A)
pillar(PX0, YB + FH, 2 * A + 16 + FH); pillar(PX1, YB + FH, 2 * A + 16 + FH)
fade = np.array(F.obj)                                                           # (las de delante se pierden en lo oscuro, como la cara de la torre)
for y0_, y1_ in ((F.AH - A, F.AH), (YB + 2 * A, YB + FH)):
    for k, yy in enumerate(range(y0_, y1_)):
        for X_ in (PX0, PX1): fade[yy, X_ - 12:X_ + 12, 3] = (fade[yy, X_ - 12:X_ + 12, 3] * (1 - k / (y1_ - y0_ - 1))).astype(np.uint8)
F.obj.paste(Image.fromarray(fade))
NO_DISH = np.array(F.obj); F.obj.alpha_composite(PLATO)                          # (el plato, delante de las columnas de la B)

FLAT = []                                                                       # (lo que se pisa por detras de cada objeto; ver stand)
def stand(x0, x1, y1, lid, draw):
    """un objeto de pie (columnas x0..x1, su fila de abajo y1; lid: px de fondo de su tapa; draw: lo dibuja): solo se bloquea su base en
    perspectiva, tan honda como su tapa; por lo de encima se pasa por detras, tapado por el (F.high: prioridad creciente hacia arriba).
    Lo que no es suyo en esas casillas (la barandilla de detras y su sombra) pasa al suelo, debajo de quien va por ahi (flatten)"""
    before = np.array(F.obj); draw(); mine = (np.array(F.obj) != before).any(-1)
    base = max(1, round(lid / A)); F.block(x0, y1 - base + 1, x1 - x0 + 1, base)
    hi = cells(x0, int(np.argmax(mine.any(1))) // A, x1, y1 - base); F.high |= hi; FLAT.append((hi, mine))
def flatten():
    obj = np.array(F.obj)
    for hi, mine in FLAT:
        for x, y in hi:
            sl = (slice(y * A, (y + 1) * A), slice(x * A, (x + 1) * A)); t = obj[sl]; g = F.G[sl]
            m = ~mine[sl] & (t[..., 3] > 0); al = t[..., 3:4] / 255.0
            g[m] = (t[..., :3] * al + g * (1 - al))[m].astype(np.uint8); t[m] = 0
    F.obj.paste(Image.fromarray(obj))

# la caseta (MGS1): tapa nevada con su reborde, frente de paneles con su rejilla de ventilacion
def hut(box, lid):                                                                # (lid: las filas de la tapa); devuelve donde empieza su frente y sus lados
    hx0, hy0, hx1, hy1 = box; HX0, HY0, HX1, HY1 = hx0 * A + 1, hy0 * A + 2, (hx1 + 1) * A - 1, (hy1 + 1) * A - 2
    FT = HY0 + lid * A - 6
    snow = np.dstack([np.tile(SNOW, (2, 2, 1))[:FT - HY0, :HX1 - HX0], np.full((FT - HY0, HX1 - HX0), 255, np.uint8)])
    F.obj.paste(Image.fromarray(snow), (HX0, HY0))
    for k, c in enumerate(("#c4cdda", "#9aa5b5", "#7c8797")):                   # el reborde de hormigon (el de arriba, a la luz; dentro, la nieve en sombra)
        F.O(HX0 + k, HY0 + k, HX1 - k, FT - k, c)
    R(HX0 + 3, HY0 + 3, HX1 - 3, HY0 + 5, "#8f9db2"); R(HX0, FT - 2, HX1, FT, "#dfe6ef")
    panel_wall(R, HX0, FT, HX1, HY1, "#4f5866", "#667080", "#333a46", 22)
    return HX0, FT, HX1, HY1
def hut_end(HX0, FT, HX1, HY1):
    for k, yy in enumerate(range(FT + 4, HY1)):                                 # (la pared, mas oscura hacia abajo)
        ov = Image.new("RGBA", (HX1 - HX0, 1), (10, 14, 24, int(90 * k / (HY1 - FT - 4)))); F.obj.alpha_composite(ov, (HX0, yy))
    F.shadow(HX0, HY1, HX1)
gx, gy = HUT_DOOR
def hut_a():
    HX0, FT, HX1, HY1 = hut(HUT, 3)
    F.G[(gy - 1) * A:(gy + 1) * A, gx * A:(gx + 1) * A] = hexc("#1b2026")        # el hueco de su puerta (la hoja es el evento), con su placa y su lector
    hut_end(HX0, FT, HX1, HY1)
    vx0, vy0 = HX0 + 7, FT + 12
    R(vx0, vy0, vx0 + 18, vy0 + 13, "#262c34"); R(vx0 + 1, vy0 + 1, vx0 + 17, vy0 + 12, "#3a414d")
    for yy in range(vy0 + 2, vy0 + 12, 2): R(vx0 + 2, yy, vx0 + 16, yy + 1, "#667080")
    F.O(HX0, HUT[1] * A + 2, HX1, HY1, "#2a303a")
stand(HUT[0], HUT[2], HUT[3], 3 * A - 6, hut_a)                                  # (el fondo de su tapa: FT - HY0, en hut)
HUT_GAP = F.door_gaps([HUT_DOOR]); Room.plaque(F, gx * A + 4, (gy - 2) * A + 2, 6); F.reader((gx + 1) * A + 2, (gy + 1) * A - 27)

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
F.blocked |= cells(px1, py0, px1, py1) | cells(px0, py1, px1, py1)              # (solo donde van: bajan por la columna de la derecha y se tienden en la de abajo)

# la caja metalica (MGS1), de pie contra la barandilla: tapa nevada, frente con su marco y sus refuerzos (una en cada azotea)
def metal_box(box):
    bx0, by0, bx1, by1 = box; BX0, BY0, BX1, BY1 = bx0 * A + 3, by0 * A - 9, (bx1 + 1) * A - 3, (by1 + 1) * A - 2
    fr = Room.box3q(F, BX0, BY0, BX1, BY1, 11, "#dfe7f1", "#5e5a6c", "#3e3a4a", "#a29eb2", "#2b2836")
    R(BX0, BY0, BX1, BY0 + 2, "#f2f6fb")
    for bx in (BX0 + 1, BX1 - 4, (BX0 + BX1) // 2 - 1): R(bx, fr, bx + 3, BY1 - 1, "#6f6a80")
    R(BX0 + 1, fr + 12, BX1 - 1, fr + 15, "#6f6a80"); R(BX0 + 1, fr, BX1 - 1, fr + 2, "#7d788e"); R(BX0 + 1, BY1 - 3, BX1 - 1, BY1 - 1, "#4c485a")
for b in (BOX, BOX_B): stand(b[0], b[2], b[3], 11, lambda b=b: metal_box(b))     # (por detras, entre ella y la barandilla, se pasa)
def floor_vent(x, y):                                                           # rejilla de ventilacion pequena en el suelo (MGS1, en la azotea de la B): su
    VX, VY = x * A + 3, y * A + 3                                               #   marco de acero con luz arriba, el hueco oscuro con sus lamas y nieve en el canto
    R(VX - 1, VY - 1, VX + 11, VY + 11, "#3f4652"); R(VX - 1, VY - 1, VX + 11, VY, "#a9b4c3")
    R(VX, VY, VX + 10, VY + 10, "#1b2026")
    for yy in range(VY + 2, VY + 10, 3): R(VX + 1, yy, VX + 9, yy + 1, "#4a535f")
    R(VX - 1, VY + 10, VX + 11, VY + 11, "#5d6676"); R(VX + 2, VY - 2, VX + 7, VY - 1, "#eef3f9")
for v in VENTS_B: floor_vent(*v)

# la Torre B (MGS1): la caseta alta con la puerta por la que se sale a la azotea (dentro acaba la escalerilla del +4: torreB_blocks.py), como la
# de la A pero sin tarjeta: el hueco (la hoja es el evento)
bx, by = HUT_B_DOOR
def hut_b():
    HX0, FT, HX1, HY1 = hut(HUT_B, 4)
    F.G[(by - 1) * A:(by + 1) * A, bx * A:(bx + 1) * A] = hexc("#1b2026")
    hut_end(HX0, FT, HX1, HY1)
    F.O(HX0, HUT_B[1] * A + 2, HX1, HY1, "#2a303a")
stand(HUT_B[0], HUT_B[2], HUT_B[3], 4 * A - 6, hut_b)
HUT_B_GAP = F.door_gaps([HUT_B_DOOR])
# la maquina de los dos hexagonos (MGS1): caja de acero sobre su bancada, con las dos tapas hexagonales juntas y aspas en el frente
ux0, uy0, ux1, uy1 = UNIT; UX0, UY0, UX1, UY1 = ux0 * A + 3, uy0 * A, (ux1 + 1) * A - 3, (uy1 + 1) * A - 4
def unit():
    fr = Room.box3q(F, UX0, UY0, UX1, UY1, 3 * A - 4, "#59636e", "#4a5361", "#2c323c", "#a9b4c3", "#20262e")
    R(UX0 + 3, UY0 + 3, UX1 - 3, fr - 5, "#3f4752"); F.O(UX0 + 3, UY0 + 3, UX1 - 3, fr - 5, "#7c8797")
    hw, hh = UX1 - UX0 - 14, 8                                                       # las tapas, una detras de otra y unidas, con su canto de luz
    for k in range(2):
        cx_, cy_ = (UX0 + UX1) // 2, UY0 + 12 + k * 21
        hexa = [(cx_ - hw // 2, cy_), (cx_ - hw // 4, cy_ - hh), (cx_ + hw // 4, cy_ - hh), (cx_ + hw // 2, cy_), (cx_ + hw // 4, cy_ + hh), (cx_ - hw // 4, cy_ + hh)]
        d.polygon(hexa, fill=F.C("#76808e"), outline=F.C("#2c323c"))
        inner = [(x_ + (cx_ - x_) // 4, y_ + (cy_ - y_) // 4) for x_, y_ in hexa]; d.polygon(inner, fill=F.C("#8c96a5"), outline=F.C("#59636e"))
        d.line(hexa[1:3], fill=F.C("#dfe6ef")); d.point((cx_, cy_), fill=F.C("#2c323c"))
    for xk in (-6, 4): R((UX0 + UX1) // 2 + xk, UY0 + 20, (UX0 + UX1) // 2 + xk + 2, UY0 + 25, "#59636e")   # (lo que las une)
    for xa in (UX0, (UX0 + UX1) // 2):                                               # el frente, en dos cuerpos con su aspa
        xb = xa + (UX1 - UX0) // 2 - 1
        R(xa + 2, fr + 2, xb - 1, UY1 - 3, "#2f3540"); d.line((xa + 3, fr + 3, xb - 2, UY1 - 4), fill=F.C("#667080"), width=2); d.line((xb - 2, fr + 3, xa + 3, UY1 - 4), fill=F.C("#667080"), width=2)
    R(UX0 + 2, UY0 + 1, UX1 - 2, UY0 + 2, "#f2f6fb")
stand(ux0, ux1, uy1, 3 * A - 4, unit)                                          # (su base, tan honda como su tapa: por detras se pasa)
px0, py0, px1, py1 = PIPES_B; PY_, PX_ = (py0 + 1) * A - 13, (px1 + 1) * A - 10   # las tuberias (MGS1): salen del suelo y se doblan hacia el sur
F.shadow(px0 * A + 2, PY_ + 8, PX_ + 8, 5)
pipe_h(px0 * A + 6, PX_ + 8, PY_); pipe_v(PX_, PY_ + 4, (py1 + 1) * A - 6)
R(PX_ - 1, PY_ - 2, PX_ + 9, PY_ + 9, "#6b4c42"); R(PX_ - 1, PY_ - 2, PX_ + 9, PY_ - 1, "#b08e80"); R(PX_ - 1, PY_ + 8, PX_ + 9, PY_ + 9, "#322220")   # el codo
R(px0 * A + 3, PY_ - 2, px0 * A + 7, PY_ + 10, "#5c4037"); R(px0 * A + 3, PY_ - 2, px0 * A + 7, PY_ - 1, "#b08e80"); R(px0 * A + 3, PY_ + 9, px0 * A + 7, PY_ + 10, "#322220")
R(PX_ - 2, (py1 + 1) * A - 8, PX_ + 10, (py1 + 1) * A - 5, "#5c4037"); R(PX_ - 2, (py1 + 1) * A - 8, PX_ + 10, (py1 + 1) * A - 7, "#b08e80")
F.blocked |= cells(px0, py0, px1, py0) | cells(px1, py0, px1, py1)              # (solo donde van: tendidas en la fila de arriba y bajando por la derecha)

WALK = ((ROOF | STUMP) - F.blocked - set(HUT_GAP)) | {HUT_DOOR}
WALK_B = (ROOF_B - F.blocked - set(HUT_B_GAP)) | {HUT_B_DOOR} | STUMP_B        # la azotea de la B (se llega por su caseta), con lo que queda del puente
RAILS = [[x, NORTH - 1] for x, y in sorted(WALK) if y == NORTH and (x, NORTH - 1) not in WALK] + [[x, LEDGE[1] - 1] for x, y in sorted(STUMP) if y == LEDGE[1]]
#                                                                                  donde se ata la cuerda: todo el borde de arriba que se pisa, con la cornisa del puente
ground = mask(WALK | BRIDGE | ROOF_B)
barandilla.cast(lambda: F.obj, ground)
flatten()
G0, O0 = F.G.copy(), F.obj.copy()

# ------------------------------- lo destrozado -------------------------------
# el puente: de el queda la cornisa, con el borde arrancado, la rejilla quemada, los perfiles asomando y las barandillas cortadas y
# dobladas; hollin y cascotes en la nieve; del mastil, los dos munones; la columna del noreste, partida
r = np.random.default_rng(30)
LIP, LIP_B = (NORTH - 2) * A + 4, YB + 2 * A + 2                                 # por donde se ha partido el puente: junto a la A y junto a la B
BX0, BX1 = BL + 1, BR + 4
jag = np.round((ndimage.gaussian_filter1d(r.random(BX1 - BX0), 2.0, mode="wrap") - 0.5) * 34).astype(int)
jag_b = np.round((ndimage.gaussian_filter1d(r.random(BX1 - BX0), 2.0, mode="wrap") - 0.5) * 34).astype(int)
obj = np.array(F.obj)
for i, xx in enumerate(range(BX0, BX1)):
    yc, yb = LIP + jag[i], LIP_B + jag_b[i]
    F.G[yb:yc, xx] = UNDER[yb:yc, xx]; obj[yb:yc, xx] = 0
    for dy in range(9):                                                          # (quemado hacia los cortes)
        F.G[yc + dy, xx] = (F.G[yc + dy, xx] * (0.42 + 0.58 * dy / 9)).astype(np.uint8); F.G[yb - 1 - dy, xx] = (F.G[yb - 1 - dy, xx] * (0.42 + 0.58 * dy / 9)).astype(np.uint8)
    if F.G[yc, xx].sum() > 0: F.G[yc, xx] = hexc("#7c8892")
    F.G[yb - 1, xx] = hexc("#7c8892")
rows = np.arange(Y0)[:, None, None]
obj[:Y0, BL - 1:BL + 7] = np.where((rows >= LIP_B + 5) & (rows < (NORTH - 1) * A + 1), 0, obj[:Y0, BL - 1:BL + 7])    # (las barandillas: mas corta la izquierda)
obj[:Y0, BR - 2:BR + 6] = np.where((rows >= LIP_B - 6) & (rows < LIP + 7), 0, obj[:Y0, BR - 2:BR + 6])
PL = np.array(PLATO)[..., 3] > 0; obj[PL] = NO_DISH[PL]                          # la antena: fuera el plato y lo alto del mastil
obj[DCY:Y0 - 13, MX0 - 1:MX1 + 1] = 0
PCUT = Y0 - 2 * A + 6; obj[Y0 - 4 * A:PCUT, PX1 - 12:PX1 + 12] = 0               # la columna del noreste, partida
Fo = Image.fromarray(obj); dd = ImageDraw.Draw(Fo)
def bent(pts, lite="#a9b4c3", dark="#3a414d"):
    dd.line(pts, fill=F.C(dark), width=3); dd.line(pts, fill=F.C(lite))
bent([(BL + 2, (NORTH - 1) * A + 4), (BL + 1, (NORTH - 1) * A - 3), (BL - 4, (NORTH - 1) * A - 8), (BL - 8, (NORTH - 1) * A - 7)])   # las barandillas, dobladas hacia fuera
bent([(BR + 2, LIP + 10), (BR + 3, LIP + 3), (BR + 8, LIP - 2)])
bent([(BL + 2, LIP_B + 3), (BL + 1, LIP_B + 10), (BL - 5, LIP_B + 15)]); bent([(BR + 2, LIP_B - 8), (BR + 2, LIP_B + 1), (BR + 7, LIP_B + 6)])   # (y las de la B)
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

# ------------------------------- la azotea de la B, tras el Hind -------------------------------
# los dos misiles grandes de MGS1 (sobre el puente ya destrozado): el izquierdo, a la zona que daba al puente (abajo); el derecho, al otro
# lado (arriba a la derecha), con la barandilla arrancada y doblada hacia fuera. Hollin con la nieve derretida y cascotes alrededor
BURN_G, BURN_O = DMG_G.copy(), DMG_O.copy()
ROOF_BM, FLOOR_BM = mask(ROOF_B | STUMP_B), mask(set(VENTS_B))
def scorch(cx, cy, rx, ry, seed):
    rr = np.random.default_rng(seed)
    sm = (1 - ((xx2 - cx) / rx) ** 2 - ((yy2 - cy) / ry) ** 2) + (noise - 0.5) * 0.7
    for lo_, f_ in ((0.05, 0.8), (0.4, 0.66), (0.75, 0.52)):                   # (tambien lo del suelo que se pisa: las rejillas)
        m = (sm > lo_) & ROOF_BM; BURN_G[m] = (BURN_G[m] * f_).astype(np.uint8)
        m &= FLOOR_BM; BURN_O[m, :3] = (BURN_O[m, :3] * f_).astype(np.uint8)
    for _ in range(22):
        a_, k_ = rr.uniform(0, 2 * np.pi), rr.uniform(0.35, 1.25)
        px_, py_ = int(cx + np.cos(a_) * rx * k_), int(cy + np.sin(a_) * ry * k_); s_ = int(rr.integers(1, 4))
        if not ROOF_BM[py_:py_ + 3, px_:px_ + s_ + 1].all() or DMG_O[py_:py_ + 3, px_:px_ + s_ + 1, 3].any(): continue   # (en el suelo, no encima de nada)
        BURN_O[py_:py_ + 2, px_:px_ + s_ + 1] = hexc("#7c8892") + (255,); BURN_O[py_ + 2, px_:px_ + s_ + 1] = hexc("#2a303a") + (255,)
scorch(6.5 * A, 12.2 * A, 2.7 * A, 1.5 * A, 41)                                  # (el izquierdo: donde daba el puente)
scorch(12.6 * A, 3.7 * A, 2.7 * A, 1.6 * A, 42)                                  # (el derecho: el otro lado)
CUT0, CUT1 = int(11.4 * A), int(13.7 * A)                                        # (la barandilla de atras, arrancada ahi)
BURN_O[YT - 16:YT + 9, CUT0:CUT1] = 0
Fb = Image.fromarray(BURN_O); dd = ImageDraw.Draw(Fb)
bent([(CUT0 - 1, YT + 6), (CUT0, YT - 4), (CUT0 + 6, YT - 9)]); bent([(CUT1, YT + 6), (CUT1 - 1, YT - 2), (CUT1 - 7, YT - 6)])
BURN_O = np.array(Fb)

# las casillas que cambian, por tramos (para la escena), y las baldosas de cada una
O0A = np.array(O0)
def tile(a, x, y): return a[y * A:(y + 1) * A, x * A:(x + 1) * A]
changed = [(x, y) for y in range(H) for x in range(W) if (tile(G0, x, y) != tile(DMG_G, x, y)).any() or (tile(O0A, x, y) != tile(DMG_O, x, y)).any()]
gsw = {f"roto_{x}_{y}_g": (x, y, tile(DMG_G, x, y).copy()) for x, y in changed}
osw = {f"roto_{x}_{y}_o": (x, y, Image.fromarray(tile(DMG_O, x, y).copy())) for x, y in changed}
burnt = [(x, y) for y in range(H) for x in range(W) if (tile(DMG_G, x, y) != tile(BURN_G, x, y)).any() or (tile(DMG_O, x, y) != tile(BURN_O, x, y)).any()]
gsw.update({f"quemado_{x}_{y}_g": (x, y, tile(BURN_G, x, y).copy()) for x, y in burnt})
osw.update({f"quemado_{x}_{y}_o": (x, y, Image.fromarray(tile(BURN_O, x, y).copy())) for x, y in burnt})
PREV = Image.fromarray(DMG_G).convert("RGBA"); PREV.alpha_composite(Image.fromarray(DMG_O)); PREV.alpha_composite(F.front)
F.G[:] = G0; F.obj.paste(O0)
n = F.save("torrea_tejado", "Shadow Moses Torre A Tejado", WALK | WALK_B, swaps=osw, gswaps=gsw)
ex = json.load(open(OUT + "torrea_tejado_blocks.json"))["extra"]
down = [[x, y, ex[f"roto_{x}_{y}_g"], None, ex[f"roto_{x}_{y}_o"]] for x, y in changed]
burnt_sw = [[x, y, ex[f"quemado_{x}_{y}_g"], None, ex[f"quemado_{x}_{y}_o"]] for x, y in burnt]   # (tras el Hind: se aplican despues de down)
json.dump({"door": list(HUT_DOOR), "door_b": list(HUT_B_DOOR), "rails": RAILS, "ledge": list(LEDGE), "north": NORTH, "down": down, "burnt": burnt_sw},
          open(OUT + "torrea_tejado_points.json", "w"))
PREV.resize((F.AW * 2, F.AH * 2), Image.NEAREST).save(OUT + "torrea_tejado_roto_preview.png")
PREV = Image.fromarray(BURN_G).convert("RGBA"); PREV.alpha_composite(Image.fromarray(BURN_O)); PREV.alpha_composite(F.front)
PREV.resize((F.AW * 2, F.AH * 2), Image.NEAREST).save(OUT + "torrea_tejado_quemado_preview.png")
if "--install" in sys.argv:                                                      # (el plato, para la escena; y el vacio, para fuera del mapa)
    os.makedirs("game/Graphics/Panoramas", exist_ok=True)
    Image.fromarray(VOID).resize((256, 256), Image.NEAREST).save("game/Graphics/Panoramas/vacio_noche.png")
    PLATO.crop((DCX - DRX, DCY - DRY, DCX + DRX + 1, DCY + DRY + 1)).resize(((2 * DRX + 1) * 2, (2 * DRY + 1) * 2), Image.NEAREST).save("game/Graphics/Pictures/antena.png")
print(f"torrea_tejado: {n} tiles, {len(WALK)} casillas transitables, {len(changed)} destrozadas, {len(burnt)} quemadas")
seen, todo = {(gx, gy + 1)}, [(gx, gy + 1)]                                      # (comprobacion: se llega a todo lo que se usa)
while todo:
    x, y = todo.pop()
    for c in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
        if c in WALK and c not in seen: seen.add(c); todo.append(c)
goals = {"cornisa": LEDGE, **{f"barandilla {x}": (x, y + 1) for x, y in RAILS}}
print("  " + ", ".join(f"{k}: {'si' if c in seen else 'NO SE LLEGA'}" for k, c in goals.items()) + f"; sin llegar: {sorted(WALK - seen)}")
