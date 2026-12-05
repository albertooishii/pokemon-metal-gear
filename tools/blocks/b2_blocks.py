#!/usr/bin/env python3
"""Sotano B2, la Armeria (MGS1), con los bloques de los sotanos (tools/blocks/sotano.py); plano work/capturas/plano_b2.png.
  - Sala principal: el ascensor en el centro del muro del fondo y, a sus lados, dos cuartos tapados con cemento (C4).
    Seis armerias (dos filas de tres) con un pasillo alrededor; cada una con su puerta de nivel (5, 1, 3 / 1, 1, 2).
  - Muro sur: la puerta de nivel 2 (a la sala de Ocelot) y, a la izquierda, el primer muro cementado.
  - Zona sur (interferencias): pasillo de la izquierda, sala de Ocelot (columnas y Baker en el centro) y pasillo de la
    derecha, con un muro comun abajo (tres muros cementados) y el pasillo de abajo de lado a lado. Tras el muro de la derecha, dos
    armerias mas (MGS1: la B2-I, con la camara, puerta de nivel 4; y debajo la B2-J, de nivel 6), con puertas laterales de B/N.
Los muros cementados son huecos rotos en el mapa; el cemento lo ponen eventos (charset c4_wall) y el C4 los quita. Salida en work/blocks/: tileset, b2_blocks.json, b2_points.json y vista previa.
Uso: python3 tools/blocks/b2_blocks.py"""
import sys, json
sys.path.insert(0, "tools/blocks"); sys.path.insert(0, "tools")
import numpy as np
from PIL import Image, ImageDraw
from sotano import Floor, OUT, A, hexc, lerp, ramp, periodic, cells, SLAB
from hangar_rooms import Room
from paintlib import dither_levels, rng
from nieve import drum

W, H = 48, 58                                                                   # (la Armeria, solo las 40 primeras columnas)
F = Floor(W, H); R = F.R

# =============================== PLANO ===============================
LIFT = (19, 20)                                                                 # ascensor: cabina x0 = 17, y0 = 5 (ascensor.rb)
SIDE = [(9, 13), (26, 30)]                                                      # cuartos de detras del muro del fondo (x0, x1), suelo filas 3-6
SIDE_C4 = [(11, 9), (28, 9)]                                                    # sus muros cementados (x, fila del pie)
HALL = cells(2, 10, 37, 38)                                                     # sala principal (con las armerias dentro)
ROOMS = [(5, 13, 5), (16, 13, 1), (27, 13, 3), (5, 25, 1), (16, 25, 1), (27, 25, 2)]   # armerias: x, y (8x9) y nivel de su puerta
SOUTH_C4 = (4, 39); DOOR4 = (19, 39)                                            # muro sur: cemento (al pasillo de la izquierda) y puerta de nivel 2
#   (en MGS1, de nivel 4; aqui de nivel 2, para salir por ella con la tarjeta de Baker: el autor)
LEFT, OCELOT, RIGHT = cells(2, 40, 6, 47), cells(9, 40, 30, 47), cells(33, 40, 37, 47)   # zona sur
BAND_TOP = 48                                                                   # el muro de abajo, grueso: su tapa (se ve desde dentro)
BAND_C4 = [(4, 51), (19, 51), (35, 51)]                                         # muro de abajo de la zona sur: tres muros cementados
BOTTOM = cells(2, 52, 37, 56)                                                   # pasillo de abajo
PILLARS = [(12, 41), (26, 41), (12, 45), (26, 45)]                              # torres de la sala de Ocelot: con la del centro (detras de
                                                                                #   Baker, 19,43), como el cinco del domino
BAKER = (19, 44)
CAM_ROOM, J_ROOM = cells(39, 40, 46, 47), cells(39, 52, 46, 56)                 # las de detras del muro de la derecha (ahi, tabiques de una
SIDE_DOORS = [(38, 43, 4), (38, 52, 6)]                                         #   casilla): sus fondos siguen la linea del muro sur y la del de
                                                                                #   abajo; sus puertas (el tabique, primera fila del hueco, nivel;
                                                                                #   la de abajo, en la linea del muro de abajo, con su tapa)
SIDE_GAPS = set().union(*(cells(x, y, x, y + 1) for x, y, _ in SIDE_DOORS))

def room_cells(x, y): return cells(x + 1, y + 3, x + 6, y + 7)                  # suelo de una armeria (filas y+6, y+7: detras de su frente)
ROOM_FLOOR = set().union(*(room_cells(x, y) for x, y, _ in ROOMS))
ROOM_DOORS = [(x + 3, y + 8) for x, y, _ in ROOMS]
ROOM_BLOCK = set().union(*(cells(x, y, x + 7, y + 8) for x, y, _ in ROOMS))
SIDE_FLOOR = set().union(*(cells(x0, 3, x1, 8) for x0, x1 in SIDE))
BACK = [(2, 7, False), (8, 14, True), (15, 24, False), (25, 31, True), (32, 37, False)]   # tramos del muro del fondo (con tapa: detras, un cuarto)

