#!/usr/bin/env python3
"""Almacen de cabezas nucleares 1F (MGS1, cap. 8), segun work/capturas/almacen_1f_plano.png y docs/almacen_1f.md: un mapa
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

W, H = 37, 41
UP = cells(2, 5, 34, 7)                                                         # 2F: balcon del ascensor y pasarela (alto 3: su cara, 8..10)
STAIRS = {"W": (2, 3), "E": (33, 34)}                                           # escaleras (columnas), filas 8 (arriba) a 10 (abajo)
ST_TOP, ST_BOT = 8, 10
LIFT = (10, 11)                                                                 # ascensor (a B1 y B2), en el muro del fondo del 2F
NDOOR = (27, 30)                                                                # puerta norte (cerrada), bajo la pasarela
HALL = cells(2, 11, 24, 33) | cells(25, 11, 34, 27)                             # planta: la de los fosos y el pasillo derecho
PITS = [(x, y, 3, 2) for x in (5, 9, 13, 17) for y in (20, 23, 26, 29)] + [(21, 20, 2, 11)]   # fosos (x, y, ancho, alto)
WARHEADS = [(5, 20, 24), (9, 20, 24)]                                           # cabezas tumbadas sobre los fosos (columna, de fila a fila)
TARP = (13, 20, 15, 24)                                                         # lona verde sobre los fosos
TRUCK = (27, 14, 30, 19)                                                        # camion de transporte de cabezas nucleares
BOXES = list(range(16, 27, 2))                                                  # contenedores contra el muro este (x 33-34), de dos en dos filas
ALCOVES = [4, 8, 12, 16, 20]                                                    # huecos del muro sur (fila 34)
SHUTTER = (28, 32)                                                              # persiana medio levantada (columnas), filas 28-30 (se gatea)
RAMP = cells(28, 31, 33, 39)                                                    # rampa del pasillo
VIEW = cells(27, 31, 27, 39)                                                    # pasarela del mirador
GATE = (29, 32)                                                                 # compuerta del Canon (abierta), muro sur del pasillo (fila 40)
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
stair_cells = set().union(*(cells(a, ST_TOP, b, ST_BOT) for a, b in STAIRS.values()))
F.paint(HALL | stair_cells | {(x, 34) for x in ALCOVES} | cells(SHUTTER[0], 28, SHUTTER[1], 30), NUKE_FLOOR)
F.paint(RAMP | cells(GATE[0], 40, GATE[1], 40), SLAB)
G = F.G                                                                         # la rampa baja hacia la persiana: mas oscura arriba
for k, yy in enumerate(range(31 * A, 37 * A)):
    f = 0.32 * (1 - k / (6 * A - 1)); G[yy, 28 * A:34 * A] = (G[yy, 28 * A:34 * A] * (1 - f)).astype(np.uint8)
for yy in range(31 * A + 4, 39 * A, 22): G[yy:yy + 12, 31 * A - 1:31 * A + 2] = hexc("#b9bdb4")   # linea del carril (pintada, gastada)
F.paint(VIEW, GRATE)                                                            # pasarela de rejilla del mirador

# =============================== MUROS ===============================
F.walls([(2, 34, 4, "steel", False)], set())                                    # muro del fondo (sobre el 2F)
F.hcaps([(2, 34, 1, False, False)])                                             # su grosor, por arriba
F.caps([(0, 1, 0, H - 1), (35, 36, 0, H - 1)])                                  # muros de los lados
for x0, x1 in ((2, 3), (5, 7), (9, 11), (13, 15), (17, 19), (21, 24)):           # muro sur de la planta (grueso), con sus huecos
    F.hcaps([(x0, x1, 34, False, False)])                                       #   para esconderse: un hueco de una casilla con el muro detras
F.hcaps([(2, 24, 35, False, False)])
F.caps([(25, 26, 28, 40)])                                                      # entre la planta y el pasillo
F.caps([(34, 34, 28, 40)])                                                      # muro este del pasillo (junto al de fuera)
F.hcaps([(26, 28, 40, False, False), (33, 34, 40, False, False)])                # muro sur del pasillo, con la compuerta del Canon
F.lift(LIFT, 4, 0)                                                              # ascensor (hojas: evento door_lift)
# cara del 2F (alto 3) entre las escaleras, con la puerta norte (la compuerta del Hangar, cerrada)
deck_face(R, 4 * A, ST_TOP * A, 33 * A, (ST_BOT + 1) * A)
draw_gate(R, d, C, NDOOR[0] * A, (NDOOR[1] + 1) * A, (ST_BOT + 1) * A, 0)
F.blocked |= cells(4, ST_TOP, 32, ST_BOT)
for x in range(4, 33): F.shadow(x * A, (ST_BOT + 1) * A, (x + 1) * A)            # su sombra al suelo
# persiana medio levantada (MGS1: Snake pasa gateando por debajo): la compuerta del Hangar a media altura, en una cara de
# muro de alto 3; por arriba (el almacen) se ve su tapa fina
F.face(27, 33, 30, "steel", True)
SHUT_CELLS = cells(SHUTTER[0], 28, SHUTTER[1], 30)
shut = F.obj.copy(); draw_gate(lambda x0, y0, x1, y1, c: ImageDraw.Draw(shut).rectangle((x0, y0, x1 - 1, y1 - 1), fill=C(c)) if C(c)[3] == 255
                              else shut.alpha_composite(Image.new("RGBA", (x1 - x0, y1 - y0), C(c)), (x0, y0)),
                              ImageDraw.Draw(shut), C, SHUTTER[0] * A, (SHUTTER[1] + 1) * A, 31 * A, 0)   # cerrada (en alerta: almacen.rb)
shut = np.asarray(shut)
F.blocked -= cells(SHUTTER[0], 28, SHUTTER[1], 30); F.crawl |= cells(SHUTTER[0], 28, SHUTTER[1], 30)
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
F.lintels |= cells(SHUTTER[0], 28, SHUTTER[1], 29)                               # (la persiana tapa a Snake al pasar)
X = 27 * A + 2                                                                  # a su izquierda, el aviso rojo de armas bloqueadas
R(X, 29 * A - 2, X + 12, 29 * A + 9, "#2a3137"); R(X + 1, 29 * A - 1, X + 11, 29 * A + 8, "#b5342c")    # (MGS1: NO USE, WEAPONS
R(X + 1, 29 * A - 1, X + 11, 29 * A, "#e35548"); R(X + 3, 29 * A + 2, X + 9, 29 * A + 3, "#f0c2b8")      #  LOCKED) y su luz verde
R(X + 3, 29 * A + 5, X + 9, 29 * A + 6, "#f0c2b8"); R(X + 2, 29 * A + 11, X + 10, 29 * A + 13, "#5fd08a")
# compuerta del Canon (abierta, como la salida de la puerta de carga): hueco oscuro y felpudo de rayas
ex0, ex1, ey = GATE[0] * A, (GATE[1] + 1) * A, 40 * A
for k, yy in enumerate(range(ey, ey + A)): R(ex0, yy, ex1, yy + 1, lerp("#2b3338", "#0d1116", k / (A - 1)))
R(ex0 - 3, ey, ex0, ey + A, "#3c464d"); R(ex1, ey, ex1 + 3, ey + A, "#3c464d")
for xx in range(ex0, ex1):
    for yy in range(39 * A + 9, 40 * A): d.point((xx, yy), fill=C("#9c8740" if ((xx + yy) // 4) % 2 == 0 else "#2a2e2c"))
R(ex0, 39 * A + 8, ex1, 39 * A + 9, "#6b777c")

# =============================== 2F Y ESCALERAS ===============================
grating(U, None, UP, UP)                                                        # rejilla maciza (debajo hay muro)
for a, b in STAIRS.values(): flight_up(R, a * A, (b + 1) * A, ST_TOP * A, (ST_BOT + 1) * A)
F.stairs |= stair_cells
for (x, y) in UP:                                                               # bordes: el muro, los lados y el frente (salvo las escaleras)
    bits = 0
    if y == 5: bits |= 8
    if x == 2: bits |= 2
    if x == 34: bits |= 4
    if y == 7 and not any(a <= x <= b for a, b in STAIRS.values()): bits |= 1
    F.up_bits[(x, y)] = bits
F.upper |= UP
barandilla.rail_h_px(UF, 4 * A, 33 * A, ST_TOP * A, True, True)                  # barandilla delantera del 2F, de escalera a escalera
barandilla.rail_v_px(R, 4 * A - 5, ST_TOP * A, (ST_BOT + 1) * A, (ST_BOT + 1) * A, False, True)   # las de las escaleras, por el lado
barandilla.rail_v_px(R, 33 * A, ST_TOP * A, (ST_BOT + 1) * A, (ST_BOT + 1) * A, False, True)      #   del suelo
barandilla.cast(lambda: F.obj, None)

# =============================== OBJETOS ===============================
for x, y, w, h in PITS:                                                         # fosos: borde de acero, dentro hondo y en sombra (la
    X0, Y0, X1, Y1 = x * A + 1, y * A + 1, (x + w) * A - 1, (y + h) * A - 1       # cara de dentro de arriba, mas oscura) y una rejilla encima
    R(X0, Y0, X1, Y1, "#56636b"); R(X0, Y0, X1, Y0 + 1, "#7f8b93"); R(X0, Y1 - 1, X1, Y1, "#2c343a")
    R(X0 + 2, Y0 + 2, X1 - 2, Y1 - 2, "#151b1f"); R(X0 + 2, Y0 + 2, X1 - 2, Y0 + 7, "#0d1114")
    for xx in range(X0 + 4, X1 - 2, 4): R(xx, Y0 + 2, xx + 1, Y1 - 2, "#3a444b")
    for yy in range(Y0 + 6, Y1 - 2, 6): R(X0 + 2, yy, X1 - 2, yy + 1, "#3a444b")
    F.blocked |= cells(x, y, x + w - 1, y + h - 1)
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
# camion de transporte (MGS1): caja blindada gris con la cabina delante (arriba), ruedas a los lados
tx0, ty0, tx1, ty1 = TRUCK; X0, X1, Y1 = tx0 * A + 3, (tx1 + 1) * A - 3, (ty1 + 1) * A - 2
for wy in (ty0 * A + 10, Y1 - 22):
    for wx in (X0 - 3, X1 - 1): R(wx, wy, wx + 4, wy + 14, "#23292d"); R(wx + 1, wy + 2, wx + 3, wy + 3, "#4a5056")
R(X0 + 6, ty0 * A - 6, X1 - 6, ty0 * A + 14, "#5d6870"); R(X0 + 6, ty0 * A - 6, X1 - 6, ty0 * A - 5, "#8a959c")   # cabina
R(X0 + 10, ty0 * A - 2, X1 - 10, ty0 * A + 4, "#26323a"); R(X0 + 11, ty0 * A - 1, X1 - 11, ty0 * A, "#5f7e8c")    # parabrisas
top = Y1 - 22                                                                   # la caja: tapa (luz) y frente de atras (en sombra)
R(X0, ty0 * A + 14, X1, top, "#8b969b"); R(X0, ty0 * A + 14, X1, ty0 * A + 15, "#b0babf")
for yy in range(ty0 * A + 22, top - 4, 10): R(X0 + 2, yy, X1 - 2, yy + 1, "#737e84")   # nervios del techo
R(X0, top, X1, top + 2, "#c0c9cd")
for k, yy in enumerate(range(top + 2, Y1)): R(X0, yy, X1, yy + 1, lerp("#5c676d", "#3c454a", k / 19))
R(X0 + 8, top + 5, X1 - 8, Y1 - 3, "#4a545a"); R((X0 + X1) // 2, top + 5, (X0 + X1) // 2 + 1, Y1 - 3, "#2c3337")   # portones
d.rectangle((X0, ty0 * A + 14, X1 - 1, Y1 - 1), outline=C("#2c3337"))
R(X0 + 1, Y1, X1 + 1, Y1 + 5, (8, 12, 22, 105))
F.blocked |= cells(tx0, ty0, tx1, ty1); F.high |= {(x, ty0 - 1) for x in range(tx0, tx1 + 1)}
for y in BOXES: Room.steel_boxes(F, 33, y, 2, cols=1)                           # contenedores apilados contra el muro este
# pasarela del mirador: su barandilla, a lo largo del lado de la rampa (se sube por abajo)
barandilla.rail_v_px(R, 28 * A - 5, 31 * A, 39 * A, 39 * A, False, True)
barandilla.cast(lambda: F.obj, None)
for y in range(31, 39): F.edge_bits[(27, y)] = 4; F.edge_bits[(28, y)] = 2

walk = (HALL | stair_cells | VIEW | RAMP | {(x, 34) for x in ALCOVES} | cells(SHUTTER[0], 28, SHUTTER[1], 30)) - F.blocked
F.blocked -= F.upper
n = F.save("almacen", "Shadow Moses Nuke Storage", walk,
           extra_tiles={f"shut_{x}_{y}": shut[y * A:(y + 1) * A, x * A:(x + 1) * A] for x, y in sorted(SHUT_CELLS)})
json.dump({"upper": sorted(UP), "stairs_top": [(x, ST_TOP) for a, b in STAIRS.values() for x in range(a, b + 1)],
           "stairs_bottom": [(x, ST_BOT) for a, b in STAIRS.values() for x in range(a, b + 1)], "lift": list(LIFT),
           "exit": [[x, 40] for x in range(GATE[0], GATE[1] + 1)], "arrive": [[x, 39] for x in range(GATE[0], GATE[1] + 1)],
           "shutter": sorted(SHUT_CELLS), "hall_side": [[x, 27] for x in range(SHUTTER[0], SHUTTER[1] + 1)], "alcoves": [[x, 34] for x in ALCOVES]},
          open(OUT + "almacen_points.json", "w"))
print(f"almacen 1F: {n} tiles")
