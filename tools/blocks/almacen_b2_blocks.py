#!/usr/bin/env python3
"""Almacen de cabezas nucleares, sotano B2 (el laboratorio, MGS1 cap. 8), con los bloques de los sotanos (sotano.py); plano
work/capturas/b2_plano.png (work/planos/b2_plano.py). Solo el escenario (los eventos, mas adelante):
  - Ascensor arriba (cabina x0 = 27, y0 = 5: ascensor.rb) y, bajo el, su sala; una puerta a la camara estanca (sin gas, como en MGS1: las
    dos maquinas de descontaminacion a los lados del paso, que echan vapor al pasar) y la puerta del gas.
  - Pasillo electrificado de rejilla (4 de ancho) con las salas de arma y equipo a los lados (cuatro a la izquierda, tres
    a la derecha). Sin puertas laterales: entre cada dos salas hay un minipasillo abierto al pasillo (o a la sala de
    oficinas) con una puerta hacia arriba (la de la sala de encima) y otra hacia abajo (la de la de debajo).
  - Abajo, el pasillo en T: a la izquierda, la sala de oficinas (con la sala de la llave de alto voltaje al fondo) y a la
    derecha, hacia arriba, la puerta del laboratorio de Hal, su camara estanca, una sala y el pasillo de los soldados
    muertos hasta la puerta de nivel 4 del laboratorio.
Salida en work/blocks/: tileset, almacen_b2_blocks.json, almacen_b2_points.json y vista previa.
Uso: python3 tools/blocks/almacen_b2_blocks.py"""
import sys, json
sys.path.insert(0, "tools/blocks"); sys.path.insert(0, "tools")
import numpy as np
from PIL import Image, ImageDraw
from sotano import Floor, OUT, A, hexc, lerp, ramp, periodic, cells, SLAB
from hangar_rooms import Room, GRATE
from paintlib import dither_levels, rng
from fr_muebles import bw_console, bw_pc

W, H = 60, 54
F = Floor(W, H); R = F.R

# =============================== PLANO ===============================
LIFT = (29, 30)                                                                 # ascensor: cabina x0 = 27, y0 = 5 (ascensor.rb)
CAB_X0, CAB_Y0 = LIFT[0] - 2, 5
AIR_FLOOR = cells(25, 10, 34, 15)                                               # la sala del ascensor (sin gas), con la puerta de la camara estanca abajo
AIR1 = cells(27, 17, 32, 21)                                                    # camara estanca del ascensor (sin gas): la puerta del gas, en su muro de abajo
SW_FLOOR = cells(2, 10, 23, 15)                                                # sala de maquinas y generador (una sola, como en MGS1: maquinas a la izquierda tras la pared de cristal y la llave de alto voltaje), detras del muro norte de la sala de oficinas
CORR = cells(28, 23, 31, 47)                                                    # pasillo electrificado (x 28-31)
HALL = cells(2, 17, 12, 47) | cells(2, 48, 14, 52)                              # sala de oficinas
STRIP = cells(15, 48, 45, 50)                                                   # pasillo de abajo, en T con el de arriba (electrificado), hasta donde cambia el muro (x 46)
SAFE = cells(46, 48, 53, 50)                                                    # la esquina de abajo a la derecha, sin electrificar: delante de la camara estanca de Hal
# salas de los lados: (arriba del muro del fondo, ultima fila de suelo visible, pie del muro de delante o None). Los muros de las oficinas son
# bajos (2 filas, el de arriba coincide con el carril de las puertas): cada sala tiene su muro del fondo y, si debajo hay un minipasillo, el de
# delante (la fila de encima de su pie es suelo detras del muro)
LEFT = [(17, 21, 23), (26, 31, None), (32, 36, 38), (41, 45, 47)]              # x 14-25 (puertas en x 19)
RIGHT = [(23, 27, 29), (32, 36, 38), (41, 45, 47)]                              # x 34-45, del mismo ancho que las de la izquierda, tres, todas con la puerta por abajo (en x 39; la de abajo da directo al pasillo electrificado) y negro arriba
LX, RX = (14, 25), (34, 45)
SH = 2                                                                          # alto de los muros de las oficinas
L_LANES, R_LANES = [(24, 25), (39, 40)], [(30, 31), (39, 40)]                   # minipasillos (filas), abiertos a la sala de oficinas / al pasillo
# puertas de cara (x izquierda, pie del muro, nivel de tarjeta; a revisar con el autor): hacia abajo (en el muro de delante de la sala de
# encima) y hacia arriba (en el del fondo de la de debajo)
L_DOORS = [(19, 23, 4), (19, 27, 4), (19, 38, 4), (19, 42, 6)]
R_DOORS = [(39, 29, 1), (39, 38, 4), (39, 47, 3)]
GAS_DOOR, SW_DOOR, AIR1_DOOR = (29, 22), (4, 16), (29, 16)                    # puerta del gas (de la camara estanca), de la sala de la llave y de la camara estanca
HAL_DOOR, AIR2_DOOR, SALA_DOOR, LAB_DOOR = (50, 47, 1), (50, 41, 0), (50, 33, 3), (38, 9, 4)
AIR2 = cells(48, 42, 53, 46)                                                    # camara estanca de Hal (sin gas)
SALA = cells(48, 34, 53, 38)                                                    # la sala de detras
DEAD = cells(36, 10, 53, 13) | cells(48, 14, 53, 30)                            # pasillo de los soldados muertos: sale de la esquina de la sala de abajo, sube pegado a la derecha, gira una sola vez al oeste y acaba en el tabique del ascensor; la puerta de nivel 4, en el muro de arriba
FACE_DOORS = L_DOORS + R_DOORS + [(29, 16, 0), (29, 22, 0), (4, 16, 0), HAL_DOOR, AIR2_DOOR, SALA_DOOR, LAB_DOOR]
GLASS = {(19, 23), (19, 27), (19, 38), (19, 42), (39, 29), (39, 38), (39, 47)}   # puertas de las oficinas: de cristal y de una hoja (una casilla)
GLASS_IN = {(19, 27), (19, 42)}                              # (las del muro del fondo de su sala: el carril y la hoja abierta quedan por el otro lado, fuera de la vista)
SINGLE = {LAB_DOOR[:2]}                                                         # puertas de acero de una hoja (la del laboratorio: door_b1)
def door_cols(d): return [(d[0], d[1])] if (d[0], d[1]) in GLASS | SINGLE else [(d[0], d[1]), (d[0] + 1, d[1])]
def door_rows(d): return 2 if (d[0], d[1]) in GLASS else 3
FACE_DOOR_CELLS = {(x, yb - k) for d in FACE_DOORS for x, yb in door_cols(d) for k in range(door_rows(d))}
def room_floor(xs, top, last, front): return cells(xs[0], top + SH, xs[1], last) | (cells(xs[0], front - 1, xs[1], front - 1) if front else set())
L_ROOMS = [room_floor(LX, t, l, f) for t, l, f in LEFT]
R_ROOMS = [room_floor(RX, t, l, f) for t, l, f in RIGHT]
LANES = ([cells(13, a, 25, b) for a, b in L_LANES] + [cells(32, a, 45, b) for a, b in R_LANES])