# detras de las caras de muro (se pasa pegado a ellas y el muro tapa a Snake; solo bloquea su pie)
BEHIND = (set().union(*(cells(x + 1, y + 6, x + 6, y + 7) for x, y, _ in ROOMS)) | set().union(*(cells(x0, 7, x1, 8) for x0, x1 in SIDE))
          | cells(2, 37, 37, 38))
FACES = ([(x0, x1, 2, "steel", False) for x0, x1 in SIDE]                       # fondo de los cuartos de detras
         + [(a, b, 9, "steel", top) for a, b, top in BACK]                      # muro del fondo de la sala: bajo el techo o, detras de los
                                                                                #   cuartos, con su tapa (se ve el suelo del cuarto encima)
         + [(x + 1, x + 6, y + 2, "steel", True) for x, y, _ in ROOMS]          # fondo de cada armeria (dentro)
         + [(x, x + 7, y + 8, "steel", True) for x, y, _ in ROOMS]              # frente de cada armeria (con su puerta), esquinas incluidas
         + [(2, 37, 39, "steel", True)]                                         # muro sur de la sala
         + [(2, 37, 51, "steel", True)]                                         # muro de abajo de la zona sur (de lado a lado)
         + [(39, 46, 39, "steel", True), (39, 46, 51, "steel", True)])          # fondos de las dos armerias de la derecha
CAPS = ([(0, 1, 0, 57), (38, 39, 0, 39), (38, 38, 40, 57)]                      # muros de fuera (en la zona sur, el de la derecha: un tabique)
        + [(x0 - 1, x0 - 1, 0, 6) for x0, _ in SIDE] + [(x1 + 1, x1 + 1, 0, 6) for _, x1 in SIDE]   # lados de los cuartos de detras
        + [(x, x, y, y + 5) for x, y, _ in ROOMS] + [(x + 7, x + 7, y, y + 5) for x, y, _ in ROOMS]  # lados de las armerias (hasta su frente:
        + [(7, 8, 40, 48), (31, 32, 40, 48)]                                    #   en las esquinas va la cara, que no tapa a quien pasa al lado)
        + [(47, 47, 37, 57)])                                                   # (el de fuera de las dos de la derecha, otro tabique)
C4_GAPS = SIDE_C4 + [SOUTH_C4] + BAND_C4

# =============================== SUELOS ===============================
# armerias: chapa de acero (planchas de 2x2 casillas); zona sur: hormigon gastado, mas pardo
PLATE = ramp("#4a524f", "#4e5653", "#525a57", "#565e5b")[dither_levels(0.3 + periodic(64, 211, ((10, 1.0), (3, 0.3))) * 0.45, 4, 0.25)].copy()
for g in (0, 32):
    PLATE[:, g] = hexc("#3b4240"); PLATE[g, :] = hexc("#3b4240"); PLATE[1:, g + 1] = hexc("#626b68"); PLATE[g + 1, 1:] = hexc("#626b68")
WORN = ramp("#4a4641", "#4e4a44", "#524e48", "#57524b")[dither_levels(0.3 + periodic(128, 221, ((12, 1.0), (3, 0.35))) * 0.5, 4, 0.3)].copy()
wr = rng(222).random((128, 128)); WORN[wr > 0.99] = hexc("#625d55"); WORN[wr < 0.012] = hexc("#3e3a35")
for g in (0, 32, 64, 96):
    WORN[:, g] = hexc("#3d3934"); WORN[g, :] = hexc("#3d3934"); WORN[1:, g + 1] = hexc("#5c5750"); WORN[g + 1, 1:] = hexc("#5c5750")

GAP_CELLS = {(x, yb - k) for x, yb in C4_GAPS + ROOM_DOORS + [DOOR4] for k in range(3)} | {(x, BAND_TOP) for x, _ in BAND_C4}   # (los de
                                                                                #   abajo atraviesan tambien la tapa del muro grueso)
FLOOR = (HALL - ROOM_BLOCK) | ROOM_FLOOR | SIDE_FLOOR | LEFT | OCELOT | RIGHT | BOTTOM | GAP_CELLS | BEHIND | CAM_ROOM | J_ROOM | SIDE_GAPS
F.paint((HALL - ROOM_BLOCK) | cells(2, 37, 37, 38), SLAB)
F.paint(ROOM_FLOOR | SIDE_FLOOR | CAM_ROOM | J_ROOM, PLATE)
F.paint(LEFT | OCELOT | RIGHT | BOTTOM, WORN)
for x, yb in C4_GAPS + ROOM_DOORS + [DOOR4]:                                     # por el hueco se ve el suelo de detras (arriba) y el de delante (el pie)
    F.paint({(x, yb - 2), (x, yb - 1)}, PLATE if (x, yb) in ROOM_DOORS or yb == 9 else WORN if yb >= 39 else SLAB)
    F.paint({(x, yb)}, WORN if yb >= 51 else SLAB)
