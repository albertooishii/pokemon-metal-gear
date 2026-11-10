#!/usr/bin/env python3
"""Torre de comunicaciones A (MGS1, cap. 18; plano aprobado: work/planos/torreA_plano.py), con los bloques del sotano (sotano.Floor).
Como las torres de Pokemon: cada piso, un mapa del tamano de la planta baja, unidos por escaleras de lado que se pisan para cambiar de
piso (pasarela.stairs_front_up / stairs_front_down, de frente: la que sube, hasta lo alto de la pared; la que baja, un hueco en el
suelo que sigue por un paso bajo la pared; se entra por abajo), en zigzag
(la que sube de un piso y la que baja del de encima, en el mismo sitio; la otra, al otro lado):
  - La planta baja (torrea_base): se llega del Pasillo subterraneo (su puerta 6) por abajo a la derecha; un pasillo estrecho sube al de
    arriba, de lado a lado (la sala de la municion y, de camino, la caja de la Cuerda de escalada), y la puerta de nivel 6 de su muro baja a
    la base de la torre: el hueco del montacargas (roto: la cabina, al fondo) en medio, los bidones, la camara en la pared izquierda y,
    contra el muro, a la derecha, la escalera que sube.
  - Los pisos 1-5 (torrea_pisos: los cinco en un mapa, como la Torre Pokemon de Anil): suelo de rejilla, el hueco del montacargas (en el
    mismo sitio en todos los pisos), la escalera que baja y la que sube, en las esquinas de arriba, y un pequeno laberinto de obra; en el 3,
    en la pared de arriba, a la derecha, la puerta helada de la otra pasarela entre las torres (por fuera, a la izquierda: fachada_blocks.py); en el 5, en vez de la que sube, la escalerilla al tejado.
  - La caseta del tejado por dentro, donde acaba la escalerilla del piso 5, en el mismo mapa que los pisos.
  - El tejado, aparte: tools/blocks/tejado_blocks.py.
Salida en work/blocks/torrea_*. Uso: python3 tools/blocks/torreA_blocks.py"""
import sys, json
sys.path.insert(0, "tools/blocks"); sys.path.insert(0, "tools")
from sotano import Floor, OUT, A, hexc, cells, lerp, SLAB
from hangar_rooms import Room
from torre import rails_ring, shaft, put_up, put_drums, bottom_wall, cast_on, stair_floor, ladder, hut_inside, check_floors

# =============================== LA PLANTA BAJA ===============================
# se llega del Pasillo por abajo a la derecha y se sube por su pasillo al de arriba, el de la sala de la municion, que llega por encima del
# muro de la puerta 6 hasta un poco pasada ella ; a su izquierda, la estructura de la torre, maciza. La puerta, en la
# columna 6, baja a la base de la torre: el hueco del montacargas en medio, los bidones y, contra el muro, a la izquierda, la escalera que
# sube (se mete en la estructura). La camara, en el muro, a la izquierda de la puerta, vigila su salida: da la alarma (torreA_events.rb)
W, H = 21, 18
DOOR6 = (6, 8)                                                                  # la puerta de nivel 6 (pie): su muro, de lado a lado (cara: filas 6-8)
WALL_Y = DOOR6[1]
TOP_X0 = DOOR6[0] - 2                                                           # (el pasillo de arriba sigue un poco pasada la puerta)
TOP = cells(TOP_X0, 3, 19, 5)                                                   # arriba: el pasillo de la sala de la municion
BLOCK = (0, TOP_X0 - 1, 0, WALL_Y - 3)                                          # a su izquierda, la estructura de la torre, maciza (x0, x1, y0, y1)
CORR = cells(18, 6, 19, 16)                                                     # el pasillo de la llegada (sube por la derecha)
HALL = cells(1, WALL_Y + 1, 16, 16)                                             # la base de la torre
ENTRY = (18, 19)                                                                # la llegada del Pasillo (fila 16; se sale pulsando abajo)
UP = (1, WALL_Y + 1)                                                            # la escalera que sube (columnas 1-3), contra el muro
PIT = (7, 10, 11, 13)                                                           # el hueco del montacargas (x0, x1, y0, y1), centrado en la base
DRUMS = [(12, 13), (14, 13)]                                                    # los bidones (x, fila de arriba)
ROPE, CAM = (5, 3), (DOOR6[0] - 1, WALL_Y)                                      # la caja de la cuerda (contra el fondo del pasillo de arriba,
                                                                                #   de camino a la puerta) y la camara (en el muro, a la izquierda de
                                                                                #   la puerta, mirando hacia ella)
