#!/usr/bin/env python3
"""El almacen frigorifico de Vulcan Raven (mapa 122; MGS1, tras el montacargas; boceto aprobado: work/planos/almacen_raven_plano.py; piezas:
almacen_raven.py): 15 montones de 4 contenedores (gris azulado) en 3 filas de 5, los de los lados contra las paredes, con pasillos entre
ellos en las dos direcciones; arriba, la pared escarchada (con sus lamparas) y la puerta 7 en medio (la corredera helada: MGGate); abajo,
la puerta 6 vista desde dentro (su hueco, como la salida del piso 1 del montacargas), por la que se llega del piso 3. Todo escarchado.
Uso: PYTHONPATH=tools/pilfix python3 tools/blocks/almacen_raven_blocks.py"""
import sys, json
import numpy as np
sys.path.insert(0, "tools/blocks")
from PIL import Image
from sotano import Floor, A, cells, OUT
from compuerta import exit_gap
import montacargas as mc
import almacen_raven as ar

W, H = 48, 32
COLS, ROWS = [1, 11, 21, 31, 41], [7, 15, 23]          # los montones (6x5: tapa de 3 filas y cara de 2), con pasillos de 4 y 3 filas libres
DX = 21 * A + 8                                        # las puertas 7 (arriba) y 6 (abajo), de 5 casillas (como la del alto horno), centradas
DX1 = DX + mc.GATE_W * A                               #   en la columna del centro (sus 6 casillas: desde media casilla)
F = Floor(W, H)
walk = cells(1, 4, W - 2, H - 2)
F.face(0, W - 1, 3, "steel", top=False, rows=4)
F.caps([(0, 0, 4, H - 2), (W - 1, W - 1, 4, H - 2)])   # (las paredes de los lados; fuera, negro)
mc.frost(F, set())                                     # la pared, escarchada, con sus carambanos
F.paint(walk, ar.ICE_SLAB)                             # el suelo de losas
mc.wall_lamps(F, [X * A + 4 for X in (8, 18, 29, 39)], A + 2)   # las lamparas de la pared (MGS1: los paneles de luz del fondo)
gate = mc.icy_gate(F, DX, 3, 7)                        # la puerta 7
mc.iced(F, lambda: exit_gap(F.R, F.d, F.C, DX, DX1, (H - 1) * A))   # la puerta 6, desde dentro (como la salida del piso 1)
for n, (x, y) in enumerate((x, y) for y in ROWS for x in COLS): ar.pile(F, x, y, "B", seed=n)
walk -= F.blocked
mc.rime(F, walk)                                       # la escarcha al pie de las paredes y de los montones
back = set().union(*(cells(x, y + 1, x + 5, y + 1) for y in ROWS for x in COLS))   # (el autor: por detras de cada monton solo se pasa por una
F.blocked |= back; walk -= back                        #   fila, la de arriba de su tapa; en la segunda no se veia a Snake. Despues de
                                                       #   la escarcha, que va alrededor de su base)
# los contenedores que empuja Raven (raven.rb): cada uno de los de delante de cada monton cae girado en el hueco de debajo (CG: 45 grados el
# de la derecha, -45 el de la izquierda) y su monton se queda con su hueco (sus baldosas: "hole<monton>_<cual>_<x>_<y>"); de cada uno, lo
# que tapa al caer (las casillas que pisa lo que ocupa en el suelo) y lo que deja libre (la ultima fila de su sitio)
import contenedor_girado as cg
from PIL import ImageDraw
spots, holes = [], {}
DROP = 12                                              # (el autor: el caido, algo mas abajo, para que corte el paso tambien por la fila de
                                                       #   detras del monton de abajo, que se pisa; con 12 px cortan todos: cut. Los de la
                                                       #   ultima fila, no: debajo esta la pared de la puerta 6)
PILES = [(x, y) for y in ROWS for x in COLS]
def fallen_mask(ang, X1, Y1):
    """lo que tapa el dibujo del contenedor caido (girado ang, con el centro de su base en X1, Y1 px): una mascara del mapa con un margen O
    (los de los bordes se salen un poco)"""
    al = np.asarray(cg.draw(ang))[..., 3] == 255                         # (solo el contenedor: no su sombra)
    O = 4 * A
    M = np.zeros(((H * A) + (2 * O), (W * A) + (2 * O)), bool); sx0, sy0 = X1 - cg.CX + O, Y1 - cg.CY + O
    M[sy0:sy0 + cg.S, sx0:sx0 + cg.S] = al
    return M, O

def hidden_behind(M, O, Y1, around):
    """las casillas de around en las que alguien de pie, detras del contenedor caido, queda tapado hasta la cabeza: mas de un cuarto de
    ella (sus 10 px de arriba, en lo que ocupa Snake: 12 de ancho y 28 de alto)"""
    out = []
    for cx, cy in sorted(around):
        bot = (cy + 1) * A + O; lx = (cx * A) + O
        if bot - O >= Y1 + 22: continue                                 # (delante de el: se le dibuja encima, raven.rb)
        if M[bot - 28:bot - 18, lx + 2:lx + 14].mean() > 0.25: out.append([cx, cy])
    return out