F.paint({(x, BAND_TOP) for x, _ in BAND_C4}, WORN)

# =============================== MUROS ===============================
for a_, b_, top in BACK:                                                         # techo sobre el muro del fondo
    if not top: R(a_ * A, 6 * A, (b_ + 1) * A, 7 * A, "#151a1f"); R(a_ * A, 7 * A - 2, (b_ + 1) * A, 7 * A, "#2a3137")
for x0, x1 in SIDE: R(x0 * A, 0, (x1 + 1) * A, A, "#151a1f"); R(x0 * A, A - 2, (x1 + 1) * A, A, "#2a3137")
F.walls(FACES, BEHIND)
CORNER = F.obj.crop((39 * A, 37 * A, 40 * A, 40 * A))                          # (la esquina de la B2-I: en la Armeria, muro de fuera; en la zona sur,
                                                                                #   el principio de su fondo)
F.door_gaps(ROOM_DOORS + [DOOR4])
F.door_gaps(SIDE_C4 + [SOUTH_C4], frame=False)                                  # los del C4: rotos, con cascotes
F.broken_gaps(BAND_C4, lintel=False)                                            #   (los de abajo, de arriba abajo: el muro es grueso)
F.lift(LIFT, 9, 2)                                                              # ascensor (en el B2 se ilumina B2)
for x, yb in ROOM_DOORS + [DOOR4]: F.reader((x + 1) * A + 2, (yb + 1) * A - 27)  # lectores de tarjeta
F.caps(CAPS)
cuts = sorted(x for x, _ in BAND_C4)                                           # tapa del muro de abajo, cortada por sus huecos
F.hcaps([(a_ + 1, b_ - 1, BAND_TOP, a_ > 1, b_ < 38) for a_, b_ in zip([1] + cuts, cuts + [38])] + [(39, 46, BAND_TOP, False, False)])
for a_, b_ in ((2, 37), (39, 46)):                                              # muro de abajo, fino
    R(a_ * A, 57 * A, (b_ + 1) * A, 57 * A + 7, "#3e4950"); R(a_ * A, 57 * A, (b_ + 1) * A, 57 * A + 2, "#5a6770"); R(a_ * A, 57 * A + 6, (b_ + 1) * A, 57 * A + 7, "#262d33")
    F.blocked |= cells(a_, 57, b_, 57)
for x, y, lv in SIDE_DOORS:                                                     # las puertas de las dos de la derecha (la hoja, en el hueco:
    F.side_exit(x, y, PLATE, to=PLATE, top=y == 52); Room.plaque(F, x * A + 4, (y - 2) * A + 2 + (3 if y == 52 else 0), lv)   #   dentro: b2_events.rb), con su placa

# placas con el nivel de la tarjeta sobre cada puerta (amarillas, como en MGS1), con la cifra de plantilla
for (dx, yb), lv in [(d_, r[2]) for d_, r in zip(ROOM_DOORS, ROOMS)] + [(DOOR4, 2)]:
    X = dx * A + 4; Y = (yb - 2) * A + 3
    R(X - 1, Y - 1, X + 9, Y + 9, "#2a3137"); R(X, Y, X + 8, Y + 8, "#c9b25a"); R(X, Y, X + 8, Y + 1, "#e6d48a"); R(X, Y + 7, X + 8, Y + 8, "#8f7e3c")
    for r_, row in enumerate(Room.GLYPHS[str(lv)]):
        for c_, bit in enumerate(row):
            if bit == "1": R(X + 3 + c_, Y + 2 + r_ - 1, X + 4 + c_, Y + 3 + r_ - 1, "#2a2a22")

