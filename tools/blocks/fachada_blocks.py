#!/usr/bin/env python3
"""La fachada de la Torre A y la pasarela de abajo (MGS1, cap. 19), en un mapa, con la camara mirando al muro (MGS1: la cara interior de la
torre, la que da a la B), asi que todo va al reves que en el tejado y en los pisos: lo de su derecha, aqui a la izquierda. Arriba, el borde del
tejado con lo que dejaron los misiles: el puente roto (a la derecha), los munones del mastil de la antena y la columna partida (a la izquierda,
por donde empieza el rapel); el muro de hormigon con sus vigas en A, entre dos columnas de celosia, por el que se
baja haciendo rapel, con las salidas de vapor de la calefaccion; a su pie, el balcon que lo recorre entero, con la puerta helada (la del
piso 3) y la pasarela hacia la Torre B, que baja por la pantalla hasta su descansillo y su puerta.
Salida en work/blocks/fachada_*. Uso: python3 tools/blocks/fachada_blocks.py"""
import sys, json
sys.path.insert(0, "tools/blocks"); sys.path.insert(0, "tools")
import numpy as np
from PIL import Image, ImageDraw
from sotano import Floor, OUT, A, hexc, cells, lerp, ramp
from hangar_rooms import GRATE, Room
from nieve import VOID, periodic
from paintlib import dither_levels
import barandilla

WALL_X0, WALL_X1 = 2, 19                                                         # el muro (columnas)
TOP, BAY = 3, 8                                                                  # donde empieza y cada cuantas filas va una viga
BAYS = 8                                                                         # (MGS1: unas 70 filas de muro)
FOOT = TOP + BAY * BAYS + 3                                                      # la ultima fila del muro (bajo la ultima viga, la puerta con su dintel)
H = FOOT + 46                                                                    # (debajo de la pasarela, el vacio por el que vuela el Hind)
BALCONY = cells(WALL_X0, FOOT + 1, WALL_X1, FOOT + 4)                            # el balcon, a todo lo ancho
DOOR = (5, FOOT)                                                                 # la puerta helada (x, pie)
BRIDGE_X = (5, 7)
TB_X0 = BRIDGE_X[1] + 4                                                         # la Torre B: como la A, del mismo ancho (columnas de su fachada), a la
TB_X1 = TB_X0 + (WALL_X1 - WALL_X0)                                              #   derecha de la pasarela, con aire entre las dos (su columna de celosia, en medio)
TB_TOP = FOOT + 11                                                               # donde se pierde en lo oscuro (la torre sigue subiendo)
TB_BEAMS = (TB_TOP + 3, TB_TOP + 3 + BAY)                                        # sus vigas (un tramo con vigas en A)
TB_FOOT = TB_BEAMS[-1] + 3                                                       # su pie (la fila de la puerta, bajo la ultima viga, como en la A)
LEG_Y = TB_FOOT + 3                                                              # el tramo de abajo (sus tres filas; entre el y la torre, dos de aire)
B_DOOR = (TB_X1 - 3, TB_FOOT)                                                    # la puerta (en la esquina de abajo a la derecha: en MGS1, arriba a la izquierda,
#                                                                                  pero aqui la vemos desde detras); se sube a ella por un descansillo
BRIDGE = cells(BRIDGE_X[0], FOOT + 5, BRIDGE_X[1], LEG_Y + 2)                    # la pasarela (MGS1): baja hasta pasar la Torre B, la rodea por debajo
LEG = cells(BRIDGE_X[1] + 1, LEG_Y, B_DOOR[0] + 1, LEG_Y + 2)                    #   y al final sube recto a la puerta, por el descansillo
STEP = cells(B_DOOR[0] - 1, TB_FOOT + 1, B_DOOR[0] + 1, LEG_Y - 1)
W = TB_X1 + 3                                                                    # (el mapa, hasta la columna de la derecha de la Torre B)
VENTS = [(y, 1 if k % 2 == 0 else -1) for k, y in enumerate((8, 13, 17, 22, 25, 30, 33, 38, 41, 46, 49, 54, 57, 62, 65))]   # las salidas de vapor (fila y hacia donde sale:
#                                                                                  las de la izquierda, a la derecha)
RATIONS = [[6, 11], [14, 27], [4, 43], [11, 59]]                                 # las raciones del muro, sobre las vigas (rapel.rb)
STUB_X = (13, 15)                                                                # lo que queda del puente del tejado (por fuera, a la derecha)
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
def beam_h(y, x0=WX0, x1=WX1):                                                   # viga de acero: la cara de arriba con luz y nieve, el frente en sombra
    R(x0, y, x1, y + 2, "#e9eff6"); R(x0, y + 2, x1, y + 3, "#c4cdd6"); R(x0, y + 3, x1, y + 6, "#98a3ae"); R(x0, y + 6, x1, y + 8, "#5d6772"); R(x0, y + 8, x1, y + 9, "#3a424c")
    for xx in range(x0 + 24, x1, 48): R(xx, y + 3, xx + 2, y + 5, "#6a7480")
