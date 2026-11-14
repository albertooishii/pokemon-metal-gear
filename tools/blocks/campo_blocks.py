#!/usr/bin/env python3
"""El campo nevado (MGS1, cap. 20; plano aprobado: work/planos/campo_plano.py, medido sobre VGCartography a 35 px por casilla), 70x42, con
bloques. El recinto vallado (la valla de reja de obra.py), nieve con huellas, y alrededor el bosque de pinos nevados (tools/blocks/pino.py,
la variante A). Al norte, contra la valla: el alto horno (puerta 6), el almacen (puerta 7) y la entrada a la base (puerta 6); a los lados,
las cuatro casetas (sus puertas, mas adelante); abajo a la izquierda, el patio del camion con su muro bajo; abajo, entre los pinos, el
muro de hormigon de la Torre B (visto desde arriba, con nieve; del ancho de la torre, 22 casillas, como su planta baja) con su puerta, como
la puerta de carga del Canon: se entra pulsando abajo. Alrededor, el bosque. Por el medio, las lomas de nieve y roca (se saltan hacia abajo, como en Pokemon; cubren de los
disparos de Wolf) y tres zonas de hierba alta nevada. Los escondites de Wolf, tras sus pinos. La estructura de vigas del original: la de la Torre B (las
columnas de celosia y las vigas en A de su fachada, torre.py), sobre su muro, delante de todo (en el aire: se pasa por detras).
Salida en work/blocks/: tileset, campo_blocks.json, campo_points.json y vista previa. Uso: python3 tools/blocks/campo_blocks.py [--ascii]"""
import sys, json
sys.path.insert(0, "tools/blocks"); sys.path.insert(0, "tools")
import numpy as np
from PIL import Image, ImageDraw
from sotano import Floor, A, OUT, cells, lerp
from nieve import SNOW, rock, snow_grass, snow_building, low_wall_path, hexc
from obra import fence_path
import torre
from truck_art import truck
from pino import pine
from paracaidas import parachute
from paintlib import rng

W, H = 70, 42
# =============================== EL PLANO (en casillas del mapa) ===============================
YARD = cells(5, 13, 57, 36)                                                     # el recinto: la nieve que se pisa
GAPS_N = cells(5, 13, 17, 13) | cells(27, 11, 57, 12)                          # hasta la valla del norte y las fachadas de los edificios
OUT_SW = cells(5, 29, 22, 36)                                                   # fuera del muro del camion (abajo a la izquierda)...
TRUCK_YARD = cells(12, 21, 22, 31)                                              # ...menos el patio del camion
BUILDINGS = {"horno": (18, 5, 26, 12, 4), "almacen": (32, 5, 38, 11, 4), "base": (44, 4, 51, 10, 4)}   # x0, y0, x1, y1, filas de pared
DOORS = {"horno": (20, 12, 6), "almacen": (35, 11, 7), "base": (47, 10, 6)}     # (x, fila del pie, nivel de la tarjeta)
HUTS = {"a": (4, 14, 10, 20), "b": (9, 22, 15, 28), "c": (58, 13, 64, 20), "d": (57, 22, 63, 28)}   # las casetas (mas adelante, por dentro)
HUT_WALL = 3                                                                      # (las filas de su pared: lo que sube su dibujo sobre su base)
HUT_DOORS = {"a": (7, 20, 6), "b": (12, 28, 1), "c": (61, 20, 6), "d": (60, 28, 6)}   # sus puertas (en medio)
FENCES = [[(4, 12), (17, 12)], [(27, 10), (31, 10)], [(39, 10), (43, 10)], [(52, 10), (58, 10), (58, 15)],   # la valla (recorridos: sus
          [(4, 21), (4, 29), (10, 29)]]                                         #   esquinas en orden; obra.fence_path)
WALL = [(11, 29), (11, 31), (23, 31), (23, 37), (32, 37)]                       # el muro bajo del patio del camion (nieve.low_wall_path), hasta la torre
TRUCK = (18, 25, 3, 5)                                                           # x, y, ancho, alto (la caja; el capo asoma arriba)
TOWER = (34, 55)                                                                  # la Torre B (columnas): su muro, en la ultima fila, y delante su
BAY = cells(TOWER[0], 37, TOWER[1], H - 2)                                        #   explanada, entre los pinos
GATE = (36, 37)                                                                   # su puerta, de dos (MGS1: a la izquierda; mira al norte, no se veria su
                                                                                  #   cara); por dentro, la del pasillo es de una
FRAME = (41, 53)                                                                  # su estructura de vigas (columnas entre las de celosia, a sus lados: de
BEAMS = (33, 37)                                                                  #   la derecha de la puerta al final de la torre) y las filas de sus vigas
                                                                                  #   (la de arriba y la de en medio, con las de A entre ellas)