# =============================== SUELOS ===============================
PLATE = ramp("#4a5456", "#4e585a", "#525c5e", "#566062")[dither_levels(0.3 + periodic(64, 311, ((10, 1.0), (3, 0.3))) * 0.45, 4, 0.25)].copy()
for g in (0, 32):                                                               # planchas de 2x2 casillas
    PLATE[:, g] = hexc("#3b4446"); PLATE[g, :] = hexc("#3b4446"); PLATE[1:, g + 1] = hexc("#626d6f"); PLATE[g + 1, 1:] = hexc("#626d6f")
TEAL = ramp("#36474a", "#3a4b4e", "#3e4f52", "#425356")[dither_levels(0.3 + periodic(128, 321, ((12, 1.0), (3, 0.3))) * 0.45, 4, 0.25)].copy()
tr = rng(322).random((128, 128)); TEAL[tr > 0.993] = hexc("#566a6e"); TEAL[tr < 0.008] = hexc("#2f3f42")
for g in range(0, 128, 32):                                                     # losas de 2x2 casillas
    TEAL[:, g] = hexc("#2d3c3f"); TEAL[g, :] = hexc("#2d3c3f"); TEAL[1:, g + 1] = hexc("#506468"); TEAL[g + 1, 1:] = hexc("#506468")
GRID = (GRATE * 0.78).astype(np.uint8)                                          # rejilla electrificada: la del Hangar, mas oscura
door_floor = lambda doors: {(x, y) for d in doors for x, yb in door_cols(d) for y in range(yb - door_rows(d) + 1, yb + 1)}
F.paint(AIR_FLOOR | door_floor([(29, 16, 0)]), SLAB); F.paint(AIR1 | door_floor([(29, 22, 0)]), GRATE)   # (la camara estanca, la rejilla de la de Hal)
F.paint(HALL | cells(15, 51, 53, 52), TEAL)
F.paint(CORR | STRIP, GRID); F.paint(SAFE | cells(28, 23, 31, 24), SLAB)    # (las dos primeras filas del pasillo, tras la puerta del gas, sin electrificar)
F.paint(SW_FLOOR | door_floor([(4, 16, 0)]) | cells(2, 16, 8, 16), PLATE)                 # (y bajo la pared de cristal, que deja verlo)
F.paint(set().union(*L_ROOMS, *R_ROOMS, *LANES) | door_floor(L_DOORS + R_DOORS), PLATE)
F.paint(SALA | DEAD | door_floor([HAL_DOOR, AIR2_DOOR, SALA_DOOR, LAB_DOOR]), SLAB)
F.paint(AIR2 | door_floor([HAL_DOOR]), GRATE)   # (tambien en el hueco de la puerta de abajo; el de la de arriba, el suelo de la sala)                                                            # camara estanca de Hal: rejilla de descontaminacion (sin corriente; la del Hangar)

# =============================== MUROS ===============================
FACES = [(25, 34, 9, "steel", False), (24, 35, 16, "steel", True),                # sala del ascensor: el fondo (el ascensor) y su muro de abajo
         (26, 33, 22, "steel", True),                                            # camara estanca: su muro de abajo, con la puerta del gas
         (2, 23, 9, "steel", False),                                             # sala de maquinas y generador: el fondo
         (2, 8, 16, "glass", True), (9, 23, 16, "steel", True)]                 # muro norte de la sala de oficinas: pared de cristal azulado y muro del generador
for (t, _, f), (xa, xb, cl, cr) in [(r, (13, 25, 0, 0)) for r in LEFT] + [(r, (32, 45, 0, 0)) for r in RIGHT]:
    xs = LX if xa == 13 else RX
    FACES.append((xs[0], xs[1], t + SH - 1, "lab", True, SH))                  # el muro del fondo de cada sala
    if f: FACES.append((xa, xb + (2 if f == 47 and xa == 13 else 0), f, "lab", True, SH))   # (el de abajo del todo llega hasta cerrar los tabiques)                          # y el de delante (sobre su minipasillo), con las esquinas
FACES += [(46, 53, 47, "steel", True), (48, 53, 41, "steel", True), (48, 53, 33, "steel", True),   # camara estanca de Hal (delante y detras) y la sala (detras)
          (36, 53, 9, "steel", False), (36, 47, 16, "steel", True),             # pasillo de los muertos: el muro de arriba (el del ascensor, con la puerta del laboratorio) y el de debajo del tramo horizontal (debajo, negro hasta las salas)
          #o de la sala de debajo
          (11, 11, 12, "steel", True),                                 # el tabique de la sala de maquinas: su cara de abajo (3/4)
          (2, 53, 53, "steel", True)]                                           # muro de abajo