def strut(x0, y0, x1, y1):                                                       # viga en diagonal: un perfil de acero, con su canto de luz
    d.line((x0 + 2, y0 + 3, x1 + 2, y1 + 3), fill=F.C((16, 20, 30, 90)), width=9)  # (su sombra en el muro)
    d.line((x0, y0, x1, y1), fill=F.C("#59636e"), width=8); d.line((x0, y0 - 2, x1, y1 - 2), fill=F.C("#a9b4bf"), width=3); d.line((x0, y0 - 3, x1, y1 - 3), fill=F.C("#dfe6ee"))
cx = (WX0 + WX1) // 2
def frame_a(by, x0=WX0, x1=WX1):                                                 # un tramo con vigas en A
    top, foot = by + 9, by + BAY * A - 1; cx = (x0 + x1) // 2
    strut(cx - 6, top + 2, x0 + 22, foot); strut(cx + 6, top + 2, x1 - 22, foot)
    R(cx - 16, top, cx + 16, top + 8, "#6a7480"); R(cx - 16, top, cx + 16, top + 2, "#a9b4bf"); R(cx - 16, top + 7, cx + 16, top + 8, "#3a424c")   # la cartela
def shaft(by):                                                                   # (MGS1) un tramo con el hueco central y sus travesanos, una bajante y dos compuertas
    top, foot = by + 9, by + BAY * A; x0, x1 = cx - 44, cx + 44
    R(x0, top, x1, foot, "#39414c"); R(x0, top, x1, top + 10, (16, 20, 30, 90))
    for yy in range(top + 12, foot - 4, 16): R(x0, yy, x1, yy + 3, "#6a7480"); R(x0, yy, x1, yy + 1, "#a9b4bf"); R(x0, yy + 3, x1, yy + 5, (16, 20, 30, 110))
    R(x0 - 3, top, x0, foot, "#98a3ae"); R(x0 - 3, top, x0 - 2, foot, "#c4cdd6"); R(x1, top, x1 + 3, foot, "#59636e"); R(x1 + 3, top, x1 + 5, foot, (16, 20, 30, 90))
    R(cx - 3, top, cx + 3, foot, "#59636e"); R(cx - 3, top, cx - 1, foot, "#a9b4bf"); R(cx + 2, top, cx + 3, foot, "#2c323c")   # la bajante
    for gx in (WX0 + 26, x1 + 26):                                               # las compuertas
        R(gx - 2, top + 28, gx + 40, top + 94, "#3a424c"); R(gx, top + 30, gx + 38, top + 92, "#4a535f"); R(gx, top + 30, gx + 38, top + 32, (16, 20, 30, 110))
        for yy in range(top + 40, top + 90, 12): R(gx + 3, yy, gx + 35, yy + 1, "#6a7480"); R(gx + 3, yy + 1, gx + 35, yy + 2, "#2c323c")
