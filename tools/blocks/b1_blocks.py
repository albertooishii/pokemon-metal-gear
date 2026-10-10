#!/usr/bin/env python3
"""Sotano B1 (MGS1) con BLOQUES, plano work/capturas/b1_plano.png: un unico mapa con el pasillo (en L, desde el
ascensor) y el bloque de celdas (dos celdas, zona abierta con la mesa del vigilante y el lavabo).
Todos los muros miden 3 casillas: la cara (mira hacia abajo, mas oscura abajo) tapa las 3 filas de encima de su pie;
los muros interiores llevan arriba su tapa (el grosor) y los verticales se ven por arriba (tapa en sombra con canto).
Las puertas del mismo mapa son un hueco del alto de Snake con el dintel encima (con prioridad: se pasa por debajo):
cerradas, la hoja corredera (evento) hace de muro; abiertas, se cruza el muro por el hueco. Sombras siempre hacia abajo.   capa 1: suelos     capa 3: muros y objetos
Salida en work/blocks/: tileset, b1_blocks.json, b1_points.json y vista previa. Uso: python3 tools/blocks/b1_blocks.py"""
import sys, json
sys.path.insert(0, "tools/blocks"); sys.path.insert(0, "tools")
import numpy as np
from PIL import Image, ImageDraw
from sotano import Floor, OUT, A, hexc, lerp, cells, SLAB, CELLF, WCF, CAP, CAP_EDGE, CAP_LITE

W, H = 28, 27; AW, AH = W * A, H * A
F = Floor(W, H); G, obj, d = F.G, F.obj, F.d; R, O, C, shadow, paint = F.R, F.O, F.C, F.shadow, F.paint
blocked, high = F.blocked, F.high

# =============================== PLANO ===============================
CORR = cells(5, 4, 10, 25) | cells(11, 22, 26, 25)                              # pasillo en L
CELL_A, CELL_M = cells(12, 4, 17, 6), cells(19, 4, 24, 6)                        # celdas: Jefe DARPA (izq.) y la mujer (der.)
WC_ROOM = cells(20, 15, 24, 18)                                                 # el lavabo, abajo a la dcha.: su muro baja hasta el del
OPEN = cells(12, 10, 24, 18) - cells(19, 12, 24, 18)                            #   bloque (en la mitad derecha de la columna 21); puerta arriba (WC_DOOR)
# detras de las paredes de abajo de cada habitacion (las 2 filas que tapa su cara): se pasa pegado a ellas y el muro tapa a
# Snake; solo bloquea su pie. Frente de las celdas (sin abrir el muro que las separa), muro sur del bloque y el del lavabo
BEHIND = (cells(12, 7, 24, 8) - cells(18, 7, 18, 8)) | (cells(12, 19, 24, 20) - cells(19, 19, 19, 20)) | cells(20, 12, 24, 13)
FACES = [  # x0, x1, fila del pie (la cara ocupa las 3 filas hasta el), tipo
    (5, 10, 3, "steel"), (12, 17, 3, "stone"), (19, 24, 3, "stone"),           # muro del fondo
    (12, 24, 9, "steel"),                                                       # frente de las celdas
    (20, 24, 14, "steel"),                                                      # muro del lavabo (con su puerta: WC_DOOR)
    (11, 26, 21, "steel")]                                                      # muro sur del bloque (al pasillo)
CAPS = [(4, 4, 0, 25), (11, 11, 0, 18), (18, 18, 0, 6), (25, 27, 0, 18), (27, 27, 19, 25)]   # muros verticales por arriba: x0, x1, y0, y1
LIFT = (7, 8)                                                                   # ascensor (hojas: evento door_lift)
DOOR6 = (5, 3)                                                                  # puerta con tarjeta a otra zona (nivel 6): hueco con marco
DOOR1 = (13, 21)                                                                # puertas del mismo mapa (x, fila del pie): hueco de toda la
CELL_DOORS = [(16, 9), (23, 9)]                                                 # altura; cerradas, la hoja (evento) hace de muro
WC_DOOR = (22, 14)                                                              # la del lavabo (sin llave)
GAPS = {(x, yb - k): fl for (x, yb), fl in [(DOOR1, "slab"), (CELL_DOORS[0], "cell"), (CELL_DOORS[1], "cell"), (WC_DOOR, "wc")] for k in range(3)}
LADDER = (26, 21)                                                               # escalerilla al conducto: al fondo del pasillo, pegada al muro este
BEDS = [(12, 4), (19, 4)]                                                       # literas (1x2) contra el muro izquierdo de cada celda
WCS = [(17, 4), (24, 4)]                                                        # vateres de las celdas
WC_TOILET, WC_SINK = (24, 16), (20, 13)                                         # el del lavabo (de lado, contra la pared derecha) y el lavamanos
DESK = (12, 12, 4)                                                              # mesa del vigilante: x, y, ancho (2 filas)
CHAIR = (14, 14)                                                                # silla del vigilante, delante del monitor
BINS = [(16, 4), (23, 4), (20, 18)]                                                     # papeleras (la del Jefe DARPA guarda una Racion; la de ella, vacia)
FLOOR = CORR | CELL_A | CELL_M | OPEN | WC_ROOM | set(GAPS) | BEHIND

