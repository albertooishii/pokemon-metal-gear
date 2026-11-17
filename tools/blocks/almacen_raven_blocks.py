#!/usr/bin/env python3
"""El almacen frigorifico de Vulcan Raven (mapa 122; MGS1, tras el montacargas; boceto aprobado: work/planos/almacen_raven_plano.py; piezas:
almacen_raven.py): 15 montones de 4 contenedores (gris azulado) en 3 filas de 5, los de los lados contra las paredes, con pasillos entre
ellos en las dos direcciones; arriba, la pared escarchada (con sus lamparas) y la puerta 7 en medio (la corredera helada: MGGate); abajo,
la puerta 6 vista desde dentro (su hueco, como la salida del piso 1 del montacargas), por la que se llega del piso 3. Todo escarchado.
Uso: PYTHONPATH=tools/pilfix python3 tools/blocks/almacen_raven_blocks.py"""
import sys, json
sys.path.insert(0, "tools/blocks")
from PIL import Image
from sotano import Floor, A, cells, OUT
from compuerta import exit_gap
import montacargas as mc
import almacen_raven as ar

W, H = 48, 32
COLS, ROWS = [1, 11, 21, 31, 41], [7, 15, 23]          # los montones (6x5: tapa de 3 filas y cara de 2), con pasillos de 4 y 3 filas libres
DOOR = 23                                              # las puertas 7 (arriba) y 6 (abajo): x 23-24, la columna del centro
F = Floor(W, H)
walk = cells(1, 4, W - 2, H - 2)
F.face(0, W - 1, 3, "steel", top=False, rows=4)
F.caps([(0, 0, 4, H - 2), (W - 1, W - 1, 4, H - 2)])   # (las paredes de los lados; fuera, negro)
mc.frost(F, set())                                     # la pared, escarchada, con sus carambanos
F.paint(walk, ar.ICE_SLAB)                             # el suelo de losas
mc.wall_lamps(F, [X * A + 4 for X in (8, 18, 29, 39)], A + 2)   # las lamparas de la pared (MGS1: los paneles de luz del fondo)
gate = mc.icy_gate(F, DOOR, 3)                         # la puerta 7
mc.iced(F, lambda: exit_gap(F.R, F.d, F.C, DOOR * A, (DOOR + 2) * A, (H - 1) * A))   # la puerta 6, desde dentro
for n, (x, y) in enumerate((x, y) for y in ROWS for x in COLS): ar.pile(F, x, y, "B", seed=n)
walk -= F.blocked
mc.rime(F, walk)                                       # la escarcha al pie de las paredes y de los montones
n = F.save("almacen_raven", "Shadow Moses Cold Storage", walk, swaps=gate)
mc.flat(F).resize((W * A * 2, H * A * 2), Image.NEAREST).save("work/capturas/almacen_raven_mapa.png")
points = {"door7": [[DOOR, 3], [DOOR + 1, 3]], "gate_cells": sorted(cells(DOOR - 1, 1, DOOR + 2, 3)),
          "door6": [[DOOR, H - 1], [DOOR + 1, H - 1]], "arrive": [DOOR, H - 2], "piles": [[x, y] for y in ROWS for x in COLS]}
json.dump(points, open(OUT + "almacen_raven_points.json", "w"))
print(f"almacen de Raven: {n} tiles")