for k, by in enumerate(BEAMS[:-1]): (shaft if k % 2 else frame_a)(by)
for by in BEAMS: beam_h(by)
# las salidas de vapor: en cada lado del muro, una tuberia con su placa y su boca, que echa el vapor en horizontal a lo largo del muro (MGS1)
VENT_LEN = 17                                                                    # (de la placa a la boca)
def vent(vy, sign):
    y = vy * A + 8; x0 = WX0 + 1 if sign > 0 else WX1 - 2                        # (x0: el borde de la placa contra el lateral)
    H = lambda a, b, y0, y1, c: R(min(x0 + sign * a, x0 + sign * b), y0, max(x0 + sign * a, x0 + sign * b) + 1, y1, c)   # (a y b, medidos desde el lateral)
    H(0, 5, y - 7, y + 7, "#3a424c"); H(1, 4, y - 6, y + 6, "#59636e"); H(1, 4, y - 6, y - 5, "#a9b4bf")   # la placa
    H(5, 14, y + 4, y + 6, (16, 20, 30, 80))                                     # (su sombra en el muro)
    for k, c in enumerate(("#c4cdd6", "#98a3ae", "#76808e", "#59636e", "#3f4752", "#2c323c")): H(5, 14, y - 3 + k, y - 2 + k, c)   # el tubo
    H(14, 16, y - 5, y + 5, "#59636e"); H(14, 16, y - 5, y - 4, "#a9b4bf"); H(14, 16, y + 4, y + 5, "#2c323c"); H(VENT_LEN - 1, VENT_LEN - 1, y - 3, y + 3, "#14181e")   # la boca
    return (x0 + sign * VENT_LEN) * 2, y * 2 - 1                                 # (la boca, en px del mapa)
VENT_PTS = [[*vent(vy, sign), sign] for vy, sign in VENTS]
# las dos columnas de celosia, de arriba abajo
def columns(x0, x1, top, foot):                                                  # (las de una torre: a los lados de su fachada, de top a foot, px)
    for pcx in (x0 - 8, x1 + 8):
        Yt, tp, _ = F.lattice_pillar(pcx, foot, w=26, h=foot - top, foot=("#5d6676", "#3a414d", "#46505c", "#76808e", "#2f3540"))
        R(pcx - 13, Yt, pcx + 13, tp, "#e3eaf3"); R(pcx - 13, Yt, pcx + 13, Yt + 1, "#f4f8fc"); R(pcx - 13, tp - 1, pcx + 13, tp, "#a9b5c4")
