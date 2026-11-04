#!/usr/bin/env python3
"""Pasillo subterraneo (MGS1, cap. 13; plano aprobado work/planos/pasillo_plano.py), con bloques y el estilo del Helipuerto
(su hormigon, sus fachadas de paneles) y las paredes del Canon en hormigon (acantilado.py). De sur a norte: la puerta 5 de la
Cueva (salida como en Pokemon), la sala del campo de minas (un rectangulo de tierra helada con borde de hormigon, mas ancha
que la carretera, focos en las paredes), la rejilla transversal, la carretera de hormigon entre muros de contencion con
entrantes para cubrirse y rejillas de desague a los lados, y la explanada al pie de la Torre de comunicaciones A: la base de
acero de la torre (patas de celosia y cruces), la pasarela de Wolf (2F, pasarela.py) con sus pilares y sus recovecos debajo
(dos persianas cerradas), su escalera a la derecha, el edificio de la puerta 6 y los bidones a la izquierda.
Salida en work/blocks/: tileset, pasillo_blocks.json, pasillo_points.json y vista previa. Uso: python3 tools/blocks/pasillo_blocks.py"""
import json
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from sotano import Floor, A, cells, OUT, lerp
from nieve import hexc, periodic, CONC, panel_wall, concrete_slab, drum
from acantilado import wall_band
from scipy import ndimage
from paintlib import rng, dither_levels
from compuerta import exit_gap
from hangar_rooms import Room
from pasarela import flight_up, grating, deck_face
import barandilla

W, H = 28, 51
# =============================== PLANO (el aprobado) ===============================
UP = cells(2, 4, 21, 5)                                                         # la pasarela de Wolf (2F, 3 de alto: su cara, filas 6-8)
DECK = (2, 19)                                                                  # su cara (columnas); a la derecha, la escalera
PILLARS = [2, 8, 13, 19]                                                        # pilares (a ras de la cara)
BAYS = [(3, 7), (9, 12), (14, 18)]                                              # recovecos entre pilares: su fila de abajo (8) se pisa
SHUTTERS = [(4, 6), (10, 11)]                                                   # persianas cerradas al fondo de los dos primeros (MGS1)
STAIRS = (20, 21, 6, 8)                                                         # escalera de la pasarela (columnas, filas de arriba a abajo)
BUILDING = (22, 0, 27, 7)                                                       # edificio de la torre (filas 0-7) con la puerta 6 abajo; delante, la casilla
                                                                                #   de la emboscada (24, 8)
DOOR6 = 24
LEGS = [(0, 1), (20, 21)]                                                       # patas de celosia de la torre
DRUMS = [(0, 6, True), (5, 47, False)]                                          # bidones grandes como los del Muelle (2x3): contra la torre, a la
                                                                                #   izquierda (entero: pegado a ella), y en la esquina de abajo a la izquierda
                                                                                #   de la sala de las minas (pisa sus dos filas de abajo; lo de arriba tapa a
                                                                                #   quien pasa por detras, como Meryl)
PLAZA = cells(0, 6, 1, 13) | cells(2, 9, 27, 13) | cells(22, 8, 27, 8) | set().union(*(cells(a, 8, b, 8) for a, b in BAYS))
ROAD = cells(9, 14, 18, 36)                                                     # carretera (la fila 36: la rejilla transversal)
GUTTERS = [9, 18]                                                               # rejillas de desague a los lados (filas 14-35)
NICHES = [(7, 8, 19, 21), (7, 8, 27, 29), (19, 20, 22, 24), (19, 20, 30, 32)]   # entrantes de los muros (x0, x1, y0, y1)
ROOM = cells(5, 37, 22, 49)                                                     # sala del campo de minas, con su borde de hormigon
FIELD = cells(6, 38, 21, 48)                                                    # el rectangulo de tierra helada
LAMPS = [(4, 43), (23, 43)]                                                     # focos de las paredes de la sala
COVERS = [(x, x, y, y + 1) for x in (5, 22) for y in (39, 42, 45)] + [(6, 7, 37, 37), (20, 21, 37, 37), (7, 8, 49, 49), (18, 19, 49, 49)]
                                                                                # rejillas de desague repartidas alrededor del campo (MGS1)