BACK = cells(TOP_X0, WALL_Y - 2, 17, WALL_Y - 1) - cells(DOOR6[0], 0, DOOR6[0], H)   # tras el muro: se va pegado a el por dentro, tapado

F = Floor(W, H); R = F.R
F.paint(TOP | CORR | HALL | BACK | cells(DOOR6[0], WALL_Y - 2, DOOR6[0], WALL_Y), SLAB)   # (todo baldosa: tambien bajo el muro, lo que se ve
F.face(TOP_X0, 19, 2, "steel", top=False)                                    #   por la puerta)          el muro del fondo
F.face(1, 17, WALL_Y, "steel", top=True)                                        # el de la puerta 6 (lo ve la base; con la esquina del pasillo)
F.caps([BLOCK, (0, 0, BLOCK[3] + 1, H - 1), (20, 20, 0, H - 1), (17, 17, WALL_Y + 1, 16)])
GAPS = F.door_gaps([DOOR6])
F.behind |= BACK; F.blocked -= BACK
Room.plaque(F, DOOR6[0] * A + 4, (DOOR6[1] - 2) * A + 2, 6)
bottom_wall(F)
F.obj.paste((0, 0, 0, 0), (ENTRY[0] * A, 17 * A, (ENTRY[1] + 1) * A, 18 * A))      # la salida al Pasillo: el hueco y su felpudo
Room.mat(F, ENTRY[0] * A + 2, 16 * A + 3, (ENTRY[1] + 1) * A - 2, 17 * A - 1)
for k in range(A):                                                              # (fuera, se pierde en lo oscuro)
    R(ENTRY[0] * A, 17 * A + k, (ENTRY[1] + 1) * A, 17 * A + k + 1, lerp("#2a3236", "#0b0e12", k / (A - 1)))
# el hueco del montacargas (roto), con su barandilla
px0, px1, py0, py1 = PIT
shaft(F, px0 * A, (px1 + 1) * A, py0 * A, (py1 + 1) * A, 3, cabin=True)
rails_ring(F, px0 * A, (px1 + 1) * A, py0 * A, (py1 + 1) * A)
F.blocked |= cells(px0, py0, px1, py1)
put_drums(F, DRUMS)                                                             # los bidones
# la sala de la municion (a la derecha del pasillo de arriba): cajas de municion y de acero contra el fondo; y la caja de la cuerda, su sombra
Room.ammo_boxes(F, 14, 3, 2); Room.steel_boxes(F, 18, 3, 2)
F.shadow((ROPE[0] + 1) * A - 15, (ROPE[1] + 1) * A - 1, (ROPE[0] + 1) * A + 15, 6)
cast_on(F, (TOP | CORR | HALL) - cells(px0, py0, px1, py1))                      # (no en el hueco)
UP_CELLS = put_up(F, *UP)                                                       # la escalera que sube (despues de las sombras: no le caen)
WALK = {c for c in TOP | CORR | HALL | GAPS | BACK | set(UP_CELLS) if c not in F.blocked}
n = F.save("torrea_base", "Shadow Moses Torre A Base", WALK)
json.dump({"entry": [[x, 16] for x in ENTRY], "door6": list(DOOR6), "up": UP_CELLS, "from_up": [UP[0] + 1, UP[1] + 3], "rope": list(ROPE),
           "camera": list(CAM), "pit": list(PIT)}, open(OUT + "torrea_base_points.json", "w"))