columns(WX0, WX1, 1 * A, Y1 + 9 * A)
# arriba, el borde del tejado: su cara, con el canto nevado, y la barandilla, cortada donde estaba el puente
SX0, SX1 = STUB_X[0] * A, (STUB_X[1] + 1) * A
R(WX0, 2 * A + 2, WX1, Y0, "#4a535f"); R(WX0, 2 * A, WX1, 2 * A + 3, "#e9eff6"); R(WX0, Y0 - 3, WX1, Y0, "#2f3540")
barandilla.rail_h_px(R, WX0 + 1, SX0 + 3, 2 * A, False, False, shadow=False); barandilla.rail_h_px(R, SX1 - 4, WX1 - 1, 2 * A, False, False, shadow=False)
r = np.random.default_rng(31)
soot = lambda cx, cy, rx, ry, cut: [F.G.__setitem__(m, (F.G[m] * f).astype(np.uint8)) for f, m in ((f, (((XX - cx) / rx) ** 2 + ((YY - cy) / ry) ** 2 + (NOISE - 0.5) * 0.8 < lim) & (YY >= Y0)) for lim, f in ((1.0, 0.88), (0.62, 0.78), (0.3, 0.66)))]
YY, XX = np.mgrid[0:F.AH, 0:F.AW]
NOISE = np.tile(periodic(128, 92, ((6, 1.0), (2, 0.3))), (F.AH // 128 + 1, F.AW // 128 + 1))[:F.AH, :F.AW]
soot((SX0 + SX1) // 2, 5 * A, 34, 30, 0); soot(4 * A + 8, 4 * A + 6, 36, 26, 0)  # (el hollin de las explosiones en el muro)
beam_h(Y0)                                                                       # (la primera viga, encima del hollin)
# el puente roto: la rejilla que queda, saliendo hacia la camara, con el borde arrancado y quemado; debajo, su sombra en el muro
jag = np.round((__import__("scipy.ndimage").ndimage.gaussian_filter1d(r.random(SX1 - SX0), 2.0, mode="wrap") - 0.5) * 34).astype(int)
END = 4 * A + 2
ob = np.array(F.obj); GT = F.tiled(GRATE)
for i, xx in enumerate(range(SX0, SX1)):
    ye = END + jag[i]
    ob[ye + 3:ye + 14, xx] = (10, 14, 24, 80); ob[ye + 14:ye + 18, xx] = (10, 14, 24, 36)
    for y in range(2 * A, ye):
        f = min(1.0, 0.42 + (0.58 * (ye - y) / 9)); ob[y, xx] = tuple(int(c * f) for c in GT[y, xx]) + (255,)
    ob[ye, xx] = hexc("#7c8892") + (255,); ob[ye + 1:ye + 3, xx] = hexc("#2c323c") + (255,)
F.obj.paste(Image.fromarray(ob))
def bent(pts, lite="#a9b4c3", dark="#3a414d"):
    d.line(pts, fill=F.C(dark), width=3); d.line(pts, fill=F.C(lite))
for X, top, tip in ((SX0 - 1, END - 2, -7), (SX1 - 3, END - 8, 6)):              # sus barandillas, cortadas y dobladas
    barandilla.rail_v_px(R, X, 2 * A - 13, top - 13, top, False, False)
    bent([(X + 2, top - 13), (X + 3, top - 4), (X + tip, top + 2)])
for x_, L in ((SX0 + 9, 8), (SX0 + 31, 6)):                                      # los perfiles asomando y un cable colgando
    bent([(x_, END), (x_ + 1, END + L)], "#5c6470", "#2c323c")
for k, (xa, ya) in enumerate(((SX0 + 20, END), (SX0 + 21, END + 8), (SX0 + 18, END + 16), (SX0 + 20, END + 24))):
    if k: d.line((px_, py_, xa, ya), fill=F.C("#2c323c"))
    px_, py_ = xa, ya
# los munones del mastil de la antena, en el muro, retorcidos, con su placa (por en medio pasa la cuerda)
for bx, top in ((3 * A - 2, 2 * A - 9), (5 * A + 8, 2 * A - 2)):
    R(bx, top, bx + 5, 6 * A, "#4a535f"); R(bx, top, bx + 1, 6 * A, "#76808e"); R(bx + 4, top, bx + 5, 6 * A, "#262c34")
    bent([(bx + 2, top + 1), (bx - 2, top - 6)], "#76808e", "#3a414d")
    R(bx - 3, 6 * A, bx + 8, 6 * A + 5, "#3a424c"); R(bx - 3, 6 * A, bx + 8, 6 * A + 1, "#76808e"); R(bx - 3, 6 * A + 5, bx + 8, 6 * A + 8, (10, 14, 24, 80))
# carambanos bajo las vigas
def icicles(by, x0=WX0, x1=WX1):
    q = np.random.default_rng(32)
    for xx in range(x0 + 6, x1 - 4, 11):
        L = int(q.integers(2, 7))
        if q.random() < 0.6: R(xx, by + 9, xx + 1, by + 9 + L, "#c4dcec"); R(xx, by + 9 + L, xx + 1, by + 10 + L, "#9ec3dc")
for by in BEAMS: icicles(by)
fade = np.array(F.obj)                                                           # (las columnas siguen bajando y se pierden en lo oscuro)
for k, yy in enumerate(range(Y1 + 6 * A, Y1 + 9 * A)):
    for pcx in (WX0 - 8, WX1 + 8): fade[yy, pcx - 14:pcx + 14, 3] = (fade[yy, pcx - 14:pcx + 14, 3] * (1 - k / (3 * A - 1))).astype(np.uint8)
PX, PCUT = WX0 - 8, 3 * A + 4                                                    # la columna de la izquierda (la partida del tejado): sin su parte de arriba
fade[:PCUT, PX - 14:PX + 14] = 0
F.obj.paste(Image.fromarray(fade))
for x_, h_ in ((PX - 10, 10), (PX + 9, 6)):                                      # (los montantes, retorcidos)
    s_ = -3 if x_ < PX else 3; d.line((x_, PCUT + 2, x_ + s_, PCUT - h_), fill=F.C("#3a414d"), width=4); d.line((x_, PCUT + 2, x_ + s_, PCUT - h_), fill=F.C("#99a5ab"))
# el balcon, con el suelo de rejilla; su cara de delante se pierde en lo oscuro
F.paint(BALCONY | BRIDGE | LEG, GRATE)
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
Room.plaque(F, gx * A + 4, (gy - 2) * A + 2, 6); F.reader((gx + 1) * A + 2, (gy + 1) * A - 27)   # (de nivel 6: su placa y su lector)
# barandillas: las del balcon (con el hueco de la pasarela), las de la pasarela y las del descansillo
FR = lambda x0, y0, x1, y1, c: ImageDraw.Draw(F.front).rectangle((x0, y0, x1 - 1, y1 - 1), fill=F.C(c))
XL, XR = WX0, WX1 - 5
barandilla.rail_h_px(FR, XL + 1, BX0 + 3, BY1, False, False); barandilla.rail_h_px(FR, BX1 - 4, XR + 4, BY1, False, False)
for X, side in ((XL, "r"), (XR, "l")):
    barandilla.rail_v_px(R, X, Y1 - 13, BY1 - 11, BY1 - 5, False, False); barandilla.corner_fix(FR, X, BY1, "bot", side)
# la Torre B (MGS1): su fachada, la que da a la pasarela de abajo, como la de la A (losas de hormigon, vigas con carambanos, un tramo con vigas en A
# y sus dos columnas de celosia a los lados), que arriba se pierde en lo oscuro y abajo sigue bajando, en sombra; al pie, la puerta (la hoja es el
# evento; de nivel 6, con su placa y su lector). La pasarela la rodea separada de ella (aire entre las dos) y sube a la puerta por un descansillo
TX0, TX1, TY0, TY1 = TB_X0 * A, (TB_X1 + 1) * A, TB_TOP * A, (TB_FOOT + 1) * A
VOIDS = F.tiled(VOID)
F.G[TY0:TY1, TX0:TX1] = PAN[TY0:TY1, TX0:TX1]
for k, yy in enumerate(range(TY1, LEG_Y * A)):                                   # (debajo del pie sigue la torre, en sombra, hasta perderse tras la pasarela)
    F.G[yy, TX0:TX1] = (PAN[yy, TX0:TX1] * (0.42 - 0.3 * k / (LEG_Y * A - TY1))).astype(np.uint8)
TBY = [b * A for b in TB_BEAMS]
for by in TBY:
    for k in range(40): F.G[by + 8 + k, TX0:TX1] = (F.G[by + 8 + k, TX0:TX1] * (0.62 + 0.38 * min(1, k / 39))).astype(np.uint8)
frame_a(TBY[0], TX0, TX1)
for by in TBY: beam_h(by, TX0, TX1); icicles(by, TX0, TX1)
gx, gy = B_DOOR
F.G[(gy - 1) * A:(gy + 1) * A, gx * A:(gx + 1) * A] = hexc("#1b2026")
F.door_gaps([B_DOOR])
Room.plaque(F, gx * A + 4, (gy - 2) * A + 2, 6); F.reader((gx + 1) * A + 2, (gy + 1) * A - 27)   # (de nivel 6: su placa y su lector)
columns(TX0, TX1, TY0, LEG_Y * A)
ob = np.array(F.obj); g = F.G.astype(float)
for k, yy in enumerate(range(TY0, TY0 + 3 * A)):                                 # arriba, se pierde en lo oscuro (la torre sigue subiendo)
    f = (1 - k / (3 * A - 1)) ** 1.4
    F.G[yy, TX0 - 24:TX1 + 24] = (g[yy, TX0 - 24:TX1 + 24] * (1 - f) + VOIDS[yy, TX0 - 24:TX1 + 24] * f).astype(np.uint8)
    ob[yy, TX0 - 24:TX1 + 24, 3] = (ob[yy, TX0 - 24:TX1 + 24, 3] * (1 - f)).astype(np.uint8)
for k, yy in enumerate(range(TY1, LEG_Y * A)):                                   # (y sus columnas, abajo, tambien: tras la pasarela ya no se ven)
    for pcx in (TX0 - 8, TX1 + 8): ob[yy, pcx - 14:pcx + 14, 3] = (ob[yy, pcx - 14:pcx + 14, 3] * (1 - k / (LEG_Y * A - TY1))).astype(np.uint8)
F.obj.paste(Image.fromarray(ob))
F.paint(STEP, GRATE)
LY, LT = (LEG_Y + 3) * A, LEG_Y * A                                              # (el borde de abajo y el de arriba del tramo de abajo)
SX0, SX1 = (B_DOOR[0] - 1) * A, (B_DOOR[0] + 2) * A                              # (el descansillo)
F.G[TY1:TY1 + 6, SX0:SX1] = (F.G[TY1:TY1 + 6, SX0:SX1] * 0.62).astype(np.uint8)   # (la torre sombrea el descansillo)
LX1 = (B_DOOR[0] + 2) * A                                                        # (el final del tramo de abajo: el lado derecho del descansillo)
for k, yy in enumerate(range(LY, LY + A + 6)):                                   # la cara de la pasarela se pierde en lo oscuro
    F.G[yy, BX0:LX1] = lerp("#5d6676", "#0b0e14", min(1, k / (A + 4)))
F.G[LY:LY + 2, BX0:LX1] = hexc("#a9b4c3")                                       # (su canto, con luz)
for k, yy in enumerate(range(TY1, TY1 + 4)): F.G[yy, SX0:SX1] = (F.G[yy, SX0:SX1] * (0.85 + 0.05 * k)).astype(np.uint8)
# las barandillas de la pasarela, por todo el borde: la de fuera baja hasta la esquina, dobla por delante del tramo de abajo y sube por la derecha del
# descansillo hasta la torre; la de dentro baja hasta el tramo de abajo y sigue por su lado de la torre hasta el descansillo, y sube por su izquierda
barandilla.rail_v_px(R, BX0 - 1, BY1 - 13, LY - 11, LY - 5, False, False); barandilla.corner_fix(FR, BX0 - 1, LY, "bot", "r")
barandilla.rail_h_px(FR, BX0, LX1 - 1, LY, False, False)
barandilla.rail_v_px(R, BX1 - 4, BY1 - 13, LT - 11, LT - 5, False, False); barandilla.corner_fix(R, BX1 - 4, LT, "bot", "r")
barandilla.rail_h_px(R, BX1 - 4, SX0 + 3, LT, False, False)
barandilla.rail_v_px(R, SX0 - 1, TY1 - 13, LT - 11, LT - 5, False, False); barandilla.corner_fix(R, SX0 - 1, LT, "bot", "l")
barandilla.rail_v_px(R, LX1 - 5, TY1 - 13, LY - 11, LY - 5, False, False); barandilla.corner_fix(FR, LX1 - 5, LY, "bot", "l")
WALK = ((BALCONY | BRIDGE | LEG | STEP) - F.blocked) | {DOOR, B_DOOR}                       # (la puerta: se pisa al abrirla)
ground = np.zeros((F.AH, F.AW), bool)
for x, y in WALK: ground[y * A:(y + 1) * A, x * A:(x + 1) * A] = True
barandilla.cast(lambda: F.obj, ground)
n = F.save("fachada", "Shadow Moses Torre A Fachada", WALK)
json.dump({"foot": FOOT, "door": list(DOOR), "vents": VENT_PTS, "rations": RATIONS, "door_b": list(B_DOOR), "leg": LEG_Y}, open(OUT + "fachada_points.json", "w"))
print(f"fachada: {n} tiles, {len(WALK)} casillas transitables")
