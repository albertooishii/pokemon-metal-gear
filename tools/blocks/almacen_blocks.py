#!/usr/bin/env python3
"""Almacen de cabezas nucleares 1F (MGS1, cap. 8), segun work/capturas/almacen_1f_plano3.png y docs/almacen_1f.md: un mapa
con el pasillo de acceso desde el Canon (abajo a la derecha) y la planta del almacen, separados por la persiana medio
levantada por la que se pasa gateando. Bloques de los sotanos (sotano.py) y, del Hangar, el 2F (pasarela.py): arriba, el
balcon del ascensor y la pasarela sobre la puerta norte, pegados al muro del fondo, con una escalera a cada lado.
  - Planta: los fosos de las cabezas nucleares (dos con su cabeza tumbada encima, uno con lona), el camion de transporte
    del pasillo derecho, los contenedores apilados contra el muro este y los huecos del muro sur para esconderse.
  - Pasillo del Canon: rampa de hormigon (en MGS1 baja hacia la persiana: se oscurece hacia ella) con su linea de carril y,
    a la izquierda, la pasarela de rejilla del mirador (su barandilla no se cruza: se sube por abajo).
Salida: work/blocks/almacen_blocks.json, almacen_points.json y vista previa. Uso: python3 tools/blocks/almacen_blocks.py"""
import json
import numpy as np
from PIL import Image, ImageDraw
from sotano import Floor, A, SLAB, cells, OUT, lerp, hexc, ramp, periodic
from paintlib import dither_levels, rng
from hangar_rooms import Room, GRATE
from compuerta import draw_gate
from pasarela import flight_up, grating, deck_face
import barandilla

W, H = 39, 41
# 2F (plano work/capturas/almacen_1f_plano3.png): de la escalera del pasillo del camion se sube junto al muro este hasta la
# pasarela de la puerta norte; desde ella, una pasarela baja por el medio y va a la izquierda del todo (en ella, el ascensor)
# y luego baja junto al muro oeste hasta su escalera, a la planta de los fosos
CAT_N = cells(23, 5, 36, 7)                                                     # sobre la puerta norte (su cara, filas 8-10)
WALK_E = cells(35, 8, 36, 11)                                                   # baja junto al muro este
MID = cells(23, 8, 24, 13)                                                      # baja por el medio
WALK_M = cells(2, 14, 24, 16)                                                   # a la izquierda del todo, con el ascensor (su cara, 17-19)
WALK_W = cells(2, 17, 3, 20)                                                    # baja junto al muro oeste
UP = CAT_N | WALK_E | MID | WALK_M | WALK_W
STAIRS = {"E": (35, 36, 12, 14), "W": (2, 3, 21, 23)}                           # columnas y filas (arriba, abajo)
LIFT, LIFT_Y = (10, 11), 13                                                     # ascensor (a B1 y B2), en el muro de detras de la pasarela
NDOOR = (30, 33)                                                                # puerta norte (cerrada), bajo la pasarela (a su izquierda, el muro
                                                                                #   llega hasta la pasarela del medio)
LEDGE = cells(25, 10, 26, 27)                                                   # pasillo a la altura de la planta de los fosos, junto a la
                                                                                #   pasarela del medio: a su derecha, el desnivel con su barandilla
PIT_FLOOR = cells(4, 20, 24, 33) | cells(2, 24, 3, 33) | LEDGE                        # planta de los fosos: se ve mas alta que...
LANE = cells(27, 11, 34, 27) | cells(35, 15, 36, 27)                            # ...el pasillo del camion (en el juego, a la misma altura)
HALL = PIT_FLOOR | LANE
PITS = [(x, y, 3, 2) for x in (5, 9, 13, 17) for y in (22, 25, 28)] + [(21, 22, 2, 8)]   # fosos (x, y, ancho, alto)
WARHEADS = [(5, 22, 26), (9, 22, 26)]                                           # cabezas tumbadas sobre los fosos (columna, de fila a fila)
TARP = (13, 22, 15, 26)                                                         # lona verde sobre los fosos
TRUCK = (30, 14, 3, 5)                                                          # el camion (el del helipuerto: x, y, ancho, alto de la caja; su rampa,
                                                                                #   abierta, en la fila de debajo: por ella se sube)