print(f"torrea_base: {n} tiles, {len(WALK)} casillas transitables")

# =============================== LOS PISOS 1-5 ===============================
# todos en un mapa (como la Torre Pokemon de Anil), separados por lo oscuro: cada uno, del tamano de la planta baja (21x18), en una
# cuadricula de 3x2. Las escaleras, pegadas a las esquinas de arriba (izquierda: columnas 1-3; derecha: 17-19), en zigzag: la que baja de
# un piso, donde la que sube del de abajo; la que sube, en la otra esquina. Cada piso, un pequeno laberinto con el material de obra de B/N
# (obra.py), los pilares de celosia, cajas y bidones; el hueco del montacargas, donde el de la planta baja
FW, FH, GAP = 21, 18, 2
PIT_UP = (5, 8, 7, 9)                                                           # su hueco del montacargas (el de la planta baja estaba ahi; los
                                                                                #   laberintos, hechos alrededor)
ORIGIN = {1: (0, 0), 2: (1, 0), 3: (2, 0), 4: (0, 1), 5: (1, 1)}               # piso -> (columna, fila) en la cuadricula
STAIRS = {1: ("l", "r"), 2: ("r", "l"), 3: ("l", "r"), 4: ("r", "l"), 5: ("l", None)}   # piso -> (la que baja, la que sube)
SX = {"l": 1, "r": 17}
ICE_DOOR = (14, 2)                                                              # la puerta helada (piso 3, pared de arriba: x, pie), centrada en su panel: a la
                                                                                #   derecha (por fuera, con la camara al reves, cae a la izquierda)
LADDER = 18                                                                     # la escalerilla del tejado (piso 5, en la esquina de la derecha)
# los laberintos: (pieza, x, y[, ancho]) en coordenadas del piso. "post" viga en pie, "postsx" dos con la cruzada (2), "girders" vigas
# tumbadas (ancho, dos apiladas), "girder" una sola, "girderx" tumbada con la cruzada (5), "fence" valla de reja, "pillar" pilar de
# celosia, "barrier" valla de peligro (2), "hpost" poste de peligro, "cone", "drum" bidon (2x3, desde su fila de arriba), "ammo"/"steel"
# cajas contra el fondo (fila 3)
MAZES = {                                                                       # (una pared seguida de arriba abajo, de cajas de acero, dos vigas
    1: [("ammo", 9, 3, 2), ("steel", 12, 3, 2), ("post", 12, 8), ("post", 13, 8), ("barrier", 12, 9),          #   largas tumbadas y la
        ("girders", 9, 10, 3), ("girder", 12, 10, 2), ("fence", 14, 10, 2), ("girders", 18, 10, 2),                                     #   valla de peligro, y
        ("pillar", 15, 7), ("cone", 15, 4), ("post", 1, 13),                                                      #   otra de lado a lado
        ("girderx", 2, 15), ("drum", 9, 12), ("postsx", 13, 15), ("barrier", 5, 12), ("cone", 18, 13), ("hpost", 7, 12)],   # con un paso
    2: [("ammo", 6, 3, 2), ("steel", 9, 3, 2), ("post", 9, 8), ("post", 10, 8), ("barrier", 9, 9), ("girder", 9, 10, 2),   #   de dos, a
        ("girders", 11, 11, 2), ("fence", 15, 11, 2), ("girders", 17, 11, 3),                                    #   la vista)
        ("postsx", 13, 8), ("cone", 17, 8), ("pillar", 3, 8),
        ("drum", 3, 13), ("post", 11, 15), ("barrier", 6, 14), ("cone", 18, 15), ("hpost", 8, 13), ("girderx", 13, 15)],
    3: [("ammo", 7, 3, 2), ("steel", 11, 3, 2), ("post", 11, 8), ("post", 12, 8), ("barrier", 11, 9), ("girder", 11, 10, 2),
        ("girders", 1, 11, 2), ("fence", 5, 11, 2), ("girders", 7, 11, 3), ("cone", 10, 11),
        ("pillar", 18, 8), ("cone", 13, 4), ("postsx", 15, 10),
        ("girderx", 4, 15), ("post", 13, 15), ("hpost", 10, 14), ("cone", 2, 14), ("drum", 16, 13)],
    4: [("ammo", 13, 3, 2), ("steel", 10, 3, 2), ("post", 10, 8), ("post", 11, 8), ("barrier", 10, 9), ("girder", 10, 10, 2),
        ("girders", 12, 11, 2), ("fence", 16, 11, 2), ("girders", 18, 11, 2),
        ("postsx", 15, 9), ("cone", 13, 5), ("cone", 2, 8), ("hpost", 4, 10),
        ("girderx", 3, 15), ("drum", 10, 13), ("post", 1, 15), ("cone", 14, 15), ("pillar", 17, 15)],
    5: [("ammo", 9, 3, 2), ("steel", 13, 3, 2), ("post", 13, 8), ("post", 14, 8), ("barrier", 13, 9), ("girder", 13, 10, 2),
        ("girders", 1, 11, 3), ("cone", 4, 11), ("fence", 7, 11, 2), ("girders", 9, 11, 2), ("barrier", 11, 11),
        ("pillar", 9, 6), ("postsx", 17, 10), ("cone", 16, 5),
        ("drum", 3, 13), ("barrier", 7, 14), ("post", 11, 15), ("cone", 15, 15), ("girderx", 14, 14)],
}