EXIT = (13, 14)                                                                 # la puerta 5 (fila 50): a la Cueva
MERYL_WAIT = (13, 34)                                                           # donde espera Meryl tras cruzar, ya en la carretera (y donde cae)
# las 4 Claymore del original (VGCartography) -> Voltorb enterrados que vigilan su cono, y el camino de Meryl (la captura del
# juego), que pasa por detras o por fuera de cada cono (plano aprobado)
MINES = {(7, 38): (0, 1), (10, 42): (-1, 0), (14, 42): (0, 1), (18, 44): (0, -1)}
PATH = ([(13, 49), (13, 48), (13, 47)] + [(x, 47) for x in range(12, 5, -1)] + [(6, 46), (6, 45)] + [(x, 45) for x in range(7, 12)] +
        [(11, y) for y in range(44, 40, -1)] +
        [(x, 41) for x in range(12, 17)] + [(16, y) for y in range(42, 46)] + [(x, 45) for x in range(17, 21)] +
        [(20, y) for y in range(44, 36, -1)] + [(x, 37) for x in range(19, 12, -1)] + [(13, 36), (13, 35), (13, 34)])
# sus conos se reparten el campo (y el borde de la izquierda): todo menos el camino de Meryl y el atajo de la derecha (MGS1: por la derecha
# no hay minas), asi solo se cruza siguiendo sus huellas o por alli; cada casilla, del Voltorb mas cercano que la tenga delante
RIGHT = {(21, y) for y in range(37, 49)} | {(x, 49) for x in range(14, 23)} | {(22, y) for y in range(37, 50)}
def owner(c):
    front = [m for m, (dx, dy) in MINES.items() if (c[0] - m[0]) * dx + (c[1] - m[1]) * dy > 0] or list(MINES)
    return min(front, key=lambda m: (c[0] - m[0]) ** 2 + (c[1] - m[1]) ** 2)
CONE = (FIELD | {(5, y) for y in range(38, 47)}) - set(PATH) - RIGHT - set(MINES)
CONES = {m: sorted(c for c in CONE if owner(c) == m) for m in MINES}
assert not CONE & set(PATH) and not set(MINES) & set(PATH) and set(PATH) <= ROOM | ROAD and PATH[-1] == MERYL_WAIT

TRENCH = PLAZA | ROAD | ROOM | set().union(*(cells(x0, y0, x1, y1) for x0, x1, y0, y1 in NICHES)) | {(x, 50) for x in EXIT}
F = Floor(W, H); R, d, C = F.R, F.d, F.C
AW, AH = F.AW, F.AH
def cmask(cs):
    m = np.zeros((AH, AW), bool)
    for x, y in cs: m[y * A:(y + 1) * A, x * A:(x + 1) * A] = True
    return m
def tiled(t, ox=0): return F.tiled(np.roll(t, ox, 1))                         # (desplazada: sin costura, se repite igual)

# =============================== SUELO ===============================
# los muros de contencion (wall_band): su tapa, de hormigon del Helipuerto (mira hacia arriba: mas claro) y, donde miran hacia abajo,
# su cara de hormigon en paneles con sus agujeros de encofrado, mas oscura abajo (se repite cada 48 px); fuera, negro
G = np.zeros((AH, AW, 3), np.uint8)
FACE = np.zeros((45, 48, 3))
for y in range(45): FACE[y] = lerp("#5d6676", "#373d49", y / 44)
fn = periodic(48, 212, ((2, 1.0),))[:45] * 10 - 5
FACE += fn[..., None]
for x in (0, 24): FACE[:, x] = hexc("#2f353f"); FACE[:, x + 1] = hexc("#6c7585")       # juntas de los paneles
for y in (15, 30): FACE[y] = FACE[y] * 0.78; FACE[y + 1] = FACE[y + 1] * 1.08          # juntas de hormigonado
for tx in (7, 17, 31, 41):
    for ty in (7, 22, 37): FACE[ty:ty + 2, tx:tx + 2] = hexc("#2a2f38")               # agujeros de los latiguillos