BOXES = [19, 22, 25]                                                            # torres de cajas de acero contra el muro este (x 35-36), con huecos
PILLARS = [(11, 12), (17, 18), (23, 24)]                                        # columnas bajo la pasarela del ascensor (MGS1: tres, la
BAYS = [(4, 24)]                                                                #   ultima en la esquina), exentas: se pasa por detras (fila 19)
ALCOVES = list(range(4, 23, 3))                                                 # huecos entre las torres de cajas del muro sur (filas 33-34)
SOUTH = [x for x in range(2, 24, 3)]                                            # esas torres (dos de ancho), de x a x+1
SHUTTER = (32, 35)                                                              # persiana medio levantada (columnas), filas 28-30 (se gatea)
RAMP = cells(31, 31, 36, 39)                                                    # rampa del pasillo
VIEW = cells(29, 30, 30, 39)                                                    # pasarela del mirador (dos de ancho)
GATE = (32, 35)                                                                 # compuerta del Canon (abierta), muro sur del pasillo (fila 40)
NUKE_FLOOR = ramp("#3d4943", "#414d47", "#45514b", "#49554f")[dither_levels(0.3 + periodic(128, 161, ((12, 1.0), (3, 0.3))) * 0.45, 4, 0.25)].copy()
for g in (0, 32, 64, 96):                                                       # paneles verdosos de 2x2 casillas (MGS1)
    NUKE_FLOOR[:, g] = hexc("#334039"); NUKE_FLOOR[g, :] = hexc("#334039"); NUKE_FLOOR[1:, g + 1] = hexc("#55625b"); NUKE_FLOOR[g + 1, 1:] = hexc("#55625b")

F = Floor(W, H); R, d, C = F.R, F.d, F.C
def U(x0, y0, x1, y1, c, img=None):                                             # en la capa del 2F (o en otra)
    img = img or F.up; c = C(c)
    if c[3] == 255: ImageDraw.Draw(img).rectangle((x0, y0, x1 - 1, y1 - 1), fill=c)
    else: img.alpha_composite(Image.new("RGBA", (x1 - x0, y1 - y0), c), (x0, y0))
def UF(x0, y0, x1, y1, c): U(x0, y0, x1, y1, c, F.front)

# =============================== SUELOS ===============================
pit_cells = set().union(*(cells(x, y, x + w - 1, y + h - 1) for x, y, w, h in PITS))
stair_cells = set().union(*(cells(a, t, b, bt) for a, b, t, bt in STAIRS.values()))
F.paint(HALL | stair_cells | cells(2, 34, 24, 34) | cells(SHUTTER[0], 28, SHUTTER[1], 30), NUKE_FLOOR)
F.paint(RAMP | cells(GATE[0], 40, GATE[1], 40), SLAB)
G = F.G                                                                         # la rampa baja hacia la persiana: mas oscura arriba
for k, yy in enumerate(range(31 * A, 37 * A)):
    f = 0.32 * (1 - k / (6 * A - 1)); G[yy, 31 * A:37 * A] = (G[yy, 31 * A:37 * A] * (1 - f)).astype(np.uint8)
for yy in range(31 * A + 4, 39 * A, 22): G[yy:yy + 12, 34 * A - 1:34 * A + 2] = hexc("#b9bdb4")   # linea del carril (pintada, gastada)
F.paint(VIEW, GRATE)                                                            # pasarela de rejilla del mirador
for x, y in LANE: G[y * A:(y + 1) * A, x * A:(x + 1) * A] = (G[y * A:(y + 1) * A, x * A:(x + 1) * A] * 0.86).astype(np.uint8)   # (abajo: mas oscuro)

# =============================== MUROS ===============================
F.walls([(23, 36, 4, "steel", False), (2, 22, LIFT_Y, "steel", False)], set())   # muros del fondo: sobre la pasarela de la puerta norte y
F.hcaps([(23, 36, 1, False, False), (2, 20, LIFT_Y - 3, False, False)])         #   detras de la del ascensor, con su grosor por arriba
F.caps([(0, 1, 0, H - 1), (37, 38, 0, H - 1), (21, 22, 1, LIFT_Y - 3)])          # muros de los lados (y el de entre los dos fondos)
F.hcaps([(2, 24, 35, False, False)])
F.caps([(25, 28, 28, 40)])                                                      # entre la planta y el pasillo
F.hcaps([(28, 31, 40, False, False), (36, 36, 40, False, False)])                # muro sur del pasillo, con la compuerta del Canon
F.lift(LIFT, LIFT_Y, 0)                                                         # ascensor (hojas: evento door_lift)
# caras de las pasarelas (alto 3): la de la puerta norte (la compuerta del Hangar, cerrada) y la del ascensor
for x0, x1, y0 in ((25, 34, 8), (4, 24, 17)):
    deck_face(R, x0 * A, y0 * A, (x1 + 1) * A, (y0 + 3) * A); F.blocked |= cells(x0, y0, x1, y0 + 2)
    for x in range(x0, x1 + 1): F.shadow(x * A, (y0 + 3) * A, (x + 1) * A)       # su sombra al suelo
