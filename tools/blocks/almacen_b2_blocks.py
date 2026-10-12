#!/usr/bin/env python3
"""Almacen de cabezas nucleares, sotano B2 (el laboratorio, MGS1 cap. 8), con los bloques de los sotanos (sotano.py); plano
work/capturas/b2_plano.png (work/planos/b2_plano.py). Solo el escenario (los eventos, mas adelante):
  - Ascensor arriba (cabina x0 = 27, y0 = 5: ascensor.rb) y, bajo el, la camara estanca (sin gas) con la puerta del gas.
  - Pasillo electrificado de rejilla (4 de ancho) con las salas de arma y equipo a los lados (cuatro a la izquierda, tres
    a la derecha; sus puertas dan a la sala de oficinas y al pasillo) y, abajo, el pasillo en T que va a la izquierda
    (sala de oficinas, con la sala de la llave de alto voltaje al fondo) y a la derecha (puerta del laboratorio de Hal,
    camara estanca, sala y el pasillo de los soldados muertos que acaba en la puerta de nivel 4 del laboratorio).
Salida en work/blocks/: tileset, almacen_b2_blocks.json, almacen_b2_points.json y vista previa.
Uso: python3 tools/blocks/almacen_b2_blocks.py"""
import sys, json
sys.path.insert(0, "tools/blocks"); sys.path.insert(0, "tools")
import numpy as np
from PIL import Image, ImageDraw
from sotano import Floor, OUT, A, hexc, lerp, ramp, periodic, cells, SLAB
from hangar_rooms import Room, GRATE
from paintlib import dither_levels, rng

W, H = 60, 52
F = Floor(W, H); R = F.R

# =============================== PLANO ===============================
LIFT = (29, 30)                                                                 # ascensor: cabina x0 = 27, y0 = 5 (ascensor.rb)
CAB_X0, CAB_Y0 = LIFT[0] - 2, 5
AIR_X = (25, 34)                                                                # camara estanca: suelo x 25-34, filas 10-15
GAS_DOOR = [(29, 16), (30, 16)]                                                 # la puerta del gas (al pasillo), en su muro de abajo
SW_X, SW_DOOR = (10, 15), [(12, 16), (13, 16)]                                  # sala de la llave de alto voltaje (detras del muro norte de la sala)
CORR = cells(28, 17, 31, 45)                                                    # pasillo electrificado (x 28-31)
HALL_FLOOR = cells(2, 17, 18, 45) | cells(2, 46, 14, 50)                        # sala de oficinas (el laboratorio de la izquierda)
STRIP = cells(15, 46, 46, 48)                                                   # pasillo de abajo, en T con el de arriba
L_T = [17, 24, 31, 38]                                                          # salas de la izquierda: arriba de cada una (su muro del fondo, 3 filas)
R_T = [17, 26, 35]                                                              # salas de la derecha
L_GAPS = [(21, 22), (28, 29), (35, 36), (41, 42)]                               # puertas (a la sala de oficinas): filas de cada hueco, en el muro x = 19
R_GAPS = [(22, 23), (31, 32), (40, 41)]                                         # puertas (al pasillo): filas, en el muro x = 32-33
L_LV, R_LV = [4, 4, 4, 6], [1, 4, 3]                                            # nivel de tarjeta de cada puerta (a revisar con el autor)
HAL_GAP, SALA_GAP = [(47, 46), (47, 47)], [(52, 46), (52, 47)]                  # puerta del laboratorio de Hal (a la camara estanca 2) y a la sala
AIR2, SALA = cells(48, 44, 51, 50), cells(53, 38, 57, 50)                       # camara estanca de Hal (sin gas) y la sala de detras
SALA_DOOR, LAB_DOOR = [(55, 37), (56, 37)], [(55, 13), (56, 13)]                # puerta de nivel 3 (al pasillo de los muertos) y la de nivel 4 (al laboratorio)
DEAD = cells(54, 14, 57, 34)                                                    # pasillo de los soldados muertos
CHAFF = cells(47, 17, 52, 22); CHAFF_GAP = [(53, 18), (53, 19)]                 # sala de la chaff (nivel 4), con su puerta al pasillo de los muertos