BEHIND = (cells(25, 14, 34, 15) | cells(27, 20, 32, 21) | cells(2, 14, 23, 15) | cells(2, 51, 53, 52) | cells(48, 45, 53, 46)
          | set().union(*(cells(xs[0], f - 1, xs[1], f - 1) for xs, rooms in ((LX, LEFT), (RX, RIGHT)) for _, _, f in rooms if f))
          | set().union(*(cells(xs[0], t, xs[1], t) for xs, rooms in ((LX, LEFT), (RX, RIGHT)) for t, _, _ in rooms   # (y el muro del fondo de cada sala
                          if (xs[0], t - 1) in set().union(*L_ROOMS, *R_ROOMS, *LANES))))                         #   que tiene suelo encima: un minipasillo u otra sala)
def segs(x0, x1, rows): return [(x0, x1, a, b) for a, b in rows]
CAPS = [(0, 1, 0, H - 1),                                   # muros de fuera
        (24, 24, 7, 13), (35, 35, 7, 13), (11, 11, 7, 9)]                       # (y el tabique de la sala de maquinas: baja desde el fondo, por el medio, y deja un paso abajo)       # camara estanca y sala de la llave
CAPS += segs(13, 13, [(17, 21), (26, 36), (41, 45)]) + segs(26, 27, [(23, 45)])             # salas de la izquierda (los minipasillos, abiertos al oeste)
CAPS += segs(32, 33, [(23, 27), (32, 36), (41, 45)]) + segs(46, 47, [(23, 44)])             # salas de la derecha (abiertos al pasillo)
CAPS += [(26, 26, 17, 19), (33, 33, 17, 19)]                                                 # los lados de la camara estanca del ascensor
CAPS += [(54, 54, 7, H - 1), (46, 47, 17, 22)]                                                    # (el muro de la derecha del bloque baja hasta abajo: cierra el pasillo de abajo en su esquina)                                                  # camara estanca de Hal y la sala; fin del pasillo de abajo
                                         # pasillo de los muertos
for a_, b_, yb, _, top, *rw in FACES:                                            # techo sobre los fondos sin tapa (vistos desde dentro)
    rows = rw[0] if rw else 3
    if not top: R(a_ * A, (yb - rows) * A, (b_ + 1) * A, (yb - rows + 1) * A, "#151a1f"); R(a_ * A, (yb - rows + 1) * A - 2, (b_ + 1) * A, (yb - rows + 1) * A, "#2a3137")
F.walls(FACES, BEHIND)
F.door_gaps([c for d in FACE_DOORS if (d[0], d[1]) not in GLASS for c in door_cols(d)])
GLASS_BASE = F.glass_base(FACES, BEHIND)                                        # (el pie de las paredes de cristal, tambien por detras: sotano.py)
for d in FACE_DOORS:
    if (d[0], d[1]) in SINGLE: continue
    if (d[0], d[1]) not in GLASS:                                               # puertas de dos de ancho: un solo marco (sin el poste del medio)
        F.obj.paste((0, 0, 0, 0), ((d[0] + 1) * A - 3, (d[1] - 1) * A + 2, (d[0] + 1) * A + 1, (d[1] + 1) * A - 2)); continue
    F.glass_door(d[0], d[1], (d[0], d[1]) in GLASS_IN)                         # de cristal, en un muro bajo (sotano.Floor.glass_door)
F.lift(LIFT, 9, 2)                                                              # ascensor (en el B2 se ilumina B2)
F.caps(CAPS)
R(2 * A, 53 * A + 2, 54 * A, 54 * A, "#262d33")

# =============================== OBJETOS ===============================
def plaque(X, Y, lv): Room.plaque(F, X, Y, lv)                                   # placa amarilla con el nivel de la tarjeta (hangar_rooms.Room.plaque)
def bolt(X, Y, c="#26292a"):                                                    # rayo (aviso de alta tension), de 6x9
    for k, (dx, w) in enumerate(((3, 3), (2, 3), (1, 3), (0, 6), (2, 4), (1, 3), (1, 2), (0, 2), (0, 1))): R(X + dx, Y + k, X + dx + w, Y + k + 1, c)
def warning(X, Y):                                                              # placa amarilla de peligro con el rayo
    R(X - 1, Y - 1, X + 15, Y + 15, "#2a3137"); R(X, Y, X + 14, Y + 14, "#c9b25a"); R(X, Y, X + 14, Y + 1, "#e6d48a"); R(X, Y + 13, X + 14, Y + 14, "#8f7e3c")
    bolt(X + 4, Y + 2)
