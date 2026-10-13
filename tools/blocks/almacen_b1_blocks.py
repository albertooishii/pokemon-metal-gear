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
from sotano import Floor, OUT, A, hexc, lerp, ramp, periodic, cells, WCF
from hangar_rooms import Room
from paintlib import dither_levels, rng
from fr_muebles import bw_pc, bw_counter, fr_pc, fr_clipboard

W, H = 38, 47
F = Floor(W, H); R = F.R

# =============================== PLANO ===============================
LIFT = (18, 19)                                                                 # ascensor: cabina x0 = 16, y0 = 6 (ascensor.rb)
CAB_X0, CAB_Y0 = LIFT[0] - 2, 6
MEN, WOMEN = cells(2, 5, 9, 9), cells(28, 5, 35, 9)                             # aseos (las dos ultimas filas, detras de su muro de delante)
CORR5 = cells(11, 5, 14, 10)                                                    # pasillo a la puerta de nivel 5 (sala del Comandante), abierto al pasillo
HALL = cells(2, 11, 35, 13)                                                     # pasillo elegante
OFFICE = cells(10, 17, 27, 44)                                                  # oficinas (moqueta)
SH = 2                                                                          # alto de los muros de las salas (como en el B2)
LX, RX = (2, 8), (29, 35)                                                       # columnas de salas (el tabique, en x 9 y x 28)
# salas: (primera fila de suelo, ultima, pie del muro de delante o None); el muro del fondo de la primera es el de cristal de las oficinas
LEFT = [(17, 20, 22), (27, 30, 32), (37, 44, None)]                             # 4, 6 y 5 (descanso)
RIGHT = [(17, 22, 24), (29, 44, None)]                                          # 3 (Electrizador) y 5
L_LANES, R_LANES = [(23, 24), (33, 34)], [(25, 26)]                             # minipasillos, abiertos a las oficinas
DOOR5 = (12, 4, 5)                                                              # puerta de nivel 5 (x, pie, nivel): a otro mapa
MEN_DOOR, WOMEN_DOOR, OFFICE_DOOR = (6, 10, 0), (30, 10, 0), (18, 16, 0)         # aseos y entrada de las oficinas (sin tarjeta)
L_DOORS = [(5, 22, 4), (5, 26, 6), (5, 36, 5)]                                  # de cristal (x, pie, nivel): hacia abajo / hacia arriba
R_DOORS = [(32, 24, 3), (32, 28, 5)]
GLASS_IN = {(5, 26), (5, 36), (32, 28)}                                         # (las del muro del fondo de su sala: vistas desde dentro)
FACE_DOORS = [DOOR5, MEN_DOOR, WOMEN_DOOR, OFFICE_DOOR]
def room_floor(xs, a, b): return cells(xs[0], a, xs[1], b)
L_ROOMS = [room_floor(LX, a, b) for a, b, _ in LEFT]
R_ROOMS = [room_floor(RX, a, b) for a, b, _ in RIGHT]
LANES = [cells(2, a, 9, b) for a, b in L_LANES] + [cells(28, a, 35, b) for a, b in R_LANES]
GLASS = {(d[0], d[1]) for d in L_DOORS + R_DOORS}
def door_cells(d): return {(d[0] + i, d[1] - k) for i in range(2) for k in range(3)}
FACE_DOOR_CELLS = set().union(*(door_cells(d) for d in FACE_DOORS)) | {(x, yb - k) for x, yb in GLASS for k in range(2)}

# =============================== SUELOS ===============================
# pasillo elegante: baldosas grandes pulidas (2x2 casillas) con brillo; oficinas y sus salas: moqueta azul apagada
TILE = ramp("#55615c", "#59655f", "#5d6963", "#616d67")[dither_levels(0.3 + periodic(64, 501, ((12, 1.0), (4, 0.3))) * 0.4, 4, 0.25)].copy()
for g in (0, 32):
    TILE[:, g] = hexc("#414c47"); TILE[g, :] = hexc("#414c47"); TILE[1:, g + 1] = hexc("#6f7b75"); TILE[g + 1, 1:] = hexc("#6f7b75")