def gap_rows(gaps): return {r for g in gaps for r in range(g[0], g[1] + 1)}
L_DOOR_CELLS = {(19, r) for g in L_GAPS for r in range(g[0], g[1] + 1)}
R_DOOR_CELLS = {(x, r) for g in R_GAPS for x in (32, 33) for r in range(g[0], g[1] + 1)}
SIDE_DOOR_CELLS = L_DOOR_CELLS | R_DOOR_CELLS | set(HAL_GAP) | set(SALA_GAP) | set(CHAFF_GAP)
FACE_DOOR_CELLS = {(x, yb - k) for x, yb in GAS_DOOR + SW_DOOR + SALA_DOOR + LAB_DOOR for k in range(3)}
L_ROOMS = [cells(20, T + 3, 25, T + 6) for T in L_T]
R_ROOMS = [cells(34, R_T[0] + 3, 39, R_T[0] + 8), cells(34, R_T[1] + 3, 39, R_T[1] + 8), cells(34, R_T[2] + 3, 39, 44)]
AIR_FLOOR = cells(AIR_X[0], 10, AIR_X[1], 15)
SW_FLOOR = cells(SW_X[0], 10, SW_X[1], 15)

# =============================== SUELOS ===============================
PLATE = ramp("#4a5456", "#4e585a", "#525c5e", "#566062")[dither_levels(0.3 + periodic(64, 311, ((10, 1.0), (3, 0.3))) * 0.45, 4, 0.25)].copy()
for g in (0, 32):                                                               # planchas de 2x2 casillas
    PLATE[:, g] = hexc("#3b4446"); PLATE[g, :] = hexc("#3b4446"); PLATE[1:, g + 1] = hexc("#626d6f"); PLATE[g + 1, 1:] = hexc("#626d6f")
TEAL = ramp("#36474a", "#3a4b4e", "#3e4f52", "#425356")[dither_levels(0.3 + periodic(128, 321, ((12, 1.0), (3, 0.3))) * 0.45, 4, 0.25)].copy()
tr = rng(322).random((128, 128)); TEAL[tr > 0.993] = hexc("#566a6e"); TEAL[tr < 0.008] = hexc("#2f3f42")
for g in range(0, 128, 32):                                                     # losas de 2x2 casillas
    TEAL[:, g] = hexc("#2d3c3f"); TEAL[g, :] = hexc("#2d3c3f"); TEAL[1:, g + 1] = hexc("#506468"); TEAL[g + 1, 1:] = hexc("#506468")
GRID = (GRATE * 0.78).astype(np.uint8)                                          # rejilla electrificada: la del Hangar, mas oscura

F.paint(AIR_FLOOR | {(x, y) for x, yb in GAS_DOOR for y in (yb - 2, yb - 1, yb)}, SLAB)
F.paint(HALL_FLOOR | cells(15, 49, 46, 50), TEAL)
F.paint(CORR | STRIP, GRID)
F.paint(SW_FLOOR | {(x, y) for x, yb in SW_DOOR for y in (yb - 2, yb - 1, yb)}, PLATE)
F.paint(set().union(*L_ROOMS, *R_ROOMS) | L_DOOR_CELLS | R_DOOR_CELLS | CHAFF, PLATE)
F.paint(AIR2 | SALA | DEAD | set(HAL_GAP) | set(SALA_GAP) | set(CHAFF_GAP), SLAB)
F.paint({(x, y) for x, yb in SALA_DOOR + LAB_DOOR for y in (yb - 2, yb - 1, yb)}, SLAB)

# =============================== MUROS ===============================
FACES = [(25, 34, 9, "steel", False), (24, 35, 16, "steel", True),                # camara estanca: el fondo (el ascensor) y su muro de abajo
         (10, 15, 9, "steel", False),                                           # sala de la llave: el fondo
         (2, 8, 16, "steel", False), (9, 16, 16, "steel", True), (17, 18, 16, "steel", False)]   # muro norte de la sala de oficinas