# bajo la pasarela del ascensor (MGS1): tres columnas (la de la esquina y dos mas), a ras de su cara; entre ellas la pared
# queda una casilla mas al fondo, bajo el borde de la pasarela: recovecos para esconderse (su fila de suelo se pisa)
G = F.G; o = np.asarray(F.obj).copy()
for bx0, bx1 in BAYS:
    X0, X1, Y0, YF = bx0 * A, (bx1 + 1) * A, 17 * A, 19 * A
    o[Y0 + 10:YF + A + 6, X0:X1] = 0                                             # (fuera la cara y su sombra: aqui va el recoveco)
    G[YF:YF + A, X0:X1] = F.tiled(NUKE_FLOOR)[YF:YF + A, X0:X1]
    for k, yy in enumerate(range(YF, YF + A)):                                   # su suelo, bajo el borde: en sombra, mas al fondo
        G[yy, X0:X1] = (G[yy, X0:X1] * (0.34 + 0.28 * k / (A - 1))).astype(np.uint8)
F.obj = Image.fromarray(o); F.d = d = ImageDraw.Draw(F.obj); R = F.R
for bx0, bx1 in BAYS:
    X0, X1, Y0, YF = bx0 * A, (bx1 + 1) * A, 17 * A, 19 * A
    R(X0, Y0 + 10, X1, Y0 + 12, "#1b2125")                                      # el canto de abajo del borde de la pasarela
    for k, yy in enumerate(range(Y0 + 12, YF)):                                  # la pared del fondo: el mismo acero, en sombra
        R(X0, yy, X1, yy + 1, lerp("#2b3338", "#1a2024", k / (YF - Y0 - 13)))
    for xx in range(X0 + 16, X1 - 8, 32): R(xx, Y0 + 12, xx + 1, YF - 2, "#232a2f"); R(xx + 1, Y0 + 12, xx + 2, YF - 2, "#36404a")   # juntas
    R(X0, Y0 + 30, X1, Y0 + 31, "#20272b")
    R(X0, YF - 3, X1, YF, "#14191c")                                             # su pie
    F.blocked -= cells(bx0, 19, bx1, 19)
for px0, px1 in PILLARS:                                                         # columnas, una casilla por delante de la pared: su cara llega
    X0, X1, Y0, YF = px0 * A, (px1 + 1) * A, 17 * A, 21 * A                      #   una fila mas abajo (tapan a quien pasa por detras: prioridad
    deck_face(R, X0, Y0, X1, YF)                                                 #   por filas); cantos con luz a la izquierda y en sombra a la
    R(X0, Y0 + 2, X0 + 2, YF - 3, "#76838c"); R(X0 + 2, Y0 + 2, X0 + 3, YF - 3, "#5b6770")   #   derecha, y su basa
    R(X1 - 3, Y0 + 2, X1 - 1, YF - 3, "#1f262b"); R(X1 - 1, Y0 + 2, X1, YF - 3, "#151a1d")
    R(X0, YF - 9, X1, YF - 7, "#5f6b74"); R(X0, YF - 7, X1, YF - 3, "#323b41")
    for x in range(px0, px1 + 1): F.shadow(x * A, YF, (x + 1) * A)
    F.blocked |= cells(px0, 20, px1, 20); F.high |= cells(px0, 17, px1, 19)