# =============================== OBJETOS ===============================
# armerias y cuartos: cada uno con su mezcla de muebles de los almacenes (Room de hangar_rooms, sobre este mapa), contra el
# fondo: estanterias (una casilla de fondo y altas, por delante de la pared), cajas de acero y pilas de madera. Nada de cajas
# de municion: esas son los cofres de los objetos clave. (dx: columna dentro de la sala; deja libre la de la puerta, x + 3;
# las cajas de acero ocupan dos filas: se apoyan una fila mas arriba, en el pie del muro, para quedar pegadas al fondo)
def shelf(x, y, goods): Room.shelf(F, x, y, 2, rows=1, rise=32, goods=goods)
def wood(x, y, n, dx=4, cs=22): Room.wood_crates(F, x, y, 1, 1, stack=n, dx=dx, cs=cs)
(ax, ay), (bx_, by_), (cx, cy), (dx_, dy), (ex, ey), (fx, fy) = [(x, y + 3) for x, y, _ in ROOMS]
# nivel 5, la del Telescopio (MGS1: la del PSG-1): al fondo, a la izquierda, un bidon quimico grande (los tanques de MGS1); el resto,
# despejado para sus dos rayos infrarrojos (infrarrojos.rb) y, contra el fondo, el maletin y las MT (b2_events.rb)
sh = Image.new("RGBA", F.obj.size, (0, 0, 0, 0))
ImageDraw.Draw(sh).ellipse(((ax + 1) * A + 3, (ay + 1) * A - 7, (ax + 3) * A + 1, (ay + 1) * A + 2), fill=(8, 12, 22, 100))   # su sombra
F.obj.alpha_composite(sh)
drum(F.d, F.C, (ax + 1) * A + 2, (ax + 3) * A - 3, (ay - 2) * A + 4, (ay + 1) * A - 2); F.blocked |= cells(ax + 1, ay, ax + 2, ay)
shelf(bx_ + 1, by_, "shells"); wood(bx_ + 6, by_, 2, 0, 15)                        # nivel 1: estanteria, tres taquillas (b2_events.rb) y madera
                                                                                  #   en la esquina; el C4, delante, pegado a la estanteria
Room.steel_boxes(F, cx + 1, cy - 1, 2); shelf(cx + 5, cy, "ammo"); wood(cx + 6, cy + 1, 1, -7)   # nivel 3: acero, estanteria y una caja delante
wood(dx_ + 1, dy, 2); wood(dx_ + 1, dy + 1, 1, -2); shelf(dx_ + 5, dy, "shells")   # nivel 1: pilas de madera y estanteria
shelf(ex + 3, ey, "ammo"); shelf(ex + 5, ey, "shells"); wood(ex + 5, ey + 1, 1)   # nivel 1: una taquilla en la esquina (b2_events.rb), las dos
F.shadow((ex + 1) * A + 1, (ey + 1) * A - 1, (ex + 2) * A - 1, 6)                   #   estanterias juntas y una caja delante de la derecha
# nivel 2 (MGS1: tambien con rayos infrarrojos): despejada para sus rayos; al fondo, sus objetos (b2_events.rb)
# sombra en el suelo de los maletines (eventos de b2_events.rb: la caja, centrada entre su casilla y la de la izquierda)
for ex, ey in ((18, 17), (31, 28), (9, 16)): F.shadow(ex * A - 15, (ey + 1) * A - 1, ex * A + 15, 6)   # el C4, el detector de minas y el Telescopio
F.shadow((bx_ + 3) * A + 1, (by_ + 1) * A - 1, (bx_ + 6) * A - 1, 6)             # la de las taquillas de la armeria de nivel 1
(l0, l1), (r0, r1) = SIDE                                                       # cuartos de detras del muro del fondo
Room.shelf(F, l0, 5, 2, rows=1, rise=24, goods="ammo"); Room.steel_boxes(F, l1 - 1, 2, 2)   # izquierda (MGS1: la estanteria a media sala, pegada a la pared izquierda)
shelf(r0, 3, "ammo"); wood(r1, 3, 1, 1)                                         # derecha: el fondo; delante, sus dos trampillas
# en los pasillos de los lados, entre las dos filas de armerias, una pila de cajas de acero (izquierda) y otra de madera (derecha), pegadas al muro
for y in (22, 23): Room.steel_boxes(F, 2, y, 1, cols=1)                        # izquierda: dos pilas de dos, una delante de otra
for k, n in enumerate((3, 2, 1)):                                               # derecha: tres pilas de madera (3, 2 y 1), pegadas al muro y
    Room.wood_crates(F, 37, 22 + k, 1, 1, stack=n, cs=15)                      #   del ancho de su casilla (no asoman al pasillo)
F.blocked |= cells(2, 21, 2, 24)                                                # (izquierda: detras de las pilas no se pasa)
F.behind |= cells(37, 18, 37, 20)                                              # (derecha: se pasa por detras y lo alto de la pila tapa entero)