FACES += [(20, 25, T + 2, "steel", True) for T in L_T] + [(19, 27, 45, "steel", True)]           # salas de la izquierda
FACES += [(34, 39, T + 2, "steel", True) for T in R_T] + [(32, 40, 45, "steel", True)]           # salas de la derecha
FACES += [(48, 51, 43, "steel", True),                                          # camara estanca de Hal
          (53, 57, 37, "steel", True),                                          # sala (y fondo del pasillo de los muertos hasta la puerta)
          (54, 57, 13, "steel", False),                                         # fondo del pasillo de los muertos (la puerta del laboratorio)
          (47, 52, 16, "steel", False), (46, 52, 23, "steel", True),            # sala de la chaff
          (2, 57, 51, "steel", True)]                                           # muro de abajo, de lado a lado
BEHIND = (cells(25, 14, 34, 15) | cells(10, 14, 15, 15) | cells(20, 43, 25, 44) | cells(34, 43, 39, 44) | cells(2, 49, 46, 50)
          | cells(48, 49, 51, 50) | cells(53, 49, 57, 50) | cells(47, 21, 52, 22))
def pieces(x, y0, y1, gaps):                                                    # un muro vertical de x, de y0 a y1, con huecos (filas) para las puertas
    out, cur = [], y0
    for a, b in sorted(gaps):
        if a > cur: out.append((x, cur, a - 1))
        cur = b + 1
    if cur <= y1: out.append((x, cur, y1))
    return out
CAPS = [(0, 1, 0, H - 1), (58, 59, 0, H - 1),                                   # muros de fuera
        (24, 24, 7, 13), (35, 35, 7, 13),                                       # camara estanca
        (9, 9, 7, 13), (16, 16, 7, 13)]                                         # sala de la llave
CAPS += [(x, x, a, b) for x, a, b in pieces(19, 17, 42, L_GAPS)] + [(26, 27, 17, 42)]            # salas de la izquierda
CAPS += [(32, 33, a, b) for _, a, b in pieces(32, 17, 42, R_GAPS)] + [(40, 40, 17, 42)]          # salas de la derecha
CAPS += [(47, 47, 41, 45), (47, 47, 48, 48), (52, 52, 35, 45), (52, 52, 48, 48)]                 # camara estanca de Hal y su sala
CAPS += [(53, 53, a, b) for _, a, b in pieces(53, 11, 34, [(18, 19)])] + [(46, 46, 14, 20)]      # pasillo de los muertos y sala de la chaff
for a_, b_, yb, _, top in FACES:                                                 # techo sobre los fondos sin tapa (vistos desde dentro)
    if not top and yb != 16 or (yb == 16 and not top):
        R(a_ * A, (yb - 3) * A, (b_ + 1) * A, (yb - 2) * A, "#151a1f"); R(a_ * A, (yb - 2) * A - 2, (b_ + 1) * A, (yb - 2) * A, "#2a3137")
F.walls(FACES, BEHIND)
F.door_gaps(GAS_DOOR + SW_DOOR + SALA_DOOR + LAB_DOOR)
for (xa, xb), yb in (((29, 30), 16), ((12, 13), 16), ((55, 56), 37), ((55, 56), 13)):   # puertas de dos de ancho: un solo marco (sin el poste del medio)
    F.obj.paste((0, 0, 0, 0), (xb * A - 3, (yb - 1) * A + 2, xb * A + 1, (yb + 1) * A - 2))
F.lift(LIFT, 9, 2)                                                              # ascensor (en el B2 se ilumina B2)
F.caps(CAPS)
R(2 * A, 51 * A + 2, 58 * A, 52 * A, "#262d33")

# =============================== OBJETOS ===============================
def plaque(X, Y, lv):                                                           # placa amarilla con el nivel de la tarjeta (como en MGS1)
    R(X - 1, Y - 1, X + 9, Y + 9, "#2a3137"); R(X, Y, X + 8, Y + 8, "#c9b25a"); R(X, Y, X + 8, Y + 1, "#e6d48a"); R(X, Y + 7, X + 8, Y + 8, "#8f7e3c")
    for r_, row in enumerate(Room.GLYPHS[str(lv)]):
        for c_, bit in enumerate(row):
            if bit == "1": R(X + 3 + c_, Y + 2 + r_ - 1, X + 4 + c_, Y + 3 + r_ - 1, "#2a2a22")
