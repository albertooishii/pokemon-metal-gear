#!/usr/bin/env python3
"""Almacen de cabezas nucleares, sotano B1 (las oficinas, MGS1 cap. 8), con los bloques de los sotanos (sotano.py) y los muebles del B2;
plano work/capturas/b1o_plano.png (work/planos/b1o_plano.py):
  - Arriba, el ascensor (cabina x0 = 16, y0 = 6: ascensor.rb) entre los dos aseos (caballeros a la izquierda, senoras a la derecha) y el
    pasillo de la puerta de nivel 5 (a la sala del Comandante, otro mapa).
  - El pasillo elegante (baldosas, lamparas, muro de madera) de lado a lado y, enfrente, las oficinas (moqueta) tras una pared de cristal
    con la entrada en medio. A los lados, las salas con tarjeta, como en el B2 (sin puertas laterales: minipasillos abiertos a las
    oficinas con las puertas de cristal hacia arriba o hacia abajo): a la izquierda, 4, 6 y 5 (el punto de descanso); a la derecha, 3 (el
    Electrizador, donde el Nikita) y 5.
Salida en work/blocks/: tileset, almacen_b1_blocks.json, almacen_b1_points.json y vista previa.
Uso: python3 tools/blocks/almacen_b1_blocks.py"""
import sys, json
sys.path.insert(0, "tools/blocks"); sys.path.insert(0, "tools")
import numpy as np
from sotano import Floor, OUT, A, hexc, lerp, ramp, periodic, cells, WCF, polished_tile
from hangar_rooms import Room
from paintlib import dither_levels, rng
from fr_muebles import bw_pc, bw_counter, fr_pc, fr_clipboard, fr_crt_side, bw_paper, bw_laptop, bw_cabinet, bw_bookshelf, bw_chair

W, H = 38, 50
F = Floor(W, H); R = F.R

# =============================== PLANO ===============================
LIFT = (20, 21)                                                                 # ascensor: cabina x0 = 18, y0 = 9 (ascensor.rb)
CAB_X0, CAB_Y0 = LIFT[0] - 2, 9
MEN, WOMEN = cells(2, 5, 11, 12), cells(26, 5, 35, 12)                             # aseos (las dos ultimas filas, detras de su muro de delante)
CORR5 = cells(13, 5, 16, 13)                                                    # pasillo a la puerta de nivel 5 (sala del Comandante), abierto al pasillo
HALL = cells(2, 14, 35, 16)                                                     # pasillo elegante
OFFICE = cells(10, 20, 27, 47)                                                  # oficinas (moqueta)
SH = 2                                                                          # alto de los muros de las salas (como en el B2)
LX, RX = (2, 8), (29, 35)                                                       # columnas de salas (el tabique, en x 9 y x 28)
# salas: (primera fila de suelo, ultima, pie del muro de delante o None); el muro del fondo de la primera es el de cristal de las oficinas
LEFT = [(20, 23, 25), (30, 33, 35), (40, 47, None)]                             # 4, 6 y 5 (descanso)
RIGHT = [(24, 27, 29), (34, 47, None)]                                          # (encima de la de nivel 3, un minipasillo de dos)                                          # 3 (Electrizador) y 5
L_LANES, R_LANES = [(26, 27), (36, 37)], [(20, 21), (30, 31)]                             # minipasillos, abiertos a las oficinas
DOOR5 = (14, 4, 5)                                                              # puerta de nivel 5 (x, pie, nivel): a otro mapa
MEN_DOOR, WOMEN_DOOR, OFFICE_DOOR = (9, 13, 0), (28, 13, 0), (18, 19, 0)         # aseos y entrada de las oficinas (sin tarjeta)
SINGLE = {MEN_DOOR, WOMEN_DOOR}                                                 # (los aseos: puerta de acero de una hoja, door_b1)
L_DOORS = [(5, 25, 4), (5, 29, 6), (5, 39, 5)]                                  # de cristal (x, pie, nivel): hacia abajo / hacia arriba
R_DOORS = [(32, 29, 3), (32, 33, 5)]
GLASS_FRONT = {(2, 35): "carpet", (28, 23): "tile"}                            # muros sin puerta, acristalados (x0, pie: el suelo que se ve detras), como en
                                                                                #   MGS1: el de delante de la sala de nivel 6 y el del fondo de la de nivel 3