# cables trampa en el suelo (MGS1: si se tocan, salta una carga): un anillo alrededor de Baker y ramales hasta las torres
# y por la sala, tirados por el suelo, un poco ondulados, con cargas de C4 (como las de las torres) en las esquinas del
# anillo y en los extremos sueltos; se pisan (ocelot.rb: hacen dano). Tramos rectos de casilla a casilla
RING = [(BAKER[0] - 2, BAKER[1] - 2), (BAKER[0] + 2, BAKER[1] - 2), (BAKER[0] + 2, BAKER[1] + 1), (BAKER[0] - 2, BAKER[1] + 1)]   # esquinas del anillo
(rtl, rtr), (rbr, rbl) = RING[:2], RING[2:]
P_TL, P_TR, P_BL, P_BR = PILLARS                                                # (las cuatro torres de las esquinas)
WIRES = ([(rtl, rtr), (rtr, rbr), (rbr, rbl), (rbl, rtl)] +
         [(rbl, P_BL), (rbr, P_BR),                                               # del anillo a las torres de abajo
          (rtl, (P_TL[0] + 1, rtl[1])), (rtr, (P_TR[0] - 1, rtr[1])),               # y hacia las de arriba (acaban en una carga)
          (P_BL, (P_BL[0], P_BL[1] + 1)), (P_BR, (P_BR[0], P_BR[1] + 1))])      # y de las de abajo hacia el muro (hasta donde se ve el suelo)
PACKS = RING + [(P_TL[0] + 1, rtl[1]), (P_TR[0] - 1, rtr[1]), (P_BL[0], P_BL[1] + 1), (P_BR[0], P_BR[1] + 1)]
TRIP = sorted({(x, y) for (ax, ay), (bx2, by2) in WIRES for x in range(min(ax, bx2), max(ax, bx2) + 1)
               for y in range(min(ay, by2), max(ay, by2) + 1)} - set(PILLARS))