RIDGES = [(20, 24, 22), (25, 29, 21), (30, 33, 22), (34, 37, 21), (38, 41, 20), (42, 46, 19)]   # lomas (x0, x1, fila)
GRASS = cells(25, 28, 31, 31) | cells(43, 21, 48, 23) | cells(5, 22, 7, 27)      # hierba alta nevada (salvajes)
PINES = [(13, 17), (16, 17), (19, 17), (24, 17), (27, 18), (30, 16), (42, 16), (46, 16), (49, 17), (52, 16), (55, 15), (13, 20),
         (55, 26), (50, 29), (52, 29), (28, 36)]                                # los del recinto (tronco: abajo a la izquierda)
PINES += [(x, 26) for x in (24, 27, 30, 33, 39, 42, 45, 48, 51)] + [(x, 32) for x in (34, 41, 44, 47, 50)]   # y dos hileras de mas (el autor,
                                                                                  #   16-nov-2026: a Wolf se la busca de cerca, entre arboles;
                                                                                  #   el hueco de en medio, el camino de la llegada)
WOLF = [(42, 15), (16, 16), (47, 11)]                                           # sus escondites (tras su pino) y, el tercero, acorralada
PARACHUTE = (58, 33)                                                              # el pino del paracaidas: fuera, al borde del bosque, bajo la caseta de abajo
                                                                                  #   a la derecha (desde el campo se ve)

F = Floor(W, H); R = F.R
F.paint(cells(0, 0, W - 1, H - 1), SNOW)                                         # todo nieve (lo de fuera, bajo el bosque)
HUT_PATHS = cells(58, 21, 61, 21) | cells(58, 29, 60, 29)                        # (hasta las puertas de las casetas de la derecha: dan fuera del recinto)
INSIDE = (YARD | GAPS_N) - OUT_SW | TRUCK_YARD | BAY | HUT_PATHS
DOOR_B = cells(GATE[0], H - 1, GATE[1], H - 1)                                    # (las casillas de su puerta: se pisan y se entra)
# =============================== LO QUE SE DIBUJA, DE ATRAS ADELANTE ===============================
# cada cosa, por la fila del suelo de lo mas al sur que tiene (lo de delante tapa a lo de detras): los edificios y las casetas (con sus
# puertas), las vallas (la que baja hasta la caseta de arriba a la derecha, por detras de ella: su techo la tapa), el muro del camion, el
# camion, las lomas y todos los pinos (los del recinto, el del paracaidas y el bosque de fuera)
from hangar_rooms import Room
face, veta = rock(W * A, H * A); r = rng(31)
def building(x0, y0, x1, y1, wall, door):
    snow_building(F, x0, y0, x1, y1, wall)
    x, yb, lv = door; F.door_gaps([(x, yb)]); Room.plaque(F, x * A + 4, (yb - 2) * A + 3, lv)   # su puerta (la hoja, un evento door_b1) y su placa
    R(x * A, (yb - 1) * A + 2, (x + 1) * A, (yb + 1) * A, (14, 17, 20, 255))        # (su hueco, oscuro: lo tapa la hoja)
def ridge(x0, x1, y):                                                             # una loma de nieve y roca (redondeada: mas baja en los extremos)
    X0, X1, Y = x0 * A + 2, (x1 + 1) * A - 2, y * A; n_ = X1 - X0
    top = [Y + 3 + int(2 * np.sin(i / 3.0 + x0)) + int(r.integers(0, 2)) + int(10 * max(0.0, 1 - min(i, n_ - 1 - i) / 10.0) ** 2) for i in range(n_)]
    for i, xx in enumerate(range(X0, X1)):
        t = top[i]; R(xx, t, xx + 1, t + 5, "#e3eaf3"); R(xx, t + 5, xx + 1, t + 6, "#b9c5d6")   # la nieve de encima
        for yy in range(t + 6, Y + A - 1): R(xx, yy, xx + 1, yy + 1, tuple(int(v * 0.9) for v in face[yy, xx]) + (255,))   # la roca, en sombra
    R(X0, Y + A - 1, X1, Y + A, "#232a3a"); F.shadow(X0, Y + A, X1, h=4); F.ledges |= cells(x0, y, x1, y)   # (un salto de Pokemon, como
    #                                                                               las lomas del Canon: se bajan saltando)
def tower():                                                                      # la Torre B, al sur: como la puerta de carga del Canon, su muro de
    X0, X1, Y = TOWER[0] * A, (TOWER[1] + 1) * A, (H - 1) * A                     #   hormigon visto desde arriba, con nieve, y su puerta abierta
    R(X0, Y, X1, H * A, "#5d6873"); R(X0, Y, X1, Y + 5, "#e8eef5"); R(X0, Y + 5, X1, Y + 6, "#aeb9c7"); R(X0, Y + 6, X1, Y + 7, "#7a8692")
    R(X0, Y, X0 + 1, H * A, "#4b5462"); R(X1 - 1, Y, X1, H * A, "#4b5462")        # (sus extremos, entre los pinos: la arista)
    torre.exit_bottom(F, GATE, H - 1); F.blocked |= cells(TOWER[0], H - 1, TOWER[1], H - 1) - DOOR_B   # (con su felpudo, mitad y mitad)