def bolt(X, Y, c="#26292a"):                                                    # rayo (aviso de alta tension), de 6x9
    for k, (dx, w) in enumerate(((3, 3), (2, 3), (1, 3), (0, 6), (2, 4), (1, 3), (1, 2), (0, 2), (0, 1))): R(X + dx, Y + k, X + dx + w, Y + k + 1, c)
def warning(X, Y):                                                              # placa amarilla de peligro con el rayo
    R(X - 1, Y - 1, X + 15, Y + 15, "#2a3137"); R(X, Y, X + 14, Y + 14, "#c9b25a"); R(X, Y, X + 14, Y + 1, "#e6d48a"); R(X, Y + 13, X + 14, Y + 14, "#8f7e3c")
    bolt(X + 4, Y + 2)
# niveles de las puertas: sobre las de cara (de dos de ancho, centrada) y en la tapa del muro, sobre cada hueco lateral (ver el plano)
for (xa, yb), lv in (((55, 37), 3), ((55, 13), 4)):
    plaque(xa * A + A - 4, (yb - 2) * A + 3, lv); F.reader((xa + 2) * A + 2, (yb + 1) * A - 27)
for x, a_, b_, lv in [(19, g[0], g[1], lv) for g, lv in zip(L_GAPS, L_LV)] + [(32, g[0], g[1], lv) for g, lv in zip(R_GAPS, R_LV)] + [(53, 18, 19, 4)]:
    plaque(x * A + (4 if x < 32 else 12), (a_ - 1) * A + 3, lv)