FACE = FACE.clip(0, 255)
valley = cmask(TRENCH)
walls_v = valley | cmask(cells(0, 3, W - 1, 8))                               # (arriba, la torre: sin muros)
road_c = tiled(CONC, ox=32)                                                     # (juntas de las losas en los bordes de las rejillas)
G[valley] = road_c[valley]
fm = cmask(FIELD)                                                               # el campo: el mismo hormigon, helado (MGS1: escarcha clara a manchas
fx0, fy0 = min(x for x, _ in FIELD) * A, min(y for _, y in FIELD) * A          #   grandes y suaves, sin repetirse, que se desvanece en el borde);
fw, fh = (max(x for x, _ in FIELD) + 1) * A - fx0, (max(y for _, y in FIELD) + 1) * A - fy0   #   no resbala y deja huellas (huellas.rb:
fr = ndimage.gaussian_filter(rng(214).random((fh, fw)), 10); fr = (fr - fr.min()) / (fr.max() - fr.min())   #   etiqueta :Prints)
edge = np.minimum.outer(np.minimum(np.arange(fh), np.arange(fh)[::-1]), np.minimum(np.arange(fw), np.arange(fw)[::-1]))
fv = np.clip((fr - 0.3) / 0.55, 0, 1) * np.clip(edge / 6, 0, 1)               # (en 4 tonos con tramado: pixel art, nada borroso)
fa = np.array([0.0, 0.3, 0.45, 0.6])[dither_levels(0.25 + fv * 0.75, 4, 0.8) * (edge > 0)][..., None]
blk = G[fy0:fy0 + fh, fx0:fx0 + fw].astype(float)
G[fy0:fy0 + fh, fx0:fx0 + fw] = (blk * (1 - fa) + np.array(hexc("#a9b7c9")) * fa).astype(np.uint8)
F.prints |= FIELD
def grate(X0, Y0, X1, Y1, ends=False):                                          # rejilla de desague (px): marco con luz, hueco oscuro y barrotes de
    vertical = Y1 - Y0 > X1 - X0                                                #   acero (ends: tambien con marco arriba y abajo, una tapa suelta)
    G[Y0:Y1, X0:X1] = hexc("#6f7889"); G[Y0 + ends:Y1 - ends, X0 + 1:X1 - 1] = hexc("#161b22")
    for k in range((Y0 if vertical else X0) + 2, (Y1 if vertical else X1) - 1, 3):
        if vertical: G[k, X0 + 1:X1 - 1] = hexc("#4f5868")
        else: G[Y0 + ends:Y1 - ends, k] = hexc("#4f5868")
    if vertical: G[Y0:Y1, X0] = hexc("#8a94a4")
    else: G[Y0, X0:X1] = hexc("#8a94a4")
for x0, x1, y0, y1 in ((9, 9, 14, 35), (18, 18, 14, 35), (9, 18, 36, 36), (27, 27, BUILDING[3] + 1, 13)):   # las de la carretera y la explanada
    grate(x0 * A + 2, y0 * A, (x1 + 1) * A - 2, (y1 + 1) * A)
for x0, x1, y0, y1 in COVERS: grate(x0 * A + 3, y0 * A + 3, (x1 + 1) * A - 3, (y1 + 1) * A - 3, True)   # las de alrededor del campo
wall_band(G, walls_v, FACE, (tiled(CONC, ox=32).astype(int) * 1.55).clip(0, 255).astype(np.uint8))
G[:BUILDING[1] * A, BUILDING[0] * A:] = hexc("#07090d")                         # (encima del edificio, el vacio)
F.G[:] = G