# =============================== SUELOS ===============================
paint((CORR | OPEN | cells(12, 19, 24, 20) | cells(19, 12, 19, 18)) - WC_ROOM, SLAB); paint(CELL_A | CELL_M | cells(12, 7, 24, 8), CELLF); paint(WC_ROOM | cells(20, 19, 24, 20), WCF)
paint({c for c, f in GAPS.items() if f == "slab"}, SLAB); paint({c for c, f in GAPS.items() if f == "cell"}, CELLF); paint({c for c, f in GAPS.items() if f == "wc"}, WCF)   # por el hueco se ve el suelo de detras

# =============================== MUROS Y OBJETOS ===============================
F.walls(FACES, BEHIND)
F.door_gaps([DOOR1] + CELL_DOORS + [WC_DOOR])
# muro izquierdo del lavabo, visto desde arriba (media casilla de grueso): de la tapa del muro de la puerta hasta el muro
# del bloque; asi los dos trozos de muro a los lados de la puerta miden lo mismo
LW = 19 * A + 8
R(LW, 12 * A, 20 * A, 19 * A, CAP); R(LW + 3, 12 * A, 20 * A - 2, 19 * A, "#2c343a")
R(LW, 12 * A, LW + 2, 19 * A, CAP_EDGE); R(20 * A - 2, 12 * A, 20 * A, 19 * A, CAP_EDGE); R(LW + 2, 12 * A, LW + 3, 19 * A, CAP_LITE)
R(LW, 12 * A, 20 * A, 12 * A + 2, CAP_EDGE)
blocked.update(cells(19, 12, 19, 18))

R(4 * A, 0, 28 * A, A, "#151a1f"); R(4 * A, A - 2, 28 * A, A, "#2a3137")        # techo sobre el muro del fondo
R(4 * A, 26 * A, 28 * A, 26 * A + 7, "#3e4950"); R(4 * A, 26 * A, 28 * A, 26 * A + 2, "#5a6770"); R(4 * A, 26 * A + 6, 28 * A, 26 * A + 7, "#262d33")   # muro de abajo, fino
blocked.update(cells(4, 26, 27, 26))

F.lift(LIFT, 3, 1)                                                              # ascensor (en el B1 se ilumina B1)

# puerta 6 (a otra zona): marco y hueco oscuro (la hoja es el evento door_slide) y lector; la 1 solo lleva el lector
reader = F.reader
X0, X1, Y1 = DOOR6[0] * A, (DOOR6[0] + 1) * A, (DOOR6[1] + 1) * A; Y0 = Y1 - 27
R(X0 - 3, Y0 - 3, X1 + 3, Y1, "#2a3137"); R(X0 - 3, Y0 - 3, X1 + 3, Y0 - 2, "#7b8a98")
R(X0 + 1, Y0, X1 - 1, Y1, "#0d1116"); R(X0 + 1, Y0, X1 - 1, Y0 + 4, "#1b2228"); reader(X1, Y0)
reader((DOOR1[0] + 1) * A + 2, (DOOR1[1] + 1) * A - 27)
F.caps(CAPS)                                                                    # (el marco de la 6 queda bajo la esquina del muro)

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
HX0, HY0, HY1 = 5 * A, 1, 14                                                    # conducto horizontal, sobre el techo: acaba arriba a la izquierda
R(HX0, HY0 - 1, cx1 + 1, HY1 + 1, "#1b2126"); R(HX0, HY0, cx1, HY1, "#5c6870")
R(HX0, HY0, cx1, HY0 + 2, "#7d8a92"); R(HX0, HY1 - 3, cx1, HY1, "#434e56")       # luz arriba, sombra abajo
for xx in range(HX0 + 16, cx0 - 8, 24):
    R(xx, HY0, xx + 2, HY1, "#46525a"); R(xx + 2, HY0, xx + 3, HY1, "#74818a")
    R(xx + 6, HY0 + 3, xx + 8, HY0 + 5, "#4b565e"); R(xx + 6, HY1 - 6, xx + 8, HY1 - 4, "#4b565e")