for k in range(10):                                                             # brillo en diagonal (pulido)
    for j in range(3): TILE[(6 + k + j) % 64, (20 - k) % 64] = hexc("#6c7872")
CARPET = ramp("#3a4258", "#3d455c", "#404860", "#434b63")[dither_levels(0.35 + periodic(64, 502, ((3, 1.0), (1.2, 0.6))) * 0.5, 4, 0.4)].copy()
cr = rng(503).random((64, 64)); CARPET[cr > 0.992] = hexc("#4b5470")
chk = (np.add.outer(np.arange(64) // 32, np.arange(64) // 32) % 2 == 1)        # placas de moqueta de 2x2 casillas, claras y oscuras alternadas (como en MGS1)
CARPET[chk] = (CARPET[chk].astype(int) - 9).clip(0, 255).astype(np.uint8)
F.paint(HALL | CORR5 | door_cells(OFFICE_DOOR) | cells(2, 14, 35, 16), TILE)  # (tambien bajo la pared de cristal, que deja verlo)                          # (por la puerta 5, oscuro: da a otro mapa)
F.paint(MEN | WOMEN | door_cells(MEN_DOOR) | door_cells(WOMEN_DOOR), WCF)
F.paint(OFFICE | set().union(*LANES, *L_ROOMS, *R_ROOMS) | cells(2, 43, 35, 44) | {(x, yb - k) for x, yb in GLASS for k in range(2)}, CARPET)   # (las salas, tambien enmoquetadas)

# =============================== MUROS ===============================
FACES = [(2, 9, 4, "tile", False), (28, 35, 4, "tile", False), (11, 14, 4, "wood", False),   # fondo de los aseos y del pasillo de la puerta 5
         (2, 9, 10, "wood", True), (15, 27, 10, "wood", True), (28, 35, 10, "wood", True),     # muro del pasillo elegante (con el ascensor)
         (2, 35, 16, "glass", True),                                                            # pared de las oficinas: cristal de pared a pared
         (2, 35, 45, "lab", True)]                                                               # muro de abajo
for (a, b, f), xs in [(r, LX) for r in LEFT] + [(r, RX) for r in RIGHT]:
    x0, x1 = (xs[0], xs[1] + 1) if xs == LX else (xs[0] - 1, xs[1])            # (con el tabique)
    if a > 17: FACES.append((x0, x1, a - 1, "lab", True, SH))                   # el muro del fondo de cada sala (el de la primera, el de cristal)
    if f: FACES.append((x0, x1, f, "lab", True, SH))                            # y el de delante
BEHIND = cells(2, 8, 9, 9) | cells(28, 8, 35, 9) | cells(2, 43, 35, 44) | set().union(*(cells(*((LX[0], f - 1, LX[1] + 1, f - 1) if xs == LX else (RX[0] - 1, f - 1, RX[1], f - 1))) for xs, rooms in ((LX, LEFT), (RX, RIGHT)) for _, _, f in rooms if f))
CAPS = [(0, 1, 0, H - 1), (36, 37, 0, H - 1), (2, 35, 0, 1),                   # muros de fuera
        (10, 10, 2, 10), (15, 27, 2, 7)]        # entre los aseos, el pasillo de la puerta 5 y el ascensor
CAPS += [(9, 9, a - SH if a > 17 else 14, f or 42) for a, _, f in LEFT] + [(28, 28, a - SH if a > 17 else 14, f or 42) for a, _, f in RIGHT]   # (los de arriba suben sobre la pared de cristal)   # tabiques de las salas (los minipasillos, abiertos)
for a_, b_, yb, _, top, *rw in FACES:                                            # techo sobre los fondos sin tapa
    rows = rw[0] if rw else 3
    if not top: R(a_ * A, (yb - rows) * A, (b_ + 1) * A, (yb - rows + 1) * A, "#151a1f"); R(a_ * A, (yb - rows + 1) * A - 2, (b_ + 1) * A, (yb - rows + 1) * A, "#2a3137")
F.walls(FACES, BEHIND)
F.door_gaps([(d[0] + i, d[1]) for d in FACE_DOORS for i in range(2)])
for d in FACE_DOORS:                                                            # puertas de dos de ancho: un solo marco (sin el poste del medio)
    F.obj.paste((0, 0, 0, 0), ((d[0] + 1) * A - 3, (d[1] - 1) * A + 2, (d[0] + 1) * A + 1, (d[1] + 1) * A - 2))
for x, yb, _ in L_DOORS + R_DOORS: F.glass_door(x, yb, (x, yb) in GLASS_IN)
F.lift(LIFT, 10, 1)                                                             # ascensor (en el B1 se ilumina B1)
F.caps(CAPS)
R(2 * A, 46 * A + 2, 36 * A, 47 * A, "#262d33")
Room.plaque(F, DOOR5[0] * A + A - 4, (DOOR5[1] - 2) * A + 3, DOOR5[2]); F.reader((DOOR5[0] + 2) * A + 2, (DOOR5[1] + 1) * A - 27)
for x, yb, lv in L_DOORS + R_DOORS: F.reader((x + 1) * A + 2, (yb + 1) * A - 27)
# lamparas de pared del pasillo elegante (MGS1: apliques con luz azulada) y la luz que echan sobre la madera
LAMPS = [c for x, _, _ in (MEN_DOOR, WOMEN_DOOR) for c in ((x + 1) * A - 40, (x + 1) * A + 40)] + [(LIFT[0] + 1) * A + d for d in (-56, 56)]   # (a los lados de
for cx in LAMPS:                                                                                                                                 #   cada puerta)
    X, Y = cx - 4, 8 * A + 10
    R(X - 4, Y - 6, X + 12, Y + 14, (150, 210, 220, 40)); R(X - 2, Y - 3, X + 10, Y + 10, (150, 210, 220, 50))
    R(X, Y, X + 8, Y + 8, "#cfeef0"); R(X, Y, X + 8, Y + 1, "#f2fbfb"); R(X, Y + 7, X + 8, Y + 8, "#7fb3b8"); R(X + 2, Y + 8, X + 6, Y + 10, "#4a3628")
# rotulos de los aseos sobre sus puertas
for (x, yb, _), lbl in ((MEN_DOOR, "#5b84b0"), (WOMEN_DOOR, "#b05b6a")):
    X, Y = x * A + A - 6, (yb - 2) * A + 2
    R(X - 1, Y - 1, X + 13, Y + 9, "#2a3137"); R(X, Y, X + 12, Y + 8, "#d6d8d0"); R(X + 4, Y + 1, X + 8, Y + 7, lbl)

# =============================== OBJETOS ===============================
def shelf(x, y, goods="ammo", w=2): Room.shelf(F, x, y, w, rows=1, rise=32, goods=goods)
# aseos: vateres contra el fondo y lavamanos colgados del muro
def partition(x, y0, y1, c=("#b9bfb6", "#d6dbd2", "#8f968d", "#9aa198", "#767d74")):   # mampara (de una casilla de alto, vista desde arriba): el canto de
    X = x * A + 6; T, B = y0 * A - A, (y1 + 1) * A - A                            #   arriba claro, del muro hasta su punta, y la punta de frente, en sombra
    R(X, T, X + 4, B, c[0]); R(X, T, X + 1, B, c[1]); R(X + 3, T, X + 4, B, c[2])
    for k, yy in enumerate(range(B, B + A)): R(X, yy, X + 4, yy + 1, lerp(c[3], c[4], k / (A - 1)))
    R(X + 4, T + 4, X + 7, B + A, (8, 12, 22, 70)); F.shadow(X, B + A, X + 4, 4)                      # su sombra, a la derecha y abajo
    F.block(x, y0, 1, y1 - y0 + 1)
for x in (2, 4, 6): F.toilet(x, 5)                                              # cada vater en su cubiculo; el de senoras, al reves
for x in (35, 33, 31): F.toilet(x, 5)                                           #   (el lavamanos a la izquierda: las escenas de Meryl)
for x in (3, 5, 7, 34, 32, 30): partition(x, 5, 6)
F.sink(8, 3); F.sink(28, 3)
# oficinas (MGS1): en medio, el cubiculo de mamparas bajas con una entrada arriba y otra abajo; dentro, dos mesas esquineras en L (los
# mostradores de Blanco/Negro), la isla con las maquinas debajo y dos armaritos
CUB = (12, 21, 25, 39)                                                          # x0, y0, x1, y1 (las mamparas); entradas en x 17-20
PART = ("#8d959b", "#b3bbc0", "#5f676d", "#7d858b", "#5a6268")                  # (mampara de oficina: gris)
def panel(x0, x1, y):                                                           # mampara horizontal baja, de frente: canto oscuro, panel gris con juntas y zocalo
    X0, X1, Y0 = x0 * A, (x1 + 1) * A, y * A - 4
    R(X0, Y0, X1, Y0 + 3, "#4a5258"); R(X0, Y0, X1, Y0 + 1, "#6e777d")
    for k, yy in enumerate(range(Y0 + 3, Y0 + 17)): R(X0, yy, X1, yy + 1, lerp("#a3abb0", "#848c91", k / 13))
    for xx in range(X0, X1, A): R(xx, Y0 + 4, xx + 1, Y0 + 16, "#747c81")
    R(X0, Y0 + 17, X1, Y0 + 20, "#4a5258"); F.shadow(X0, Y0 + 20, X1, 4)
    F.block(x0, y, x1 - x0 + 1, 1)
def side_panel(X, y0, y1):                                                      # mampara de un lado, vista desde arriba: su canto oscuro, de una a otra
    R(X, y0 * A - 4, X + 4, y1 * A - 1, "#4a5258"); R(X + 1, y0 * A - 4, X + 2, y1 * A - 1, "#6e777d")   #   (sombra a la derecha)
    R(X + 4, y0 * A, X + 6, y1 * A - 1, (8, 12, 22, 60))
cx0, cy0, cx1, cy1 = CUB
for a, b in ((cx0, 16), (21, cx1)): panel(a, b, cy0); panel(a, b, cy1)
side_panel(cx0 * A, cy0, cy1); side_panel((cx1 + 1) * A - 4, cy0, cy1)
F.block(cx0, cy0, 1, cy1 - cy0 + 1); F.block(cx1, cy0, 1, cy1 - cy0 + 1)
L1 = cells(13, 22, 16, 23) | cells(13, 24, 14, 27); L2 = cells(21, 22, 24, 23) | cells(23, 24, 24, 27)   # mesas esquineras
bw_counter(F, L1); bw_counter(F, L2)
F.obj.alpha_composite(fr_pc(), (13 * A + 3, 22 * A - 8)); F.obj.alpha_composite(fr_clipboard(), (23 * A + 2, 23 * A - 4))
F.high |= {(x, 21) for x in range(13, 17)}
bw_counter(F, cells(16, 29, 21, 30))                                           # la isla: impresoras y papeles
for px in range(16 * A + 9, 22 * A - 18, 30):                                    # (repartidas)
    R(px, 29 * A + 2, px + 18, 29 * A + 14, "#c9cbc0"); R(px, 29 * A + 2, px + 18, 29 * A + 3, "#e1e2d8"); R(px + 3, 29 * A + 6, px + 15, 29 * A + 8, "#3a3f3c")
    R(px + 4, 29 * A - 2, px + 14, 29 * A + 2, "#f0eee4"); R(px, 29 * A + 14, px + 18, 29 * A + 16, (8, 12, 22, 60))
F.high |= {(x, 28) for x in range(16, 22)}
bw_counter(F, cells(13, 36, 14, 37)); bw_counter(F, cells(23, 36, 24, 37))   # armaritos
shelf(24, 17, "shells", 3); shelf(10, 17, "ammo", 3)
# salas
Room.steel_boxes(F, 2, 17, 2); shelf(6, 17, "ammo")                             # nivel 4: caja de carton B y racion
shelf(2, 27, "shells"); Room.desk(F, 6, 29, 3, "pc")                            # nivel 6: medicina
Room.steel_boxes(F, 29, 17, 3, 3); shelf(33, 17, "ammo")                        # nivel 3: municion y el Electrizador (el maletin, un evento)
shelf(29, 29, "ammo"); shelf(34, 29, "shells"); Room.steel_boxes(F, 29, 40, 3, 3)   # nivel 5: municion y racion
# nivel 5 de la izquierda: el punto de descanso (el PC de los Centros Pokemon en la esquina, el catre y una estanteria)
pcs = bw_pc(); PCX, PCY = 2, 37
F.shadow(PCX * A + 2, (PCY + 1) * A - 3, (PCX + 1) * A - 2, 3); F.obj.alpha_composite(pcs, (PCX * A + (A - pcs.width) // 2, (PCY + 1) * A - 1 - pcs.height))
F.block(PCX, PCY, 1, 1); F.high.add((PCX, PCY - 1))
F.cot(2, 40); shelf(7, 37, "ammo")

# =============================== GUARDAR ===============================
CABIN = cells(LIFT[0] - 1, CAB_Y0 + 1, LIFT[1] + 1, CAB_Y0 + 2) | cells(LIFT[0], CAB_Y0 + 3, LIFT[1], CAB_Y0 + 4)
CAB_RECT = cells(CAB_X0, CAB_Y0, CAB_X0 + 5, CAB_Y0 + 4)
for st in (F.behind, F.cap_cells, F.lintels, F.lintel_sides, F.high): st -= CAB_RECT
FLOOR = MEN | WOMEN | CORR5 | HALL | OFFICE | set().union(*L_ROOMS, *R_ROOMS, *LANES) | FACE_DOOR_CELLS | BEHIND
WALK = ((FLOOR - F.blocked) | FACE_DOOR_CELLS) | CABIN
seen, todo = set(), [(LIFT[0], 11)]                                              # comprobacion: desde el ascensor se llega a todo (con las puertas abiertas)
while todo:
    c = todo.pop()
    if c in seen or c not in WALK: continue
    seen.add(c); todo += [(c[0] + dx, c[1] + dy) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))]
assert seen == WALK, f"casillas sueltas: {sorted(WALK - seen)}"
n = F.save("almacen_b1", "Shadow Moses Nuke B1", WALK)
pts = {"lift": [(x, 10) for x in LIFT], "lift_arrive": [(x, 11) for x in LIFT],
       "doors": {"door5": list(DOOR5), "men": list(MEN_DOOR), "women": list(WOMEN_DOOR), "office": list(OFFICE_DOOR)},
       "glass": [[d[0], d[1], d[2], (d[0], d[1]) in GLASS_IN] for d in L_DOORS + R_DOORS], "pc": [PCX, PCY], "cot": [2, 40]}
json.dump(pts, open(OUT + "almacen_b1_points.json", "w"))
print(f"almacen B1: {n} tiles; {len(WALK)} casillas transitables")
# vista para el autor en cada cambio: el original (VGCartography) al lado del nuestro, a la misma altura
from PIL import Image
o = Image.open("work/capturas/b1o_original.png").convert("RGB"); m = Image.open(OUT + "almacen_b1_preview.png").convert("RGB")
HH = 1200; o = o.resize((o.width * HH // o.height, HH), Image.LANCZOS); m = m.resize((m.width * HH // m.height, HH), Image.LANCZOS)
cmp_ = Image.new("RGB", (o.width + m.width + 20, HH), (255, 255, 255)); cmp_.paste(o, (0, 0)); cmp_.paste(m, (o.width + 20, 0))
cmp_.save("work/capturas/b1o_original_vs_nuestro.png"); m.save("work/capturas/b1o_mapa.png")
