#!/usr/bin/env python3
"""El campo nevado (MGS1, cap. 20; plano aprobado: work/planos/campo_plano.py, medido sobre VGCartography a 35 px por casilla), 70x42, con
bloques. El recinto vallado (la valla de reja de obra.py), nieve con huellas, y alrededor el bosque de pinos nevados (tools/blocks/pino.py,
la variante A). Al norte, contra la valla: el alto horno (puerta 6), el almacen (puerta 7) y la entrada a la base (puerta 6); a los lados,
las cuatro casetas (sus puertas, mas adelante); abajo a la izquierda, el patio del camion con su muro bajo; abajo en medio, la llegada de la
Torre B (el pasillo, por su puerta de nivel 6: un camino que sale por abajo). Por el medio, las lomas de nieve y roca (cubren de los
disparos de Wolf) y tres zonas de hierba alta nevada. Los escondites de Wolf, tras sus pinos. Sin la estructura de vigas del original (solo
adorno: quitada el 15-nov-2026).
Salida en work/blocks/: tileset, campo_blocks.json, campo_points.json y vista previa. Uso: python3 tools/blocks/campo_blocks.py [--ascii]"""
import sys, json
sys.path.insert(0, "tools/blocks"); sys.path.insert(0, "tools")
import numpy as np
from PIL import Image, ImageDraw
from sotano import Floor, A, OUT, cells, lerp
from nieve import SNOW, rock, snow_grass, snow_building, hexc
from obra import fence
from truck_art import truck
from pino import pine
from paintlib import rng

W, H = 70, 42
# =============================== EL PLANO (en casillas del mapa) ===============================
YARD = cells(5, 13, 57, 36) - cells(57, 29, 57, 36)                            # el recinto: la nieve que se pisa
GAPS_N = cells(5, 13, 17, 13) | cells(27, 11, 31, 12) | cells(39, 11, 43, 12) | cells(52, 11, 57, 12)   # hasta la valla del norte, entre edificios
OUT_SW = cells(5, 29, 22, 36)                                                   # fuera del muro del camion (abajo a la izquierda)...
TRUCK_YARD = cells(12, 21, 22, 31)                                              # ...menos el patio del camion
BUILDINGS = {"horno": (18, 7, 26, 14, 4), "almacen": (32, 7, 38, 13, 4), "base": (44, 5, 51, 11, 4)}   # x0, y0, x1, y1, filas de pared
DOORS = {"horno": (20, 14, 6), "almacen": (35, 13, 7), "base": (47, 11, 6)}     # (x, fila del pie, nivel de la tarjeta)
HUTS = {"a": (4, 14, 10, 20), "b": (9, 22, 15, 28), "c": (58, 13, 64, 20), "d": (57, 22, 63, 28)}   # las casetas (mas adelante, por dentro)
HUT_DOORS = {"a": (9, 20, 6), "b": (14, 28, 1), "c": (59, 20, 6), "d": (58, 28, 6)}   # sus puertas, de cara al campo
FENCES_H = [(10, 17, 12), (27, 31, 10), (39, 43, 10), (52, 57, 10), (38, 57, 37), (4, 10, 29)]   # valla: tramos horizontales (x0, x1,
FENCES_V = [(4, 21, 28), (57, 29, 36)]                                          #   fila) y verticales (x, y0, y1)
WALLS = [("v", 11, 29, 31), ("h", 11, 22, 31), ("v", 23, 31, 36), ("h", 23, 34, 37)]   # el muro bajo del patio del camion
TRUCK = (18, 25, 3, 5)                                                           # x, y, ancho, alto (la caja; el capo asoma arriba)
ENTRY = 36                                                                        # la llegada de la Torre B: un camino que sale por abajo (MGS1: su puerta
PATH = cells(ENTRY - 1, 37, ENTRY + 1, H - 1)                                     #   mira al norte, no se veria); se sale por la ultima fila
RIDGES = [(20, 24, 22), (25, 29, 21), (30, 33, 22), (34, 37, 21), (38, 41, 20), (42, 46, 19)]   # lomas (x0, x1, fila)
GRASS = cells(25, 28, 31, 31) | cells(43, 21, 48, 23) | cells(6, 22, 7, 27)      # hierba alta nevada (salvajes)
PINES = [(13, 17), (16, 17), (19, 17), (24, 17), (27, 18), (30, 16), (42, 16), (46, 16), (49, 17), (52, 16), (55, 15), (13, 20),
         (55, 26), (50, 29), (52, 29), (28, 36)]                                # los del recinto (tronco: abajo a la izquierda)