def cut(sp, x, y):
    """si el contenedor caido corta el paso de un lado al otro de su tramo de pasillo: entre los pasillos de los lados (o la pared), por
    sus filas, su hueco y la de detras del monton de abajo"""
    w = (walk | {tuple(c) for c in sp["hole"]}) - {tuple(c) for c in sp["cells"]}
    region = cells(x, y + 4, x + 5, y + 8)
    start = [c for c in region if c[0] == x and c in w]; seen = set(start); q = list(start)
    while q:
        cx, cy = q.pop()
        for n in ((cx + 1, cy), (cx - 1, cy), (cx, cy + 1), (cx, cy - 1)):
            if n in region and n in w and n not in seen: seen.add(n); q.append(n)
    return not any(c[0] == x + 5 for c in seen)

def ration_cell(M, O, X1, Y1, around, taken):
    """donde sale la racion de debajo del contenedor caido (raven.rb): la casilla del pasillo, libre, mas cerca de su centro, en la que se
    ve entera (ni detras de el ni en la fila de arriba de un monton, que la tapa)"""
    best = None
    for cx, cy in sorted(around):
        if (cx, cy) not in walk or [cx, cy] in taken or any(cy == py for _, py in PILES): continue
        if (cy + 1) * A < Y1 + 22 and M[(cy * A) + O:((cy + 1) * A) + O, (cx * A) + O:((cx + 1) * A) + O].mean() > 0.05: continue
        d = ((cx * A) + 8 - X1) ** 2 + ((cy * A) + 8 - Y1) ** 2
        if best is None or d < best[0]: best = (d, [cx, cy])
    return best[1]
for n, (x, y) in enumerate((x, y) for y in ROWS for x in COLS):
    for i in (0, 1):
        T = Floor(W, H); T.obj = F.obj.copy(); T.obj.paste((0, 0, 0, 0), (x * A, y * A, (x + 6) * A, (y + 6) * A)); T.d = ImageDraw.Draw(T.obj)
        ar.pile(T, x, y, "B", seed=n, missing=i)
        for cx, cy in sorted(cells(x, y, x + 5, y + 5)):
            holes[f"hole{n}_{i}_{cx}_{cy}"] = (cx, cy, T.obj.crop((cx * A, cy * A, (cx + 1) * A, (cy + 1) * A)))
        ang = 45 if i else -45
        X0 = (x + 3 * i) * A + ar.CW // 2; Y0 = y * A + 2 * ar.CH + ar.FH - ar.CH // 2   # (el centro de su base, en el monton)
        X1, Y1 = X0, (y + 5) * A + 3 * A // 2 + (DROP if y != ROWS[-1] else 0)            # (y en el hueco de debajo: sus 3 filas)
        fp = cg.footprint(ang, X1, Y1)
        spots.append({"pile": n, "missing": i, "angle": ang, "from": [X0, Y0], "to": [X1, Y1],
                      "cells": [[cx, cy] for cx, cy in sorted(cells(x - 1, y + 4, x + 6, y + 9))   # (las que pisa algo mas que una punta)
                                if any(cg.inside((cx * A + 8 + dx, cy * A + 8 + dy), fp) for dx in (-4, 0, 4) for dy in (-4, 0, 4))],
                      "hole": [[cx, y + 4] for cx in range(x + 3 * i, x + 3 * i + 3)],
                      "tiles": [[cx, cy] for cx, cy in sorted(cells(x, y, x + 5, y + 5))]})
        sp = spots[-1]; M, O = fallen_mask(ang, X1, Y1)
        behind = hidden_behind(M, O, Y1, cells(x - 1, y + 4, x + 6, y + 8))          # (como en los montones: por detras, solo donde se le
        sp["cells"] += [c for c in behind if c not in sp["cells"]]                  #   ve la cabeza entera)
        sp["hole"] = [c for c in sp["hole"] if c not in behind]
        if not cut(sp, x, y): print(f"  ¡el contenedor {sp['pile']}/{i} no corta el paso!")
        sp["ration"] = ration_cell(M, O, X1, Y1, cells(x - 1, y + 5, x + 6, y + 7), sp["cells"])   # (la racion que sale de debajo)
n = F.save("almacen_raven", "Shadow Moses Cold Storage", walk, swaps={**gate, **holes})
mc.flat(F).resize((W * A * 2, H * A * 2), Image.NEAREST).save("work/capturas/almacen_raven_mapa.png")
c0, c1 = DX // A, (DX1 - 1) // A                       # (las columnas que toca: las de las medias casillas, solo para darle a A en la 7;
points = {"door7": [[x, 3] for x in range(c0, c1 + 1)], "gate_cells": sorted(cells(c0, 1, c1, 3)), "reader7": [(DX1 + 9) // A, 3],   #   por la 6
          "door6": [[x, H - 1] for x in range(c0 + 1, c1)], "arrive_y": H - 2, "piles": [[x, y] for y in ROWS for x in COLS],   #   se sale por las
          "spots": spots}                                                                                                       #   enteras)
json.dump(points, open(OUT + "almacen_raven_points.json", "w"))
print(f"almacen de Raven: {n} tiles")