W, H = 3 * FW + 2 * GAP, 2 * FH + GAP
F = Floor(W, H); R = F.R
WALK, PTS = set(), {}
def special(k, ox, oy):                                                         # lo propio de cada piso: la puerta helada del 3 y la escalerilla del 5
    def f(F, pts):
        if k == 3:                                                              # la puerta helada (su hoja, helada, es el evento)
            ix, iy = ox + ICE_DOOR[0], oy + ICE_DOOR[1]; F.G[(iy - 1) * A:(iy + 1) * A, ix * A:(ix + 1) * A] = hexc("#1b2026")
            F.door_gaps([(ix, iy)]); pts["ice_door"] = [ix, iy]                 # (se pasa por ella cuando el C4 le quita el hielo, desde fuera)
            Room.plaque(F, ix * A + 4, (iy - 2) * A + 2, 6); F.reader((ix + 1) * A + 2, (iy + 1) * A - 27)   # (de nivel 6: su placa y su lector)
            return {(ix, iy)}
        if k == 5:                                                              # la escalerilla, contra la pared, hasta la escotilla de arriba
            ladder(F, ox + LADDER, oy); pts["ladder"] = [[ox + LADDER, oy + 3]]
    return f
for k, (dn, upside) in STAIRS.items():
    ox, oy = ORIGIN[k][0] * (FW + GAP), ORIGIN[k][1] * (FH + GAP)
    walk, PTS[k] = stair_floor(F, ox, oy, PIT_UP, MAZES[k], SX[dn], upside and SX[upside], k, special(k, ox, oy))
    WALK |= walk
# la caseta del tejado por dentro (MGS1: la escalerilla del piso 5 acaba aqui; se sale por su puerta de nivel 6, en el frente): un sitio estrecho, en el hueco
# que queda libre en la cuadricula de los pisos, en negro desde ellos (MGRoomMask). Por fuera: tejado_blocks.py
HX, HY = 2 * (FW + GAP) + 8, FH + GAP + 4                                       # su esquina (5x9, con los muros)
HATCH, HUT_DOOR, hut_walk = hut_inside(F, HX, HY, card=True)
WALK |= hut_walk
n = F.save("torrea_pisos", "Shadow Moses Torre A Pisos", WALK)
json.dump(PTS, open(OUT + "torrea_pisos_points.json", "w"))
json.dump({"hatch": list(HATCH), "door": list(HUT_DOOR)}, open(OUT + "torrea_caseta_points.json", "w"))
print(f"torrea_pisos: {n} tiles, {len(WALK)} casillas transitables")
check_floors(WALK, PTS)