# niveles de las puertas: una placa amarilla sobre cada una (centrada en sus dos casillas) y su lector a la derecha
for x0, yb, lv in FACE_DOORS:
    one = len(door_cols((x0, yb))) == 1
    if lv and (x0, yb) not in GLASS: plaque(x0 * A + (A // 2 if one else A) - 4, (yb - 2) * A + 3, lv)   # (las de cristal llevan el nivel en la propia hoja: door_glass.py)
    if lv: F.reader((x0 + (1 if one else 2)) * A + 2, (yb + 1) * A - 27)
# aviso de alta tension a los lados de la puerta del gas, y su placa verde (gas toxico)
GY = GAS_DOOR[1] - 2                                                            # (la fila de arriba del muro de la puerta del gas)
warning(27 * A + 1, GY * A + 12); warning(32 * A + 1, GY * A + 12)
R(29 * A + 2, GY * A + 4, 31 * A - 2, GY * A + 12, "#2a3137"); R(29 * A + 3, GY * A + 5, 31 * A - 3, GY * A + 11, "#3f9a58"); R(29 * A + 3, GY * A + 5, 31 * A - 3, GY * A + 6, "#6bc47f")
for k in range(3): R(30 * A - 6 + k * 5, GY * A + 7, 30 * A - 3 + k * 5, GY * A + 9, "#1d3a26")
# suelo electrificado: cinta de peligro donde empieza (a la entrada del pasillo y en los dos extremos del de abajo) y una linea
# amarilla a cada lado del pasillo
G = F.G
def tape(x0, y0, x1, y1):
    for py in range(y0, y1):
        for px in range(x0, x1): G[py, px] = hexc("#b49a2e") if ((px + py) // 5) % 2 == 0 else hexc("#26292a")
tape(28 * A, 25 * A, 32 * A, 25 * A + 7)
tape(15 * A, 48 * A, 15 * A + 7, 51 * A); tape(46 * A - 7, 48 * A, 46 * A, 51 * A)
for px in list(range(28 * A, 28 * A + 2)) + list(range(32 * A - 2, 32 * A)):
    G[25 * A:48 * A, px] = hexc("#8f7e2c")
# pasillo de los soldados muertos (MGS1: el Ninja). Al principio, limpio (desde arriba se ve por encima de los muros); con la escena se llena de
# sangre en tres tiempos (interruptores de almacen_b2_events.rb): los gritos (la matanza: salpicaduras, los charcos de los cuerpos y los tajos
# del muro), el soldado moribundo que cae en la esquina (su charco) y el que el Ninja estrella contra el muro (el impacto y su charco). Las
# casillas que cambian en cada tiempo van en "story" (MGTiles.swap); el mapa se guarda limpio
pool = F.blood_pool                                                             # (charcos de sangre en el suelo: sotano.py)
def splat(cx, cy, r, seed):                                                     # salpicadura de sangre en el muro: mancha central irregular, gotas alrededor y chorretones hacia abajo
    sr = rng(seed)
    for py in range(cy - r - 4, cy + r + 5):
        for px in range(cx - r - 4, cx + r + 5):
            d_ = ((px - cx) ** 2 + (py - cy) ** 2) ** 0.5 / r + (sr.random() - 0.5) * 0.45
            if d_ < 0.55: R(px, py, px + 1, py + 1, "#6a2a28")
            elif d_ < 0.85: R(px, py, px + 1, py + 1, "#5b2424")
    for _ in range(26):                                                         # gotas
        ang = sr.random() * 6.283; dist = r * (0.9 + sr.random() * 1.1); gx, gy = int(cx + np.cos(ang) * dist), int(cy + np.sin(ang) * dist * 0.8)
        R(gx, gy, gx + 1 + int(sr.random() * 2), gy + 1 + int(sr.random() * 2), "#5b2424")
    for k in range(5):                                                          # chorretones
        dx = int((sr.random() - 0.5) * r * 1.2); ln = int(4 + sr.random() * 10); R(cx + dx, cy + 2, cx + dx + 1, cy + 2 + ln, "#5b2424"); R(cx + dx, cy + 2 + ln, cx + dx + 2, cy + 4 + ln, "#4a1d1f")
def impact(IX, IY, seed):                                                      # un muro roto por el golpe de un soldado: grietas que salen del impacto, el
    br2 = rng(seed)                                                             #   hundimiento y la sangre, que chorrea hasta el suelo
    for k in range(9):
        ang = k / 9 * 6.283 + br2.random() * 0.4; ln = 7 + int(br2.random() * 8); px_, py_ = IX, IY
        for t in range(ln):
            px_ += np.cos(ang) + (br2.random() - 0.5) * 0.8; py_ += np.sin(ang) * 0.8 + (br2.random() - 0.5) * 0.8
            R(int(px_), int(py_), int(px_) + 1, int(py_) + 1, "#262c31"); R(int(px_) + 1, int(py_), int(px_) + 2, int(py_) + 1, "#8d989e")
    R(IX - 3, IY - 2, IX + 4, IY + 3, "#20262b"); R(IX - 2, IY - 1, IX + 3, IY + 2, "#323a40")
    splat(IX, IY, 6, seed)
    for dx in (-4, -1, 2, 5): R(IX + dx, IY + 4, IX + dx + 1, 10 * A - 2 - int(br2.random() * 10), "#5b2424")
STAGES, _snaps = [], [(G.copy(), np.asarray(F.obj).copy())]
def stage(name):                                                                # las casillas que ha cambiado este tiempo de la escena
    (g0, o0), g1, o1 = _snaps[-1], G.copy(), np.asarray(F.obj).copy()
    dg = (g0 != g1).any(-1).reshape(H, A, W, A).any((1, 3)); do = (o0 != o1).any(-1).reshape(H, A, W, A).any((1, 3))
    STAGES.append((name, sorted((int(x), int(y)) for y, x in zip(*np.where(dg | do))), g1, o1, g0, o0)); _snaps.append((g1, o1))
def snap(): _snaps.append((G.copy(), np.asarray(F.obj).copy()))                 # (el estado de partida del siguiente tiempo, si entre medias se ha dibujado mas)
# los soldados muertos (eventos: almacen_b2_events.rb, de los puntos): x, y, postura (genome_dead.py: 1-2 tirados, 3-4 sentados contra la
# pared, 5 boca abajo, 6 tirado con la cabeza hacia arriba) y el charco de debajo de cada uno, unos mas grandes y otros mas chicos (como en MGS1). DYING: el moribundo que cae en
# la esquina; SMASHED: el que el Ninja estrella contra el muro, a la derecha de la puerta del laboratorio
BODIES = [(37, 13, 1, 22, 7), (52, 21, 2, 15, 5), (53, 10, 4, 12, 5), (48, 30, 3, 17, 6), (50, 10, 5, 13, 5), (49, 13, 7, 25, 8), (42, 10, 6, 13, 5)]
DYING, SMASHED = BODIES[5], BODIES[6]
def body_pool(k, b): bx, by, v, rx, ry = b; pool(bx * A + (8 if v not in (3, 4) else 7 + (4 if v == 3 else -4)), by * A + (15 if v >= 3 else 12), rx, ry, k + 1)
br = rng(417)                                                                   # 1. la matanza
for _ in range(40):
    cx, cy = int(br.integers(48 * A + 4, 54 * A - 4)), int(br.integers(13 * A + 6, 30 * A - 4)); n_ = int(br.integers(3, 8))
    for _k in range(n_):
        ox, oy = int(br.integers(-5, 6)), int(br.integers(-3, 4)); w_ = int(br.integers(2, 6))
        G[cy + oy:cy + oy + 2, cx + ox:cx + ox + w_] = hexc(("#5b2424", "#4a1d1f", "#6a2a28")[int(br.integers(0, 3))])
for k, b in enumerate(BODIES[:5]): body_pool(k, b)
impact(BODIES[4][0] * A + 8, 8 * A + 2, 54)                                      # (el otro estrellado contra el muro, al final del pasillo vertical)
pool(43 * A + 4, 12 * A + 2, 5, 2, 9); pool(50 * A + 4, 24 * A + 8, 4, 2, 10)       # (y alguno suelto)
for k in range(14): R(46 * A + 3 + k // 2, 7 * A + 3 + k, 46 * A + 4 + k // 2, 7 * A + 4 + k, "#1d2226")    # dos tajos de espada en el muro
for k in range(12): R(46 * A + 8 + k // 2, 7 * A + 5 + k, 46 * A + 9 + k // 2, 7 * A + 6 + k, "#1d2226")
splat(46 * A + 10, 7 * A + 12, 6, 7)
stage("matanza")
body_pool(5, DYING); stage("moribundo")                                         # 2. el moribundo, en la esquina
impact(SMASHED[0] * A + 8, 8 * A + 2, 53); body_pool(6, SMASHED); stage("golpe")
RX0, RY0 = (LAB_DOOR[0] + 1) * A + 2, (LAB_DOOR[1] + 1) * A - 27                 # 4. el Ninja raja el lector de la puerta: quemado y roto (las chispas: un evento)
for py in range(RY0 + 2, RY0 + 25):                                             # el hollin alrededor, mas oscuro cerca
    for px in range(RX0 - 3, RX0 + 18):
        d_ = ((px - RX0 - 7) ** 2 / 64 + (py - RY0 - 13) ** 2 / 100) ** 0.5 + (rng(px * 31 + py).random() - 0.5) * 0.4
        if d_ < 1.0: R(px, py, px + 1, py + 1, (16, 18, 20, int(150 * (1 - d_) + 40)))
R(RX0 + 4, RY0 + 8, RX0 + 10, RY0 + 18, "#16191d"); R(RX0 + 5, RY0 + 10, RX0 + 9, RY0 + 12, "#3a1e1c")   # el lector, apagado y negro
for k in range(9): R(RX0 + 3 + k // 1, RY0 + 7 + k, RX0 + 4 + k // 1, RY0 + 8 + k, "#9aa4ab")                # el tajo, con el metal brillando
for px_, py_, c in ((RX0 + 6, RY0 + 14, "#ff9a2e"), (RX0 + 8, RY0 + 16, "#ffd84a"), (RX0 + 4, RY0 + 12, "#ff9a2e")): R(px_, py_, px_ + 1, py_ + 1, c)   # brasas
stage("panel")
# camara estanca de Hal: en medio de la sala, a los lados del paso, las dos maquinas de descontaminacion de MGS1 (en 3/4: tapa, frente con la
# reja de agujeros por donde sale el vapor al entrar Snake, MGPuffs; costado en sombra y su sombra en el suelo)
DECON = [(48, 42), (52, 42)]                                                     # (x, y de arriba de su base de 2x2; los eventos echan el vapor desde ahi)
DECON1 = [(27, 17), (31, 17)]                                                    # (y las de la camara estanca del ascensor, iguales)
for dx0, dy0 in DECON + DECON1:
    X0, X1, T, Y1 = dx0 * A + 2, (dx0 + 2) * A - 2, dy0 * A - 10, (dy0 + 2) * A - 3
    R(X0, T, X1, T + 9, "#a5b0b6"); R(X0, T, X1, T + 1, "#c9d2d7"); R(X0 + 3, T + 3, X1 - 3, T + 6, "#8e999f")   # la tapa, con una rejilla de ventilacion
    for vx in range(X0 + 5, X1 - 5, 3): R(vx, T + 3, vx + 1, T + 6, "#6b767c")
    R(X0, T + 9, X1, T + 11, "#d3dbe0")                                         # canto con luz
    for k, yy in enumerate(range(T + 11, Y1)): R(X0, yy, X1, yy + 1, lerp("#87939a", "#5e696f", k / max(1, Y1 - T - 12)))   # el frente, mas oscuro abajo
    R(X1 - 3, T + 11, X1, Y1, "#4c565c")                                        # el costado, en sombra
    for gy in range(T + 15, Y1 - 6, 5):                                         # la reja de agujeros
        for gx in range(X0 + 4, X1 - 6, 5): R(gx, gy, gx + 3, gy + 3, "#262e33"); R(gx, gy + 2, gx + 3, gy + 3, "#57626a")
    R(X0 + 2, Y1 - 4, X1 - 4, Y1 - 3, "#4c565c")                                # zocalo
    F.O(X0, T, X1, Y1, "#3a4348"); F.shadow(X0, Y1, X1, 4)
    F.block(dx0, dy0, 2, 2); F.high |= {(dx0, dy0 - 1), (dx0 + 1, dy0 - 1)}
# sala de la llave de alto voltaje (MGS1): armarios a los lados y, en el centro, el conmutador (palanca roja en un marco de peligro)
for cx0 in (14, 18):
    X0, X1, Y0, Y1 = cx0 * A + 2, (cx0 + 2) * A - 2, 7 * A + 6, 9 * A + 8
    R(X0, Y0, X1, Y1, "#5d6a72"); R(X0, Y0, X1, Y0 + 1, "#8a979f"); R(X0, Y1 - 3, X1, Y1, "#36424a"); R(X0 + (X1 - X0) // 2, Y0 + 2, X0 + (X1 - X0) // 2 + 1, Y1 - 3, "#3c474e")
    for vy in range(Y0 + 5, Y1 - 6, 4): R(X0 + 3, vy, X0 + 12, vy + 1, "#3c474e"); R(X1 - 12, vy, X1 - 3, vy + 1, "#3c474e")
    F.O(X0, Y0, X1, Y1, "#20262b")
# el conmutador (la llave de alto voltaje): la consola con ondas de Blanco/Negro, con su pantalla cambiada por el panel de peligro, la palanca roja y las luces
sw = bw_console().copy(); sd = ImageDraw.Draw(sw)
X0, Y0, X1, Y1 = 2, 13, 26, 43                                                    # el panel entero de la pared (26x37) ocupa todo el frente de la consola
sd.rectangle((X0 - 1, Y0 - 1, X1, Y1), fill="#20262b"); sd.rectangle((X0, Y0, X1 - 1, Y1 - 1), fill="#2f383e")
for k in range(0, X1 - X0, 8):                                                   # marco de peligro, arriba y abajo
    sd.rectangle((X0 + k, Y0, min(X0 + k + 3, X1 - 1), Y0 + 2), fill="#c9b25a"); sd.rectangle((X0 + k, Y1 - 3, min(X0 + k + 3, X1 - 1), Y1 - 1), fill="#c9b25a")
for k, (dx, w) in enumerate(((3, 3), (2, 3), (1, 3), (0, 6), (2, 4), (1, 3), (1, 2), (0, 2), (0, 1))): sd.rectangle((X0 + 3 + dx, Y0 + 5 + k, X0 + 3 + dx + w - 1, Y0 + 5 + k), fill="#d6c460")   # rayo
sd.rectangle((X0 + 11, Y0 + 7, X0 + 22, Y0 + 8), fill="#1a1f23"); sd.rectangle((X0 + 14, Y0 + 8, X0 + 15, Y0 + 20), fill="#8a1f1f"); sd.rectangle((X0 + 12, Y0 + 4, X0 + 17, Y0 + 8), fill="#d44a40")   # la palanca
for k, c in enumerate(("#e35548", "#e0b040", "#5fc47a")): sd.rectangle((X0 + 4 + k * 6, Y1 - 9, X0 + 7 + k * 6, Y1 - 6), fill=c)
Room.sprite(F, 16, 9, 2, sw)
snap()                                                                          # reventada por el Pokemon (la llave apagada): quemada, rota y echando chispas
CX0, CY0 = 16 * A + 1, 11 * A - 1 - 45                                          #   (las chispas: un evento)
for py in range(CY0 + 6, CY0 + 46):
    for px in range(CX0 - 4, CX0 + 34):
        d_ = ((px - CX0 - 15) ** 2 / 300 + (py - CY0 - 26) ** 2 / 420) ** 0.5 + (rng(px * 17 + py).random() - 0.5) * 0.4
        if d_ < 1.0: R(px, py, px + 1, py + 1, (14, 16, 18, int(170 * (1 - d_) + 40)))
R(CX0 + 7, CY0 + 3, CX0 + 23, CY0 + 9, "#1d2a30")                               # el visor, apagado y roto
for k in range(6): R(CX0 + 9 + k * 2, CY0 + 4 + (k % 3), CX0 + 10 + k * 2, CY0 + 5 + (k % 3), "#8fb7c2")
R(CX0 + 11, CY0 + 20, CX0 + 23, CY0 + 22, "#3a2a24"); R(CX0 + 15, CY0 + 22, CX0 + 17, CY0 + 29, "#4a1f1c")   # la palanca, partida y chamuscada
for k in range(3): R(CX0 + 7 + k * 6, CY0 + 35, CX0 + 10 + k * 6, CY0 + 38, "#2b2321")                         # las luces, fundidas
for k in range(12): R(CX0 + 6 + k, CY0 + 14 + k, CX0 + 7 + k, CY0 + 15 + k, "#9aa4ab")                          # una raja en la chapa
for px_, py_, c in ((CX0 + 12, CY0 + 30, "#ff9a2e"), (CX0 + 18, CY0 + 27, "#ffd84a"), (CX0 + 9, CY0 + 24, "#ff9a2e")): R(px_, py_, px_ + 1, py_ + 1, c)
stage("consola")
F.shadow(14 * A + 2, 9 * A + 8, 16 * A - 2, 4); F.shadow(18 * A + 2, 9 * A + 8, 20 * A - 2, 4)
# muebles (de hangar_rooms.Room, sobre este mapa): estanterias contra el muro del fondo de cada sala, mesas con ordenador y cajas;
# libres las columnas de las puertas (x 22-23 a la izquierda, 36-37 a la derecha) y los minipasillos
def shelf(x, y, goods="ammo", w=2): Room.shelf(F, x, y, w, rows=1, rise=32, goods=goods)
def cream_unit(x, y, w):                                                        # mueble grande crema de MGS1 (fotocopiadora / armario de ordenador): tapa clara, frente en sombra, rejillas
    X0, X1, Y1 = x * A + 1, (x + w) * A - 1, (y + 2) * A - 2; T = y * A - 4
    R(X0, T, X1, T + 10, "#d8d1b6"); R(X0, T, X1, T + 1, "#ece6cf"); R(X0, T + 10, X1, T + 12, "#efe9d4")          # tapa y canto con luz
    for k, yy in enumerate(range(T + 12, Y1)): R(X0, yy, X1, yy + 1, lerp("#bdb597", "#948d72", k / max(1, Y1 - T - 13)))   # frente, mas oscuro abajo
    for vy in range(T + 16, T + 26, 3): R(X0 + 4, vy, X0 + 16, vy + 1, "#857e64")                                  # rejilla
    R(X1 - 14, T + 15, X1 - 5, T + 19, "#6f6a56"); R(X1 - 13, T + 16, X1 - 10, T + 18, "#7fc48d")                  # panel con un piloto
    R(X0 + 3, Y1 - 6, X1 - 3, Y1 - 5, "#857e64")                                                                   # junta del zocalo
    F.O(X0, T, X1, Y1, "#6e6853"); F.shadow(X0, Y1, X1, 4)
    F.block(x, y, w, 2); F.high |= {(x + i, y - 1) for i in range(w)}
# cada oficina, como en MGS1: lo grande al lado oeste, contra el muro del fondo, y un ordenador en una mesa pequena al este
# izquierda: gafas (nivel 4; dos armarios oscuros), municion (4; mueble largo con baldas), granadas y C4 (4; dos armarios), armadura (6; estanteria grande)
Room.steel_boxes(F, 14, 18, 2)
shelf(14, 28, "ammo"); shelf(16, 28, "shells")             # (las estanterias, en la primera fila de suelo: suben por el muro)
Room.steel_boxes(F, 16, 33, 2)
shelf(14, 43, "ammo"); shelf(16, 43, "shells")
for y in (18, 27, 33, 42): Room.desk(F, 24, y, 2, "pc")                    # (todo, pegado al muro del fondo)
# derecha (las tres con la puerta por abajo): racion (1; mueble grande crema), aturdidoras (4; tres armarios oscuros), mascara de gas (3; mueble grande crema)
cream_unit(34, 24, 3); Room.steel_boxes(F, 35, 33, 3, 3); cream_unit(34, 42, 3)
for y in (24, 33, 42): Room.desk(F, 44, y, 2, "pc")
# la sala de oficinas, como en MGS1: cuatro bloques pegados a la pared oeste, alternando (estanteria sobre mesa con papeles; mesa con ordenador)
# (la pared norte, de cristal y con la puerta de la sala de maquinas, se deja libre)
shelf(2, 24, "ammo", 5); Room.desk(F, 2, 25, 5, "printers")                     # (bajados 4 filas: entre las torretas queda sitio para pasar)
Room.desk(F, 2, 29, 3, "pc")
shelf(2, 34, "shells", 5); Room.desk(F, 2, 35, 5, "printers")
Room.desk(F, 2, 39, 3, "pc")
cream_unit(10, 16, 3)                                                           # el mueble grande crema, arriba a la derecha (junto a la puerta de cristal, en MGS1)
# sala de maquinas: el generador (como las maquinas grises de MGS1, en Blanco/Negro: lamas de entrada, panel con pantalla, pilotos y la placa
# del rayo, rejilla de salida en la tapa, el conducto que sube al techo y el zocalo con bandas de peligro) y armarios de acero contra el fondo
def generator(w):                                                               # (w casillas de ancho; de pie en el suelo: Room.sprite)
    W_ = w * A; im = Image.new("RGBA", (W_, 64), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    def r(x0, y0, x1, y1, c):
        if x1 > x0 and y1 > y0: d.rectangle((x0, y0, x1 - 1, y1 - 1), fill=hexc(c) + (255,) if isinstance(c, str) else c)
    def mix(c0, c1, f): return tuple(int(a * (1 - f) + b * f) for a, b in zip(hexc(c0), hexc(c1))) + (255,)
    X0, X1, Y1, FT, T, PX0, PX1, OUT = 2, W_ - 2, 62, 30, 17, 7, 17, "#353e43"     # (cuerpo; frente desde FT, tapa desde T; el conducto)
    for k, c in enumerate(("#5b666c", "#b9c3c8", "#a1acb2", "#8c979d", "#7a858b", "#6a757b", "#5b666c", "#4e595f", "#434e54", "#3c464c")):
        r(PX0 + k, 0, PX0 + k + 1, T + 3, c)                                    # el conducto, redondo (luz a la izquierda)
    for fy in (2, 10):                                                          # sus bridas
        r(PX0, fy, PX1, fy + 3, "#7a858b"); r(PX0 - 1, fy + 1, PX1 + 1, fy + 3, "#7a858b"); r(PX0, fy, PX1, fy + 1, "#c9d2d7"); r(PX0 - 1, fy + 2, PX1 + 1, fy + 3, "#4e595f")
    for k, yy in enumerate(range(T, FT - 2)): r(X0, yy, X1, yy + 1, mix("#b3bdc2", "#9aa6ac", k / (FT - 2 - T)))   # la tapa
    r(X0, T, X1, T + 1, "#cfd8dc")
    r(PX0 - 2, T + 1, PX1 + 2, T + 5, "#8c979d"); r(PX0 - 2, T + 1, PX1 + 2, T + 2, "#c3ccd1"); r(PX0 - 2, T + 4, PX1 + 2, T + 5, "#5f6a70")   # el collar del conducto
    GX0, GX1 = 23, X1 - 3                                                       # rejilla de salida
    r(GX0, T + 2, GX1, FT - 4, "#4a555b")
    for gx in range(GX0 + 1, GX1 - 1, 3): r(gx, T + 3, gx + 2, FT - 5, "#2f383d"); r(gx, T + 3, gx + 2, T + 4, "#6d787e")
    r(GX0, FT - 4, GX1, FT - 3, "#c3ccd1"); r(X0, FT - 2, X1, FT, "#d8e0e4")    # (y el canto con luz)
    for k, yy in enumerate(range(FT, Y1)): r(X0, yy, X1, yy + 1, mix("#8a979e", "#5d6970", k / (Y1 - FT - 1)))   # el frente, mas oscuro abajo
    LX0, LX1 = X0 + 3, X0 + 23 + (W_ - 48)                                      # lamas de entrada
    r(LX0 - 1, FT + 3, LX1 + 1, Y1 - 7, "#3f494f")
    for ly in range(FT + 4, Y1 - 8, 3): r(LX0, ly, LX1, ly + 1, "#a4afb5"); r(LX0, ly + 1, LX1, ly + 2, "#5a656b"); r(LX0, ly + 2, LX1, ly + 3, "#2f383d")
    JX = LX1 + 2; r(JX, FT + 1, JX + 1, Y1 - 4, "#4f5a60"); r(JX + 1, FT + 1, JX + 2, Y1 - 4, "#9aa6ac")   # junta
    QX0 = JX + 4                                                                # panel: pantalla, pilotos y la placa del rayo
    r(QX0, FT + 3, X1 - 5, FT + 11, "#2f383d"); r(QX0 + 1, FT + 4, X1 - 6, FT + 10, "#3d7a80"); r(QX0 + 2, FT + 6, X1 - 8, FT + 7, "#7fc0c0"); r(QX0 + 2, FT + 8, QX0 + 6, FT + 9, "#7fc0c0")
    for k, c in enumerate(("#5aa877", "#c49a48", "#b85448")): r(QX0 + 1 + k * 4, FT + 13, QX0 + 3 + k * 4, FT + 15, c); r(QX0 + 1 + k * 4, FT + 13, QX0 + 2 + k * 4, FT + 14, "#e8eef0")
    YX, YY = QX0 + 1, FT + 16
    r(YX - 1, YY - 1, YX + 10, YY + 10, "#3a3f2e"); r(YX, YY, YX + 9, YY + 9, "#c9b25a"); r(YX, YY, YX + 9, YY + 1, "#e0cf8a")
    for k, (dx, bw) in enumerate(((4, 2), (3, 2), (2, 3), (1, 6), (3, 3), (2, 2), (1, 2), (1, 1))): r(YX + 1 + dx, YY + 1 + k, YX + 1 + dx + bw, YY + 2 + k, "#3a3f2e")
    r(X0, Y1 - 5, X1, Y1, "#3c464c")                                            # zocalo con bandas de peligro
    for px in range(X0 + 1, X1 - 1):
        for py in range(Y1 - 4, Y1 - 1): r(px, py, px + 1, py + 1, "#a8902e" if ((px + py) // 3) % 2 == 0 else "#2e3336")
    r(X1 - 3, FT, X1, Y1 - 5, "#56626a")                                        # el costado, en sombra
    d.rectangle((X0, T, X1 - 1, Y1 - 1), outline=hexc(OUT) + (255,))           # contorno, con las esquinas redondeadas
    for cx, cy, ix, iy in ((X0, T, 1, 1), (X1 - 1, T, -1, 1), (X0, Y1 - 1, 1, -1), (X1 - 1, Y1 - 1, -1, -1)):
        im.putpixel((cx, cy), (0, 0, 0, 0)); im.putpixel((cx + ix, cy + iy), hexc(OUT) + (255,))
    for x_ in (PX0, PX1 - 1): r(x_, 0, x_ + 1, T + 1, OUT)
    return im.crop(im.getbbox())
Room.sprite(F, 2, 9, 4, generator(4)); Room.steel_boxes(F, 6, 9, 3, 3); Room.steel_boxes(F, 12, 9, 2); Room.steel_boxes(F, 21, 12, 2)   # (y obstaculos en el camino al generador)
# la sala de detras de la camara estanca de Hal
shelf(52, 34, "ammo"); F.cot(48, 36)                                             # punto de descanso: el PC de los Centros Pokemon (el de la carpa del
pcs = bw_pc(); PCX, PCY = 48, 34                                                 #   helipuerto) en la esquina, el catre a la izquierda y una estanteria
                                                                                 #   a la derecha de la puerta (almacen_b2_events.rb)
F.shadow(PCX * A + 2, (PCY + 1) * A - 3, (PCX + 1) * A - 2, 3); F.obj.alpha_composite(pcs, (PCX * A + (A - pcs.width) // 2, (PCY + 1) * A - 1 - pcs.height))
F.block(PCX, PCY, 1, 1); F.high.add((PCX, PCY - 1))

# =============================== GUARDAR ===============================
CABIN = cells(LIFT[0] - 1, CAB_Y0 + 1, LIFT[1] + 1, CAB_Y0 + 2) | cells(LIFT[0], CAB_Y0 + 3, LIFT[1], CAB_Y0 + 4)
CAB_RECT = cells(CAB_X0, CAB_Y0, CAB_X0 + 5, CAB_Y0 + 4)
for st in (F.behind, F.cap_cells, F.lintels, F.lintel_sides, F.high): st -= CAB_RECT   # (la cabina, sin prioridad: la pinta el plugin)
FLOOR = (AIR_FLOOR | AIR1 | CORR | HALL | STRIP | SAFE | SW_FLOOR | AIR2 | SALA | DEAD | cells(15, 51, 53, 52)
         | set().union(*L_ROOMS, *R_ROOMS, *LANES) | FACE_DOOR_CELLS | BEHIND | GLASS_BASE)
WALK = ((FLOOR - F.blocked) | FACE_DOOR_CELLS) | CABIN
# la escena del Ninja: cada tiempo, sus casillas (suelo y objetos) como baldosas aparte, y el mapa, limpio (como antes de los gritos)
gsw, osw = {}, {}
for name, cl, g1, o1, _, _ in STAGES:
    for x, y in cl:
        sl = (slice(y * A, (y + 1) * A), slice(x * A, (x + 1) * A))
        gsw[f"{name}_{x}_{y}_g"] = (x, y, g1[sl].copy()); osw[f"{name}_{x}_{y}_o"] = (x, y, Image.fromarray(o1[sl].copy()))
done = set()
for _, cl, _, _, g0, o0 in STAGES:                                                # (cada casilla, como estaba antes del primer tiempo que la cambia)
    for x, y in cl:
        if (x, y) in done: continue
        done.add((x, y)); sl = (slice(y * A, (y + 1) * A), slice(x * A, (x + 1) * A)); G[sl] = g0[sl]; F.obj.paste(Image.fromarray(o0[sl].copy()), (x * A, y * A))
n = F.save("almacen_b2", "Shadow Moses Nuke B2", WALK, swaps=osw, gswaps=gsw)
ex = json.load(open(OUT + "almacen_b2_blocks.json"))["extra"]
pts = {"lift": [(x, 9) for x in LIFT], "lift_arrive": [(x, 10) for x in LIFT],
       "doors": {k: list(v) for k, v in dict(gas=(29, 22, 0), air1=(29, 16, 0), switch=(4, 16, 0), hal=HAL_DOOR, air2=AIR2_DOOR, sala=SALA_DOOR, lab=LAB_DOOR).items()},
       "left_doors": [list(d) for d in L_DOORS], "right_doors": [list(d) for d in R_DOORS],
       "glass": [[d[0], d[1], d[2], (d[0], d[1]) in GLASS_IN] for d in L_DOORS + R_DOORS ],      # puertas de cristal: x, pie, nivel, y si se ven desde dentro
       "decon": [list(d) for d in DECON], "decon1": [list(d) for d in DECON1], "bodies": [list(b[:3]) for b in BODIES], "dying": list(DYING[:2]), "smashed": list(SMASHED[:2]),
       "story": [[name, [[x, y, ex[f"{name}_{x}_{y}_g"], None, ex[f"{name}_{x}_{y}_o"]] for x, y in cl]] for name, cl, _, _, _, _ in STAGES], "corridor": [28, 23, 31, 47], "strip": [15, 48, 49, 50]}
json.dump(pts, open(OUT + "almacen_b2_points.json", "w"))
print(f"almacen B2: {n} tiles; {len(WALK)} casillas transitables")
