#!/usr/bin/env python3
"""La fachada de la Torre A y la pasarela de abajo (MGS1, cap. 19), en un mapa, con la camara mirando al muro (MGS1: la cara interior de la
torre, la que da a la B): arriba, el borde del tejado; el muro de hormigon con sus vigas en A, entre dos columnas de celosia, por el que se
baja haciendo rapel, con las salidas de vapor de la calefaccion; a su pie, el balcon que lo recorre entero, con la puerta helada (la del
piso 3) y la pasarela hacia la Torre B, que baja por la pantalla hasta su descansillo y su puerta.
Salida en work/blocks/fachada_*. Uso: python3 tools/blocks/fachada_blocks.py"""
import sys, json
sys.path.insert(0, "tools/blocks"); sys.path.insert(0, "tools")
import numpy as np
from PIL import Image, ImageDraw
from sotano import Floor, OUT, A, hexc, cells, lerp, ramp
from hangar_rooms import GRATE
from nieve import VOID, periodic
from paintlib import dither_levels
import barandilla

W, H = 22, 67
WALL_X0, WALL_X1 = 2, 19                                                         # el muro (columnas)
TOP, BAY = 3, 8                                                                  # donde empieza y cada cuantas filas va una viga
BAYS = 4
FOOT = TOP + BAY * BAYS + 2                                                      # la ultima fila del muro (bajo la ultima viga, la puerta)
BALCONY = cells(WALL_X0, FOOT + 1, WALL_X1, FOOT + 4)                            # el balcon, a todo lo ancho
DOOR = (5, FOOT)                                                                 # la puerta helada (x, pie)
BRIDGE_X = (5, 7)
BRIDGE = cells(BRIDGE_X[0], FOOT + 5, BRIDGE_X[1], FOOT + 22)                    # la pasarela a la Torre B
LANDING = cells(2, FOOT + 23, 10, FOOT + 27)                                     # el descansillo de la Torre B
EXIT_Y = FOOT + 28
EXIT = (5, 6)                                                                    # su puerta (salida como en Pokemon: se sale pulsando abajo)
VENTS = [(7, 8), (13, 12), (16, 16), (5, 20), (10, 24), (15, 28), (8, 32)]       # las salidas de vapor
ITEMS = [[4, 11, ":SUPERPOTION", 1], [13, 19, ":ETHER", 1], [17, 27, ":ETHER", 1]]   # (MGS1: municion y racion en el muro), sobre las vigas
F = Floor(W, H); R = F.R; d = F.d
F.G[:] = F.tiled(VOID)
WX0, WX1, Y0, Y1 = WALL_X0 * A, (WALL_X1 + 1) * A, TOP * A, (FOOT + 1) * A
# el muro: losas de hormigon claro (se repiten cada viga: 128 px), con sus juntas, algo mas oscuras bajo cada viga
PAN = np.tile(ramp("#747e89", "#7c8691", "#848e99", "#8c96a1")[dither_levels(0.25 + periodic(128, 91, ((14, 1.0), (4, 0.3))) * 0.5, 4, 0.3)], (F.AH // 128 + 1, F.AW // 128 + 1, 1))[:F.AH, :F.AW].copy()
for xx in range(WX0, WX1, 48): PAN[:, xx] = hexc("#5d6772"); PAN[:, xx + 1] = hexc("#99a3ae")
for yy in range(Y0 % 128 + 40, F.AH, 128): PAN[yy, :] = hexc("#5d6772"); PAN[yy + 1, :] = hexc("#99a3ae")
for yy in range(Y0 % 128 + 84, F.AH, 128): PAN[yy, :] = hexc("#5d6772"); PAN[yy + 1, :] = hexc("#99a3ae")
F.G[Y0:Y1, WX0:WX1] = PAN[Y0:Y1, WX0:WX1]
BEAMS = [Y0 + k * BAY * A for k in range(BAYS + 1)]
for by in BEAMS[:-1]:                                                            # bajo cada viga, su sombra, que se pierde hacia abajo
    for k in range(40): F.G[by + 8 + k, WX0:WX1] = (F.G[by + 8 + k, WX0:WX1] * (0.62 + 0.38 * min(1, k / 39))).astype(np.uint8)
def beam_h(y):                                                                   # viga de acero: la cara de arriba con luz y nieve, el frente en sombra
    R(WX0, y, WX1, y + 2, "#e9eff6"); R(WX0, y + 2, WX1, y + 3, "#c4cdd6"); R(WX0, y + 3, WX1, y + 6, "#98a3ae"); R(WX0, y + 6, WX1, y + 8, "#5d6772"); R(WX0, y + 8, WX1, y + 9, "#3a424c")
    for xx in range(WX0 + 24, WX1, 48): R(xx, y + 3, xx + 2, y + 5, "#6a7480")
def strut(x0, y0, x1, y1):                                                       # viga en diagonal: un perfil de acero, con su canto de luz
    d.line((x0 + 2, y0 + 3, x1 + 2, y1 + 3), fill=F.C((16, 20, 30, 90)), width=9)  # (su sombra en el muro)
    d.line((x0, y0, x1, y1), fill=F.C("#59636e"), width=8); d.line((x0, y0 - 2, x1, y1 - 2), fill=F.C("#a9b4bf"), width=3); d.line((x0, y0 - 3, x1, y1 - 3), fill=F.C("#dfe6ee"))
cx = (WX0 + WX1) // 2
for by in BEAMS[:-1]:                                                            # las vigas en A de cada tramo
    top, foot = by + 9, by + BAY * A - 1
    strut(cx - 6, top + 2, WX0 + 22, foot); strut(cx + 6, top + 2, WX1 - 22, foot)
    R(cx - 16, top, cx + 16, top + 8, "#6a7480"); R(cx - 16, top, cx + 16, top + 2, "#a9b4bf"); R(cx - 16, top + 7, cx + 16, top + 8, "#3a424c")   # la cartela
for by in BEAMS: beam_h(by)
# las salidas de vapor: una boca de acero en el muro, con su rejilla
for vx, vy in VENTS:
    x, y = vx * A + 2, vy * A + 3
    R(x - 1, y - 1, x + 13, y + 10, "#3a424c"); R(x, y, x + 12, y + 9, "#59636e"); R(x, y, x + 12, y + 1, "#a9b4bf"); R(x + 2, y + 2, x + 10, y + 8, "#20262e")
    for yy in range(y + 3, y + 8, 2): R(x + 2, yy, x + 10, yy + 1, "#4a535f")
    R(x - 1, y + 10, x + 13, y + 13, (16, 20, 30, 80))
# las dos columnas de celosia, de arriba abajo
for pcx in (WX0 - 8, WX1 + 8):
    Yt, tp, _ = F.lattice_pillar(pcx, Y1 + 9 * A, w=26, h=Y1 + 9 * A - 1 * A, foot=("#5d6676", "#3a414d", "#46505c", "#76808e", "#2f3540"))
    R(pcx - 13, Yt, pcx + 13, tp, "#e3eaf3"); R(pcx - 13, Yt, pcx + 13, Yt + 1, "#f4f8fc"); R(pcx - 13, tp - 1, pcx + 13, tp, "#a9b5c4")
# arriba, el borde del tejado: su cara, con el canto nevado, y la barandilla
R(WX0, 2 * A + 2, WX1, Y0, "#4a535f"); R(WX0, 2 * A, WX1, 2 * A + 3, "#e9eff6"); R(WX0, Y0 - 3, WX1, Y0, "#2f3540")
barandilla.rail_h_px(R, WX0 + 1, WX1 - 1, 2 * A, False, False, shadow=False)
fade = np.array(F.obj)                                                           # (las columnas siguen bajando y se pierden en lo oscuro)
for k, yy in enumerate(range(Y1 + 6 * A, Y1 + 9 * A)):
    for pcx in (WX0 - 8, WX1 + 8): fade[yy, pcx - 14:pcx + 14, 3] = (fade[yy, pcx - 14:pcx + 14, 3] * (1 - k / (3 * A - 1))).astype(np.uint8)
F.obj.paste(Image.fromarray(fade))
# el balcon, con el suelo de rejilla; su cara de delante se pierde en lo oscuro
F.paint(BALCONY | BRIDGE | LANDING, GRATE)
F.G[(FOOT + 1) * A:(FOOT + 1) * A + 6, WX0:WX1] = (F.G[(FOOT + 1) * A:(FOOT + 1) * A + 6, WX0:WX1] * 0.62).astype(np.uint8)   # (el muro sombrea el suelo)
BY1 = (FOOT + 5) * A
BX0, BX1 = BRIDGE_X[0] * A, (BRIDGE_X[1] + 1) * A
for k, yy in enumerate(range(BY1, BY1 + A + 6)):
    c = lerp("#5d6676", "#0b0e14", min(1, k / (A + 4)))
    F.G[yy, WX0:BX0] = c; F.G[yy, BX1:WX1] = c
F.G[BY1:BY1 + 2, WX0:BX0] = hexc("#a9b4c3"); F.G[BY1:BY1 + 2, BX1:WX1] = hexc("#a9b4c3")
# la puerta helada en el pie del muro (el hueco, oscuro; su hoja es el evento)
gx, gy = DOOR
F.G[(gy - 1) * A:(gy + 1) * A, gx * A:(gx + 1) * A] = hexc("#1b2026")
F.door_gaps([DOOR])
# barandillas: las del balcon (con el hueco de la pasarela), las de la pasarela y las del descansillo
FR = lambda x0, y0, x1, y1, c: ImageDraw.Draw(F.front).rectangle((x0, y0, x1 - 1, y1 - 1), fill=F.C(c))
XL, XR = WX0, WX1 - 5
barandilla.rail_h_px(FR, XL + 1, BX0 + 3, BY1, False, False); barandilla.rail_h_px(FR, BX1 - 4, XR + 4, BY1, False, False)
for X, side in ((XL, "r"), (XR, "l")):
    barandilla.rail_v_px(R, X, Y1 - 13, BY1 - 11, BY1 - 5, False, False); barandilla.corner_fix(FR, X, BY1, "bot", side)
LY0, LY1 = (FOOT + 23) * A, (FOOT + 28) * A
LX0, LX1 = 2 * A, 11 * A
for X in (BX0 - 1, BX1 - 4):
    barandilla.rail_v_px(R, X, BY1 - 13, LY0, LY0, False, False)
barandilla.rail_h_px(R, LX0 + 1, BX0 + 3, LY0, False, False); barandilla.rail_h_px(R, BX1 - 4, LX1 - 1, LY0, False, False)
for X, side in ((LX0, "r"), (LX1 - 5, "l")):
    barandilla.rail_v_px(R, X, LY0, LY1 - 2, LY1 - 2, False, False); barandilla.corner_fix(R, X, LY0, "top", side)
# abajo, la Torre B: su muro, visto desde arriba, con la salida (dos casillas)
TB0 = (FOOT + 28) * A
R(1 * A, TB0, 12 * A, TB0 + 2, "#e9eff6"); R(1 * A, TB0 + 2, 12 * A, F.AH, "#6a7383")
for yy in range(TB0 + 6, F.AH, 6): R(1 * A, yy, 12 * A, yy + 1, "#59636e")
ex0, ex1 = EXIT[0] * A, (EXIT[1] + 1) * A
F.obj.paste((0, 0, 0, 0), (ex0, TB0, ex1, F.AH))
for k, yy in enumerate(range(TB0, F.AH)): F.G[yy, ex0:ex1] = lerp("#2a3236", "#0b0e12", min(1, k / (A - 1)))
WALK = ((BALCONY | BRIDGE | LANDING) - F.blocked) | {DOOR}                       # (la puerta: se pisa cuando la vuela el C4)
ground = np.zeros((F.AH, F.AW), bool)
for x, y in WALK: ground[y * A:(y + 1) * A, x * A:(x + 1) * A] = True
barandilla.cast(lambda: F.obj, ground)
n = F.save("fachada", "Shadow Moses Torre A Fachada", WALK)
json.dump({"foot": FOOT, "door": list(DOOR), "vents": VENTS, "items": ITEMS, "exit": [[x, EXIT_Y - 1] for x in EXIT], "start": [15, TOP + 1]}, open(OUT + "fachada_points.json", "w"))
print(f"fachada: {n} tiles, {len(WALK)} casillas transitables")