GLASS_IN = {(5, 29), (5, 39), (32, 33)}                                         # (las del muro del fondo de su sala: vistas desde dentro)
FACE_DOORS = [DOOR5, MEN_DOOR, WOMEN_DOOR]                                      # (la entrada de las oficinas, un hueco abierto en el cristal)
def room_floor(xs, a, b): return cells(xs[0], a, xs[1], b)
L_ROOMS = [room_floor(LX, a, b) for a, b, _ in LEFT]
R_ROOMS = [room_floor(RX, a, b) for a, b, _ in RIGHT]
LANES = [cells(2, a, 9, b) for a, b in L_LANES] + [cells(28, a, 35, b) for a, b in R_LANES]
GLASS = {(d[0], d[1]) for d in L_DOORS + R_DOORS}
def door_cols(d): return [d[0]] if d in SINGLE else [d[0], d[0] + 1]
def door_cells(d): return {(x, d[1] - k) for x in door_cols(d) for k in range(3)}
def door_cx(d): return (d[0] + (0.5 if d in SINGLE else 1)) * A               # (el centro de la puerta, en px de arte)
FACE_DOOR_CELLS = set().union(*(door_cells(d) for d in FACE_DOORS + [OFFICE_DOOR])) | {(x, yb - k) for x, yb in GLASS for k in range(2)}