R(HX0, HY0, HX0 + 3, HY1, "#3a444b"); R(HX0, HY0, HX0 + 1, HY1, "#8a979f")       # tapa del extremo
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
# el del lavabo, de lado (mirando a la izquierda): cisterna contra la pared derecha, taza ovalada hacia la izquierda y su pie
x, y = WC_TOILET; X1 = (x + 1) * A - 1; cy = y * A + 9
R(X1 - 6, cy - 16, X1, cy + 4, "#b9bdb4"); R(X1 - 6, cy - 16, X1, cy - 14, "#d9dcd3"); R(X1 - 6, cy - 16, X1 - 5, cy + 4, "#d0d3ca")   # cisterna
R(X1 - 4, cy - 11, X1 - 2, cy - 10, "#8d9289")                                  # (pulsador)
d.ellipse((X1 - 21, cy - 7, X1 - 5, cy + 3), fill=C("#d4d7ce"), outline=C("#9ca197"))   # taza ovalada (vista de lado y desde arriba)
d.ellipse((X1 - 18, cy - 5, X1 - 8, cy + 1), fill=C("#8f958c")); d.ellipse((X1 - 16, cy - 3, X1 - 9, cy + 1), fill=C("#6f766e"))
R(X1 - 19, cy - 6, X1 - 8, cy - 5, "#eef0e8")                                   # brillo del aro
R(X1 - 17, cy + 3, X1 - 6, cy + 7, "#a7aba1"); R(X1 - 15, cy + 7, X1 - 7, cy + 9, "#8d9188")   # frente y pie
R(X1 - 20, cy + 9, X1, cy + 11, (8, 12, 22, 90))
blocked.add((x, y)); high.add((x, y - 1))
# lavamanos colgado del muro de arriba (sin pie), visto desde arriba: pila de porcelana con su borde, el seno en sombra y
# el grifo contra la pared; su sombra en el muro, debajo
x, y = WC_SINK; cx = (x + 1) * A; Y0 = (y + 1) * A - 9                            # (colgado del muro, centrado en su trozo izquierdo)
R(cx - 6, Y0 + 9, cx + 6, Y0 + 12, (8, 12, 22, 80))                            # sombra en el suelo, justo debajo
R(cx - 7, Y0, cx + 7, Y0 + 9, "#c9ccc3"); R(cx - 7, Y0, cx + 7, Y0 + 1, "#e6e8e0")   # pila: borde con luz
R(cx - 5, Y0 + 2, cx + 5, Y0 + 7, "#8f958c"); R(cx - 4, Y0 + 3, cx + 4, Y0 + 7, "#7a8078")   # seno
R(cx - 7, Y0 + 8, cx + 7, Y0 + 9, "#9ca197")                                   # (su canto de abajo, en sombra)
R(cx - 1, Y0 - 3, cx + 1, Y0 + 2, "#9aa3a8"); R(cx - 1, Y0 - 3, cx + 2, Y0 - 2, "#c8d0d4")   # grifo, en la pared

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
# la cabina del ascensor (detras de la puerta, dentro del muro): suelo 4x2 y el hueco de la puerta. Por fuera se ve el muro;
# la cabina la pinta el plugin con Snake dentro (ascensor.rb: CABINS, x0 = LIFT[0] - 2, y0 = -1)
CABIN = cells(LIFT[0] - 1, 0, LIFT[1] + 1, 1) | cells(LIFT[0], 2, LIFT[1], 3)
WALK |= CABIN
# el hueco que deja Snake al quitar la rejilla de la celda del Jefe: baldosa aparte (la pone un evento al bajar)
hole_im = obj.copy(); hd = ImageDraw.Draw(hole_im); gx = DUCT_GRATES["jefe"]
X0, X1, Y0, Y1 = gx * A + 2, gx * A + 14, HY0 + 2, HY1 - 2
hd.rectangle((X0, Y0, X1 - 1, Y1 - 1), fill=C("#11171a"), outline=C("#566567"))
hd.rectangle((X0 + 2, Y0 + 4, X1 - 3, Y1 - 2), fill=C("#7fb6b4")); hd.line((X0 + 2, Y0 + 4, X1 - 3, Y0 + 4), fill=C("#a9dcda"))
HOLE_TILE = np.asarray(hole_im)[0:A, gx * A:(gx + 1) * A].copy()
TSNAME = "Shadow Moses B1"
n = F.save("b1", TSNAME, WALK, {"duct_hole_jefe": HOLE_TILE}, {"duct_hole_x": DUCT_GRATES["jefe"]})
pts = {"lift": [(x, 3) for x in LIFT], "lift_arrive": [(x, 4) for x in LIFT], "door6": DOOR6, "door1": DOOR1, "cell_doors": CELL_DOORS,
       "ladder": LADDER, "ladder_foot": (LADDER[0], LADDER[1] + 1), "beds": BEDS, "wcs": WCS, "bins": BINS, "wc_door": WC_DOOR, "wc_toilet": WC_TOILET}
json.dump(pts, open(OUT + "b1_points.json", "w"))
print(f"B1: {n} tiles, {len(WALK)} casillas transitables")
