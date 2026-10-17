#!/usr/bin/env python3
"""Sala del Comandante (MGS1, cap. 12: Psycho Mantis), tras la puerta de nivel 5 del almacen B1; plano aprobado work/capturas/mantis_plano.png
(work/planos/mantis_plano.py), del original de VGCartography (Commander's Room, work/capturas/comandante_original.png). Con los bloques de
los interiores (Room de hangar_rooms.py), el suelo pulido del pasillo elegante del B1 (sotano.polished_tile) y piezas de Blanco/Negro:
  - Despacho cuadrado: la pared del fondo de madera rojiza en paneles, con los retratos de los comandantes y diplomas.
  - Arriba a la izquierda, las librerias; a la derecha, el hueco del pasillo oculto (a la Cueva), tapado por la libreria que se aparta (es
    un evento: su charset sale de aqui, libreria_mantis).
  - El escritorio en L del Comandante sobre la alfombra, con su silla detras; a la izquierda, la maqueta de Shadow Moses (las dos torres);
    a la derecha, los dos sofas con la mesita y la lampara; estatuas vendadas en las cuatro esquinas.
  - Salida como en Pokemon (felpudo de dos de ancho), abajo en medio: al pasillo de la puerta 5 del B1.
Salida en work/blocks/comandante_*. Uso: python3 tools/blocks/comandante_blocks.py"""
import sys, json
sys.path.insert(0, "tools/blocks"); sys.path.insert(0, "tools")
import numpy as np
from PIL import Image
from hangar_rooms import Room, A, OUT, lerp, hexc
from paintlib import dither_levels, rng
from sotano import polished_tile, periodic, ramp
from fr_muebles import bw_counter, bw_laptop, bw_paper, office_chair