WOLF = [(42, 15), (16, 16), (47, 12)]                                           # sus escondites (tras su pino) y, el tercero, acorralada
PARACHUTE = (65, 26)                                                              # el pino del paracaidas, fuera de la valla

F = Floor(W, H); R = F.R
F.paint(cells(0, 0, W - 1, H - 1), SNOW)                                         # todo nieve (lo de fuera, bajo el bosque)
INSIDE = (YARD | GAPS_N) - OUT_SW | TRUCK_YARD
# =============================== LO DEL RECINTO ===============================
for k, (x0, y0, x1, y1, wall) in BUILDINGS.items():
    snow_building(F, x0, y0, x1, y1, wall)
for k, (x0, y0, x1, y1) in HUTS.items():
    snow_building(F, x0, y0, x1, y1, 3)
from hangar_rooms import Room
door_cells = set()
for x, yb, lv in list(DOORS.values()) + list(HUT_DOORS.values()):                 # las puertas (sus hojas, eventos door_b1), con su placa
    door_cells |= F.door_gaps([(x, yb)]); Room.plaque(F, x * A + 4, (yb - 2) * A + 3, lv)
    R(x * A, (yb - 1) * A + 2, (x + 1) * A, (yb + 1) * A, (14, 17, 20, 255))        # (su hueco, oscuro: lo tapa la hoja)
def fence_v(x, y0, y1):                                                           # la valla, de lado: la reja de rombos en una franja
    X = x * A + 5; top = 22; Ya, Yb = y0 * A - top + 4, (y1 + 1) * A - 3          #   estrecha entre sus dos largueros y, en cada casilla, un
    for yy in range(Ya, Yb):                                                      #   poste con su remate (lo de arriba sube lo alto de la valla)
        for xx in range(X + 1, X + 6):
            if (xx + yy) % 4 == 0 or (xx - yy) % 4 == 0: R(xx, yy, xx + 1, yy + 1, "#8a8f86")
    R(X, Ya, X + 1, Yb, "#c9cdc2"); R(X + 6, Ya, X + 7, Yb, "#5d625a")
    for y in range(y0, y1 + 1):
        Yp = (y + 1) * A - 9 if y > y0 else Ya
        R(X - 1, Yp, X + 8, Yp + 6, "#7d8278"); R(X - 1, Yp, X + 8, Yp + 2, "#c9cdc2"); R(X - 1, Yp + 5, X + 8, Yp + 6, "#4c5149")
    F.shadow(X + 7, y0 * A, X + 10, h=4); F.blocked |= cells(x, y0, x, y1); F.high |= {(x, y0 - 1)}
def low_wall(kind, a, b, c):                                                      # el muro bajo de hormigon del patio del camion: su tapa
    if kind == "h":                                                               #   con nieve, su cara (en sombra) y su sombra
        X0, X1, Y = a * A, (b + 1) * A, c * A
        R(X0, Y + 2, X1, Y + 6, "#e3eaf3"); R(X0, Y + 6, X1, Y + 7, "#b9c5d6")
        for k, yy in enumerate(range(Y + 7, Y + A)): R(X0, yy, X1, yy + 1, lerp("#7a8392", "#545d6b", k / (A - 8)))
        F.shadow(X0, Y + A, X1, h=4); F.blocked |= cells(a, c, b, c)
    else:
        X, Y0, Y1 = a * A + 4, b * A, (c + 1) * A
        R(X, Y0, X + 8, Y1, "#e3eaf3"); R(X + 6, Y0, X + 8, Y1, "#b9c5d6"); R(X - 1, Y0, X, Y1, "#545d6b"); R(X + 8, Y0, X + 9, Y1, "#545d6b")
        F.blocked |= cells(a, b, a, c)