CHARGES = Image.new("RGBA", F.obj.size, (0, 0, 0, 0))                          # las cargas de las torres (por encima de ellas)
WIRE = Image.new("RGBA", F.obj.size, (0, 0, 0, 0))                             # los cables y sus cargas, en su propia capa (el Ninja los corta: se
def tripwire():                                                                 #   guarda tambien cada casilla sin ellos)
    obj, d = F.obj, F.d; F.obj, F.d = WIRE, ImageDraw.Draw(WIRE)
    for (ax, ay), (bx2, by2) in WIRES:
        X0, Y0, X1, Y1 = ax * A + 8, ay * A + 8, bx2 * A + 8, by2 * A + 8
        hz = Y0 == Y1; L = abs(X1 - X0) + abs(Y1 - Y0); waves = max(1, L // 40)
        for t in range(L + 1):                                                  # (ondulado: nada de rectas de regla; recto en
            o = round(np.sin(np.pi * t / L * waves) * 1.0)                      #   los extremos, para empalmar)
            x = X0 + (t if X1 > X0 else -t) * hz; y = Y0 + (t if Y1 > Y0 else -t) * (not hz)
            x, y = (x, y + o) if hz else (x + o, y)
            R(x, y + 1, x + 1, y + 2, (8, 12, 22, 70))                          # su sombra, debajo
            R(x, y, x + 1, y + 1, "#26292a")
            if hz: R(x, y - 1, x + 1, y, "#6b6f6c")                             # (y su brillo: un cable redondo, no una grieta)
            else: R(x - 1, y, x, y + 1, "#6b6f6c")
    for cx, cy in PACKS:                                                        # cargas de C4 (con los cables: tambien se van)
        x, y = cx * A + 8, cy * A + 8
        R(x - 4, y + 3, x + 5, y + 5, (8, 12, 22, 90))
        R(x - 4, y - 3, x + 4, y + 3, "#c8b98a"); R(x - 4, y - 3, x + 4, y - 2, "#e2d6ab"); R(x - 4, y + 2, x + 4, y + 3, "#6a6248")
        F.O(x - 5, y - 4, x + 5, y + 4, "#4a4433"); R(x - 1, y - 1, x + 1, y + 1, "#e35548")
    F.obj, F.d = obj, d
tripwire()

# pilares de la sala de Ocelot (MGS1): torres de acero de celosia, todas iguales (las cuatro de las esquinas y la del centro,
# a la que esta atado Baker): tapa de chapa con luz, montantes a los lados y vigas con aspas en el frente, el hueco de
# dentro en sombra, y en cada una su carga de C4. Dos casillas de ancho y altas
def lattice_pillar(cx, Y1, w=20):                                                # la torre (Floor.lattice_pillar) con su carga de C4
    Y0, top, step = F.lattice_pillar(cx, Y1, w)
    cy = top + 2 + step // 2 + step                                              # la carga de C4, sujeta al frente
    obj, d = F.obj, F.d; F.obj, F.d = CHARGES, ImageDraw.Draw(CHARGES)         # (en su capa, encima de la torre: tambien se va)
    R(cx - 5, cy - 4, cx + 5, cy + 3, "#c8b98a"); R(cx - 5, cy - 4, cx + 5, cy - 3, "#e2d6ab"); R(cx - 5, cy + 3, cx + 5, cy + 4, "#6a6248")
    R(cx - 1, cy - 2, cx + 1, cy, "#e35548")
    F.obj, F.d = obj, d
    return (cx, Y0 + 14), (cx, cy)                                               # (de donde salen sus cables: arriba y en la carga)
wall_foot = F.obj.crop((0, SOUTH_C4[1] * A, F.AW, (SOUTH_C4[1] + 1) * A))   # el pie del muro sur sin las torres (para la Armeria)
tops = []
for px, py in PILLARS:
    tops.append(lattice_pillar(px * A + 8, (py + 1) * A - 1))
    F.block(px, py, 1, 1); F.high |= {(px, py - j) for j in (1, 2)}
bx = BAKER[0] * A + 8                                                           # la del centro, justo detras de Baker (centrada en el)
center = lattice_pillar(bx, BAKER[1] * A - 1)
F.block(BAKER[0], BAKER[1] - 1, 1, 1); F.high |= {(BAKER[0], BAKER[1] - 1 - j) for j in (1, 2)}   # (20 de ancho: cabe en su casilla, salvo 2 px a cada lado)
# los cables con C4, tendidos en el aire entre las torres (por encima de todos): de cada una a la del centro y en las
# diagonales grandes, formando una estrella; negros con un brillo
ad = ImageDraw.Draw(F.air)
def cable(p0, p1):
    ad.line((p0[0], p0[1] + 1, p1[0], p1[1] + 1), fill=(10, 12, 14, 90), width=1)   # (su sombra, un pelo debajo)
    ad.line((p0, p1), fill=(28, 30, 30, 255), width=1)
(tl, tlm), (tr, trm), (bl, blm), (br, brm) = tops
(c, cm) = center
for t_, m_ in tops: cable(t_, c); cable(m_, cm)                                 # de cada torre a la del centro, arriba y en las cargas
cable(tl, tr); cable(bl, br)                                                    # arriba y abajo (los de los lados irian por delante de las torres)
cable(tl, brm); cable(tr, blm); cable(bl, trm); cable(br, tlm)                  # y las diagonales cruzadas: la estrella
# rejillas en el suelo de la sala (como en MGS1)
for gx, gy in ((10, 41), (28, 41), (10, 47), (28, 47)):
    X0, Y0 = gx * A + 1, gy * A + 1
    R(X0, Y0, X0 + A - 2, Y0 + A - 2, "#2e2b27")
    for k in range(2, A - 3, 3): R(X0 + 1, Y0 + k, X0 + A - 3, Y0 + k + 1, "#4b4741")

# zona sur, abandonada (MGS1: escombros y material apilado): tuberias por el muro sur, cascotes por el suelo y cajas
for yy, c0, c1 in ((37 * A + 10, "#6d6a5e", "#4a483f"), (37 * A + 17, "#5f6a70", "#3f484e")):   # dos tuberias, con sus abrazaderas
    for a_, b_ in ((2 * A, SOUTH_C4[0] * A - 2), ((SOUTH_C4[0] + 1) * A + 2, DOOR4[0] * A - 4), ((DOOR4[0] + 1) * A + 14, 38 * A)):
        R(a_, yy, b_, yy + 4, c0); R(a_, yy, b_, yy + 1, "#8f8b7d" if c0 == "#6d6a5e" else "#7e8a90"); R(a_, yy + 3, b_, yy + 4, c1)
        for xx in range(a_ + 10, b_ - 4, 40): R(xx, yy - 1, xx + 3, yy + 5, "#2f363b")
r = rng(241)
for cx, cy, n in ((4, 44, 5), (3, 54, 6), (14, 55, 5), (24, 53, 6), (35, 45, 5), (22, 41, 4), (14, 46, 4)):   # cascotes (no estorban)
    for _ in range(n):
        X = cx * A + int(r.integers(-10, 14)); Y = cy * A + int(r.integers(-6, 10)); w = int(r.integers(2, 5))
        R(X, Y + 2, X + w + 1, Y + 4, (8, 12, 22, 80)); R(X, Y, X + w, Y + 3, ("#6a655c", "#5a564e", "#77726a")[int(r.integers(0, 3))]); R(X, Y, X + w, Y + 1, "#8a857a")
Room.steel_boxes(F, 28, 53, 2); Room.steel_boxes(F, 8, 53, 2)                    # material apilado en el pasillo de abajo
Room.wood_crates(F, 36, 42, 1, 1, stack=1)                                      # y en el de la derecha
# las dos armerias de detras del muro de la derecha (MGS1: estanterias y cajas; la camara, arriba a la izquierda de la B2-I, en su maletin)
shelf(42, 40, "ammo"); Room.steel_boxes(F, 45, 39, 2)                           # B2-I: contra el fondo
for k, n in enumerate((2, 1)): Room.wood_crates(F, 46, 44 + k, 1, 1, stack=n, cs=15)   #   y dos pilas de madera contra la pared derecha
F.shadow(40 * A - 15, 42 * A - 1, 40 * A + 15, 6)                               #   (la sombra del maletin de la camara)
shelf(41, 52, "shells"); Room.steel_boxes(F, 45, 51, 2)                         # B2-J: contra el fondo
Room.wood_crates(F, 46, 55, 1, 1, stack=2, cs=15)
X0, Y0 = 43 * A + 1, 55 * A + 1                                                 #   y una rejilla en el suelo (como las de la sala de Ocelot)
R(X0, Y0, X0 + A - 2, Y0 + A - 2, "#2e2b27")
for k in range(2, A - 3, 3): R(X0 + 1, Y0 + k, X0 + A - 3, Y0 + k + 1, "#4b4741")

WALK = (FLOOR - F.blocked) | (cells(LIFT[0] - 1, 6, LIFT[1] + 1, 7) | cells(LIFT[0], 8, LIFT[1], 9))   # (y la cabina del ascensor)

# =============================== CEMENTO (charset del evento que tapa cada hueco del C4) ===============================
# el hueco tapado hace poco (MGS1: la pared de otro color): un parche de cemento liso, mas claro y calido que el acero,
# que sigue la cara del muro (mas oscuro abajo, con su pie); las dos filas del hueco. Charset c4_wall (4x4 iguales).
FRESH = ramp("#7a7c74", "#7e8078", "#82847c")[dither_levels(0.4 + periodic(32, 231, ((3, 1.0),)) * 0.3, 3, 0.3)]
c4a = np.zeros((2 * A, A, 4), np.uint8); c4a[..., 3] = 255
for y in range(2 * A): c4a[y, :, :3] = (FRESH[y, :A] * (1 - 0.32 * (y + A) / (3 * A))).astype(np.uint8)   # (sigue el degradado de la cara)
c4a[:2, :, 3] = 0                                                               # (del alto del hueco y de las hojas de las puertas: 30)
c4a[2:4, :, :3] = hexc("#5c5e57"); c4a[2:, 0, :3] = hexc("#64665f"); c4a[2:, -1, :3] = hexc("#4c4e48")   # bordes del parche
c4a[2 * A - 3:, :, :3] = hexc("#2a3137")                                       # pie, como el del muro
fr = Image.fromarray(c4a, "RGBA"); sheet = Image.new("RGBA", (4 * A, 4 * 2 * A), (0, 0, 0, 0))
for i in range(4):
    for j in range(4): sheet.paste(fr, (i * A, j * 2 * A))
sheet.resize((sheet.width * 2, sheet.height * 2), Image.NEAREST).save(OUT + "c4_wall.png")
# el mismo, para los huecos del muro grueso de abajo (charset c4_wall_tall): el cemento rellena todo el grosor; arriba su
# cara de encima (con luz, como la tapa del muro, y el canto), y debajo la cara, como el de arriba
tall = np.zeros((4 * A, A, 4), np.uint8); tall[..., 3] = 255
CAPH = A + 5                                                                    # (la tapa del muro: una fila y 5 px de la cara)
for y in range(CAPH): tall[y, :, :3] = (FRESH[y % A, :A] * 0.86).astype(np.uint8)
tall[:2, :, :3] = hexc("#8c8e85"); tall[2, :, :3] = hexc("#a2a499")              # canto de arriba, con luz
tall[CAPH:CAPH + 3, :, :3] = hexc("#a2a499"); tall[CAPH + 3, :, :3] = hexc("#5c5e57")   # canto de la cara
for y in range(CAPH + 4, 4 * A): tall[y, :, :3] = (FRESH[y % A, :A] * (1 - 0.32 * (y - CAPH) / (3 * A - 5))).astype(np.uint8)
tall[:, 0, :3] = hexc("#64665f"); tall[:, -1, :3] = hexc("#4c4e48")              # bordes del parche
tall[4 * A - 3:, :, :3] = hexc("#2a3137")                                       # pie, como el del muro
fr = Image.fromarray(tall, "RGBA"); sheet = Image.new("RGBA", (4 * A, 4 * 4 * A), (0, 0, 0, 0))
for i in range(4):
    for j in range(4): sheet.paste(fr, (i * A, j * 4 * A))
sheet.resize((sheet.width * 2, sheet.height * 2), Image.NEAREST).save(OUT + "c4_wall_tall.png")

# carga de C4 que Snake pega en las paredes en la pelea con Ocelot (MGOcelot): la misma de las torres, con su piloto
# parpadeando (dos fotogramas: encendido y apagado)
chg = Image.new("RGBA", (2 * A, A), (0, 0, 0, 0)); cd = ImageDraw.Draw(chg)
for f in range(2):
    X = f * A + 3
    cd.rectangle((X + 1, 11, X + 10, 12), fill=(8, 12, 22, 90))                 # sombra en la pared, debajo
    cd.rectangle((X, 4, X + 9, 10), fill=hexc("#4a4433")); cd.rectangle((X + 1, 5, X + 8, 9), fill=hexc("#c8b98a"))
    cd.rectangle((X + 1, 5, X + 8, 5), fill=hexc("#e2d6ab")); cd.rectangle((X + 1, 9, X + 8, 9), fill=hexc("#6a6248"))
    cd.rectangle((X + 4, 6, X + 5, 7), fill=hexc("#e35548" if f == 0 else "#7a3a33"))
chg.resize((chg.width * 2, chg.height * 2), Image.NEAREST).save(OUT + "c4_charge.png")

# =============================== TRAMPILLAS (baldosas sueltas: las ponen sus eventos, trampillas.rb) ===============================
from trapdoor import frames as trap_frames                                      # (tools/trapdoor.py)
TRAPS = [(2, 16, 3, 2), (13, 17, 3, 2), (24, 18, 3, 2),                         # x, y, ancho, alto: en los pasillos de entre armerias
         (26, 4, 3, 1), (28, 6, 3, 1)]                                          #   y dos en el cuarto del C4 (MGS1): arriba a la izquierda y
                                                                                #   abajo a la derecha, con un hueco entre ambas
extra_tiles = {}
for i, (tx, ty, tw, th) in enumerate(TRAPS):
    for st, im in enumerate(trap_frames(tw, th)[1:], 1):                        # (cerrada no hace falta: es el suelo, camuflada)
        a_ = np.asarray(im)
        for k in range(tw * th): extra_tiles[f"trap{i}_{st}_{k}"] = a_[(k // tw) * A:(k // tw + 1) * A, (k % tw) * A:(k % tw + 1) * A].copy()

# dos mapas: la Armeria (hasta el muro sur del pasillo) y la zona sur (desde ese mismo muro, visto desde abajo); se pasa de
# uno a otro por el hueco del C4 y por la puerta de nivel 2 (tools/b2_events.rb)
SY = SOUTH_C4[1] - 2                                                            # primera fila de la zona sur: la de arriba del muro
# los cables, debajo de todo lo demas de la capa de objetos (las torres, las sombras...), y las cargas de las torres encima;
# y cada casilla sin ellos
NOWIRE = np.asarray(F.obj).copy()
F.obj = Image.alpha_composite(Image.alpha_composite(WIRE, F.obj), CHARGES); F.d = ImageDraw.Draw(F.obj)
CUTS = np.maximum(np.asarray(WIRE)[..., 3], np.asarray(CHARGES)[..., 3])
wire_cells = {(x, y) for x in range(W) for y in range(H) if CUTS[y * A:(y + 1) * A, x * A:(x + 1) * A].any()}
swaps = {f"nowire_{x}_{y}": (x, y, NOWIRE[y * A:(y + 1) * A, x * A:(x + 1) * A]) for x, y in wire_cells}
with_towers = F.obj.crop((0, SOUTH_C4[1] * A, F.AW, (SOUTH_C4[1] + 1) * A))
F.obj.paste(wall_foot, (0, SOUTH_C4[1] * A))                                 # (desde el pasillo no se ven: el muro las tapa)
n = F.save("b2", "Shadow Moses B2", WALK, extra_tiles, rows=(0, SOUTH_C4[1] + 1), width=40)
F.obj.paste(with_towers, (0, SOUTH_C4[1] * A)); F.obj.paste(CORNER, (39 * A, 37 * A)); F.cap_cells -= cells(39, 37, 39, 39)
ns = F.save("b2s", "Shadow Moses B2 Sur", WALK, rows=(SY, H), swaps=swaps)
pts = {"lift": [(x, 9) for x in LIFT], "lift_arrive": [(x, 10) for x in LIFT], "rooms": [[dx, yb, lv] for (dx, yb), (_, _, lv) in zip(ROOM_DOORS, ROOMS)],
       "door4": DOOR4, "c4": SIDE_C4, "south_c4": SOUTH_C4, "band_c4": BAND_C4, "baker": BAKER, "trip": TRIP, "wire_cells": sorted(wire_cells), "ocelot_room": (min(OCELOT)[0], min(y for _, y in OCELOT), max(OCELOT)[0], max(y for _, y in OCELOT)), "south_top": SY, "traps": TRAPS,
       "side_doors": [[x, y + 1, lv] for x, y, lv in SIDE_DOORS]}
json.dump(pts, open(OUT + "b2_points.json", "w"))
print(f"B2: {n} tiles; zona sur: {ns} tiles; {len(WALK)} casillas transitables")