draw_gate(R, d, C, NDOOR[0] * A, (NDOOR[1] + 1) * A, 11 * A, 0)
# persiana medio levantada (MGS1: Snake pasa gateando por debajo): la compuerta del Hangar a media altura, en una cara de
# muro de alto 3; por arriba (el almacen) se ve su tapa fina
F.face(29, 36, 30, "steel", True)
SHUT_CELLS = cells(SHUTTER[0], 28, SHUTTER[1], 30)
shut = F.obj.copy(); draw_gate(lambda x0, y0, x1, y1, c: ImageDraw.Draw(shut).rectangle((x0, y0, x1 - 1, y1 - 1), fill=C(c)) if C(c)[3] == 255
                              else shut.alpha_composite(Image.new("RGBA", (x1 - x0, y1 - y0), C(c)), (x0, y0)),
                              ImageDraw.Draw(shut), C, SHUTTER[0] * A, (SHUTTER[1] + 1) * A, 31 * A, 0)   # cerrada (en alerta: almacen.rb)
shut = np.asarray(shut)
CRAWL = cells(SHUTTER[0], 28, SHUTTER[1], 30)                                    # se gatea por todo su ancho (lo que asoma de Snake tumbado,
F.blocked -= CRAWL; F.crawl |= CRAWL                                              #   mas ancho que su casilla, lo tapa el muro de los lados)
draw_gate(R, d, C, SHUTTER[0] * A, (SHUTTER[1] + 1) * A, 31 * A, 2)
gx0, gx1, gy1 = SHUTTER[0] * A, (SHUTTER[1] + 1) * A, 31 * A                     # por el hueco de debajo se ve el suelo del almacen, en la
gy0 = gy1 - 34 + 17                                                              # sombra de la persiana (mas oscuro pegado a ella)
tex = F.tiled(NUKE_FLOOR)
for k, yy in enumerate(range(gy0, gy1)):
    f = 0.62 - 0.3 * k / (gy1 - gy0 - 1)
    for xx in range(gx0, gx1): d.point((xx, yy), fill=tuple(int(v * (1 - f)) for v in tex[yy - 3 * A, xx]) + (255,))   # (el suelo de dentro: 3 filas mas arriba)