for w_ in WALLS: low_wall(*w_)
tx, ty, tw, th = TRUCK; F.obj.alpha_composite(truck(), (tx * A, ty * A - 6)); F.blocked |= cells(tx, ty, tx + tw - 1, ty + th - 1)   # el camion
F.high |= cells(tx, ty - 1, tx + tw - 1, ty - 1)
# las lomas de nieve y roca: una casilla de alto, su cara de roca y la nieve por encima, con el borde irregular
face, veta = rock(W * A, H * A)
r = rng(31)
for x0, x1, y in RIDGES:                                                         # (redondeadas: mas bajas hacia los extremos)
    X0, X1, Y = x0 * A + 2, (x1 + 1) * A - 2, y * A; n_ = X1 - X0
    top = [Y + 3 + int(2 * np.sin(i / 3.0 + x0)) + int(r.integers(0, 2)) + int(10 * max(0.0, 1 - min(i, n_ - 1 - i) / 10.0) ** 2) for i in range(n_)]
    for i, xx in enumerate(range(X0, X1)):
        t = top[i]; R(xx, t, xx + 1, t + 5, "#e3eaf3"); R(xx, t + 5, xx + 1, t + 6, "#b9c5d6")   # la nieve de encima
        for yy in range(t + 6, Y + A - 1):
            c = face[yy, xx]; R(xx, yy, xx + 1, yy + 1, tuple(int(v * 0.9) for v in c) + (255,))   # la roca, en sombra
    R(X0, Y + A - 1, X1, Y + A, "#232a3a"); F.shadow(X0, Y + A, X1, h=4); F.blocked |= cells(x0, y, x1, y)
# la hierba alta nevada (salvajes) y los pinos (los del recinto, el del paracaidas y el bosque de fuera)
F.grass.update(snow_grass(GRASS, A))
for x, y in PINES + [PARACHUTE]: pine(F, x, y)
taken = set(F.blocked) | INSIDE | {(x, y) for x, y in PATH for x in (x - 1, x, x + 1)}
taken |= {(x, y) for x0, x1, y in FENCES_H for x in range(x0, x1 + 1)} | {(x, y) for x, y0, y1 in FENCES_V for y in range(y0, y1 + 1)}
for x0, y0, x1, y1, _ in BUILDINGS.values(): taken |= cells(x0 - 1, y0, x1 + 1, y1 + 1)
for x0, y0, x1, y1 in HUTS.values(): taken |= cells(x0 - 1, y0, x1 + 1, y1 + 1)
forest = []
for y in range(1, H + 2, 2):                                                      # el bosque: filas de pinos, al tresbolillo (de arriba abajo:
    for x in range(-1 + (y // 2) % 2, W, 2):                                       #   los de delante tapan a los de detras)
        if not (cells(x, y - 2, x + 1, y) & taken): forest.append((x, y))
# lo que se dibuja, de atras adelante: el bosque del norte, las vallas y el resto del bosque
for x, y in sorted(forest, key=lambda c: c[1]):
    if y < 13: pine(F, x, y)
for x0, x1, y in FENCES_H: fence(F, x0, y, x1 - x0 + 1)
for x, y0, y1 in FENCES_V: fence_v(x, y0, y1)
for x, y in sorted(forest, key=lambda c: c[1]):
    if y >= 13: pine(F, x, y)
WALK = {c for c in INSIDE | PATH if c not in F.blocked}
F.prints |= WALK                                                                  # (huellas en la nieve)
n = F.save("campo", "Shadow Moses Campo Nevado", WALK)
PTS = {"entry": [ENTRY, H - 2], "exit": [[x, H - 1] for x in range(ENTRY - 1, ENTRY + 2)], "wolf": [list(c) for c in WOLF], "doors": {k: list(v) for k, v in DOORS.items()},
       "huts": {k: list(v) for k, v in HUT_DOORS.items()}, "parachute": list(PARACHUTE), "truck": list(TRUCK)}
json.dump(PTS, open(OUT + "campo_points.json", "w"))
print(f"campo: {n} tiles, {len(WALK)} casillas transitables, {len(forest)} pinos de bosque")
if "--ascii" in sys.argv:
    for y in range(H): print("%2d " % y + "".join("." if (x, y) in WALK else "#" for x in range(W)))
