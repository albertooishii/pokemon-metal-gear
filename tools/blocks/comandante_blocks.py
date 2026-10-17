#!/usr/bin/env python3
"""Sala del Comandante (MGS1, cap. 12: Psycho Mantis), tras la puerta de nivel 5 del almacen B1; plano aprobado work/capturas/mantis_plano.png
(work/planos/mantis_plano.py), del original de VGCartography (Commander's Room). Un solo mapa con sus tres partes, como en MGS1, con los
bloques de los sotanos (sotano.Floor), el suelo pulido del pasillo elegante del B1 (sotano.polished_tile) y piezas de Blanco/Negro:
  - Abajo, el pasillo corto que sale de la puerta 5 del B1 (se entra por el felpudo; aqui le duele la cabeza a Meryl), con la segunda
    puerta de nivel 5 al fondo, la de madera de la sala.
  - La sala: despacho cuadrado con la pared del fondo de madera rojiza en paneles, los retratos de los comandantes y diplomas; arriba a
    la izquierda, las librerias; el escritorio sobre la alfombra, con su silla detras; a la izquierda, la maqueta de Shadow Moses (las
    dos torres); a la derecha, los dos sofas con la mesita y la lampara; estatuas vendadas en las cuatro esquinas.
  - Arriba a la derecha, el hueco del pasillo oculto, tapado por la libreria que se aparta (un evento: su charset sale de aqui,
    libreria_mantis), y el pasillo con la municion y la racion hasta la entrada de la Cueva.
Salida en work/blocks/comandante_*. Uso: python3 tools/blocks/comandante_blocks.py"""
import sys, json
sys.path.insert(0, "tools/blocks"); sys.path.insert(0, "tools")
import numpy as np
from PIL import Image
from sotano import Floor, OUT, A, hexc, lerp, ramp, periodic, cells, polished_tile
from hangar_rooms import Room
from paintlib import dither_levels
from fr_muebles import bw_counter, bw_paper, office_chair