plaque(47 * A + 4, 45 * A + 3, 1)                                               # la puerta del laboratorio de Hal (nivel 1: "prohibida la entrada")
plaque(52 * A + 4, 45 * A + 3, 3)
# aviso de alta tension a los lados de la puerta del gas, y su placa verde (gas toxico)
warning(27 * A + 1, 14 * A + 12); warning(32 * A + 1, 14 * A + 12)
R(29 * A + 2, 14 * A + 4, 31 * A - 2, 14 * A + 12, "#2a3137"); R(29 * A + 3, 14 * A + 5, 31 * A - 3, 14 * A + 11, "#3f9a58"); R(29 * A + 3, 14 * A + 5, 31 * A - 3, 14 * A + 6, "#6bc47f")
for k in range(3): R(30 * A - 6 + k * 5, 14 * A + 7, 30 * A - 3 + k * 5, 14 * A + 9, "#1d3a26")
# suelo electrificado: cinta de peligro donde empieza (a la entrada del pasillo y en los dos extremos del de abajo) y una linea
# amarilla a cada lado del pasillo
G = F.G
def tape(x0, y0, x1, y1):
    for py in range(y0, y1):
        for px in range(x0, x1): G[py, px] = hexc("#b49a2e") if ((px + py) // 5) % 2 == 0 else hexc("#26292a")
tape(28 * A, 17 * A + 2, 32 * A, 17 * A + 9)
tape(15 * A, 46 * A, 15 * A + 7, 49 * A); tape(47 * A - 7, 46 * A, 47 * A, 49 * A)
for px in list(range(28 * A, 28 * A + 2)) + list(range(32 * A - 2, 32 * A)):
    G[19 * A:46 * A, px] = hexc("#8f7e2c")
# pasillo de los soldados muertos: charcos y salpicaduras de sangre en el suelo (los cuerpos, mas adelante, son eventos) y, en el
# muro de la puerta del laboratorio, el tajo y la mancha de MGS1
br = rng(417)
for _ in range(34):
    cx, cy = int(br.integers(54 * A + 4, 58 * A - 4)), int(br.integers(14 * A + 6, 35 * A - 4)); n_ = int(br.integers(3, 8))
    for _k in range(n_):
        ox, oy = int(br.integers(-5, 6)), int(br.integers(-3, 4)); w_ = int(br.integers(2, 6))
        G[cy + oy:cy + oy + 2, cx + ox:cx + ox + w_] = hexc(("#5b2424", "#4a1d1f", "#6a2a28")[int(br.integers(0, 3))])
def pool(cx, cy, rx, ry, seed):                                                  # charco de sangre: ovalo con el borde irregular, mas oscuro en el canto
    pr = rng(seed)
    for py in range(cy - ry - 2, cy + ry + 3):
        for px in range(cx - rx - 2, cx + rx + 3):
            d_ = ((px - cx) / rx) ** 2 + ((py - cy) / ry) ** 2 + (pr.random() - 0.5) * 0.35
            if d_ < 0.62: G[py, px] = hexc("#6a2a28")
            elif d_ < 1.0: G[py, px] = hexc("#4a1d1f")
for cx, cy, rx, ry, sd in ((55 * A + 8, 20 * A, 11, 5, 1), (56 * A + 8, 27 * A + 4, 14, 6, 2), (54 * A + 12, 31 * A + 6, 8, 4, 3), (57 * A, 16 * A + 8, 7, 4, 4)):
    pool(cx, cy, rx, ry, sd)
R(54 * A + 2, 11 * A + 5, 55 * A - 3, 12 * A + 12, "#5b2424"); R(54 * A + 3, 11 * A + 6, 55 * A - 4, 11 * A + 9, "#6a2a28")   # mancha en el muro, junto a la puerta
for k in range(14): R(54 * A + 3 + k // 2, 11 * A + 3 + k, 54 * A + 4 + k // 2, 11 * A + 4 + k, "#1d2226")                    # dos tajos
for k in range(12): R(54 * A + 8 + k // 2, 11 * A + 5 + k, 54 * A + 9 + k // 2, 11 * A + 6 + k, "#1d2226")
# sala de la llave de alto voltaje (MGS1): armarios a los lados y, en el centro, el conmutador (palanca roja en un marco de peligro)
for cx0 in (10, 14):
    X0, X1, Y0, Y1 = cx0 * A + 2, (cx0 + 2) * A - 2, 7 * A + 6, 9 * A + 8
    R(X0, Y0, X1, Y1, "#5d6a72"); R(X0, Y0, X1, Y0 + 1, "#8a979f"); R(X0, Y1 - 3, X1, Y1, "#36424a"); R(X0 + (X1 - X0) // 2, Y0 + 2, X0 + (X1 - X0) // 2 + 1, Y1 - 3, "#3c474e")
    for vy in range(Y0 + 5, Y1 - 6, 4): R(X0 + 3, vy, X0 + 12, vy + 1, "#3c474e"); R(X1 - 12, vy, X1 - 3, vy + 1, "#3c474e")
    F.O(X0, Y0, X1, Y1, "#20262b")
X0, X1, Y0, Y1 = 12 * A + 3, 14 * A - 3, 7 * A + 3, 9 * A + 8
R(X0 - 1, Y0 - 1, X1 + 1, Y1 + 1, "#20262b"); R(X0, Y0, X1, Y1, "#2f383e")
for k in range(0, X1 - X0, 8): R(X0 + k, Y0, min(X0 + k + 4, X1), Y0 + 3, "#c9b25a")                      # marco de peligro, arriba y abajo
for k in range(0, X1 - X0, 8): R(X0 + k, Y1 - 3, min(X0 + k + 4, X1), Y1, "#c9b25a")
bolt(X0 + 3, Y0 + 6, "#d6c460")
R(X0 + 13, Y0 + 7, X0 + 24, Y0 + 9, "#1a1f23"); R(X0 + 16, Y0 + 8, X0 + 18, Y0 + 20, "#8a1f1f"); R(X0 + 14, Y0 + 5, X0 + 20, Y0 + 9, "#d44a40")  # la palanca
for k, c in enumerate(("#e35548", "#e0b040", "#5fc47a")): R(X0 + 3 + k * 5, Y1 - 9, X0 + 6 + k * 5, Y1 - 6, c)
F.shadow(10 * A + 2, 9 * A + 8, 12 * A - 2, 4); F.shadow(14 * A + 2, 9 * A + 8, 16 * A - 2, 4)
# muebles (de hangar_rooms.Room, sobre este mapa): estanterias contra el muro del fondo de cada sala, mesas con ordenador y cajas
def shelf(x, y, goods="ammo", w=2): Room.shelf(F, x, y, w, rows=1, rise=32, goods=goods)
# izquierda: gafas (nivel 4), municion, granadas y C4, armadura (nivel 6); las filas de las puertas (a la izquierda) quedan libres
Room.desk(F, 23, 20, 3, "pc"); shelf(20, 20, "ammo")
shelf(20, 27, "ammo"); shelf(23, 27, "shells")
shelf(20, 34, "shells"); Room.steel_boxes(F, 23, 34, 2); Room.steel_boxes(F, 25, 34, 1, cols=1)
shelf(23, 41, "ammo")
# derecha: racion (nivel 1), aturdidoras (nivel 4), mascara de gas (nivel 3)
Room.desk(F, 36, 20, 3, "pc"); shelf(34, 20, "shells"); Room.desk(F, 36, 24, 3, "printers")
shelf(36, 29, "ammo"); Room.desk(F, 36, 33, 3, "pc")
Room.desk(F, 36, 38, 3, "pc"); shelf(34, 38, "shells"); Room.steel_boxes(F, 36, 41, 2)
# la sala de oficinas: estanterias contra el muro del fondo y dos filas de mesas con ordenador, dejando libre el paso al fondo
for sx in (2, 4, 6, 16): shelf(sx, 17, "shells" if sx % 4 == 0 else "ammo")
for k, dy in enumerate((20, 26, 32, 38)): Room.desk(F, 3, dy, 3, "pc" if k % 2 == 0 else "printers")
for k, dy in enumerate((22, 28, 34, 40)): Room.desk(F, 8, dy, 3, "pc" if k % 2 == 0 else "printers")
# sala de la chaff y sala de detras de la camara estanca de Hal
shelf(47, 17, "ammo"); shelf(50, 17, "shells"); Room.steel_boxes(F, 47, 19, 2)
Room.desk(F, 54, 40, 3, "pc"); shelf(54, 38, "ammo"); Room.steel_boxes(F, 56, 42, 2)

# =============================== GUARDAR ===============================
FLOOR = (AIR_FLOOR | CORR | HALL_FLOOR | STRIP | SW_FLOOR | AIR2 | SALA | DEAD | CHAFF | cells(15, 49, 46, 50)
         | set().union(*L_ROOMS, *R_ROOMS) | SIDE_DOOR_CELLS | FACE_DOOR_CELLS | BEHIND)
CABIN = cells(LIFT[0] - 1, CAB_Y0 + 1, LIFT[1] + 1, CAB_Y0 + 2) | cells(LIFT[0], CAB_Y0 + 3, LIFT[1], CAB_Y0 + 4)
CAB_RECT = cells(CAB_X0, CAB_Y0, CAB_X0 + 5, CAB_Y0 + 4)
for st in (F.behind, F.cap_cells, F.lintels, F.lintel_sides, F.high): st -= CAB_RECT   # (la cabina, sin prioridad: la pinta el plugin)
WALK = ((FLOOR - F.blocked) | FACE_DOOR_CELLS | SIDE_DOOR_CELLS) | CABIN
n = F.save("almacen_b2", "Shadow Moses Nuke B2", WALK)
pts = {"lift": [(x, 9) for x in LIFT], "lift_arrive": [(x, 10) for x in LIFT], "gas_door": GAS_DOOR, "switch_door": SW_DOOR,
       "left_doors": [[19, a, b, lv] for (a, b), lv in zip(L_GAPS, L_LV)], "right_doors": [[32, a, b, lv] for (a, b), lv in zip(R_GAPS, R_LV)],
       "hal_door": HAL_GAP, "sala_door": SALA_GAP, "dead_door": SALA_DOOR, "lab_door": LAB_DOOR, "chaff_door": CHAFF_GAP}
json.dump(pts, open(OUT + "almacen_b2_points.json", "w"))
print(f"almacen B2: {n} tiles; {len(WALK)} casillas transitables")
