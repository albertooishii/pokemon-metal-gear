#!/usr/bin/env python3
"""Sotano B1 (MGS1) con BLOQUES, plano work/capturas/b1_plano.png: un unico mapa con el pasillo (en L, desde el
ascensor) y el bloque de celdas (dos celdas, zona abierta con la mesa del vigilante y el lavabo).
Todos los muros miden 3 casillas: la cara (mira hacia abajo, mas oscura abajo) tapa las 3 filas de encima de su pie;
los muros interiores llevan arriba su tapa (el grosor) y los verticales se ven por arriba (tapa en sombra con canto).
Las puertas del mismo mapa son un hueco del alto de Snake con el dintel encima (con prioridad: se pasa por debajo):
cerradas, la hoja corredera (evento) hace de muro; abiertas, se cruza el muro por el hueco. Sombras siempre hacia abajo.   capa 1: suelos     capa 3: muros y objetos
Salida en work/blocks/: tileset, b1_blocks.json, b1_points.json y vista previa. Uso: python3 tools/blocks/b1_blocks.py"""
import sys, json, os
sys.path.insert(0, "tools")
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage
from paintlib import dither_levels, rng

OUT = "work/blocks/"; os.makedirs(OUT, exist_ok=True)
A = 16; W, H = 28, 24; AW, AH = W * A, H * A
def hexc(h): h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
def lerp(c0, c1, f): return tuple(int(a * (1 - f) + b * f) for a, b in zip(hexc(c0), hexc(c1)))
def ramp(*hs): return np.array([hexc(h) for h in hs], dtype=np.uint8)
def periodic(n, seed, sig):
    r = rng(seed); v = sum(ndimage.gaussian_filter(r.random((n, n)), s, mode="wrap") * w for s, w in sig)
    return (v - v.min()) / (v.max() - v.min() + 1e-9)
def cells(x0, y0, x1, y1): return {(x, y) for x in range(x0, x1 + 1) for y in range(y0, y1 + 1)}

# =============================== PLANO ===============================
CORR = cells(5, 4, 10, 22) | cells(11, 19, 26, 22)                              # pasillo en L
CELL_A, CELL_M = cells(12, 4, 17, 6), cells(19, 4, 24, 6)                        # celdas: Jefe DARPA (izq.) y la mujer (der.)
OPEN = cells(12, 10, 24, 15) - cells(22, 12, 24, 12)                            # zona abierta del bloque (con el lavabo, abajo a la dcha.)
# detras de las paredes de abajo de cada habitacion (las 2 filas que tapa su cara): se pasa pegado a ellas y el muro tapa a
# Snake; solo bloquea su pie. Frente de las celdas (sin abrir el muro que las separa), muro sur del bloque y el del lavabo
BEHIND = (cells(12, 7, 24, 8) - cells(18, 7, 18, 8)) | cells(12, 16, 24, 17) | cells(22, 10, 24, 11)
WC_ROOM = cells(22, 13, 24, 15)
FACES = [  # x0, x1, fila del pie (la cara ocupa las 3 filas hasta el), tipo
    (5, 10, 3, "steel"), (12, 17, 3, "stone"), (19, 24, 3, "stone"),           # muro del fondo
    (12, 24, 9, "steel"),                                                       # frente de las celdas
    (22, 24, 12, "tile"),                                                       # muro del lavabo
    (11, 26, 18, "steel")]                                                      # muro sur del bloque (al pasillo)
CAPS = [(4, 4, 0, 22), (11, 11, 0, 15), (18, 18, 0, 6), (25, 27, 0, 15), (27, 27, 16, 22)]   # muros verticales por arriba: x0, x1, y0, y1
LIFT = (7, 8)                                                                   # ascensor (hojas: evento door_lift)
DOOR6 = (5, 3)                                                                  # puerta con tarjeta a otra zona (nivel 6): hueco con marco
DOOR1 = (13, 18)                                                                # puertas del mismo mapa (x, fila del pie): hueco de toda la
CELL_DOORS = [(16, 9), (23, 9)]                                                 # altura; cerradas, la hoja (evento) hace de muro
GAPS = {(x, yb - k): fl for (x, yb), fl in [(DOOR1, "slab"), (CELL_DOORS[0], "cell"), (CELL_DOORS[1], "cell")] for k in range(3)}
LADDER = (26, 18)                                                               # escalerilla al conducto: al fondo del pasillo, pegada al muro este
BEDS = [(12, 4), (19, 4)]                                                       # literas (1x2) contra el muro izquierdo de cada celda
WCS = [(17, 4), (24, 4), (24, 13)]                                              # vateres
DESK = (12, 12, 4)                                                              # mesa del vigilante: x, y, ancho (2 filas)
CHAIR = (14, 14)                                                                # silla del vigilante, delante del monitor
BINS = [(16, 4)]                                                                # papeleras (la del Jefe DARPA guarda una Racion)
FLOOR = CORR | CELL_A | CELL_M | OPEN | set(GAPS) | BEHIND