W, H = 18, 32
F = Floor(W, H); R = F.R
OY = 7                                                                          # (la sala empieza en la fila 7: encima, el pasillo de la Cueva)
ROOM = cells(1, OY + 3, 16, OY + 15)                                            # suelo de la sala (filas 10-22)
PASS = (12, 13)                                                                 # el pasillo oculto, tras la libreria de la derecha
PASSAGE = cells(12, 3, 13, 6)                                                   # (hasta la Cueva)
CORR = cells(7, 26, 10, 30)                                                     # el pasillo corto de abajo (desde la puerta 5 del B1)
MAT = (8, 9)                                                                    # su salida (felpudo), en la ultima fila
DOOR5 = (8, 25, 5)                                                              # la puerta de madera de la sala (x, pie, nivel): dos hojas
_TS = Image.open("referencias/bw_tilesets/gen5_RriSFxo.png").convert("RGBA")
def bw(x0, y0, x1, y1):                                                         # pieza de la hoja de interiores de B/N, a px de arte
    c = _TS.crop((x0, y0, x1, y1)); return c.resize((c.width // 2, c.height // 2), Image.NEAREST)
def box3q(*a): return Room.box3q(F, *a)                                         # (mueble en 3/4 de los interiores)

# =============================== SUELOS ===============================
TILE = polished_tile()
F.paint(ROOM | PASSAGE | CORR | cells(12, OY, 13, OY + 2) | cells(8, 23, 9, 25), TILE)
for k, y in enumerate(range(0, 3 * A)):                                         # la Cueva: oscuridad por el hueco del fondo del pasillo
    F.G[y, 12 * A:14 * A] = lerp("#05070a", "#141a1e", k / (3 * A - 1))
# la alfombra bajo el escritorio (MGS1: oscura, con dibujo y cenefa): campo pardo con rombos, una banda verde oliva y el borde crema
RX0, RY0, RX1, RY1 = 4 * A + 4, (OY + 3) * A + 6, 13 * A - 4, (OY + 8) * A - 2
yy, xx = np.mgrid[RY0:RY1, RX0:RX1]
field = ramp("#3f2c22", "#432f24", "#473326")[dither_levels(0.3 + periodic(64, 801, ((6, 1.0), (2, 0.4)))[yy % 64, xx % 64] * 0.4, 3, 0.3)]
d1 = ((xx - RX0) + (yy - RY0)) % 16; d2 = ((xx - RX0) - (yy - RY0)) % 16
field[(d1 == 0) | (d2 == 0)] = hexc("#5a4430")                                  # rombos
field[((d1 == 8) & (d2 == 8))] = hexc("#7a6040")
bx = np.minimum.reduce([xx - RX0, RX1 - 1 - xx, yy - RY0, RY1 - 1 - yy])
field[(bx >= 3) & (bx < 7)] = hexc("#3c4634"); field[bx == 5] = hexc("#4c5840")  # banda verde oliva con su filete
field[bx < 3] = hexc("#8a7a56"); field[bx == 0] = hexc("#5e5038"); field[(bx == 1)] = hexc("#a08e64")
F.G[RY0:RY1, RX0:RX1] = field

# =============================== MUROS ===============================
# la pared del fondo de la sala, la de abajo (con la puerta 5, vista desde el pasillo corto) y el fondo del pasillo de la Cueva; los muros de
# los lados, vistos desde arriba. Detras de la pared de abajo (su tapa y sus filas de arriba) se pasa desde la sala, tapado por ella
FACES = [(1, 16, OY + 2, "wood", False), (1, 16, 25, "wood", True), (12, 13, 2, "stone", False)]
BEHIND = cells(1, 23, 16, 24) - cells(8, 23, 9, 24)
F.walls(FACES, BEHIND)
GAPS = F.door_gaps([(PASS[0], OY + 2), (PASS[1], OY + 2), (DOOR5[0], 25), (DOOR5[0] + 1, 25), (12, 2), (13, 2)])
for gx, gy in ((PASS[0], OY + 2), (DOOR5[0], 25), (12, 2)):                     # huecos de dos de ancho: un solo marco (sin el poste del medio)
    F.obj.paste((0, 0, 0, 0), ((gx + 1) * A - 3, (gy - 1) * A + 2, (gx + 1) * A + 1, (gy + 1) * A - 2))
F.caps([(0, 0, OY, 25), (17, 17, OY, 25), (11, 11, 0, OY - 1), (14, 14, 0, OY - 1), (6, 6, 26, 31), (11, 11, 26, 31)])
for a_, b_ in ((7 * A, MAT[0] * A), ((MAT[1] + 1) * A, 11 * A)):                 # el muro fino de abajo del pasillo corto; la salida, en medio
    R(a_, 31 * A, b_, 31 * A + 8, "#4c2c1f"); R(a_, 31 * A, b_, 31 * A + 2, "#865640"); R(a_, 31 * A + 7, b_, 31 * A + 8, "#2e1a12")
MX0, MY0, MX1, MY1 = MAT[0] * A + 1, 30 * A + 8, (MAT[1] + 1) * A - 1, 31 * A + 8   # felpudo: mitad dentro, mitad en el hueco
R(MX0, MY0, MX1, MY1, "#7d8483"); R(MX0 + 2, MY0 + 2, MX1 - 2, MY1 - 2, "#959c9a")
for y in range(MY0 + 4, MY1 - 3, 3): R(MX0 + 3, y, MX1 - 3, y + 1, "#838a88")
R(MX0, MY1 - 2, MX1, MY1, "#5b615f")
F.blocked |= cells(7, 31, 10, 31)

# las paredes de madera rojiza (la del fondo de la sala y la de la puerta 5): paneles de 2 casillas (marco con luz arriba y a la izquierda),
# moldura arriba y zocalo oscuro; despues, los huecos de las puertas, por los que se ve el suelo de detras
def wood_wall(x0, x1, yb, top=False):
    X0, X1, WY = x0 * A, (x1 + 1) * A, (yb - 2) * A + (5 if top else 0); WH = (yb + 1) * A - WY
    for k, y in enumerate(range(WY, WY + WH)): R(X0, y, X1, y + 1, lerp("#6e4330", "#4c2c1f", k / (WH - 1)))
    for px in range(X0, X1, 2 * A):
        R(px, WY + 5, px + 1, WY + WH - 5, "#3a2117")                            # junta entre paneles
        for (a, b) in ((8, WH // 2 - 2), (WH // 2 + 1, WH - 8)):                 # dos plafones por panel
            R(px + 4, WY + a, px + 2 * A - 3, WY + b, "#5c3526"); R(px + 4, WY + a, px + 2 * A - 3, WY + a + 1, "#3e2318"); R(px + 4, WY + a, px + 5, WY + b, "#3e2318")
            R(px + 4, WY + b - 1, px + 2 * A - 3, WY + b, "#865640"); R(px + 2 * A - 4, WY + a, px + 2 * A - 3, WY + b, "#865640")
    R(X0, WY, X1, WY + 3, "#9a6a4c"); R(X0, WY + 3, X1, WY + 5, "#5a3424")      # moldura de arriba
    R(X0, WY + WH - 5, X1, WY + WH - 2, "#3a2218"); R(X0, WY + WH - 5, X1, WY + WH - 4, "#6a4430")   # zocalo
def hole(x, yb, frame="#3a2117", lite="#865640"):                               # hueco de dos de ancho (x, pie): el suelo de detras y el marco de madera
    X0, X1, Y0 = x * A, (x + 2) * A, (yb - 1) * A + 2
    F.obj.paste((0, 0, 0, 0), (X0, Y0, X1, (yb + 1) * A))
    R(X0 - 3, Y0 - 4, X0, (yb + 1) * A, frame); R(X1, Y0 - 4, X1 + 3, (yb + 1) * A, frame); R(X0 - 3, Y0 - 4, X1 + 3, Y0, lite)
    R(X0, Y0, X1, Y0 + 3, (8, 12, 22, 110))                                     # sombra del dintel en el hueco
WY = OY * A
wood_wall(1, 16, OY + 2); wood_wall(1, 16, 25, True)
hole(PASS[0], OY + 2); hole(DOOR5[0], 25, "#6a5030", "#b8955a")
# los retratos de los comandantes (MGS1: tres cuadros grandes en medio) y dos diplomas: marco dorado apagado, fondo oscuro, la cara
# palida y el traje oscuro, con su sombra en la pared
def portrait(X, Y, k):
    w, h = 18, 22
    R(X - 1, Y - 1, X + w + 1, Y + h + 1, "#4a3a22"); R(X, Y, X + w, Y + h, "#8a7446"); R(X, Y, X + w, Y + 1, "#b09a64")
    R(X + 2, Y + 2, X + w - 2, Y + h - 2, ("#2e3a34", "#3a2e2a", "#2c3038")[k])
    cx = X + w // 2; hy = Y + 5 + (k % 2)
    R(cx - 3, hy, cx + 3, hy + 7, ("#c9b8a0", "#d0bea4", "#bfae96")[k]); R(cx - 2, hy - 1, cx + 2, hy, "#c9b8a0" if k != 1 else "#6a5a4a")   # cara (el del medio, con pelo)
    R(cx - 2, hy + 3, cx - 1, hy + 4, "#3a3028"); R(cx + 1, hy + 3, cx + 2, hy + 4, "#3a3028")                                            # ojos
    R(cx - 6, hy + 8, cx + 6, Y + h - 2, "#20242a"); R(cx - 1, hy + 8, cx + 1, hy + 12, "#d8d4c8")                                         # traje y camisa
    R(X - 1, Y + h + 1, X + w + 1, Y + h + 3, (12, 6, 4, 90))
for k, X in enumerate((7 * A + 6, 9 * A - 1, 10 * A + 8)): portrait(X, WY + 6, k)
for X, Y in ((14 * A + 3, WY + 10), (15 * A + 3, WY + 20)):                     # diplomas
    R(X - 1, Y - 1, X + 11, Y + 9, "#4a3a22"); R(X, Y, X + 10, Y + 8, "#ddd6c2"); R(X + 2, Y + 2, X + 8, Y + 3, "#8a8070"); R(X + 3, Y + 5, X + 7, Y + 6, "#a03a30")
    R(X - 1, Y + 9, X + 11, Y + 11, (12, 6, 4, 90))
# la puerta 5 de la sala, vista desde el pasillo corto (marco de madera clara: MGS1, puerta doble dorada): la placa del nivel y el lector;
# a los lados, los apliques del pasillo elegante del B1 con su luz azulada
DX0, DX1 = DOOR5[0] * A, (DOOR5[0] + 2) * A
Room.plaque(F, DX0 + A - 4, (DOOR5[1] - 2) * A + 3, DOOR5[2]); F.reader(DX1 + 2, (DOOR5[1] + 1) * A - 27)
for cx in (7 * A + 6, 11 * A - 6):
    X, Y = cx - 4, 23 * A + 10
    R(X - 4, Y - 6, X + 12, Y + 14, (150, 210, 220, 40)); R(X - 2, Y - 3, X + 10, Y + 10, (150, 210, 220, 50))
    R(X, Y, X + 8, Y + 8, "#cfeef0"); R(X, Y, X + 8, Y + 1, "#f2fbfb"); R(X, Y + 7, X + 8, Y + 8, "#7fb3b8"); R(X + 2, Y + 8, X + 6, Y + 10, "#4a3628")

# =============================== MUEBLES ===============================
# librerias contra la pared (en la primera fila de la sala, hasta arriba): la de madera oscura de la hoja de B/N (y 19566, tres baldas de
# libros azules), con la balda de arriba y la del medio cambiadas por libros verdes y rojos de la biblioteca de la misma hoja; la de 2 de
# ancho, sin su columna del medio (los lomos siguen igual)
_BK = bw(0, 19566, 96, 19700)                                                   # 48x67: el mueble con sus patas y su sombra en el suelo
_SH = [bw(104, 19532, 184, 19552), bw(104, 19628, 184, 19648)]                    # (lomos verdes y rojos, 40x10)
def bookcase_img(w, k=0):
    b = _BK.copy()
    for n, y in enumerate((15, 31)): b.paste(_SH[(n + k) % 2], (4, y))           # (las baldas de arriba y del medio; la de abajo, azul)
    if w == 2: c = Image.new("RGBA", (32, b.height)); c.paste(b.crop((0, 0, 16, b.height)), (0, 0)); c.paste(b.crop((32, 0, 48, b.height)), (16, 0)); b = c
    return b
def bookcase(x, w, k=0):
    img = bookcase_img(w, k); F.obj.alpha_composite(img, (x * A, (OY + 4) * A + 1 - img.height)); F.block(x, OY + 3, w, 1)   # (las patas, en su pie)
bookcase(2, 3); bookcase(5, 2, 1)
# la libreria que se aparta (evento "Libreria"): la misma, en su charset de 3 casillas de ancho (la libreria a la derecha: el evento esta en
# la casilla de su izquierda, PASS[0], y el sprite se centra en ella); con su sombra (el mueble queda 1 px mas alto: no se nota)
_lib = bookcase_img(2, 1); FH = _lib.height
_f = Image.new("RGBA", (3 * A, FH)); _f.alpha_composite(_lib, (A, 0))
sheet = Image.new("RGBA", (4 * 3 * A, 4 * FH), (0, 0, 0, 0))
for i in range(16): sheet.alpha_composite(_f, ((i % 4) * 3 * A, (i // 4) * FH))
sheet.resize((sheet.width * 2, sheet.height * 2), Image.NEAREST).save(OUT + "libreria_mantis.png")

# el escritorio del Comandante (caoba, mostrador de B/N), dos de fondo, sobre la alfombra; encima, la pantalla verdeazulada (MGS1)
# tumbada, papeles y la lampara de mesa; la silla, detras
MAHOGANY = ((118, 72, 48), (150, 98, 68), (70, 40, 26), (88, 52, 34), (58, 32, 20))
DY = OY + 4
F.block(7, OY + 3, 1, 1); office_chair(F, 8, OY + 3, facing=2)                  # (de cara: detras del escritorio; a su izquierda no se llega)
bw_counter(F, cells(5, DY, 11, DY + 1), colors=MAHOGANY)
SX = 5 * A + 4
R(SX, DY * A + 2, SX + 20, DY * A + 12, "#2a3134"); R(SX + 2, DY * A + 3, SX + 18, DY * A + 10, "#4fb0a8"); R(SX + 2, DY * A + 3, SX + 18, DY * A + 4, "#a8ece4")
for k in range(3): R(SX + 4, DY * A + 6 + k, SX + 10 + k * 2, DY * A + 7 + k, "#2f6f6c")
R(SX + 20, DY * A + 4, SX + 22, DY * A + 12, (8, 12, 22, 70))
for k, (px, py) in enumerate(((7 * A + 4, DY * A + 6), (9 * A + 1, DY * A + 9), (11 * A + 1, DY * A + 4))): F.obj.alpha_composite(bw_paper(k % 4), (px, py))
lamp = bw(100, 16036, 122, 16074); F.obj.alpha_composite(lamp, (10 * A + 2, DY * A - 8))
F.high |= {(10, DY - 1)}                                                        # (la lampara asoma por encima de la mesa)

# la maqueta de Shadow Moses (MGS1: holograma verdeazulado sobre una mesa de madera): la mesa en 3/4 y, encima, la base luminosa con su
# cuadricula, los edificios en cubitos (tapa clara, frente oscuro) y, al fondo, las dos torres de comunicaciones con su antena
MY = OY + 8
MX0, MX1, MY0, MY1 = 2 * A + 1, 5 * A - 1, MY * A, (MY + 2) * A - 2
box3q(MX0, MY0, MX1, MY1, 19, "#7a4a32", "#5a3424", "#3e2318", "#9a6a4c", "#2e1a12")
BX0, BX1, BY0, BY1 = MX0 + 3, MX1 - 3, MY0 + 3, MY0 + 17
R(BX0, BY0, BX1, BY1, "#1f4e4c"); R(BX0, BY0, BX1, BY0 + 1, "#5fc4bc"); R(BX0, BY1 - 1, BX1, BY1, "#3c8c88")
for gx in range(BX0 + 5, BX1, 6): R(gx, BY0 + 1, gx + 1, BY1 - 1, "#2a6462")
for gy in range(BY0 + 4, BY1, 4): R(BX0 + 1, gy, BX1 - 1, gy + 1, "#2a6462")
def cube(X, Y, w, h, d):                                                        # edificio: tapa y frente
    R(X, Y - h, X + w, Y - h + d, "#a8ece4"); R(X, Y - h + d, X + w, Y, "#4fb0a8"); R(X + w - 1, Y - h + d, X + w, Y, "#3c8c88")
for X, Y, w, h in ((BX0 + 3, BY1 - 3, 7, 6), (BX0 + 13, BY1 - 2, 5, 4), (BX0 + 26, BY1 - 3, 8, 7), (BX0 + 22, BY0 + 9, 5, 4), (BX0 + 4, BY0 + 8, 5, 4)):
    cube(X, Y, w, h, 3)
for tx in (BX0 + 13, BX0 + 21):                                                 # las dos torres (MGS1: sobresalen)
    R(tx, BY0 - 13, tx + 4, BY0 + 7, "#5fc4bc"); R(tx, BY0 - 13, tx + 1, BY0 + 7, "#c8f4ee"); R(tx + 3, BY0 - 13, tx + 4, BY0 + 7, "#3c8c88")
    R(tx, BY0 - 13, tx + 4, BY0 - 12, "#e0fbf7"); R(tx + 1, BY0 - 17, tx + 2, BY0 - 13, "#a8ece4")
R(BX0 - 2, BY0 - 15, BX1 + 2, BY1 + 1, (120, 230, 220, 30))                     # el brillo del holograma
F.block(2, MY, 3, 2); F.high |= {(2, MY - 1), (3, MY - 1), (4, MY - 1)}

# los sofas (cuero granate apagado, capitone como en MGS1), frente a frente, y entre ellos la mesita con la lampara de la hoja de B/N
LEA, LEA_L, LEA_D, LEA_DD = "#6a2a26", "#8e4a40", "#4e1e1c", "#381412"
def sofa(x, y, w, facing):
    X0, X1 = x * A + 1, (x + w) * A - 1; Y1 = (y + 1) * A - 1
    if facing == 2:                                                              # de cara (mira hacia abajo): respaldo detras, asiento y su frente
        T = y * A - 9
        R(X0 + 3, T, X1 - 3, T + 11, LEA_D); R(X0 + 3, T, X1 - 3, T + 2, LEA_L)       # respaldo con el canto con luz
        for bx_ in range(X0 + 8, X1 - 5, 7):                                     # capitone: botones
            R(bx_, T + 4, bx_ + 1, T + 5, LEA_DD); R(bx_ + 3, T + 7, bx_ + 4, T + 8, LEA_DD)
        R(X0 + 3, T + 11, X1 - 3, T + 18, LEA); R(X0 + 3, T + 11, X1 - 3, T + 12, LEA_L)   # cojines del asiento (tapa)
        cw = (X1 - X0 - 6) // w
        for k in range(1, w): R(X0 + 3 + k * cw, T + 11, X0 + 4 + k * cw, T + 18, LEA_D)
        for k, y_ in enumerate(range(T + 18, Y1 - 1)): R(X0 + 3, y_, X1 - 3, y_ + 1, lerp(LEA_D, LEA_DD, k / 5))   # frente del asiento
    else:                                                                        # de espaldas (mira hacia arriba): se ve la trasera del respaldo
        T = y * A - 5
        R(X0 + 3, T, X1 - 3, T + 4, LEA); R(X0 + 3, T, X1 - 3, T + 1, LEA_L)          # (los cojines, asomando por detras)
        R(X0 + 3, T + 4, X1 - 3, T + 6, LEA_L)                                     # el canto del respaldo
        for k, y_ in enumerate(range(T + 6, Y1 - 1)): R(X0 + 3, y_, X1 - 3, y_ + 1, lerp(LEA_D, LEA_DD, k / 14))
        for bx_ in range(X0 + 8, X1 - 5, 7): R(bx_, T + 9, bx_ + 1, T + 10, LEA_DD)
    for ax, side in ((X0, -1), (X1 - 5, 1)):                                    # brazos redondeados (tapa con luz, cara en sombra)
        R(ax, T + 3, ax + 5, Y1, LEA_D); R(ax, T + 3, ax + 5, T + 6, LEA_L); R(ax + 1, T + 2, ax + 4, T + 3, LEA_L)
        R(ax + (4 if side > 0 else 0), T + 6, ax + (5 if side > 0 else 1), Y1, LEA_DD)
    R(X0, Y1 - 1, X1, Y1, LEA_DD); R(X0 + 1, Y1, X0 + 3, Y1 + 1, "#2a1a14"); R(X1 - 3, Y1, X1 - 1, Y1 + 1, "#2a1a14")   # base y patas
    F.shadow(X0, Y1, X1, 4); F.block(x, y, w, 1); F.high |= {(x + i, y - 1) for i in range(w)}
SY = OY + 8
sofa(12, SY, 4, 2)
TX0, TX1, TY0, TY1 = 13 * A + 2, 15 * A - 2, (SY + 1) * A + 3, (SY + 2) * A + 9
box3q(TX0, TY0, TX1, TY1, 12, "#7a4a32", "#5a3424", "#3e2318", "#9a6a4c", "#2e1a12")
F.obj.alpha_composite(lamp, (TX0 + 11, TY0 - 12)); F.obj.alpha_composite(bw_paper(2), (TX0 + 2, TY0 + 2))
R(TX0 + 6, TY0 - 4, TX0 + 26, TY0 + 8, (255, 230, 160, 35))                     # la luz de la lampara
F.block(13, SY + 1, 2, 2); F.high |= {(13, SY), (14, SY)}
sofa(12, SY + 3, 4, 8)                                                          # (despues de la mesita: su sombra no cae encima)

# las estatuas vendadas de las esquinas (MGS1: figuras envueltas en vendas color crema, hechas por Mantis con su cara): el pedestal de la
# hoja de B/N y, encima, la figura envuelta (cabeza y hombros, con las vendas en diagonal y la luz de arriba a la izquierda)
PED = bw(192, 13376, 224, 13440)
def statue(x, y):
    cx = x * A + 8; Yb = (y + 1) * A - 1
    F.obj.alpha_composite(PED, (cx - PED.width // 2, Yb - PED.height)); top = Yb - PED.height + 2
    R(cx - 6, top - 10, cx + 6, top + 1, "#b8a07a"); R(cx - 4, top - 18, cx + 4, top - 9, "#c8b28a")   # hombros y cabeza
    R(cx - 3, top - 19, cx + 3, top - 18, "#c8b28a"); R(cx - 4, top - 18, cx - 3, top - 9, "#e0d0aa"); R(cx + 3, top - 17, cx + 4, top - 9, "#937c58")
    for k in range(-20, 12, 4):                                                  # vendas en diagonal
        for j in range(12):
            px_, py_ = cx - 6 + j, top + k + j // 2
            if top - 19 <= py_ <= top and (abs(px_ - cx) <= 4 or py_ >= top - 10): R(px_, py_, px_ + 1, py_ + 1, "#937c58")
    R(cx - 6, top - 10, cx - 5, top + 1, "#e0d0aa"); R(cx + 5, top - 10, cx + 6, top + 1, "#82694a")
    F.shadow(cx - 7, Yb, cx + 7, 4); F.block(x, y, 1, 1); F.high |= {(x, y - k) for k in range(1, (PED.height + 20) // A + 2)}
for c in ((1, OY + 3), (16, OY + 3), (1, OY + 14), (16, OY + 14)): statue(*c)

# =============================== GUARDAR ===============================
# todo lo que se pisa, alcanzable desde la salida (con las puertas abiertas); delante de lo que se usa, una casilla libre
FLOOR = ROOM | PASSAGE | CORR | BEHIND | GAPS
WALK = (FLOOR - F.blocked) | GAPS
seen, todo = set(), [(MAT[0], 30)]
while todo:
    c = todo.pop()
    if c in seen or c not in WALK: continue
    seen.add(c); todo += [(c[0] + dx, c[1] + dy) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))]
assert seen == WALK, f"casillas sueltas: {sorted(WALK - seen)}"
ITEMS = {"TM04": (2, OY + 4), "TM16": (10, OY + 3), "TM33": (15, OY + 3), "TM44": (13, OY + 5), "TM48": (5, OY + 11), "TM85": (15, OY + 13),
         "TM92": (2, OY + 14), "TWISTEDSPOON": (11, OY + 14), "DAWNSTONE": (3, OY + 12),
         "RATION": (13, 3), "AMMO1": (13, 4), "AMMO2": (13, 5)}                   # (en el pasillo de la Cueva, como en MGS1; todo en la columna de la derecha)
for c in list(ITEMS.values()) + [(PASS[0], OY + 3), (PASS[1], OY + 3), (8, 15), (8, 19), (8, 27)]: assert c in seen, f"no se llega a {c}"
n = F.save("comandante", "Shadow Moses Commander", WALK)
json.dump({"exit": [[x, 30] for x in MAT], "cave": [[x, 2] for x in (12, 13)], "passage": [[x, OY + 2] for x in PASS], "bookcase": [PASS[0], OY + 3],
           "door5": list(DOOR5), "items": ITEMS, "mantis": [8, 14], "meryl": [8, 18], "snake": [8, 20], "headache": [8, 27]},
          open(OUT + "comandante_points.json", "w"))
# vistas para el autor: el original al lado del nuestro (con la libreria en su sitio) y la libreria apartada
m = Image.open(OUT + "comandante_preview.png").convert("RGBA")
fr0 = Image.open(OUT + "libreria_mantis.png").crop((0, 0, 6 * A, 2 * FH))
closed, opened = m.copy(), m.copy()
closed.alpha_composite(fr0, ((PASS[0] - 1) * A * 2, (OY + 4) * A * 2 - 2 * FH)); opened.alpha_composite(fr0, ((PASS[0] + 1) * A * 2, (OY + 4) * A * 2 - 2 * FH))
o = Image.open("referencias/vgcartography_mgs1/05 Nuclear Warhead Storage Building.png").convert("RGB").crop((560, 1700, 1360, 2780))
oh = closed.height; o = o.resize((int(o.width * oh / o.height), oh))
cmp_ = Image.new("RGB", (o.width + closed.width + 20, oh), (22, 26, 30)); cmp_.paste(o, (0, 0)); cmp_.paste(closed.convert("RGB"), (o.width + 20, 0))
cmp_.save("work/capturas/comandante_original_vs_nuestro.png"); closed.convert("RGB").save("work/capturas/comandante_mapa.png")
ab = Image.new("RGB", (m.width * 2 + 20, m.height), (22, 26, 30)); ab.paste(closed.convert("RGB"), (0, 0)); ab.paste(opened.convert("RGB"), (m.width + 20, 0))
ab.save("work/capturas/comandante_cerrada_abierta.png")
print(f"sala del Comandante: {n} tiles; {len(WALK)} casillas transitables")