# =============================== OBJETOS ===============================
# base de la Torre de comunicaciones A (MGS1): paneles de acero como la fachada del Helipuerto, dos patas de celosia y las
# grandes cruces entre ellas
TW = BUILDING[0] * A                                                            # (hasta el edificio de la puerta 6)
panel_wall(R, 0, 0, TW, 6 * A, "#4b5361", "#5a6372", "#323844", 48)
R(0, 6 * A - 4, TW, 6 * A, "#262b34")
def beam(x0, y0, x1, y1, w=7):                                                  # viga de acero en diagonal: canto de arriba con luz
    d.line((x0, y0, x1, y1), fill=C("#3a4250"), width=w); d.line((x0, y0 - w // 2, x1, y1 - w // 2), fill=C("#7d8796"), width=1)
L0, L1 = (LEGS[0][1] + 1) * A, LEGS[1][0] * A
for x0, y0, x1, y1 in ((L0, 2, L1, 4 * A - 6), (L0, 4 * A - 6, L1, 2)): beam(x0, y0, x1, y1)
for lx0, lx1 in LEGS:                                                           # patas de celosia (las del montacargas del Helipuerto)
    X0, X1, Y1 = lx0 * A, (lx1 + 1) * A, 6 * A if lx0 == 0 else 4 * A
    R(X0, 0, X1, Y1, "#20262f")
    for bx in (X0, X1 - 6): R(bx, 0, bx + 6, Y1, "#3a4756"); R(bx + 1, 0, bx + 2, Y1, "#6f8396")
    for yy in range(0, Y1, A):
        d.line((X0 + 6, yy, X1 - 6, yy + A), fill=C("#6c8092"), width=2); d.line((X1 - 6, yy, X0 + 6, yy + A), fill=C("#526577"), width=2)
        R(X0 + 6, yy, X1 - 6, yy + 2, "#879cae")
F.blocked |= cells(0, 0, W - 1, 5)
# bidones quimicos grandes (los del Muelle)
sh = Image.new("RGBA", (AW, AH), (0, 0, 0, 0))
for x, y, _ in DRUMS: ImageDraw.Draw(sh).ellipse((x * A + 3, (y + 3) * A - 7, (x + 2) * A + 1, (y + 3) * A + 2), fill=(8, 12, 22, 100))   # su sombra
F.obj.alpha_composite(sh)
for x, y, whole in DRUMS:
    drum(d, C, x * A + 2, (x + 2) * A - 3, y * A + 4, (y + 3) * A - 2)
    F.blocked |= cells(x, y + (0 if whole else 1), x + 1, y + 2); F.high |= set() if whole else cells(x, y, x + 1, y)
# edificio de la torre (MGS1), como los bloques de hormigon del Helipuerto: su techo (losas con nieve; mira hacia arriba: claro),
# su canto con luz y su pared, en sombra y mas oscura abajo, con la puerta 6 (tarjeta de nivel 6: la hoja es un evento), su placa,
# su lector y un foco; encima, el vacio
bx0, by0, bx1, by1 = BUILDING
X0, X1, YW, Y1 = bx0 * A, (bx1 + 1) * A, (by1 - 3) * A, (by1 + 1) * A           # (el techo, filas 0-3; la pared, 4-7)
def L(x0, y0, x1, y1, c): d.line((x0, y0, x1, y1), fill=C(c))
concrete_slab(R, L, X0, by0 * A, X1, YW)
R(X0, YW, X1, YW + 3, "#a3aebd")                                                # canto iluminado del techo
for k, yy in enumerate(range(YW + 3, Y1)): R(X0, yy, X1, yy + 1, lerp("#545d6b", "#363c47", k / (Y1 - YW - 4)))
for xx in range(X0 + 24, X1, 24): R(xx, YW + 3, xx + 1, Y1 - 3, "#3a414d")       # juntas de la pared
R(X0, Y1 - 3, X1, Y1, "#272c35"); R(X0, by0 * A, X0 + 1, Y1, "#20252d")          # su pie y la arista de la izquierda
for x in range(bx0, bx1 + 1): F.shadow(x * A, (by1 + 1) * A, (x + 1) * A)
F.blocked |= cells(bx0, by0, bx1, by1)
DOOR6_GAP = F.door_gaps([(DOOR6, by1)])                                        # (el hueco se cruza: la Torre A, tras la puerta)
R(DOOR6 * A, (by1 - 1) * A + 2, (DOOR6 + 1) * A, (by1 + 1) * A, (14, 17, 20, 255))   # (su hueco, oscuro: lo tapa la hoja)
Room.plaque(F, DOOR6 * A + 4, (by1 - 2) * A + 3, 6); F.reader((DOOR6 + 1) * A + 2, (by1 + 1) * A - 34)
lx, ly = 26 * A, (by1 - 2) * A                                                       # foco (el de la fachada del Helipuerto)
R(lx + 3, ly + 2, lx + 13, ly + 9, "#22272f"); R(lx + 4, ly + 3, lx + 12, ly + 8, "#ece6b8"); R(lx + 7, ly + 9, lx + 9, ly + 15, "#3a404b")

# la pasarela de Wolf (pasarela.py, como la del almacen): su cara de acero (3 de alto), con los pilares a ras y, entre ellos,
# los recovecos bajo su borde (la pared del fondo, en sombra, con dos persianas cerradas; su fila de suelo se pisa)
fx0, fx1 = DECK[0] * A, (DECK[1] + 1) * A
deck_face(R, fx0, 6 * A, fx1, 9 * A); F.blocked |= cells(DECK[0], 6, DECK[1], 8)
for x in range(DECK[0], DECK[1] + 1): F.shadow(x * A, 9 * A, (x + 1) * A)
o = np.asarray(F.obj).copy()
for bx0_, bx1_ in BAYS:
    X0, X1 = bx0_ * A, (bx1_ + 1) * A
    o[6 * A + 10:9 * A + 6, X0:X1] = 0                                          # (fuera la cara y su sombra: aqui va el recoveco)
    for k, yy in enumerate(range(8 * A, 9 * A)): G[yy, X0:X1] = (road_c[yy, X0:X1] * (0.34 + 0.28 * k / (A - 1))).astype(np.uint8)
F.obj = Image.fromarray(o); F.d = d = ImageDraw.Draw(F.obj); F.G[:] = G
for bx0_, bx1_ in BAYS:
    X0, X1, Y0, YF = bx0_ * A, (bx1_ + 1) * A, 6 * A, 8 * A
    R(X0, Y0 + 10, X1, Y0 + 12, "#1b2125")                                      # el canto de abajo del borde de la pasarela
    for k, yy in enumerate(range(Y0 + 12, YF)): R(X0, yy, X1, yy + 1, lerp("#2b3338", "#1a2024", k / (YF - Y0 - 13)))
    for xx in range(X0 + 16, X1 - 8, 32): R(xx, Y0 + 12, xx + 1, YF - 2, "#232a2f"); R(xx + 1, Y0 + 12, xx + 2, YF - 2, "#36404a")
    R(X0, YF - 3, X1, YF, "#14191c")                                             # su pie
    F.blocked -= cells(bx0_, 8, bx1_, 8)
for sx0, sx1 in SHUTTERS:                                                       # persianas cerradas (MGS1): lamas de acero en su marco
    X0, X1, Y0, Y1 = sx0 * A + 2, (sx1 + 1) * A - 2, 6 * A + 14, 8 * A - 3
    R(X0 - 2, Y0 - 2, X1 + 2, Y1, "#161b1f")
    for k, yy in enumerate(range(Y0, Y1)): R(X0, yy, X1, yy + 1, lerp("#3e4851", "#2c343b", k / (Y1 - Y0)))
    for yy in range(Y0 + 2, Y1 - 1, 3): R(X0, yy, X1, yy + 1, "#262d33")
for px in PILLARS:                                                              # pilares: cantos con luz a la izquierda y en sombra a la
    X0, X1, Y0, YF = px * A + 2, (px + 1) * A - 2, 6 * A, 9 * A                 #   derecha, y su basa
    R(X0, Y0, X1, YF, "#47525a"); R(X0, Y0, X0 + 2, YF - 3, "#76838c"); R(X1 - 2, Y0, X1, YF - 3, "#1f262b")
    R(X0 - 1, YF - 7, X1 + 1, YF - 3, "#323b41"); R(X0 - 1, YF - 7, X1 + 1, YF - 6, "#5f6b74"); R(X0, YF - 3, X1, YF, "#262d33")
# su escalera, a la derecha, que sube hacia arriba hasta la pasarela
sx0, sx1, sy0, sy1 = STAIRS
flight_up(R, sx0 * A, (sx1 + 1) * A, sy0 * A, (sy1 + 1) * A)
stair_cells = cells(sx0, sy0, sx1, sy1); F.stairs |= stair_cells
# 2F: la rejilla (maciza: debajo hay muro), sus bordes y las barandillas (la de delante tapa a quien va por la pasarela)
def U(x0, y0, x1, y1, c, img=None):
    img = img or F.up; c = C(c)
    if c[3] == 255: ImageDraw.Draw(img).rectangle((x0, y0, x1 - 1, y1 - 1), fill=c)
    else: img.alpha_composite(Image.new("RGBA", (x1 - x0, y1 - y0), c), (x0, y0))
def UF(x0, y0, x1, y1, c): U(x0, y0, x1, y1, c, F.front)
grating(U, None, UP, UP)
tops = {(x, sy0) for x in range(sx0, sx1 + 1)}
for (x, y) in UP:
    F.up_bits[(x, y)] = sum(bit for (dx, dy), bit in (((0, 1), 1), ((-1, 0), 2), ((1, 0), 4), ((0, -1), 8))
                            if (x + dx, y + dy) not in UP and (x + dx, y + dy) not in tops)
for y in (4, 5): F.up_bits[(PILLARS[0], y)] = 15                                # (la columna del pilar de la esquina, con la barandilla del extremo;
                                                                                #   por detras de los demas se pasa, pegado a la barandilla, tapado)
F.upper |= UP
XL = DECK[0] * A + 1                                                            # lateral izquierdo (el extremo de la pasarela)
barandilla.rail_h_px(UF, XL + 1, sx0 * A, 6 * A, False, True)                   # de frente, del lateral a la escalera
barandilla.rail_v_px(UF, XL, 6 * A - 13, 6 * A, 6 * A, False, False); barandilla.corner_fix(UF, XL, 6 * A, "top", "r")
barandilla.rail_v_px(U, XL, 4 * A, 6 * A - 13, 6 * A - 13, False, False)
up_mask = np.zeros((AH, AW), bool)
for x, y in UP: up_mask[y * A:(y + 1) * A, x * A:(x + 1) * A] = True
barandilla.cast(lambda: F.up, up_mask, blend=True)
# arriba (MGS1): los pilares siguen por encima de la pasarela hasta dos vigas horizontales como ellos, de lado a lado: la de delante,
# donde acaban, y la de detras, sobre los pilares del fondo (dos filas mas arriba: el fondo de la pasarela). Lo de delante va en el
# aire (prioridad: tapa a quien va por la pasarela detras de un pilar, como Wolf al esconderse) y su tramo de la fila de la
# barandilla, con ella; lo de detras, detras de la pasarela. La pasarela queda en penumbra
BX0, BX1 = PILLARS[0] * A + 2, (PILLARS[-1] + 1) * A - 2
FB0 = 3 * A - 5; BB0 = FB0 - 2 * A                                               # (lo alto de la viga de delante y de la de detras: 12 px)
def AIR(x0, y0, x1, y1, c): U(x0, y0, x1, y1, c, F.air)
U(DECK[0] * A, 4 * A, (DECK[1] + 1) * A, 6 * A, (8, 12, 22, 80))                 # la pasarela, a la sombra de las vigas (MGS1)
def beam_h(P, y0):                                                    # viga: canto de arriba con luz, de abajo en sombra
    P(BX0, y0, BX1, y0 + 12, "#47525a"); P(BX0, y0, BX1, y0 + 2, "#76838c"); P(BX0, y0 + 10, BX1, y0 + 12, "#1f262b")
def pillar(P, X0, X1, y0, y1):
    P(X0, y0, X1, y1, "#47525a"); P(X0, y0, X0 + 2, y1, "#76838c"); P(X1 - 2, y0, X1, y1, "#1f262b")
for px in PILLARS:                                                              # los del fondo (detras de la pasarela) y su viga
    pillar(R, px * A + 2, (px + 1) * A - 2, max(0, BB0 + 12), 4 * A)
beam_h(R, BB0)
for px in PILLARS:                                                              # los de delante, de la viga a la pasarela
    pillar(AIR, px * A + 2, (px + 1) * A - 2, FB0 + 12, 5 * A); pillar(UF, px * A + 2, (px + 1) * A - 2, 5 * A, 6 * A)
beam_h(AIR, FB0)
barandilla.rail_v_px(R, sx0 * A - 5, sy0 * A, (sy1 + 1) * A, (sy1 + 1) * A, False, True)   # la de la escalera, hasta el suelo
barandilla.cast(lambda: F.obj, None)

# la explanada: tubos tendidos sobre el borde de los muros de contencion (MGS1)
def hpipe(x0, x1, y):
    R(x0, y, x1, y + 4, "#8a96a6"); R(x0, y, x1, y + 1, "#c4ccd6"); R(x0, y + 3, x1, y + 4, "#5b6573")
    R(x0, y + 4, x1, y + 6, (8, 12, 22, 70))
for x0, x1 in ((0, 9 * A - 26), (19 * A + 26, AW)):
    for py in (14 * A + 5, 14 * A + 11): hpipe(x0, x1, py)
# focos de la sala de las minas: tubos de luz en las paredes de los lados, con su luz en el suelo
glow = Image.new("RGBA", (AW, AH), (0, 0, 0, 0)); gd = ImageDraw.Draw(glow)
for lx_, ly_ in LAMPS:
    X = (lx_ + 1) * A - 7 if lx_ < W // 2 else lx_ * A + 2
    R(X - 1, ly_ * A - 9, X + 6, ly_ * A + 13, "#262d33"); R(X, ly_ * A - 8, X + 5, ly_ * A + 12, "#eef0d8"); R(X, ly_ * A - 8, X + 5, ly_ * A - 7, "#ffffff")
    cx = X + 3 + (40 if lx_ < W // 2 else -40)
    gd.ellipse((cx - 60, ly_ * A - 34, cx + 60, ly_ * A + 40), fill=(236, 232, 200, 26))
glow = glow.filter(ImageFilter.GaussianBlur(14))
gm = np.asarray(glow).astype(float); al = gm[..., 3:4] / 255
G2 = F.G.astype(float); G2 = G2 * (1 - al) + gm[..., :3] * al; F.G[:] = G2.clip(0, 255).astype(np.uint8)
# la puerta 5: la compuerta abierta, como la salida de un interior de Pokemon (se sale pulsando abajo)
exit_gap(R, d, C, EXIT[0] * A, (EXIT[1] + 1) * A, 50 * A)

walk = (TRENCH - F.blocked) | stair_cells | {(x, 8) for a, b in BAYS for x in range(a, b + 1)} | DOOR6_GAP
F.blocked -= F.upper
# la sangre de Meryl, herida por Wolf (MGS1): un charco bajo ella y otro junto a su brazo; el mapa se guarda limpio y salen con los
# disparos (MGTiles: interruptor de Meryl herida, tools/pasillo.rb)
G0 = F.G.copy(); mx, my = MERYL_WAIT
F.blood_pool(mx * A + 4, my * A + 13, 14, 5, 215); F.blood_pool(mx * A + 21, my * A + 7, 4, 3, 216)
BLOOD = sorted((int(x), int(y)) for y, x in zip(*np.where((G0 != F.G).any(-1).reshape(H, A, W, A).any((1, 3)))))
gsw = {f"sangre_{x}_{y}": (x, y, F.G[y * A:(y + 1) * A, x * A:(x + 1) * A].copy()) for x, y in BLOOD}
F.G[:] = G0
# la sangre de Wolf tras el duelo (MGS1: "desde donde disparaba Wolf, puede ver manchas de sangre en el suelo"): en la rejilla de la
# pasarela, junto a la columna del centro, y unas gotas hacia las escaleras por donde huye (MGTiles: duelo ganado, tools/pasillo.rb)
UPA = np.array(F.up); U0 = UPA.copy()
for p in ((14 * A + 6, 4 * A + 9, 7, 3, 301), (15 * A + 10, 4 * A + 11, 2, 1, 302), (17 * A + 2, 4 * A + 8, 2, 1, 303)): F.blood_pool(*p, G=UPA)
WBLOOD = sorted((int(x), int(y)) for y, x in zip(*np.where((U0 != UPA).any(-1).reshape(H, A, W, A).any((1, 3)))))
usw = {f"sangre_wolf_{x}_{y}": (x, y, UPA[y * A:(y + 1) * A, x * A:(x + 1) * A].copy()) for x, y in WBLOOD}
n = F.save("pasillo", "Shadow Moses Underground Passage", walk, gswaps=gsw, swaps=usw)
ex = json.load(open(OUT + "pasillo_blocks.json"))["extra"]
json.dump({"upper": sorted(UP), "stairs_top": sorted(tops), "stairs_bottom": [(x, sy1) for x in range(sx0, sx1 + 1)],
           "exit": [[x, 50] for x in EXIT], "arrive": [[x, 49] for x in EXIT], "door6": [DOOR6, BUILDING[3]], "building": [BUILDING[0], BUILDING[2]],
           "field": sorted(FIELD), "mines": [[x, y, CONES[(x, y)]] for x, y in MINES], "cone": sorted(CONE), "path": PATH,
           "meryl_wait": list(MERYL_WAIT), "blood": [[x, y, ex[f"sangre_{x}_{y}"], None, None] for x, y in BLOOD],
           "wolf_blood": [[x, y, None, None, ex[f"sangre_wolf_{x}_{y}"]] for x, y in WBLOOD], "snake_cover": [21, 37], "wolf": [7, 5], "lamps": LAMPS, "niches": NICHES},
          open(OUT + "pasillo_points.json", "w"))
print(f"pasillo: {n} tiles")