# =============================== SUELOS ===============================
P = 128
def tiled(t): return np.tile(t, (AH // t.shape[0] + 1, AW // t.shape[1] + 1, 1))[:AH, :AW]
SLAB = ramp("#3d474a", "#414b4e", "#454f52", "#495356")[dither_levels(0.3 + periodic(P, 61, ((12, 1.0), (3, 0.3))) * 0.45, 4, 0.25)].copy()
sp = rng(62).random((P, P)); SLAB[sp > 0.992] = hexc("#56626a"); SLAB[sp < 0.008] = hexc("#3a4447")
for g in (0, 32, 64, 96):                                                       # losas de 2x2 casillas (las del Hangar)
    SLAB[:, g] = hexc("#353f42"); SLAB[g, :] = hexc("#353f42"); SLAB[1:, g + 1] = hexc("#56616a"); SLAB[g + 1, 1:] = hexc("#56616a")
CELLF = ramp("#43463a", "#474a3d", "#4b4e40", "#4f5243")[dither_levels(0.3 + periodic(64, 71, ((6, 1.0), (2, 0.4))) * 0.45, 4, 0.3)].copy()
for g in range(0, 64, 16):                                                      # baldosas de celda: olivas, gastadas
    CELLF[:, g] = hexc("#393c31"); CELLF[g, :] = hexc("#393c31"); CELLF[1:, g + 1] = hexc("#55584a"); CELLF[g + 1, 1:] = hexc("#55584a")
WCF = ramp("#4a5559", "#4e595d", "#525d61")[dither_levels(0.3 + periodic(32, 81, ((4, 1.0),)) * 0.4, 3, 0.3)].copy()
for g in range(0, 32, 8):                                                       # azulejo pequeno del lavabo, mas oscuro que su pared
    WCF[:, g] = hexc("#3e484c"); WCF[g, :] = hexc("#3e484c"); WCF[1:, g + 1] = hexc("#5a656a"); WCF[g + 1, 1:] = hexc("#5a656a")

G = np.zeros((AH, AW, 3), np.uint8); G[:] = hexc("#0b0e12")
def paint(cs, tex):
    t = tiled(tex)
    for x, y in cs: G[y * A:(y + 1) * A, x * A:(x + 1) * A] = t[y * A:(y + 1) * A, x * A:(x + 1) * A]
paint((CORR | OPEN | cells(12, 16, 24, 17)) - WC_ROOM, SLAB); paint(CELL_A | CELL_M | cells(12, 7, 24, 8), CELLF); paint(WC_ROOM, WCF)
paint({c for c, f in GAPS.items() if f == "slab"}, SLAB); paint({c for c, f in GAPS.items() if f == "cell"}, CELLF)   # por el hueco se ve el suelo de detras

# =============================== MUROS Y OBJETOS ===============================
obj = Image.new("RGBA", (AW, AH), (0, 0, 0, 0)); d = ImageDraw.Draw(obj)
blocked, high = set(), set()
def C(c): return (hexc(c) + (255,)) if isinstance(c, str) else (c if len(c) == 4 else c + (255,))
def R(x0, y0, x1, y1, c):
    c = C(c)
    if x1 <= x0 or y1 <= y0: return
    if c[3] == 255: d.rectangle((x0, y0, x1 - 1, y1 - 1), fill=c)
    else: obj.alpha_composite(Image.new("RGBA", (x1 - x0, y1 - y0), c), (x0, y0))
def O(x0, y0, x1, y1, c): d.rectangle((x0, y0, x1 - 1, y1 - 1), outline=C(c))
def shadow(X0, Y, X1, h=6): R(X0, Y, X1, Y + h - 2, (8, 12, 22, 100)); R(X0, Y + h - 2, X1, Y + h, (8, 12, 22, 45))

W_BASE, W_LITE, W_DARK, W_COL = "#56636b", "#68757d", "#3c464d", "#47525a"
CAP, CAP_EDGE, CAP_LITE = "#262d33", "#3c464d", "#5a666e"
STONE = ramp("#5f665c", "#646b60", "#6a7165", "#70776a")[dither_levels(0.3 + periodic(96, 91, ((5, 1.0), (1.5, 0.5))) * 0.5, 4, 0.35)]
TILEW = ramp("#7c8781", "#818c86")[dither_levels(0.4 + periodic(32, 93, ((3, 1.0),)) * 0.3, 2, 0.3)].copy()
for g in range(0, 32, 8): TILEW[:, g] = hexc("#66716b"); TILEW[g, :] = hexc("#66716b")

def dark(rgb, f): return tuple(int(v * (1 - f)) for v in rgb)
def face(x0, x1, yb, kind):                                                     # cara de muro: filas yb-2..yb, de x0 a x1
    X0, X1, Y0, Y1 = x0 * A, (x1 + 1) * A, (yb - 2) * A, (yb + 1) * A
    for k, yy in enumerate(range(Y0, Y1)):
        f = k / (Y1 - Y0 - 1) * 0.42                                            # mas oscura hacia abajo
        if kind == "steel":
            R(X0, yy, X1, yy + 1, lerp(W_BASE, W_DARK, f / 0.42 * 0.45))
        else:
            tex = STONE if kind == "stone" else TILEW
            row = tex[yy % tex.shape[0]]
            for xx in range(X0, X1): d.point((xx, yy), fill=dark(row[xx % tex.shape[1]], f * 0.8) + (255,))
    if kind == "steel":                                                         # paneles con columnas, como el Hangar
        for xx in range(X0, X1, 48):
            xe = min(xx + 48, X1)
            R(xx, Y0, xx + 5, Y1, W_COL); R(xx, Y0, xx + 1, Y1, W_LITE); R(xx + 4, Y0, xx + 5, Y1, W_DARK)
            if xe - xx > 24: R(xx + 11, Y0 + 12, xe - 6, Y0 + 26, "#4e5a62"); R(xx + 11, Y0 + 12, xe - 6, Y0 + 13, W_LITE); R(xx + 11, Y0 + 25, xe - 6, Y0 + 26, W_DARK)
    elif kind == "stone":                                                       # piedra: alguna grieta
        r = rng(x0 * 7 + yb)
        for _ in range((x1 - x0 + 1) // 2):
            cx, cy = int(r.integers(X0 + 4, X1 - 8)), int(r.integers(Y0 + 8, Y1 - 10))
            for k in range(int(r.integers(4, 9))): d.point((cx + k, cy + (k * 3) // 5 + (k % 2)), fill=C("#4a5148"))
        R(X0, Y1 - 6, X1, Y1 - 4, "#55584c")                                    # zocalo
    if yb > 3:                                                                  # muro interior: tapa (grosor) en sombra
        R(X0, Y0, X1, Y0 + 5, CAP); R(X0, Y0, X1, Y0 + 1, CAP_EDGE); Y0 += 5
    R(X0, Y0, X1, Y0 + 3, "#87939b" if kind == "steel" else "#a3aca6" if kind == "tile" else "#8b9286")   # canto con luz
    R(X0, Y0 + 3, X1, Y0 + 4, "#4a555c")
    R(X0, Y1 - 3, X1, Y1, "#2a3137")                                            # pie
    shadow(X0, Y1, X1)
    blocked.update(cells(x0, yb - 2, x1, yb))
for f in FACES: face(*f)
blocked.difference_update(BEHIND)                                               # (del muro del lavabo solo bloquea su pie)
LINTELS = {(x, yb - 2) for x, yb in [DOOR1] + CELL_DOORS}
LINTEL_SIDES = {(x + s, yb - 2) for x, yb in [DOOR1] + CELL_DOORS for s in (-1, 1)}   # (Snake es mas ancho que el hueco: lo que asoma, tapado)
for (x, y) in GAPS:                                                             # huecos de las puertas: del alto de Snake (2 filas); encima
    blocked.discard((x, y))                                                     # queda el muro (dintel), con prioridad: se pasa por debajo
    if (x, y) in LINTELS: high.add((x, y))
for x, yb in [DOOR1] + CELL_DOORS:                                              # marco grueso de acero oscuro (el de la primera version),
    Y0, Y1 = (yb - 1) * A, (yb + 1) * A                                          # con bisagras; la hoja (evento) va dentro
    R(x * A - 3, Y0, (x + 1) * A + 3, Y1, "#2a3137")
    obj.paste((0, 0, 0, 0), (x * A, Y0 + 2, (x + 1) * A, Y1 - 2))                # el hueco: se ve el suelo
    for hy in (Y0 + 6, Y1 - 7): R(x * A - 3, hy, x * A - 1, hy + 3, "#3f494f")
    R(x * A, Y0 + 2, (x + 1) * A, Y0 + 5, (8, 12, 22, 110))                     # sombra del dintel en el hueco
R(22 * A, 10 * A + 5, 22 * A + 2, 13 * A, "#5d6863"); R(22 * A, 10 * A + 5, 22 * A + 1, 13 * A, "#8e9993")   # extremo del muro del lavabo

R(4 * A, 0, 28 * A, A, "#151a1f"); R(4 * A, A - 2, 28 * A, A, "#2a3137")        # techo sobre el muro del fondo
def caps():                                                                     # muros verticales: tapa en sombra, cantos a los lados
    for x0, x1, y0, y1 in CAPS:
        X0, X1, Y0, Y1 = x0 * A, (x1 + 1) * A, y0 * A, (y1 + 1) * A
        R(X0, Y0, X1, Y1, CAP); R(X0 + 3, Y0, X1 - 3, Y1, "#2c343a")
        R(X0, Y0, X0 + 2, Y1, CAP_EDGE); R(X1 - 2, Y0, X1, Y1, CAP_EDGE); R(X0 + 2, Y0, X0 + 3, Y1, CAP_LITE)
        blocked.update(cells(x0, y0, x1, y1))
R(4 * A, 23 * A, 28 * A, 23 * A + 7, "#3e4950"); R(4 * A, 23 * A, 28 * A, 23 * A + 2, "#5a6770"); R(4 * A, 23 * A + 6, 28 * A, 23 * A + 7, "#262d33")   # muro de abajo, fino
blocked.update(cells(4, 23, 27, 23))

# ascensor: marco empotrado, cabina oscura (las hojas son el evento door_lift), dos luces y el panel 1 / B1 / B2
ly1 = (3 + 1) * A; dx0, dx1 = LIFT[0] * A, (LIFT[1] + 1) * A; dy0 = ly1 - 28
R(dx0 - 6, dy0 - 12, dx1 + 6, ly1, "#3a454c"); R(dx0 - 6, dy0 - 12, dx1 + 6, dy0 - 11, "#76828a")
R(dx0 - 3, dy0 - 3, dx1 + 3, ly1, "#2a3137")
for lxx in (dx0 + 2, dx1 - 12): R(lxx, dy0 - 9, lxx + 10, dy0 - 5, "#bfe8e4"); R(lxx, dy0 - 5, lxx + 10, dy0 - 4, "#5e8f8c")
for k, yy in enumerate(range(dy0, ly1)): R(dx0, yy, dx1, yy + 1, lerp("#161b1f", "#2b3338", k / 27))
px_ = dx1 + 6
R(px_, dy0 - 2, px_ + 10, ly1 - 2, "#4b565d"); R(px_, dy0 - 2, px_ + 10, dy0 - 1, "#7d8990")
for k, c in enumerate(("#7aa0c8", "#d8f0ec", "#7aa0c8")):                       # en el B1 se ilumina B1
    R(px_ + 2, dy0 + 1 + k * 7, px_ + 8, dy0 + 6 + k * 7, c); R(px_ + 2, dy0 + 6 + k * 7, px_ + 8, dy0 + 7 + k * 7, "#2a3137")
R(dx0 - 6, ly1 - 3, dx1 + 6, ly1, "#22282d")
R(dx0, ly1, dx1, ly1 + 4, "#4e5a5f"); R(dx0, ly1, dx1, ly1 + 1, "#6b777c")       # umbral de acero

# puerta 6 (a otra zona): marco y hueco oscuro (la hoja es el evento door_slide) y lector; la 1 solo lleva el lector
def reader(X1, Y0): R(X1 + 4, Y0 + 8, X1 + 10, Y0 + 18, "#26323e"); R(X1 + 5, Y0 + 10, X1 + 9, Y0 + 12, "#e35548")
X0, X1, Y1 = DOOR6[0] * A, (DOOR6[0] + 1) * A, (DOOR6[1] + 1) * A; Y0 = Y1 - 27
R(X0 - 3, Y0 - 3, X1 + 3, Y1, "#2a3137"); R(X0 - 3, Y0 - 3, X1 + 3, Y0 - 2, "#7b8a98")
R(X0 + 1, Y0, X1 - 1, Y1, "#0d1116"); R(X0 + 1, Y0, X1 - 1, Y0 + 4, "#1b2228"); reader(X1, Y0)
reader((DOOR1[0] + 1) * A + 2, (DOOR1[1] + 1) * A - 27)
caps()                                                                          # (el marco de la 6 queda bajo la esquina del muro)

# escalerilla al conducto: sube por el muro sur del bloque y pasa por encima de su borde hasta la trampilla de la tapa
# (una casilla mas alta que el muro); de la trampilla sale el conducto, que sube por el muro este y gira por encima de
# las celdas (por dentro es el mapa del conducto)
lx0, lx1 = LADDER[0] * A - 1, (LADDER[0] + 1) * A + 1; lyb = (LADDER[1] + 1) * A
hy0, hy1 = (LADDER[1] - 3) * A + 1, (LADDER[1] - 3) * A + 13                    # trampilla (vista desde arriba, en la tapa)
cx0, cx1 = LADDER[0] * A - 3, (LADDER[0] + 1) * A + 3                           # conducto vertical
def duct_v(y0, y1):
    R(cx0 - 1, y0, cx1 + 1, y1, "#1b2126"); R(cx0, y0, cx1, y1, "#5c6870")
    R(cx0, y0, cx0 + 2, y1, "#7d8a92"); R(cx1 - 3, y0, cx1, y1, "#434e56")       # luz a la izquierda, sombra a la derecha
    for yy in range(y0 + 22, y1 - 8, 18):                                       # juntas con remaches
        R(cx0, yy, cx1, yy + 2, "#46525a"); R(cx0, yy + 2, cx1, yy + 3, "#74818a")
        for rx in (cx0 + 3, cx1 - 5): R(rx, yy + 6, rx + 2, yy + 8, "#4b565e")
HX0, HY0, HY1 = 12 * A, 1, 14                                                   # conducto horizontal, sobre el techo de las celdas
R(HX0, HY0 - 1, cx1 + 1, HY1 + 1, "#1b2126"); R(HX0, HY0, cx1, HY1, "#5c6870")
R(HX0, HY0, cx1, HY0 + 2, "#7d8a92"); R(HX0, HY1 - 3, cx1, HY1, "#434e56")       # luz arriba, sombra abajo
for xx in range(HX0 + 16, cx0 - 8, 24):
    R(xx, HY0, xx + 2, HY1, "#46525a"); R(xx + 2, HY0, xx + 3, HY1, "#74818a")
    R(xx + 6, HY0 + 3, xx + 8, HY0 + 5, "#4b565e"); R(xx + 6, HY1 - 6, xx + 8, HY1 - 4, "#4b565e")
R(HX0, HY0, HX0 + 3, HY1, "#3a444b"); R(HX0, HY0, HX0 + 1, HY1, "#8a979f")       # tapa del extremo (donde acaban las celdas)
duct_v(HY0, hy0 - 1)
DUCT_GRATES = {"jefe": 15, "meryl": 22}                                          # rejillas del conducto, encima de cada celda (fila 0)
def duct_grate(x):                                                              # rejilla en la cara de arriba del conducto (luz de la celda)
    X0, X1, Y0, Y1 = x * A + 2, x * A + 14, HY0 + 2, HY1 - 2
    R(X0, Y0, X1, Y1, "#1a2122"); O(X0, Y0, X1, Y1, "#566567")
    for i in range(3):
        for j in range(2): R(X0 + 2 + 3 * i, Y0 + 2 + 4 * j, X0 + 4 + 3 * i, Y0 + 4 + 4 * j, "#7fb0ae" if j == 0 else "#a9dcda")
for gx in DUCT_GRATES.values(): duct_grate(gx)
R(cx0, HY0, cx1, HY1, "#5c6870"); R(cx0, HY0, cx0 + 2, HY1, "#7d8a92"); R(cx0, HY0, cx1, HY0 + 2, "#7d8a92")   # codo
R(cx1 - 3, HY0, cx1, hy0 - 1, "#434e56")
R(lx0 - 3, hy0 - 2, lx1 + 3, hy1 + 2, "#2a3137"); R(lx0 - 3, hy0 - 2, lx1 + 3, hy0 - 1, "#7b8a98")   # trampilla: marco
R(lx0 - 1, hy0, lx1 + 1, hy1, "#0d1116"); R(lx0 - 1, hy0, lx1 + 1, hy0 + 3, "#1b2228")
R(lx0 + 3, hy1 + 6, lx1 - 3, lyb, (20, 26, 30, 70))                             # sombra de la escalerilla en el muro
for xx in (lx0, lx1 - 3): R(xx, hy0 + 4, xx + 3, lyb, "#7c8892"); R(xx, hy0 + 4, xx + 1, lyb, "#a3afb8"); R(xx + 2, hy0 + 4, xx + 3, lyb, "#3a444a")
for yy in range(hy0 + 8, lyb - 2, 7): R(lx0 + 3, yy, lx1 - 3, yy + 2, "#9aa6b0"); R(lx0 + 3, yy + 1, lx1 - 3, yy + 2, "#56626a")

# literas (catre de acero en 3/4: colchon con almohada y manta, larguero de frente y patas con el hueco en sombra)
for x, y in BEDS:
    X0, X1, Y0, Y1 = x * A + 1, (x + 1) * A - 1, y * A - 3, (y + 2) * A - 2
    R(X0 + 1, Y1 - 1, X1 + 1, Y1 + 3, (8, 12, 22, 95))                          # sombra en el suelo
    R(X0, Y0, X1, Y1 - 8, "#5d666c"); R(X0, Y0, X1, Y0 + 1, "#86909a")          # marco (canto con luz)
    R(X0 + 1, Y0 + 2, X1 - 1, Y1 - 9, "#b9b7a8"); R(X0 + 1, Y0 + 2, X1 - 1, Y0 + 3, "#d3d1c2")   # colchon
    R(X0 + 3, Y0 + 3, X1 - 3, Y0 + 9, "#e2e0d4"); R(X0 + 3, Y0 + 9, X1 - 3, Y0 + 10, "#a6a497")   # almohada
    for px, py in ((X0 + 3, Y0 + 3), (X1 - 4, Y0 + 3), (X0 + 3, Y0 + 8), (X1 - 4, Y0 + 8)): R(px, py, px + 1, py + 1, "#c8c6b8")   # (redondeada)
    R(X0 + 1, Y0 + 12, X1 - 1, Y1 - 9, "#5f6648"); R(X0 + 1, Y0 + 12, X1 - 1, Y0 + 14, "#858c69")   # manta oliva: doblez con luz,
    R(X0 + 1, Y0 + 14, X1 - 1, Y0 + 15, "#4a503a"); R(X0 + 1, Y0 + 20, X1 - 1, Y0 + 21, "#545a41")   # su sombra y una arruga
    R(X0 + 1, Y1 - 11, X1 - 1, Y1 - 9, "#4f553c")
    R(X0, Y1 - 8, X1, Y1 - 4, "#4f585f"); R(X0, Y1 - 8, X1, Y1 - 7, "#727c84")  # larguero de frente
    R(X0 + 2, Y1 - 4, X1 - 2, Y1, "#1d2226")                                    # hueco en sombra
    for lx in (X0, X1 - 2): R(lx, Y1 - 4, lx + 2, Y1, "#3f474d")               # patas
    blocked.update(cells(x, y, x, y + 1))

# vateres (porcelana mate en 3/4: cisterna contra la pared, taza ovalada y pie con su sombra)
for x, y in WCS:
    cx = x * A + 8; Y0 = y * A - 7
    R(cx - 5, Y0, cx + 5, Y0 + 7, "#b9bdb4"); R(cx - 5, Y0, cx + 5, Y0 + 2, "#d9dcd3"); R(cx - 1, Y0 + 3, cx + 2, Y0 + 4, "#8d9289")   # cisterna
    for px in (cx - 5, cx + 4): R(px, Y0, px + 1, Y0 + 1, "#7d8279")                               # (cantos redondeados)
    R(cx - 5, Y0 + 7, cx + 5, Y0 + 8, "#80857c")
    d.ellipse((cx - 6, Y0 + 7, cx + 5, Y0 + 17), fill=C("#d4d7ce"), outline=C("#9ca197"))      # taza ovalada
    d.ellipse((cx - 4, Y0 + 9, cx + 3, Y0 + 15), fill=C("#8f958c")); d.ellipse((cx - 3, Y0 + 11, cx + 2, Y0 + 15), fill=C("#6f766e"))   # dentro, en sombra
    R(cx - 4, Y0 + 8, cx + 3, Y0 + 9, "#eef0e8")                                                   # brillo del aro
    R(cx - 4, Y0 + 17, cx + 4, Y0 + 20, "#a7aba1"); R(cx - 3, Y0 + 20, cx + 3, Y0 + 22, "#8d9188")   # frente y pie
    R(cx - 4, Y0 + 22, cx + 5, Y0 + 24, (8, 12, 22, 90))
    blocked.add((x, y))

# mesa del vigilante (MGS1: portatil, papeles y un monitor), con cajonera y el hueco en sombra; delante, su silla
x, y, w = DESK
X0, X1, Y1 = x * A + 1, (x + w) * A - 1, (y + 2) * A - 2; TOPY = y * A + 4
R(X0, TOPY, X1, TOPY + 12, "#8a8f86"); R(X0, TOPY, X1, TOPY + 1, "#a9aea4"); R(X0, TOPY + 12, X1, TOPY + 14, "#b5b9b0")
R(X0 + 2, TOPY + 14, X1 - 2, Y1 - 4, "#1f2428")
R(X0, TOPY + 14, X0 + 3, Y1, "#5e635b"); R(X1 - 3, TOPY + 14, X1, Y1, "#4a4f48")
R(X1 - 17, TOPY + 14, X1 - 3, Y1 - 2, "#6a6f66"); R(X1 - 17, TOPY + 14, X1 - 3, TOPY + 15, "#848980")   # cajonera (a la dcha.)
for yy in range(TOPY + 18, Y1 - 4, 6): R(X1 - 15, yy, X1 - 5, yy + 1, "#4a4f48")
shadow(X0, Y1, X1, 5)
lx = X0 + 6; R(lx, TOPY + 1, lx + 14, TOPY + 3, "#3a3f3c"); R(lx + 1, TOPY - 7, lx + 13, TOPY + 1, "#2e3533"); R(lx + 2, TOPY - 6, lx + 12, TOPY, "#5fa8a0")   # portatil
R(X0 + 24, TOPY + 2, X0 + 33, TOPY + 9, "#c9c6b8"); R(X0 + 26, TOPY + 3, X0 + 35, TOPY + 10, "#e6e4da")                 # papeles (un monton)
R(X0 + 28, TOPY + 5, X0 + 34, TOPY + 6, "#a9a79e"); R(X0 + 28, TOPY + 7, X0 + 33, TOPY + 8, "#a9a79e")
R(X0 + 37, TOPY + 3, X0 + 43, TOPY + 11, "#7c6a4a"); R(X0 + 38, TOPY + 4, X0 + 42, TOPY + 10, "#ece9de")                 # carpeta con pinza
R(X0 + 39, TOPY + 2, X0 + 41, TOPY + 4, "#9aa3a8"); R(X0 + 39, TOPY + 6, X0 + 41, TOPY + 7, "#a9a79e")
mx = X1 - 22; R(mx, TOPY - 14, mx + 18, TOPY + 4, "#bdbfb4"); R(mx + 2, TOPY - 12, mx + 16, TOPY - 2, "#2c4a4c")       # monitor
R(mx + 3, TOPY - 11, mx + 15, TOPY - 9, "#6fc3bc"); R(mx + 3, TOPY - 7, mx + 12, TOPY - 6, "#4fa39c"); O(mx, TOPY - 14, mx + 18, TOPY + 4, "#7d8076")
blocked.update(cells(x, y, x + w - 1, y + 1)); high.update({(x + i, y - 1) for i in range(w)})
cx = CHAIR[0] * A + 8; Yb = (CHAIR[1] + 1) * A - 2                             # silla giratoria, de espaldas (mira a la mesa):
R(cx - 7, Yb - 1, cx + 8, Yb + 2, (8, 12, 22, 95))                              # sombra
R(cx - 6, Yb - 3, cx + 6, Yb - 2, "#2f353a")                                    # base de cinco patas con ruedas
for wx in (cx - 7, cx - 1, cx + 5): R(wx, Yb - 2, wx + 2, Yb, "#1c2024")
R(cx - 1, Yb - 7, cx + 1, Yb - 3, "#4a525a")                                    # columna
R(cx - 7, Yb - 11, cx + 7, Yb - 7, "#3a454d"); R(cx - 7, Yb - 11, cx + 7, Yb - 10, "#5d6a73")   # asiento (asoma por los lados)
R(cx - 6, Yb - 7, cx + 6, Yb - 6, "#262d33")
R(cx - 5, Yb - 22, cx + 5, Yb - 9, "#4a5660"); R(cx - 4, Yb - 23, cx + 4, Yb - 22, "#4a5660")   # respaldo redondeado, visto por detras
R(cx - 4, Yb - 23, cx + 4, Yb - 22, "#76838d"); R(cx - 5, Yb - 21, cx - 4, Yb - 10, "#66737d")   # (luz arriba y a la izquierda)
R(cx + 4, Yb - 21, cx + 5, Yb - 10, "#353f47"); R(cx - 3, Yb - 18, cx + 3, Yb - 13, "#414c55")   # sombra a la derecha y costura
blocked.add(CHAIR); high.add((CHAIR[0], CHAIR[1] - 1))

# papeleras: la de Pokemon Blanco/Negro (con papeles dentro; referencias/bw_tilesets), recoloreada de rojo a los tonos de MGS
BIN_RAMP = ["#93a08f", "#727e6f", "#646f61", "#434b42", "#3a4239", "#323931", "#2b312a"]   # gris verdoso (como los bidones)
BIN_RED = [(200, 72, 56), (152, 56, 48), (136, 48, 40), (72, 24, 16), (56, 16, 16), (40, 16, 8), (32, 8, 8)]   # rampa roja original
def bw_bin():
    src = np.asarray(Image.open("referencias/bw_tilesets/gen5_RriSFxo.png").convert("RGBA").crop((224, 14872, 256, 14912)))[::2, ::2].copy()   # (x2 -> arte)
    for red, new in zip(BIN_RED, BIN_RAMP):
        m = (src[..., :3] == red).all(-1) & (src[..., 3] == 255); src[m, :3] = hexc(new)
    src[(src[..., 3] > 0) & (src[..., 3] < 255)] = 0                                 # (sin su sombra en diagonal: va la nuestra, debajo)
    return Image.fromarray(src, "RGBA")
BIN = bw_bin()
for x, y in BINS:
    bb = BIN.getbbox(); bx = x * A + (A - (bb[2] - bb[0])) // 2 - bb[0]; by = (y + 1) * A - 1 - bb[3]
    R(bx + bb[0], by + bb[3] - 2, bx + bb[2], by + bb[3] + 1, (8, 12, 22, 95))     # sombra justo debajo
    obj.alpha_composite(BIN, (bx, by))                                                # (asoma por arriba de su casilla)
    blocked.add((x, y)); high.add((x, y - 1))

# =============================== GUARDAR (bloques) ===============================
WALK = {c for c in FLOOR if c not in blocked}
tiles, attrs, index = [], [], {}
def add(t, at):
    if t.shape[2] == 3: t = np.dstack([t, np.full((A, A), 255, np.uint8)])
    if not t[..., 3].any(): return -1
    k = (t.tobytes(), at)
    if k not in index: index[k] = len(tiles); tiles.append(t); attrs.append(at)
    return index[k]
OBJ = np.asarray(obj)
# el hueco que deja Snake al quitar la rejilla de la celda del Jefe: baldosa aparte (la pone un evento al bajar)
hole_im = obj.copy(); hd = ImageDraw.Draw(hole_im); gx = DUCT_GRATES["jefe"]
X0, X1, Y0, Y1 = gx * A + 2, gx * A + 14, HY0 + 2, HY1 - 2
hd.rectangle((X0, Y0, X1 - 1, Y1 - 1), fill=C("#11171a"), outline=C("#566567"))
hd.rectangle((X0 + 2, Y0 + 4, X1 - 3, Y1 - 2), fill=C("#7fb6b4")); hd.line((X0 + 2, Y0 + 4, X1 - 3, Y0 + 4), fill=C("#a9dcda"))
HOLE_TILE = np.asarray(hole_im)[0:A, gx * A:(gx + 1) * A].copy()
layers = [[[-1] * W for _ in range(H)] for _ in range(3)]
for y in range(H):
    for x in range(W):
        at = (0, 0, 0) if (x, y) in WALK else (15, 0, 0)
        layers[0][y][x] = add(G[y * A:(y + 1) * A, x * A:(x + 1) * A], at)
        t = OBJ[y * A:(y + 1) * A, x * A:(x + 1) * A]
        pri = 2 if (x, y) in LINTELS | LINTEL_SIDES | BEHIND else 1 if (x, y) in high and (x, y) in WALK else 0   # dintel y muro del lavabo: tapan a Snake
        if t[..., 3].any(): layers[2][y][x] = add(t, (at[0], pri, 0))
extra = {"duct_hole_jefe": add(HOLE_TILE, (15, 0, 0)), "duct_hole_x": DUCT_GRATES["jefe"]}
cols = 8; rows = (len(tiles) + cols - 1) // cols
ts = Image.new("RGBA", (cols * A, rows * A), (0, 0, 0, 0))
for i, t in enumerate(tiles): ts.paste(Image.fromarray(t, "RGBA"), ((i % cols) * A, (i // cols) * A))
TSNAME = "Shadow Moses B1"
ts.resize((ts.width * 2, ts.height * 2), Image.NEAREST).save(OUT + TSNAME + ".png")
json.dump({"w": W, "h": H, "layers": layers, "attrs": attrs, "tiles": len(tiles), "tileset": TSNAME, "extra": extra}, open(OUT + "b1_blocks.json", "w"))
pts = {"lift": [(x, 3) for x in LIFT], "lift_arrive": [(x, 4) for x in LIFT], "door6": DOOR6, "door1": DOOR1, "cell_doors": CELL_DOORS,
       "ladder": LADDER, "ladder_foot": (LADDER[0], LADDER[1] + 1), "beds": BEDS, "wcs": WCS, "bins": BINS}
json.dump(pts, open(OUT + "b1_points.json", "w"))
prev = np.zeros((AH, AW, 3), np.uint8)
for li in range(3):
    for y in range(H):
        for x in range(W):
            v = layers[li][y][x]
            if v < 0: continue
            t = tiles[v]; al = t[..., 3:4] / 255.0; dst = prev[y * A:(y + 1) * A, x * A:(x + 1) * A]
            dst[:] = (t[..., :3] * al + dst * (1 - al)).astype(np.uint8)
Image.fromarray(prev).resize((AW * 2, AH * 2), Image.NEAREST).save(OUT + "b1_preview.png")
print(f"B1: {len(tiles)} tiles, {len(WALK)} casillas transitables")