W, H = 18, 17
r = Room(W, H); R = r.R
MAT = (8, 9)                                                                    # la salida (felpudo), abajo en medio
PASS = (12, 13)                                                                 # el pasillo oculto (a la Cueva), tras la libreria de la derecha
def cells(x0, y0, x1, y1): return {(x, y) for x in range(x0, x1 + 1) for y in range(y0, y1 + 1)}
_TS = Image.open("referencias/bw_tilesets/gen5_RriSFxo.png").convert("RGBA")
def bw(x0, y0, x1, y1):                                                         # pieza de la hoja de interiores de B/N, a px de arte
    c = _TS.crop((x0, y0, x1, y1)); return c.resize((c.width // 2, c.height // 2), Image.NEAREST)

# =============================== SUELO Y PAREDES ===============================
r.floor(1, 3, 16, 15, polished_tile()); r.shell(1, 3, 16, 15, mat=MAT)
for a_, b_ in ((1 * A, MAT[0] * A), ((MAT[1] + 1) * A, 17 * A)):                 # el muro fino de abajo, de la madera de la sala
    R(a_, 16 * A, b_, 16 * A + 8, "#4c2c1f"); R(a_, 16 * A, b_, 16 * A + 2, "#865640"); R(a_, 16 * A + 7, b_, 16 * A + 8, "#2e1a12")
# la alfombra bajo el escritorio (MGS1: oscura, con dibujo y cenefa): campo pardo con rombos, una banda verde oliva y el borde crema
RX0, RY0, RX1, RY1 = 4 * A + 4, 3 * A + 6, 13 * A - 4, 8 * A - 2
yy, xx = np.mgrid[RY0:RY1, RX0:RX1]
field = ramp("#3f2c22", "#432f24", "#473326")[dither_levels(0.3 + periodic(64, 801, ((6, 1.0), (2, 0.4)))[yy % 64, xx % 64] * 0.4, 3, 0.3)]
d1 = ((xx - RX0) + (yy - RY0)) % 16; d2 = ((xx - RX0) - (yy - RY0)) % 16
field[(d1 == 0) | (d2 == 0)] = hexc("#5a4430")                                  # rombos
field[((d1 == 8) & (d2 == 8))] = hexc("#7a6040")
bx = np.minimum.reduce([xx - RX0, RX1 - 1 - xx, yy - RY0, RY1 - 1 - yy])
field[(bx >= 3) & (bx < 7)] = hexc("#3c4634"); field[bx == 5] = hexc("#4c5840")  # banda verde oliva con su filete
field[bx < 3] = hexc("#8a7a56"); field[bx == 0] = hexc("#5e5038"); field[(bx == 1)] = hexc("#a08e64")
r.G[RY0:RY1, RX0:RX1] = field

# la pared del fondo: madera rojiza en paneles de 2 casillas (marco con luz arriba y a la izquierda), moldura arriba y zocalo oscuro
X0, X1, WH = 1 * A, 17 * A, 3 * A
for k, y in enumerate(range(0, WH)): R(X0, y, X1, y + 1, lerp("#6e4330", "#4c2c1f", k / (WH - 1)))
for px in range(X0, X1, 2 * A):
    R(px, 5, px + 1, WH - 5, "#3a2117")                                          # junta entre paneles
    for (a, b) in ((8, 22), (25, WH - 8)):                                       # dos plafones por panel, el de abajo mas alto
        R(px + 4, a, px + 2 * A - 3, b, "#5c3526"); R(px + 4, a, px + 2 * A - 3, a + 1, "#3e2318"); R(px + 4, a, px + 5, b, "#3e2318")
        R(px + 4, b - 1, px + 2 * A - 3, b, "#865640"); R(px + 2 * A - 4, a, px + 2 * A - 3, b, "#865640")
R(X0, 0, X1, 3, "#9a6a4c"); R(X0, 3, X1, 5, "#5a3424")                          # moldura de arriba
R(X0, WH - 5, X1, WH - 2, "#3a2218"); R(X0, WH - 5, X1, WH - 4, "#6a4430")      # zocalo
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
for k, X in enumerate((7 * A + 6, 9 * A - 1, 10 * A + 8)): portrait(X, 6, k)
for X, Y in ((14 * A + 3, 10), (15 * A + 3, 20)):                               # diplomas
    R(X - 1, Y - 1, X + 11, Y + 9, "#4a3a22"); R(X, Y, X + 10, Y + 8, "#ddd6c2"); R(X + 2, Y + 2, X + 8, Y + 3, "#8a8070"); R(X + 3, Y + 5, X + 7, Y + 6, "#a03a30")
    R(X - 1, Y + 9, X + 11, Y + 11, (12, 6, 4, 90))
# el hueco del pasillo oculto en la pared (oscuro, con su marco de madera): lo tapa la libreria (evento) hasta que se aparta
PX0, PX1 = PASS[0] * A, (PASS[1] + 1) * A
R(PX0 - 3, 4, PX1 + 3, WH, "#3a2117"); R(PX0 - 3, 4, PX1 + 3, 6, "#865640")
for k, y in enumerate(range(7, WH)): R(PX0, y, PX1, y + 1, lerp("#0b0e12", "#1d2328", k / (WH - 8)))
R(PX0, WH - 2, PX1, WH, "#262d33")
r.blocked -= {(PASS[0], 2), (PASS[1], 2)}; r.walk |= {(PASS[0], 2), (PASS[1], 2)}   # (se entra hasta el pie del hueco: ahi esta el paso a la Cueva)

# =============================== MUEBLES ===============================
# librerias contra la pared (de la fila 3 hasta arriba): la de madera oscura de la hoja de B/N (y 19566, tres baldas de libros azules), con
# la balda de arriba y la del medio cambiadas por libros verdes y rojos de la biblioteca de la misma hoja; la de 2 de ancho, sin su
# columna del medio (los lomos siguen igual)
_BK = bw(0, 19566, 96, 19700)                                                   # 48x67: el mueble y su sombra en el suelo (3 filas)
_SH = [bw(104, 19532, 184, 19552), bw(104, 19628, 184, 19648)]                    # (lomos verdes y rojos, 40x10)
def bookcase_img(w, k=0):
    b = _BK.copy()
    for n, y in enumerate((15, 31)): b.paste(_SH[(n + k) % 2], (4, y))           # (las baldas de arriba y del medio; la de abajo, azul)
    if w == 2: c = Image.new("RGBA", (32, b.height)); c.paste(b.crop((0, 0, 16, b.height)), (0, 0)); c.paste(b.crop((32, 0, 48, b.height)), (16, 0)); b = c
    return b
def bookcase(F, x, w, k=0):                                                     # (de pie en la fila 3, contra la pared)
    img = bookcase_img(w, k); F.obj.alpha_composite(img, (x * A, 4 * A + 1 - img.height)); F.block(x, 3, w, 1)   # (las patas, en el pie de la fila 3)
bookcase(r, 2, 3); bookcase(r, 5, 2, 1)
# la libreria que se aparta (evento "Libreria"): la misma, en su charset de 3 casillas de ancho (la libreria a la derecha: el evento esta en
# la casilla de su izquierda, PASS[0], y el sprite se centra en ella)
_lib = bookcase_img(2, 1); FH = _lib.height                                     # (con su sombra: el mueble queda 1 px mas alto, no se nota)
_f = Image.new("RGBA", (3 * A, FH)); _f.alpha_composite(_lib.crop((0, 0, 32, FH)), (A, 0))
sheet = Image.new("RGBA", (4 * 3 * A, 4 * FH), (0, 0, 0, 0))
for i in range(16): sheet.alpha_composite(_f, ((i % 4) * 3 * A, (i // 4) * FH))
sheet.resize((sheet.width * 2, sheet.height * 2), Image.NEAREST).save(OUT + "libreria_mantis.png")

# el escritorio del Comandante, en L (madera de caoba, mostrador de B/N): el tramo largo delante y la vuelta a la derecha; encima, el
# portatil, papeles, la lampara de mesa y una pantalla verdeazulada (MGS1); la silla detras
MAHOGANY = ((118, 72, 48), (150, 98, 68), (70, 40, 26), (88, 52, 34), (58, 32, 20))
DESK = cells(5, 4, 11, 5)
r.block(7, 3, 1, 1); office_chair(r, 8, 3, facing=2)                                                 # (de cara: detras del escritorio)
bw_counter(r, DESK, colors=MAHOGANY)
SX = 5 * A + 4                                                                  # la pantalla verdeazulada del escritorio (MGS1), tumbada
R(SX, 4 * A + 2, SX + 20, 4 * A + 12, "#2a3134"); R(SX + 2, 4 * A + 3, SX + 18, 4 * A + 10, "#4fb0a8"); R(SX + 2, 4 * A + 3, SX + 18, 4 * A + 4, "#a8ece4")
for k in range(3): R(SX + 4, 4 * A + 6 + k * 1, SX + 10 + k * 2, 4 * A + 7 + k * 1, "#2f6f6c")
R(SX + 20, 4 * A + 4, SX + 22, 4 * A + 12, (8, 12, 22, 70))
for k, (px, py) in enumerate(((7 * A + 4, 4 * A + 6), (9 * A + 1, 4 * A + 9), (11 * A + 1, 4 * A + 4))): r.obj.alpha_composite(bw_paper(k % 4), (px, py))
lamp = bw(100, 16036, 122, 16074); r.obj.alpha_composite(lamp, (10 * A + 2, 4 * A - 8))
r.high |= {(10, 3)}                                                             # (la lampara asoma por encima de la mesa)

# la maqueta de Shadow Moses (MGS1: holograma verdeazulado sobre una mesa de madera): la mesa en 3/4 y, encima, la base luminosa con su
# cuadricula, los edificios en cubitos (tapa clara, frente oscuro) y, al fondo, las dos torres de comunicaciones con su antena
MX0, MX1, MY0, MY1 = 2 * A + 1, 5 * A - 1, 8 * A, 10 * A - 2
fr = r.box3q(MX0, MY0, MX1, MY1, 19, "#7a4a32", "#5a3424", "#3e2318", "#9a6a4c", "#2e1a12")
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
r.block(2, 8, 3, 2); r.high |= {(2, 7), (3, 7), (4, 7)}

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
        n = w; cw = (X1 - X0 - 6) // n
        for k in range(1, n): R(X0 + 3 + k * cw, T + 11, X0 + 4 + k * cw, T + 18, LEA_D)
        for k, yy in enumerate(range(T + 18, Y1 - 1)): R(X0 + 3, yy, X1 - 3, yy + 1, lerp(LEA_D, LEA_DD, k / 5))   # frente del asiento
    else:                                                                        # de espaldas (mira hacia arriba): se ve la trasera del respaldo
        T = y * A - 5
        R(X0 + 3, T, X1 - 3, T + 4, LEA); R(X0 + 3, T, X1 - 3, T + 1, LEA_L)          # (los cojines, asomando por detras)
        R(X0 + 3, T + 4, X1 - 3, T + 6, LEA_L)                                     # el canto del respaldo
        for k, yy in enumerate(range(T + 6, Y1 - 1)): R(X0 + 3, yy, X1 - 3, yy + 1, lerp(LEA_D, LEA_DD, k / 14))
        for bx_ in range(X0 + 8, X1 - 5, 7): R(bx_, T + 9, bx_ + 1, T + 10, LEA_DD)
    for ax, side in ((X0, -1), (X1 - 5, 1)):                                    # brazos redondeados (tapa con luz, cara en sombra)
        R(ax, T + 3, ax + 5, Y1, LEA_D); R(ax, T + 3, ax + 5, T + 6, LEA_L); R(ax + 1, T + 2, ax + 4, T + 3, LEA_L)
        R(ax + (4 if side > 0 else 0), T + 6, ax + (5 if side > 0 else 1), Y1, LEA_DD)
    R(X0, Y1 - 1, X1, Y1, LEA_DD); R(X0 + 1, Y1, X0 + 3, Y1 + 1, "#2a1a14"); R(X1 - 3, Y1, X1 - 1, Y1 + 1, "#2a1a14")   # base y patas
    r.shadow(X0, Y1, X1, 4); r.block(x, y, w, 1); r.high |= {(x + i, y - 1) for i in range(w)}
sofa(12, 8, 4, 2)
TX0, TX1, TY0, TY1 = 13 * A + 2, 15 * A - 2, 9 * A + 3, 10 * A + 9
r.box3q(TX0, TY0, TX1, TY1, 12, "#7a4a32", "#5a3424", "#3e2318", "#9a6a4c", "#2e1a12")
r.obj.alpha_composite(lamp, (TX0 + 11, TY0 - 12)); r.obj.alpha_composite(bw_paper(2), (TX0 + 2, TY0 + 2))
R(TX0 + 6, TY0 - 4, TX0 + 26, TY0 + 8, (255, 230, 160, 35))                     # la luz de la lampara
r.block(13, 9, 2, 2); r.high |= {(13, 8), (14, 8)}
sofa(12, 11, 4, 8)                                                              # (despues de la mesita: su sombra no cae encima)

# las estatuas vendadas de las esquinas (MGS1: figuras envueltas en vendas color crema, hechas por Mantis con su cara): el pedestal de la
# hoja de B/N y, encima, la figura envuelta (cabeza y hombros, con las vendas en diagonal y la luz de arriba a la izquierda)
PED = bw(192, 13376, 224, 13440)
def statue(x, y):
    cx = x * A + 8; Yb = (y + 1) * A - 1
    r.obj.alpha_composite(PED, (cx - PED.width // 2, Yb - PED.height)); top = Yb - PED.height + 2
    R(cx - 6, top - 10, cx + 6, top + 1, "#b8a07a"); R(cx - 4, top - 18, cx + 4, top - 9, "#c8b28a")   # hombros y cabeza
    R(cx - 3, top - 19, cx + 3, top - 18, "#c8b28a"); R(cx - 4, top - 18, cx - 3, top - 9, "#e0d0aa"); R(cx + 3, top - 17, cx + 4, top - 9, "#937c58")
    for k in range(-20, 12, 4):                                                  # vendas en diagonal
        for j in range(12):
            px_, py_ = cx - 6 + j, top + k + j // 2
            if top - 19 <= py_ <= top and (abs(px_ - cx) <= 4 or py_ >= top - 10): R(px_, py_, px_ + 1, py_ + 1, "#937c58")
    R(cx - 6, top - 10, cx - 5, top + 1, "#e0d0aa"); R(cx + 5, top - 10, cx + 6, top + 1, "#82694a")
    r.shadow(cx - 7, Yb, cx + 7, 4); r.block(x, y, 1, 1); r.high |= {(x, y - k) for k in range(1, (PED.height + 20) // A + 2)}
for c in ((1, 3), (16, 3), (1, 14), (16, 14)): statue(*c)

# todo lo que se pisa, alcanzable desde la salida; delante de lo que se usa (el hueco tras la libreria, los objetos), una casilla libre
WALK = r.walk - r.blocked
seen, todo = set(), [(MAT[0], 15)]
while todo:
    c = todo.pop()
    if c in seen or c not in WALK: continue
    seen.add(c); todo += [(c[0] + dx, c[1] + dy) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))]
assert seen == WALK, f"casillas sueltas: {sorted(WALK - seen)}"
ITEMS = {"TM04": (2, 4), "TM16": (10, 3), "TM33": (15, 3), "TM44": (13, 5), "TM48": (5, 11), "TM85": (15, 13), "TM92": (2, 14),
         "TWISTEDSPOON": (11, 14), "DAWNSTONE": (3, 12)}
for c in list(ITEMS.values()) + [(PASS[0], 3), (PASS[1], 3), (8, 8), (8, 12)]: assert c in seen, f"no se llega a {c}"
_o = np.asarray(r.obj)[..., 3]
loose = [(x, y) for x, y in sorted(WALK - r.high) if (x, y) not in {(MAT[0], 15), (MAT[1], 15)} | {(PASS[0], 2), (PASS[1], 2)}
         and (_o[y * A:(y + 1) * A, x * A:(x + 1) * A] == 255).any()]
assert not loose, f"asoma sin prioridad: {loose}"
r.save("comandante", "Shadow Moses Commander")
json.dump({"exit": [[x, 15] for x in MAT], "passage": [[x, 2] for x in PASS], "bookcase": [PASS[0], 3], "items": ITEMS,
           "mantis": [8, 7], "meryl": [8, 11], "snake": [8, 13]}, open(OUT + "comandante_points.json", "w"))
# vista para el autor: el original al lado del nuestro, a la misma altura (con la libreria en su sitio)
m = Image.open(OUT + "comandante_preview.png").convert("RGBA")
bk = Image.open(OUT + "libreria_mantis.png").crop((0, 0, 6 * A, 2 * FH))
m.alpha_composite(bk, ((PASS[0] - 1) * A * 2, (4 * A - FH) * 2)); m = m.convert("RGB").resize((W * A * 2, H * A * 2), Image.NEAREST)
o = Image.open("referencias/vgcartography_mgs1/05 Nuclear Warhead Storage Building.png").convert("RGB").crop((460, 1940, 1290, 2480))
oh = m.height; o = o.resize((int(o.width * oh / o.height), oh))
cmp_ = Image.new("RGB", (o.width + m.width + 20, oh), (22, 26, 30)); cmp_.paste(o, (0, 0)); cmp_.paste(m, (o.width + 20, 0))
cmp_.save("work/capturas/comandante_original_vs_nuestro.png"); m.save("work/capturas/comandante_mapa.png")
print(f"sala del Comandante: {W}x{H}; {len(WALK)} casillas transitables")