R(gx0, gy0, gx1, gy0 + 3, (8, 12, 22, 120))                                     # canto de la persiana: su sombra pegada
o = np.asarray(F.obj).copy(); o[gy1:gy1 + 6, gx0:gx1] = 0                          # (bajo el hueco no cae la sombra del muro: el suelo sigue)
F.obj = Image.fromarray(o); F.d = d = ImageDraw.Draw(F.obj)
F.lintels |= cells(SHUTTER[0], 28, SHUTTER[1], 29)                               # (la persiana tapa a Snake al pasar, y el muro de sus lados,
F.lintel_sides |= cells(SHUTTER[0] - 1, 28, SHUTTER[0] - 1, 30) | cells(SHUTTER[1] + 1, 28, SHUTTER[1] + 1, 30)   #   lo que asoma de el)
X, Y = 30 * A - 6, 29 * A - 4                                                   # a su izquierda, sobre el mirador (centrada), una ventana al almacen
R(X - 1, Y - 1, X + 13, Y + 14, "#2a3137"); R(X - 1, Y - 1, X + 13, Y, "#76828a")   # (evento Ventana: se observa con los prismaticos) marco,
for k, yy in enumerate(range(Y + 1, Y + 13)): R(X + 1, yy, X + 11, yy + 1, lerp("#3d5a52", "#22302d", k / 11))   # cristal con la luz de dentro
for k in range(5): R(X + 2 + k, Y + 6 - k, X + 3 + k, Y + 7 - k, "#7f9c94")      # reflejo
R(X + 1, Y + 7, X + 11, Y + 8, "#2a3137")                                        # travesano
R(X - 1, Y + 14, X + 13, Y + 16, "#5a666e")                                      # alfeizar
# la pasarela del mirador llega hasta la cara: sobre ella, la cara acaba una fila antes, con su pie y su sombra
o = np.asarray(F.obj).copy(); o[30 * A:31 * A + 6, 29 * A:31 * A] = 0; F.obj = Image.fromarray(o); F.d = d = ImageDraw.Draw(F.obj)
R(29 * A, 30 * A - 3, 31 * A, 30 * A, "#2a3137")
for x in (29, 30): F.shadow(x * A, 30 * A, (x + 1) * A)
F.blocked -= cells(29, 30, 30, 30)
# compuerta del Canon (abierta, como la salida de la puerta de carga): hueco oscuro y felpudo de rayas
ex0, ex1, ey = GATE[0] * A, (GATE[1] + 1) * A, 40 * A
for k, yy in enumerate(range(ey, ey + A)): R(ex0, yy, ex1, yy + 1, lerp("#2b3338", "#0d1116", k / (A - 1)))
R(ex0 - 3, ey, ex0, ey + A, "#3c464d"); R(ex1, ey, ex1 + 3, ey + A, "#3c464d")
for xx in range(ex0, ex1):
    for yy in range(39 * A + 9, 40 * A): d.point((xx, yy), fill=C("#9c8740" if ((xx + yy) // 4) % 2 == 0 else "#2a2e2c"))
R(ex0, 39 * A + 8, ex1, 39 * A + 9, "#6b777c")

# =============================== 2F Y ESCALERAS ===============================
grating(U, None, UP, UP)                                                        # rejilla maciza (debajo hay muro)
for a, b, t, bt in STAIRS.values(): flight_up(R, a * A, (b + 1) * A, t * A, (bt + 1) * A)
F.stairs |= stair_cells
tops = {(x, t) for a, b, t, bt in STAIRS.values() for x in range(a, b + 1)}
for (x, y) in UP:                                                               # bordes: todo lo que no es 2F, salvo la escalera de debajo
    F.up_bits[(x, y)] = sum(bit for (dx, dy), bit in (((0, 1), 1), ((-1, 0), 2), ((1, 0), 4), ((0, -1), 8))
                            if (x + dx, y + dy) not in UP and (x + dx, y + dy) not in tops)
for x in LIFT: F.up_bits[(x, LIFT_Y + 1)] &= ~8                                  # (la puerta del ascensor: se entra desde la pasarela)
F.upper |= UP
# barandillas: las de frente (tapan a quien va por la pasarela) y las laterales, de la pasarela a su escalera
XM, XW, XE = 25 * A - 6, 4 * A - 6, 35 * A                                      # laterales: el del medio (lado este), el del oeste y el del este
barandilla.rail_h_px(UF, XM + 1, XE + 4, 8 * A, False, False)                     # pasarela de la puerta norte (de lateral a lateral)
barandilla.rail_h_px(UF, XW + 1, XM + 4, 17 * A, False, False)                    # pasarela del ascensor (del oeste al del medio)
barandilla.rail_v_px(U, XM, 8 * A, 17 * A - 11, 17 * A - 5, False, False)          # la del medio: baja de la de la puerta norte a la del ascensor
barandilla.rail_v_px(U, XW, 17 * A, 21 * A, 21 * A, False, False)                # la del oeste...
barandilla.rail_v_px(U, XE, 8 * A, 12 * A, 12 * A, False, False)                 # ...y la del este, por su lado de dentro
for X, Yb, kind, side in ((XM, 8 * A, "top", "r"), (XE, 8 * A, "top", "l"), (XW, 17 * A, "top", "r"), (XM, 17 * A, "bot", "l")):
    if kind == "top": barandilla.rail_v_px(UF, X, Yb - 13, Yb, Yb, False, False)  # esquinas en L, rematadas como en el Hangar: el lateral
    barandilla.corner_fix(UF, X, Yb, kind, side)                                 #   arranca del pasamanos o llega al tramo de delante
up_mask = np.zeros((F.AH, F.AW), bool)
for x, y in UP: up_mask[y * A:(y + 1) * A, x * A:(x + 1) * A] = True
barandilla.cast(lambda: F.up, up_mask, blend=True)
barandilla.rail_v_px(R, 4 * A - 6, 21 * A, 24 * A, 24 * A, False, True)          # sus escaleras, hasta el suelo
barandilla.rail_v_px(R, 35 * A, 12 * A, 15 * A, 15 * A, False, True)
barandilla.cast(lambda: F.obj, None)

# =============================== OBJETOS ===============================
for x, y, w, h in PITS:                                                         # rejillas del suelo (se pisan): borde de acero, debajo hondo (la
    X0, Y0, X1, Y1 = x * A + 1, y * A + 1, (x + w) * A - 1, (y + h) * A - 1       # cara de dentro de arriba, mas oscura) y una rejilla encima
    R(X0, Y0, X1, Y1, "#56636b"); R(X0, Y0, X1, Y0 + 1, "#7f8b93"); R(X0, Y1 - 1, X1, Y1, "#2c343a")
    R(X0 + 2, Y0 + 2, X1 - 2, Y1 - 2, "#151b1f"); R(X0 + 2, Y0 + 2, X1 - 2, Y0 + 7, "#0d1114")
    for xx in range(X0 + 4, X1 - 2, 4): R(xx, Y0 + 2, xx + 1, Y1 - 2, "#3a444b")
    for yy in range(Y0 + 6, Y1 - 2, 6): R(X0 + 2, yy, X1 - 2, yy + 1, "#3a444b")
def steel(f): return lerp("#c3ccd2", "#6c777e", (f - 0.35) / 0.65) if f > 0.35 else lerp("#9aa5ac", "#d6dde1", f / 0.35)   # cilindro con luz
for cx, y0, y1 in WARHEADS:                                                     # cabeza nuclear tumbada (MGS1): ojiva arriba, cuerpo con sus
    X0, X1, Y0, Y1 = cx * A + 9, (cx + 3) * A - 9, y0 * A - 4, (y1 + 1) * A - 4   # zunchos y la cola con aletas que asoman a los lados
    for (fx0, fx1) in ((X0 - 6, X0), (X1, X1 + 6)):                             # aletas: chapas en cuna, la de la derecha en sombra
        for k, yy in enumerate(range(Y1 - 18, Y1)):
            w = min(6, 1 + k // 2); xa, xb = (fx1 - w, fx1) if fx0 < X0 else (fx0, fx0 + w)
            R(xa, yy, xb, yy + 1, "#8d989f" if fx0 < X0 else "#4a555c")
    for k, yy in enumerate(range(Y0, Y1)):
        nose = 16
        inset = int(round((1 - (k / nose) ** 0.6) * (X1 - X0) / 2)) if k < nose else 0
        for xx in range(X0 + inset, X1 - inset): R(xx, yy, xx + 1, yy + 1, steel((xx - X0) / (X1 - X0 - 1)))
    for yy in (Y0 + 22, Y0 + 44, Y1 - 20): R(X0, yy, X1, yy + 2, "#56616a"); R(X0, yy, X1, yy + 1, "#7d8990")   # zunchos
    R(X0 + 2, Y1 - 3, X1 - 2, Y1, "#4f5a61")                                      # el culo plano
    R(X0 - 4, Y1, X1 + 6, Y1 + 4, (8, 12, 22, 100))
    F.blocked |= cells(cx, y0, cx + 2, y1)
tx0, ty0, tx1, ty1 = TARP                                                       # lona verde oliva sobre los fosos: arriba, con sus pliegues;
X0, Y0, X1, Y1 = tx0 * A - 2, ty0 * A - 3, (tx1 + 1) * A + 2, (ty1 + 1) * A - 2   # delante, la caida en sombra
FT = Y1 - 8
d.rounded_rectangle((X0, Y0, X1 - 1, FT + 2), 4, fill=C("#56623f"))
R(X0 + 3, Y0, X1 - 3, Y0 + 2, "#7a875a")
for xx in range(X0 + 6, X1 - 4, 9): R(xx, Y0 + 3, xx + 2, FT, "#62704a"); R(xx + 2, Y0 + 3, xx + 3, FT, "#46512f")
for k, yy in enumerate(range(FT, Y1)): R(X0, yy, X1, yy + 1, lerp("#46512f", "#2c3420", k / 7))
R(X0, FT, X1, FT + 1, "#7a875a")
R(X0 + 1, Y1, X1 + 1, Y1 + 4, (8, 12, 22, 100)); F.blocked |= cells(tx0, ty0, tx1, ty1)
# el camion (MGS1: el mismo que en el helipuerto, truck_art.py), con la trasera abierta y su rampa: se sube por ella
from truck_art import truck
tx, ty, tw, th = TRUCK; F.obj.alpha_composite(truck(snow=False), (tx * A, ty * A - 6)); F.d = d = ImageDraw.Draw(F.obj)
sh = Image.new("RGBA", (F.AW, F.AH), (0, 0, 0, 0))                               # su sombra al suelo (como en el helipuerto)
ImageDraw.Draw(sh).rounded_rectangle((tx * A + 3, ty * A + 8, (tx + tw) * A - 1, (ty + th) * A + 5), 4, fill=(8, 12, 22, 105))
under = F.obj.copy(); under.alpha_composite(sh); under.alpha_composite(F.obj); F.obj = under; F.d = d = ImageDraw.Draw(F.obj)
F.blocked |= cells(tx, ty, tx + tw - 1, ty + th - 1); F.high |= {(x, ty - 1) for x in range(tx, tx + tw)}
for y in BOXES: Room.steel_boxes(F, 35, y, 2, cols=1)                           # cajas de acero apiladas contra el muro este y el sur, de
for x in SOUTH: Room.steel_boxes(F, x, 33, 2, cols=1)                           #   dos en dos, con un hueco entre torre y torre para esconderse
# pasarela del mirador: su barandilla, a lo largo del lado de la rampa (se sube por abajo)
barandilla.rail_v_px(R, 31 * A - 5, 30 * A, 39 * A, 39 * A, False, True)
barandilla.cast(lambda: F.obj, None)
for y in range(30, 39): F.edge_bits[(30, y)] = 4; F.edge_bits[(31, y)] = 2

# una torre de cajas de acero en la pasarela del medio (MGS1: junto a la camara, antes de la esquina): los mismos muebles que
# abajo (hangar_rooms.Room.steel_boxes), pintados en la capa del 2F y que bloquean con up_bits; se pasa por el otro lado
class UpRoom:
    high = set()
    def R(s, x0, y0, x1, y1, c): U(x0, y0, x1, y1, c)
    def O(s, x0, y0, x1, y1, c): ImageDraw.Draw(F.up).rectangle((x0, y0, x1 - 1, y1 - 1), outline=C(c))
    def shadow(s, X0, Y, X1, h=6): U(X0, Y, X1, Y + h - 2, (8, 12, 22, 100)); U(X0, Y + h - 2, X1, Y + h, (8, 12, 22, 45))
    def block(s, x, y, w, h): F.up_bits.update({(x + i, y + j): 15 for i in range(w) for j in range(h)})
UP_BOXES = [(23, 9)]
for bx, by in UP_BOXES: Room.steel_boxes(UpRoom(), bx, by, 1, cols=1)

# la cabina del ascensor (detras de la puerta, dentro del muro): suelo 4x2 y el hueco de la puerta, transitables y sin
# prioridad (por fuera se ve el muro; la pinta el plugin con Snake dentro: ascensor.rb, CABINS => x0, y0 = 8, 9). Todo su
# rectangulo (6x5) sin prioridad: si no, el muro se pintaria por encima de la cabina
CAB_X0, CAB_Y0 = LIFT[0] - 2, LIFT_Y - 4
CABIN = cells(LIFT[0] - 1, CAB_Y0 + 1, LIFT[1] + 1, CAB_Y0 + 2) | cells(LIFT[0], CAB_Y0 + 3, LIFT[1], CAB_Y0 + 4)
for st in (F.behind, F.cap_cells, F.lintels, F.lintel_sides, F.high): st -= cells(CAB_X0, CAB_Y0, CAB_X0 + 5, CAB_Y0 + 4)

walk = ((HALL | stair_cells | VIEW | RAMP | {(x, 34) for x in ALCOVES} | CRAWL | set().union(*(cells(a, 19, b, 19) for a, b in BAYS))) - F.blocked) | CABIN
F.blocked -= F.upper
n = F.save("almacen", "Shadow Moses Nuke Storage", walk,
           extra_tiles={f"shut_{x}_{y}": shut[y * A:(y + 1) * A, x * A:(x + 1) * A] for x, y in sorted(SHUT_CELLS)})
json.dump({"upper": sorted(UP), "stairs_top": [(x, t) for a, b, t, bt in STAIRS.values() for x in range(a, b + 1)],
           "stairs_bottom": [(x, bt) for a, b, t, bt in STAIRS.values() for x in range(a, b + 1)], "lift": list(LIFT), "lift_y": LIFT_Y, "cabin": sorted(CABIN),
           "exit": [[x, 40] for x in range(GATE[0], GATE[1] + 1)], "arrive": [[x, 39] for x in range(GATE[0], GATE[1] + 1)],
           "shutter": sorted(SHUT_CELLS), "hall_side": [[x, 27] for x in range(SHUTTER[0], SHUTTER[1] + 1)], "alcoves": [[x, 34] for x in ALCOVES],
           "truck_door": [TRUCK[0] + 1, TRUCK[1] + TRUCK[3]], "window": sorted({(x, 29) for x, _ in VIEW})},
          open(OUT + "almacen_points.json", "w"))
print(f"almacen 1F: {n} tiles")