# =============================== SUELOS ===============================
# pasillo elegante (y las oficinas): baldosas grandes pulidas (2x2 casillas) con brillo; moqueta azul apagada en el centro de las oficinas y en las salas
TILE = polished_tile()
CARPET = ramp("#3a4258", "#3d455c", "#404860", "#434b63")[dither_levels(0.35 + periodic(64, 502, ((3, 1.0), (1.2, 0.6))) * 0.5, 4, 0.4)].copy()
cr = rng(503).random((64, 64)); CARPET[cr > 0.992] = hexc("#4b5470")
chk = (np.add.outer(np.arange(64) // 32, np.arange(64) // 32) % 2 == 1)        # placas de moqueta de 2x2 casillas, claras y oscuras alternadas (como en MGS1)
CARPET[chk] = (CARPET[chk].astype(int) - 9).clip(0, 255).astype(np.uint8)
F.paint(HALL | CORR5 | door_cells(OFFICE_DOOR) | cells(2, 17, 35, 19), TILE)  # (tambien bajo la pared de cristal, que deja verlo)                          # (por la puerta 5, oscuro: da a otro mapa)
F.paint(MEN | WOMEN | door_cells(MEN_DOOR) | door_cells(WOMEN_DOOR), WCF)
RUG = cells(13, 25, 24, 39)                                                     # moqueta solo en el centro de las oficinas (las mesas) y en las salas, como
F.paint(OFFICE | set().union(*LANES) | cells(2, 46, 35, 47), TILE)              #   en MGS1; el resto, las baldosas del pasillo
F.paint(RUG | set().union(*L_ROOMS, *R_ROOMS) | {(x, yb - k) for x, yb in GLASS - GLASS_IN for k in range(2)}, CARPET)
F.paint({(x, yb - k) for x, yb in GLASS_IN for k in range(2)}, TILE)
for (x0, f), fl in GLASS_FRONT.items(): F.paint(cells(x0, f - SH + 1, x0 + 7, f), CARPET if fl == "carpet" else TILE)   # (bajo el cristal)            # (por el hueco de una puerta se ve el suelo de detras: desde dentro de la sala, el minipasillo)

# =============================== MUROS ===============================
FACES = [(2, 11, 4, "tile", False), (26, 35, 4, "tile", False), (13, 16, 4, "wood", False),   # fondo de los aseos y del pasillo de la puerta 5
         (2, 12, 13, "wood", True), (17, 25, 13, "wood", True), (26, 35, 13, "wood", True),     # muro del pasillo elegante (con el ascensor)
         (2, 35, 19, "glass", True),                                                            # pared de las oficinas: cristal de pared a pared
         (2, 35, 48, "lab", True, SH)]                                                           # (bajo, de 2 filas, como los de las salas)                                                               # muro de abajo
for (a, b, f), xs in [(r, LX) for r in LEFT] + [(r, RX) for r in RIGHT]:
    x0, x1 = (xs[0], xs[1] + 1) if xs == LX else (xs[0] - 1, xs[1])            # (con el tabique)
    if a > 20: FACES.append((x0, x1, a - 1, "glass" if (x0, a - 1) in GLASS_FRONT else "lab", True, SH))                   # el muro del fondo de cada sala (el de la primera, el de cristal)
    if f: FACES.append((x0, x1, f, "glass" if (x0, f) in GLASS_FRONT else "lab", True, SH))   # y el de delante
SPLIT = [(29, 29), (31, 35)]                                                    # sala de nivel 5 de la derecha: un tabique abajo (fila 42), de un cuadro, un hueco y
FACES += [(a, b, 42, "lab", True, SH) for a, b in SPLIT]                        #   hasta la pared (detras, las cajas de acero)
# detras de cada muro con tapa (la cara mira hacia abajo): sus filas de arriba se pisan desde el suelo de encima, tapadas por la cara (se
# baja pegado a la pared de cristal, a los muros de las salas, a los de los aseos...); solo su pie bloquea
OPEN = MEN | WOMEN | CORR5 | HALL | OFFICE | set().union(*L_ROOMS, *R_ROOMS, *LANES)
BEHIND = {(x, y) for a_, b_, yb, _, top, *rw in FACES if top for x in range(a_, b_ + 1) if (x, yb - (rw[0] if rw else 3)) in OPEN
          for y in range(yb - (rw[0] if rw else 3) + 1, yb)}
CAPS = [(0, 1, 0, H - 1), (36, 37, 0, H - 1), (2, 35, 0, 1),                   # muros de fuera
        (12, 12, 2, 10), (17, 25, 2, 10)]        # entre los aseos, el pasillo de la puerta 5 y el ascensor
# el tabique de entre salas (x 9 y x 28) se para encima del muro de abajo de cada sala: ese muro va entero hasta el pasillo
CUT = lambda f: (f or 48) - SH
CAPS += [(9, 9, a - SH if a > 20 else 17, CUT(f)) for a, _, f in LEFT] + [(28, 28, a - SH if a > 20 else 17, CUT(f)) for a, _, f in RIGHT]
for a_, b_, yb, _, top, *rw in FACES:                                            # techo sobre los fondos sin tapa
    rows = rw[0] if rw else 3
    if not top: R(a_ * A, (yb - rows) * A, (b_ + 1) * A, (yb - rows + 1) * A, "#151a1f"); R(a_ * A, (yb - rows + 1) * A - 2, (b_ + 1) * A, (yb - rows + 1) * A, "#2a3137")
F.walls(FACES, BEHIND)
F.door_gaps([(x, d[1]) for d in FACE_DOORS for x in door_cols(d)])
GLASS_BASE = F.glass_base(FACES, BEHIND)                                        # (el pie de las paredes de cristal, tambien por detras: sotano.py)
for d in set(FACE_DOORS) - SINGLE:                                             # puertas de dos de ancho: un solo marco (sin el poste del medio)
    F.obj.paste((0, 0, 0, 0), ((d[0] + 1) * A - 3, (d[1] - 1) * A + 2, (d[0] + 1) * A + 1, (d[1] + 1) * A - 2))
F.wood_hole(DOOR5[0], DOOR5[1], *F.DOOR5_WOOD)                                  # la puerta 5: el marco de madera clara, como por dentro (las hojas, eventos)
for x, yb, _ in L_DOORS + R_DOORS: F.glass_door(x, yb, (x, yb) in GLASS_IN)
ox, oy = OFFICE_DOOR[0] * A, OFFICE_DOOR[1]                                    # la entrada de las oficinas: la pared de cristal, cortada de arriba abajo
F.obj.paste((0, 0, 0, 0), (ox, (oy - 2) * A, ox + 2 * A, (oy + 1) * A + 6))     #   (sin dintel; tampoco su sombra en el suelo) y rematada a cada lado
for ex in (ox - 3, ox + 2 * A):                                                 #   con un montante de acero, de la tapa al pie
    R(ex, (oy - 2) * A, ex + 3, (oy + 1) * A, "#46585f"); R(ex + (2 if ex < ox else 0), (oy - 2) * A, ex + (3 if ex < ox else 1), (oy + 1) * A, "#6b7f87")
F.blocked -= door_cells(OFFICE_DOOR)
F.lift(LIFT, 13, 1)                                                             # ascensor (en el B1 se ilumina B1)
F.caps(CAPS)
# lo alto de cada tabique, a la altura de la cara del muro del fondo de su sala (o de la pared de cristal): se pisa por detras como el resto
# del muro (tapado, con su prioridad); solo bloquea el pie
TOPS = {(x, y) for xs, rooms in ((9, LEFT), (28, RIGHT)) for a, _, _ in rooms for x in [xs] for y in range(a - SH if a > 20 else 17, a - 1)}
F.blocked -= TOPS; F.behind |= TOPS
R(2 * A, 49 * A + 2, 36 * A, 50 * A, "#262d33")
Room.plaque(F, DOOR5[0] * A + A - 4, (DOOR5[1] - 2) * A + 3, DOOR5[2]); F.reader((DOOR5[0] + 2) * A + 2, (DOOR5[1] + 1) * A - 27)
for x, yb, lv in L_DOORS + R_DOORS: F.reader((x + 1) * A + 2, (yb + 1) * A - 27)
# lamparas de pared del pasillo elegante (MGS1: apliques con luz azulada) y la luz que echan sobre la madera
LAMPS = [int(door_cx(d)) + k for d in (MEN_DOOR, WOMEN_DOOR) for k in (-32, 32)] + [(LIFT[0] + 1) * A + d for d in (-40, 40)]   # (a los lados de
for cx in LAMPS:                                                                                                                                 #   cada puerta)
    X, Y = cx - 4, 11 * A + 10
    R(X - 4, Y - 6, X + 12, Y + 14, (150, 210, 220, 40)); R(X - 2, Y - 3, X + 10, Y + 10, (150, 210, 220, 50))
    R(X, Y, X + 8, Y + 8, "#cfeef0"); R(X, Y, X + 8, Y + 1, "#f2fbfb"); R(X, Y + 7, X + 8, Y + 8, "#7fb3b8"); R(X + 2, Y + 8, X + 6, Y + 10, "#4a3628")
# rotulos de los aseos sobre sus puertas
LETTERS = {"M": ("1100011", "1110111", "1111111", "1101011", "1100011", "1100011"),   # (en negrita: trazos de 2)
           "W": ("1100011", "1100011", "1101011", "1111111", "1110111", "1100011")}
for d, ch, lbl in ((MEN_DOOR, "M", "#4f76a3"), (WOMEN_DOOR, "W", "#a3505f")):   # (M y W, como en el original)
    X, Y = int(door_cx(d)) - 6, (d[1] - 2) * A + 2
    R(X - 1, Y - 1, X + 14, Y + 9, "#2a3137"); R(X, Y, X + 13, Y + 8, "#d6d8d0")
    for r_, row in enumerate(LETTERS[ch]):
        for c_, bit in enumerate(row):
            if bit == "1": R(X + 3 + c_, Y + 1 + r_, X + 4 + c_, Y + 2 + r_, lbl)

# =============================== OBJETOS ===============================
def put(x, y, w, img):                                                            # mueble de Blanco/Negro de pie (ya trae su sombra): ocupa w x 2 casillas desde (x, y)
    F.obj.alpha_composite(img, (x * A + (w * A - img.width) // 2, (y + 2) * A - img.height))
    F.block(x, y, w, 2); F.high |= {(x + i, y - 1) for i in range(w)}
def books(x, y, n): [put(x + i, y, 1, bw_bookshelf()) for i in range(n)]        # librerias negras
def cabinet(x, y): put(x, y, 2, bw_cabinet())                                    # armario gris de baldas con cajas
# aseos: vateres contra el fondo y lavamanos colgados del muro
def partition(x, y0, y1):                                                         # mampara entre vateres (de una casilla de alto, vista desde arriba): el canto de
    X = x * A + 6; T, B = y0 * A - A, (y1 + 1) * A - A                            #   arriba claro, del muro hasta su punta, y la punta de frente, en sombra
    R(X, T, X + 4, B, "#8a6a50"); R(X, T, X + 1, B, "#a5856a"); R(X + 3, T, X + 4, B, "#5e4636")   # (de madera, como los muros)
    for k, yy in enumerate(range(B, B + A)): R(X, yy, X + 4, yy + 1, lerp("#7a5c44", "#5a4232", k / (A - 1)))
    R(X + 4, T + 4, X + 7, B + A, (8, 12, 22, 70)); F.shadow(X, B + A, X + 4, 4)                      # su sombra, a la derecha y abajo
    F.block(x, y0, 1, y1 - y0 + 1)
for x in (2, 4, 6): F.toilet(x, 5)                                              # cada vater en su cubiculo; el de senoras, al reves
for x in (35, 33, 31): F.toilet(x, 5)                                           #   (el lavamanos a la izquierda: las escenas de Meryl)
for x in (3, 5, 7, 34, 32, 30): partition(x, 5, 6)
def mirror(x, y):                                                                 # espejo en la pared, encima de un lavabo (y: su fila): marco de acero y el cristal
    X0, X1, Y0, Y1 = x * A + 2, (x + 1) * A - 2, y * A - 37, y * A - 22           #   azulado, mas claro arriba, con un reflejo en diagonal y su sombra en la pared
    R(X0, Y0, X1, Y1, "#5f6b70"); R(X0, Y0, X1, Y0 + 1, "#8b979c")
    for k, yy in enumerate(range(Y0 + 1, Y1 - 1)): R(X0 + 1, yy, X1 - 1, yy + 1, lerp("#b7cdd3", "#7f9aa3", k / (Y1 - Y0 - 3)))
    for k in range(4): R(X0 + 3 + k, Y0 + 6 - k, X0 + 4 + k, Y0 + 7 - k, "#dbe8ec")
    R(X0, Y1, X1, Y1 + 2, (8, 12, 22, 60))
for y in (8, 9, 10): F.urinal(2, y)                                               # urinarios en la pared izquierda del de caballeros (MGS1)
bw_counter(F, cells(35, 8, 35, 10))                                             # y en el de senoras, el tocador: una mesa larga contra la pared derecha
for y in (8, 9, 10):                                                            #   con tres sillas blancas de Blanco/Negro delante, mirandola
    ch = bw_chair(); F.obj.alpha_composite(ch, (34 * A + (A - ch.width) // 2, (y + 1) * A - ch.height)); F.block(34, y, 1, 1)
for x in (9, 10, 11, 26, 27, 28): mirror(x, 5); F.sink(x, 5)                      # tres lavabos de pie en cada aseo, en la esquina, con su espejo
# oficinas (MGS1): en medio, cuatro mesas esquineras en L (los mostradores de Blanco/Negro), en las esquinas de un cuadro, y la isla de
# impresoras en el centro
for desk in (cells(13, 25, 16, 26) | cells(13, 27, 14, 30), cells(21, 25, 24, 26) | cells(23, 27, 24, 30),   # arriba (el brazo hacia abajo)
             cells(13, 34, 14, 37) | cells(13, 38, 16, 39), cells(23, 34, 24, 37) | cells(21, 38, 24, 39)):  # y abajo (hacia arriba)
    bw_counter(F, desk)
F.obj.alpha_composite(fr_pc(), (15 * A + 3, 25 * A - 8)); F.obj.alpha_composite(fr_clipboard(), (23 * A + 2, 26 * A - 4))
F.obj.alpha_composite(fr_clipboard(), (13 * A + 2, 34 * A - 4))
F.high |= {(x, 24) for x in range(13, 17)}
# la isla del centro: el mostrador blanco en vertical (4x4, centrado entre las mesas), con un monitor de tubo de lado (mirando a la isla) y papeles
bw_counter(F, cells(17, 30, 20, 33))
crt = fr_crt_side(); F.obj.alpha_composite(crt, (20 * A + (A - crt.width) // 2, 33 * A + 2 - crt.height)); F.high.add((20, 31))
for (px, py), k in (((17 * A + 4, 30 * A + 3), 0), ((19 * A + 2, 30 * A + 6), 3), ((18 * A + 6, 31 * A + 6), 2), ((17 * A + 2, 32 * A + 4), 1), ((18 * A + 9, 32 * A + 8), 3)):
    F.obj.alpha_composite(bw_paper(k), (px, py))
books(30, 19, 3); cabinet(10, 19)                           # (la de la derecha, en el minipasillo de encima de la sala de nivel 3, como en MGS1)
# salas
def corner_desk(x0, x1, y0, arm, left=False, dark=False):                                    # mesa esquinera en L (los mostradores blancos del centro) en una esquina de arriba de
    xa = x0 if left else x1                                                      #   una sala: un tramo contra el fondo y el brazo bajando por la pared (left: la izquierda);
    bw_counter(F, cells(x0, y0, x1, y0 + 1) | cells(xa, y0 + 2, xa, y0 + 1 + arm))   # en el brazo, el portatil de Blanco/Negro (gris, de lado, abierto hacia la sala)
    lp = bw_laptop((2 if dark else 0) + (0 if left else 1))                      # (dark: el azul oscuro)
    F.obj.alpha_composite(lp, (xa * A + (A - lp.width) // 2, (y0 + 2) * A + 12 - lp.height))
Room.steel_boxes(F, 7, 19, 2); corner_desk(2, 4, 20, 2, left=True)                   # nivel 4: caja de carton B y racion
books(7, 29, 2); corner_desk(2, 4, 30, 2, left=True, dark=True)                          # nivel 6: medicina
Room.steel_boxes(F, 29, 23, 3, 3); corner_desk(33, 35, 24, 2, dark=True)             # nivel 3: municion y el Electrizador (el maletin, un evento)
cabinet(29, 33); corner_desk(33, 35, 34, 2); Room.steel_boxes(F, 32, 42, 3, 3)   # nivel 5: municion y racion
# papeles de Blanco/Negro por las mesas, como en MGS1 (sueltos, escritos y doblados): en las cuatro mesas esquineras del centro y en las de las salas
# (siempre sobre la tapa: en la ultima fila de un tramo, la parte de abajo es el frente)
PAPERS = [((13, 26), 2, 4, 3), ((14, 28), 3, 3, 2), ((21, 25), 0, 2, 2), ((23, 28), 3, 5, 1), ((24, 29), 2, 2, 6),   # (casilla, tipo, dx, dy)
          ((14, 36), 0, 1, 2), ((15, 38), 3, 4, 3), ((21, 38), 1, 3, 2), ((23, 35), 2, 3, 1), ((24, 37), 3, 4, 4),
          ((3, 20), 0, 2, 2), ((4, 20), 3, 3, 6), ((3, 30), 3, 4, 2), ((4, 30), 2, 1, 6),
          ((33, 24), 1, 2, 2), ((34, 24), 3, 5, 6), ((33, 34), 2, 3, 2), ((34, 34), 0, 1, 6)]
for (x, y), k, dx, dy in PAPERS: F.obj.alpha_composite(bw_paper(k), (x * A + dx, y * A + dy))
# nivel 5 de la izquierda: el punto de descanso (el PC de los Centros Pokemon en la esquina, el catre y una estanteria)
pcs = bw_pc(); PCX, PCY = 2, 40
F.shadow(PCX * A + 2, (PCY + 1) * A - 3, (PCX + 1) * A - 2, 3); F.obj.alpha_composite(pcs, (PCX * A + (A - pcs.width) // 2, (PCY + 1) * A - 1 - pcs.height))
F.block(PCX, PCY, 1, 1); F.high.add((PCX, PCY - 1))
F.cot(2, 43); cabinet(7, 39)

# =============================== GUARDAR ===============================
CABIN = cells(LIFT[0] - 1, CAB_Y0 + 1, LIFT[1] + 1, CAB_Y0 + 2) | cells(LIFT[0], CAB_Y0 + 3, LIFT[1], CAB_Y0 + 4)
CAB_RECT = cells(CAB_X0, CAB_Y0, CAB_X0 + 5, CAB_Y0 + 4)
for st in (F.behind, F.cap_cells, F.lintels, F.lintel_sides, F.high): st -= CAB_RECT
FLOOR = TOPS | MEN | WOMEN | CORR5 | HALL | OFFICE | set().union(*L_ROOMS, *R_ROOMS, *LANES) | FACE_DOOR_CELLS | BEHIND | GLASS_BASE
WALK = ((FLOOR - F.blocked) | FACE_DOOR_CELLS) | CABIN
seen, todo = set(), [(LIFT[0], 14)]                                              # comprobacion: desde el ascensor se llega a todo (con las puertas abiertas)
while todo:
    c = todo.pop()
    if c in seen or c not in WALK: continue
    seen.add(c); todo += [(c[0] + dx, c[1] + dy) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))]
assert seen == WALK, f"casillas sueltas: {sorted(WALK - seen)}"
F.shadow(23 * A + 1, 21 * A - 1, 27 * A - 1)                                      # la de las cuatro taquillas de la fila 20 (almacen_b1_events.rb)
n = F.save("almacen_b1", "Shadow Moses Nuke B1", WALK)
pts = {"lift": [(x, 13) for x in LIFT], "lift_arrive": [(x, 14) for x in LIFT],
       "doors": {"door5": list(DOOR5), "men": list(MEN_DOOR), "women": list(WOMEN_DOOR), "office": list(OFFICE_DOOR)},
       "glass": [[d[0], d[1], d[2], (d[0], d[1]) in GLASS_IN] for d in L_DOORS + R_DOORS], "pc": [PCX, PCY], "cot": [2, 43]}
json.dump(pts, open(OUT + "almacen_b1_points.json", "w"))
print(f"almacen B1: {n} tiles; {len(WALK)} casillas transitables")
# vista para el autor en cada cambio: el original (VGCartography) al lado del nuestro, a la misma altura
from PIL import Image
o = Image.open("work/capturas/b1o_original.png").convert("RGB"); m = Image.open(OUT + "almacen_b1_preview.png").convert("RGB")
HH = 1200; o = o.resize((o.width * HH // o.height, HH), Image.LANCZOS); m = m.resize((m.width * HH // m.height, HH), Image.LANCZOS)
cmp_ = Image.new("RGB", (o.width + m.width + 20, HH), (255, 255, 255)); cmp_.paste(o, (0, 0)); cmp_.paste(m, (o.width + 20, 0))
cmp_.save("work/capturas/b1o_original_vs_nuestro.png"); m.save("work/capturas/b1o_mapa.png")