def frame():                                                                      # la estructura de la Torre B: delante de todo (en el aire)
    o, dd = F.obj, F.d; F.obj, F.d = F.air, ImageDraw.Draw(F.air)
    X0, X1, (b0, b1) = FRAME[0] * A, (FRAME[1] + 1) * A, (y * A for y in BEAMS)
    torre.frame_a(F, b0, b1 - b0, X0, X1, wall=False)
    for by in (b0, b1): torre.beam_h(F, by, X0, X1); torre.icicles(F, by, X0, X1)
    torre.columns(F, X0, X1, b0 - 12, H * A)
    ar = np.array(F.air); inner = (ar[..., :3] == hexc("#1d2327")).all(-1) & (ar[..., 3] == 255)   # (sus columnas, de celosia: por dentro se ve
    ar[inner] = (22, 28, 40, 70); F.air.paste(Image.fromarray(ar))                                #   la nieve de detras, en su sombra)
    F.obj, F.d = o, dd
def truck_at():
    tx, ty, tw, th = TRUCK; F.obj.alpha_composite(truck(), (tx * A, ty * A - 6)); F.blocked |= cells(tx, ty, tx + tw - 1, ty + th - 1)
    F.high |= cells(tx, ty - 1, tx + tw - 1, ty - 1)
seg_cells = lambda path: {(x, y) for (ax, ay), (bx, by) in zip(path, path[1:]) for x in range(min(ax, bx), max(ax, bx) + 1) for y in range(min(ay, by), max(ay, by) + 1)}
FENCE_ROWS = cells(4, 12, 17, 12) | cells(52, 10, 58, 10)                         # las vallas con nieve a su lado (la de arriba a la izquierda, desde
#                                                                                 la franja; la de arriba a la derecha, desde detras de la caseta C):
#                                                                                 se pasa por detras, a lo largo de su fila, tapado por ella (el
#                                                                                 autor); sin cruzarla ni meterse en los pinos. Las de entre los
#                                                                                 edificios y la de la caseta B no tienen por donde entrar
taken = INSIDE | cells(TOWER[0], H - 1, TOWER[1], H + 1) | seg_cells(WALL) | cells(TRUCK[0], TRUCK[1], TRUCK[0] + 2, TRUCK[1] + 4)
taken |= set().union(*(seg_cells(p_) for p_ in FENCES)) | set().union(*(cells(x0, y, x1, y) for x0, x1, y in RIDGES))
taken |= set().union(*(cells(x, y - 2, x + 1, y) for x, y in PINES)) | cells(PARACHUTE[0], PARACHUTE[1] - 3, PARACHUTE[0] + 2, PARACHUTE[1])
for x0, y0, x1, y1, _ in BUILDINGS.values(): taken |= cells(x0 - 1, y0, x1 + 1, y1 + 1)
for x0, y0, x1, y1 in HUTS.values(): taken |= cells(x0 - 1, y0, x1 + 1, y1 + 1)
over = taken - seg_cells(WALL)                                                    # (la copa de un pino del bosque puede tapar el muro: esta delante)
forest = [(x, y) for y in range(1, H + 2, 2) for x in range(-1 + (y // 2) % 2, W, 2)
          if not (cells(x, y - 1, x + 1, y) & taken) and not (cells(x, y - 2, x + 1, y - 2) & over)]   # (al tresbolillo)
forest += [(16, 11)]                                                              # (el autor: un pino donde la valla de arriba a la izquierda acaba
#                                                                                 contra el alto horno; si no, quedaba un hueco por el que no se subia)
items = [(y1, lambda b=b, k=k: building(*b, DOORS[k])) for k, b in BUILDINGS.items()]
items += [(y1, lambda b=b, k=k: building(*b, HUT_WALL, HUT_DOORS[k])) for k, b in HUTS.items() for y1 in [b[3]]]
items += [(max(y for _, y in p_), lambda p_=p_: fence_path(F, p_)) for p_ in FENCES]
items += [(WALL[2][1], lambda: low_wall_path(F, WALL)), (TRUCK[1] + TRUCK[3] - 1, truck_at), (H, tower), (H + 1, frame)]   # (el muro, por su tramo de arriba: los pinos
items += [(y, lambda a=a, b=b, y=y: ridge(a, b, y)) for a, b, y in RIDGES]                      #   de fuera, al sur, lo tapan)
items += [(y, lambda x=x, y=y: pine(F, x, y)) for x, y in PINES + forest] + [(PARACHUTE[1], lambda: parachute(F, *PARACHUTE))]
for _, draw in sorted(items, key=lambda t: t[0]): draw()
# las casetas, como todo lo que se ve en perspectiva: su base no se pisa; lo de arriba de su dibujo (lo que sube su pared), si, por detras,
# tapando a Snake (el autor: como en todos los escenarios; Floor.rise, la prioridad); sin cruzar la valla que baja hasta la caseta C
hut_rise = set().union(*(cells(x0, y0, x1, y0 + HUT_WALL - 1) for x0, y0, x1, y1 in HUTS.values()))
F.blocked -= hut_rise; F.high |= hut_rise
# los tramos de arriba abajo de las vallas se dibujan en un borde de su casilla (obra.fence_path): el resto es nieve y se pisa; solo no se
# cruza ese borde (el autor). La de la caseta B, en su borde izquierdo; la que baja a la caseta C, en el derecho (tambien por detras de ella)
VSIDE = {(4, y): 2 for y in range(21, 29)} | {(58, y): 4 for y in range(11, 16)}   # casilla -> el lado que no se cruza (2: izquierda, 4: derecha)
F.blocked -= set(VSIDE)
for c, bit in VSIDE.items(): F.edge_bits[c] = F.edge_bits.get(c, 0) | bit
behind_h = set().union(*(cells(min(a[0], b[0]), a[1] - 2, max(a[0], b[0]), a[1] - 1) for p_ in FENCES for a, b in zip(p_, p_[1:]) if a[1] == b[1]))
F.high -= set(VSIDE) - hut_rise - behind_h                                        # (Snake, a su lado, la tapa a ella, no al reves (el autor);
#                                                                                 si, detras de una caseta o de una valla de frente)
F.grass.update(snow_grass(GRASS, A))                                              # la hierba alta nevada (salvajes)
# fuera del recinto, la nieve que queda libre hasta el bosque, desde el recinto (el autor: el tope, los pinos; sin meterse bajo las copas
# del bosque, ni en las casetas y edificios): a los lados de las casetas, detras de ellas y de la valla, junto a la Torre B... Lo que tapa
# por arriba (la valla, el pino del paracaidas) se pisa por detras, tapando a Snake, como los pinos del recinto
def reach(seeds, ok):
    seen, todo = set(seeds), list(seeds)
    while todo:
        x, y = todo.pop()
        for n in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if n in ok and n not in seen: seen.add(n); todo.append(n)
    return seen
canopy = set().union(*(cells(x, y - 2, x + 1, y - 1) for x, y in forest))      # (bajo las copas del bosque, no)
F.blocked -= FENCE_ROWS                                                           # (su fila: de lado a lado, no hacia arriba ni abajo; y por
F.edge_bits.update({c: 1 | 8 for c in FENCE_ROWS})                                #   encima de Snake: la prioridad 1, como lo de detras de un
F.pri.update({c: max(F.pri.get(c, 0), 1) for c in FENCE_ROWS})                    #   mueble alto; y lo de detras, los troncos y lo alto de la
F.pri.update({(x, y - 1): max(F.pri.get((x, y - 1), 0), 2) for x, y in FENCE_ROWS}) #   valla, le tapa la cabeza)
walls = set().union(*(cells(x0 - 1, y0 - 1, x1 + 1, y1) for x0, y0, x1, y1, _ in BUILDINGS.values()),   # (los edificios, con sus lados y
                    *(cells(x0, y0 + HUT_WALL, x1, y1) for x0, y0, x1, y1 in HUTS.values()))   #   su parte de atras: no se pasa por detras;
#                                                                                 las casetas, solo su base)
free = {c for c in cells(0, 0, W - 1, H - 1) if c not in F.blocked and c not in canopy} - (walls - FENCE_ROWS)   # (la fila de una valla,
#                                                                                 hasta pegado al edificio)
base = {c for c in INSIDE | DOOR_B if c not in F.blocked}
WALK = reach(base, free | base)
F.prints |= WALK                                                                  # (huellas en la nieve)
n = F.save("campo", "Shadow Moses Campo Nevado", WALK)
PTS = {"entry": [GATE[1], H - 2], "exit": sorted(map(list, DOOR_B)), "wolf": [list(c) for c in WOLF], "doors": {k: list(v) for k, v in DOORS.items()},
       "huts": {k: list(v) for k, v in HUT_DOORS.items()}, "parachute": list(PARACHUTE), "truck": list(TRUCK)}
json.dump(PTS, open(OUT + "campo_points.json", "w"))
print(f"campo: {n} tiles, {len(WALK)} casillas transitables, {len(forest)} pinos de bosque")
if "--ascii" in sys.argv:
    for y in range(H): print("%2d " % y + "".join("." if (x, y) in WALK else "#" for x in range(W)))
