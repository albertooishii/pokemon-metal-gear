#!/usr/bin/env python3
"""Hangar de tanques 1F (MGS1) con BLOQUES, plano work/capturas/hangar_plano_v2.png (tools/hangar_plan.py).
Dos niveles: el suelo y el anillo de pasarelas 2F. Todas las superficies del 2F llevan la etiqueta Bridge: desde el
suelo son muro; con pbBridgeOn (escaleras, llegada desde el conducto, puertas) se pisan, y sus barandillas son bordes
que no se cruzan. La pasarela sur y el tramo este son puentes de verdad (prioridad): por debajo se pasa andando.
  capa 1: suelo (losas, marcas, plataforma giratoria) y muros
  capa 2: objetos (tanque, cajas, grua, pilares, sombras) y escaleras / caras de las pasarelas
  capa 3: superficies del 2F (rejilla + barandillas), etiqueta Bridge
Salida en work/blocks/: tileset, hangar_blocks.json, hangar_points.json y vista previa. Uso: python3 tools/blocks/hangar_blocks.py [--sin-tanque | --puerta=1..4]"""
import sys, json, os
sys.path.insert(0, "tools")
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage
from paintlib import dither_levels, rng

OUT = "work/blocks/"; os.makedirs(OUT, exist_ok=True)
A = 16; W, H = 36, 30; AW, AH = W * A, H * A
BRIDGE = 15                                                                     # etiqueta de terreno :Bridge
def hexc(h): h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
def lerp(c0, c1, f): return tuple(int(a * (1 - f) + b * f) for a, b in zip(hexc(c0), hexc(c1)))
def ramp(*hs): return np.array([hexc(h) for h in hs], dtype=np.uint8)
def periodic(n, seed, sig):
    r = rng(seed); v = sum(ndimage.gaussian_filter(r.random((n, n)), s, mode="wrap") * w for s, w in sig)
    return (v - v.min()) / (v.max() - v.min() + 1e-9)
def rect_cells(x0, y0, x1, y1): return {(x, y) for x in range(x0, x1 + 1) for y in range(y0, y1 + 1)}

# =============================== PLANO ===============================
ALCOVE = rect_cells(13, 5, 16, 5)                                               # el ascensor va hundido en el muro (MGS1): hueco de una fila
LIFT_COLS = [(11, 12), (17, 18)]                                                # columnas a los lados del ascensor: sobresalen una fila (y=6)
COL_CELLS = {(x, 6) for a, b in LIFT_COLS for x in range(a, b + 1)}
FLOOR = (rect_cells(2, 6, 33, 27) - rect_cells(2, 6, 4, 9) - {(6, 6), (7, 6)}) | ALCOVE              # suelo 1F: tambien bajo la pasarela oeste, pero no
# bajo su fila pegada al muro (la cabeza de Snake asomaria por encima), ni bajo el tramo de la escalera (2-4, 6-9: por abajo no se llega al fondo),
# ni debajo del descanso, a la derecha del peldano de arriba (6-7, 6)
CAT_W, CAT_N, LAND_W = rect_cells(2, 5, 4, 21), rect_cells(22, 5, 33, 6), rect_cells(5, 5, 7, 5)   # el 2F junto al muro norte, todo a la misma altura (fila 5)
BALCONY = set()
CAT_E = set()
DECK_S, DECK_E = rect_cells(2, 22, 33, 23), rect_cells(31, 10, 33, 21)         # puentes: se pasa por debajo (la sur y la este)
CAT_E_TOP = rect_cells(31, 7, 33, 9)                                            # arranque de la este: debajo sigue el muro de la compuerta
UPPER = CAT_W | CAT_N | LAND_W | CAT_E | DECK_S | DECK_E | CAT_E_TOP | BALCONY   # todo el 2F
DECKS = DECK_S | DECK_E | ((CAT_W | LAND_W) & FLOOR)                            # puentes: por debajo se pasa (todo menos la pasarela norte)
SEE_E = rect_cells(31, 9, 33, 9)                                                # fila de abajo del arranque de la este: rejilla hueca (no se pasa)
SOLID = CAT_N | (CAT_E_TOP - SEE_E) | (UPPER - FLOOR)                           # maciza donde debajo hay muro (sobre la compuerta del Canon)
HT = 3                                                                          # alto del 2F (casillas): caras, pilares y escaleras
FACES = [(22, 7, 31, 9)]                                                         # cara (muro) de la pasarela norte, hasta la pasarela este
FACE_N = set().union(*(rect_cells(*f) for f in FACES))
STAIRS = {"W": (5, 6, 5, 9)}                                                                                  # x0, y0 (arriba), x1, y1 (abajo): suben hacia arriba, HT filas
STAIR_CELLS = set().union(*(rect_cells(*s) for s in STAIRS.values()))
GIRDER_Y = 24                                                                   # fila de debajo del canto sur de la pasarela sur
PILLARS = [(x, y) for x in (8, 14, 21, 27) for y in (24, 25)]                    # pilares: salen del centro de la pasarela sur y bajan al suelo
TANKS, CRATES = [(8, 13, 5, 5), (22, 14, 5, 5)], (16, 14, 2, 2)                # x, y, ancho, alto (al principio hay dos tanques)
NOTANK = "--sin-tanque" in sys.argv                                            # el hangar tras la muerte de Baker: Raven se ha llevado el de la
if NOTANK: TANKS = TANKS[:1]                                                    # derecha al Canon (MGS1, cap. 7). Lo cambia hangar_full.py
GATE = next((int(a.split("=")[1]) for a in sys.argv if a.startswith("--puerta=")), 0)   # la compuerta del Canon abriendose (1..4 de 4):
SUF = "_sintanque" if NOTANK else f"_puerta{GATE}" if GATE else ""             # fotogramas de su animacion (los pone hangar_events.rb)
LIFT = (13, 16)                                                                 # ascensor (x0..x1, al pie del muro norte)
CANYON = (25, 28)                                                               # puerta al Canon: en el muro bajo la pasarela norte, a nivel del suelo
LADDER = (26, 26)                                                               # escalerilla que sube al conducto (muro norte, sobre la pasarela)
NCRATES = [(24, 5, 2, 1)]                                                       # caja para esconderse, a la izquierda de la escalerilla, pegada al muro
CABLES = [(8, 2), (23, 1), (28, 1)]                                             # registros con cables en el muro norte (x, y de arriba)
DOOR1, DOOR2 = (3, 3), (31, 31)                                                 # puertas con tarjeta (x0..x1) en el muro norte, nivel 2F: sobre la pasarela oeste y al final de la norte
PORTON = (15, 20)                                                               # porton al helipuerto (muro sur)
CAMERAS = [(2, 4), (33, 4)]                                                   # en el muro norte y en la cara de la pasarela norte
NCRATE_CELLS = set().union(*(rect_cells(x, y, x + w - 1, y + h - 1) for x, y, w, h in NCRATES))
BLOCK_OBJ = set().union(*(rect_cells(x, y, x + w - 1, y + h - 1) for x, y, w, h in TANKS)) | \
            rect_cells(CRATES[0], CRATES[1], CRATES[0] + CRATES[2] - 1, CRATES[1] + CRATES[3] - 1) | set(PILLARS)

def floor_walk(x, y):                                                           # se pisa a nivel del suelo
    if (x, y) in COL_CELLS: return False
    if (x, y) not in FLOOR or (x, y) in BLOCK_OBJ or (x, y) in FACE_N: return False
    if y == CRATES[1] - 1 and CRATES[0] <= x < CRATES[0] + CRATES[2]: return False   # la tapa de la pila de cajas: no se mete uno dentro
    if (x, y) in UPPER and (x, y) not in DECKS: return False                    # bajo una pasarela que no es puente: muro
    return True

# =============================== CAPA DE SUELO ===============================
P = 128
def tiled(t): return np.tile(t, (AH // P + 1, AW // P + 1, 1))[:AH, :AW]
SLAB = ramp("#3d474a", "#414b4e", "#454f52", "#495356")[dither_levels(0.3 + periodic(P, 61, ((12, 1.0), (3, 0.3))) * 0.45, 4, 0.25)].copy()
sp = rng(62).random((P, P)); SLAB[sp > 0.992] = hexc("#56626a"); SLAB[sp < 0.008] = hexc("#3a4447")
for g in (0, 32, 64, 96):                                                       # losas de 2x2 casillas
    SLAB[:, g] = hexc("#353f42"); SLAB[g, :] = hexc("#353f42"); SLAB[1:, g + 1] = hexc("#56616a"); SLAB[g + 1, 1:] = hexc("#56616a")
G = np.zeros((AH, AW, 3), np.uint8); G[:] = hexc("#0b0e12")
fl = np.zeros((AH, AW), bool)
for x, y in FLOOR: fl[y * A:(y + 1) * A, x * A:(x + 1) * A] = True
G[fl] = tiled(SLAB)[fl]
gi = Image.fromarray(G); gd = ImageDraw.Draw(gi, "RGBA")
YEL, YEL_D = (150, 136, 74, 255), (112, 102, 58, 255)
for x0, yfrom in ((6 * A + 10, 13), (29 * A + 6, 15)):                          # lineas amarillas gastadas a lo largo
    for yy in range(yfrom * A, 21 * A, 20): gd.rectangle((x0, yy, x0 + 2, yy + 12), fill=YEL)
for xx in range(7 * A, 30 * A, 22): gd.rectangle((xx, 26 * A + 4, xx + 14, 26 * A + 6), fill=YEL)   # linea delante del porton
px0, px1, py0, py1 = 13 * A + 1, 17 * A - 1, 5 * A, 6 * A + 4                   # plancha de acero (umbral) delante del ascensor
gd.rectangle((px0, py0, px1 - 1, py1 - 1), fill=(78, 90, 96, 255), outline=(44, 52, 56, 255))
gd.line((px0 + 1, py0 + 1, px1 - 2, py0 + 1), fill=(104, 116, 122, 255))
for bx_, by_ in ((px0 + 3, py0 + 4), (px1 - 5, py0 + 4), (px0 + 3, py1 - 5), (px1 - 5, py1 - 5)): gd.rectangle((bx_, by_, bx_ + 1, by_ + 1), fill=(120, 132, 138, 255))
mx0, mx1, my0, my1 = 10 * A + 8, 19 * A + 8, 7 * A + 14, 10 * A                  # marcas amarillas en esquina (zona del ascensor)
for (cx_, cy_, sx_, sy_) in ((mx0, my0, 1, 1), (mx1, my0, -1, 1), (mx0, my1, 1, -1), (mx1, my1, -1, -1)):
    gd.rectangle((min(cx_, cx_ + sx_ * 14), min(cy_, cy_ + sy_ * 2), max(cx_, cx_ + sx_ * 14), max(cy_, cy_ + sy_ * 2)), fill=YEL_D)
    gd.rectangle((min(cx_, cx_ + sx_ * 2), min(cy_, cy_ + sy_ * 14), max(cx_, cx_ + sx_ * 2), max(cy_, cy_ + sy_ * 14)), fill=YEL_D)
for xx in range(mx0 + 22, mx1 - 20, 22): gd.rectangle((xx, my1 - 2, xx + 12, my1), fill=YEL_D)
G = np.asarray(gi.convert("RGB")).copy()

# muros: norte alto (paneles de acero con columnas), laterales (tapa oscura), sur fino
W_BASE, W_LITE, W_DARK, W_COL = "#56636b", "#68757d", "#3c464d", "#47525a"
wall = Image.new("RGBA", (AW, AH), (0, 0, 0, 0)); wd = ImageDraw.Draw(wall)
def WR(x0, y0, x1, y1, c): wd.rectangle((x0, y0, x1 - 1, y1 - 1), fill=(hexc(c) + (255,)) if isinstance(c, str) else c)
def panel_face(X0, Y0, X1, Y1, step=48):                                        # muro que mira hacia abajo: paneles, mas oscuro abajo
    for k, yy in enumerate(range(Y0, Y1)):
        f = k / max(1, Y1 - Y0 - 1); WR(X0, yy, X1, yy + 1, tuple(int(a * (1 - f * 0.45) + b * f * 0.45) for a, b in zip(hexc(W_BASE), hexc(W_DARK))) + (255,))
    for xx in range(X0, X1, step):
        xe = min(xx + step, X1)
        WR(xx, Y0, xx + 6, Y1, W_COL); WR(xx, Y0, xx + 1, Y1, W_LITE); WR(xx + 5, Y0, xx + 6, Y1, W_DARK)   # columna
        if xe - xx > 24:
            for py in range(Y0 + 8, Y1 - 12, 22):
                WR(xx + 12, py, xe - 6, py + 14, "#4e5a62"); WR(xx + 12, py, xe - 6, py + 1, W_LITE); WR(xx + 12, py + 13, xe - 6, py + 14, W_DARK)
    WR(X0, Y0, X1, Y0 + 2, "#7a868e"); WR(X0, Y1 - 4, X1, Y1, "#2a3137")
WR(0, 0, AW, AH, (0, 0, 0, 0))
panel_face(2 * A, 1 * A, 22 * A, 6 * A)                                         # muro norte, de una pieza (la pasarela oeste y el descanso tapan su pie)
panel_face(22 * A, 1 * A, 34 * A, 5 * A)                                        # muro norte sobre la pasarela norte
WR(0, 0, AW, A, "#232a30")                                                      # encima del muro: el exterior (en el mapa completo, el suelo
WR(2 * A, A, 34 * A, A + 5, "#262d33"); WR(2 * A, A, 34 * A, A + 1, "#3c464d")   # de los almacenes); tapa fina del muro (grosor), como en el
WR(2 * A, A + 5, 34 * A, A + 8, "#7a868e")                                      # Sotano B1, y su canto con luz
for X0, X1 in ((0, 2 * A), (34 * A, AW)):                                       # muros laterales: tapa (en sombra) con su canto
    WR(X0, 0, X1, 28 * A, "#232a30")
    WR(X0 + (X1 - X0 - 3) if X0 == 0 else X0, A, X0 + (X1 - X0) if X0 == 0 else X0 + 3, 28 * A, "#4a555c")
WR(0, 28 * A, AW, AH, "#0b0e12"); WR(2 * A, 28 * A, 34 * A, 28 * A + 6, "#2a3137"); WR(2 * A, 28 * A, 34 * A, 28 * A + 2, "#4a555c")   # muro sur, fino
X0, X1 = PORTON[0] * A, (PORTON[1] + 1) * A                                     # porton al helipuerto (cerrado): rayas de aviso
for xx in range(X0, X1):
    for yy in range(27 * A + 8, 28 * A + 6): wd.point((xx, yy), fill=(hexc("#a8913e") if ((xx + yy) // 4) % 2 == 0 else hexc("#1c2026")) + (255,))
# ascensor (MGS1): al fondo del hueco, dos hojas del ancho de dos puertas normales y de su alto, marco con dos luces
# encima y, a la derecha, el panel con el indicador 1 / B1 / B2
lx0, lx1 = LIFT[0] * A, (LIFT[1] + 1) * A; ly1 = 5 * A                                  # el hueco (columnas a los lados)
WR(lx0, 5 * A, lx1, 6 * A, (0, 0, 0, 0))                                                    # el hueco: se ve el suelo
dx0, dx1 = (LIFT[0] + 1) * A, LIFT[1] * A; dy0 = ly1 - 28                                 # hojas: 2 puertas de ancho, 28 de alto
WR(lx0 + 4, dy0 - 12, lx1 - 4, ly1, "#3a454c"); WR(lx0 + 4, dy0 - 12, lx1 - 4, dy0 - 11, "#76828a")   # marco empotrado
WR(dx0 - 3, dy0 - 3, dx1 + 3, ly1, "#2a3137")
for lxx in (dx0 + 2, dx1 - 12): WR(lxx, dy0 - 9, lxx + 10, dy0 - 5, "#bfe8e4"); WR(lxx, dy0 - 5, lxx + 10, dy0 - 4, "#5e8f8c")   # luces
mid = (dx0 + dx1) // 2
for k, yy in enumerate(range(dy0, ly1)): WR(dx0, yy, dx1, yy + 1, lerp("#161b1f", "#2b3338", k / 27))   # la cabina; las hojas son
                                                                                           # el evento (door_lift: se abren hacia los lados)
px_ = dx1 + 6                                                                              # panel y el indicador 1 / B1 / B2
WR(px_, dy0 - 2, px_ + 10, ly1 - 2, "#4b565d"); WR(px_, dy0 - 2, px_ + 10, dy0 - 1, "#7d8990")
for k, c in enumerate(("#d8f0ec", "#7aa0c8", "#7aa0c8")): WR(px_ + 2, dy0 + 1 + k * 7, px_ + 8, dy0 + 6 + k * 7, c); WR(px_ + 2, dy0 + 6 + k * 7, px_ + 8, dy0 + 7 + k * 7, "#2a3137")
WR(lx0 + 4, ly1 - 3, lx1 - 4, ly1, "#22282d")
# columnas a los lados del ascensor (MGS1): sobresalen del muro hasta el techo, con su ranura de tubos; frente en sombra
for (a_, b_) in LIFT_COLS:
    X0, X1 = a_ * A + (2 if a_ < LIFT[0] else 0), (b_ + 1) * A - (0 if a_ < LIFT[0] else 2); Y0, Y1 = A, 7 * A
    for k, yy in enumerate(range(Y0, Y1)): WR(X0, yy, X1, yy + 1, lerp("#5c6870", "#3a444b", k / (Y1 - Y0 - 1)))
    WR(X0, Y0, X0 + 3, Y1, "#7f8b93"); WR(X1 - 3, Y0, X1, Y1, "#2c343a")                       # canto con luz / canto en sombra
    gx0, gx1 = X0 + 8, X1 - 8                                                                  # ranura con tubos
    WR(gx0, 2 * A + 6, gx1, 6 * A + 4, "#1b2126")
    for k, tx_ in enumerate(range(gx0 + 2, gx1 - 2, 4)):
        WR(tx_, 2 * A + 8, tx_ + 2, 6 * A + 2, ("#4a555c", "#3a444b")[k % 2]); WR(tx_, 2 * A + 8, tx_ + 1, 6 * A + 2, "#66727a")
    for yy in (A + 8, 6 * A + 10): WR(X0 + 4, yy, X1 - 4, yy + 6, "#4b565d"); WR(X0 + 4, yy, X1 - 4, yy + 1, "#76828a")   # placas
    WR(X0, Y1 - 4, X1, Y1, "#20262b")
# escalerilla que sube al conducto: largueros y peldanos sobre el muro hasta el techo; arriba, la boca oscura por donde se entra
lx0, lx1 = LADDER[0] * A - 2, (LADDER[1] + 1) * A + 2                                     # centrada con Snake
lad = Image.new("RGBA", (AW, AH), (0, 0, 0, 0)); ld = ImageDraw.Draw(lad)
def LR(x0, y0, x1, y1, c): ld.rectangle((x0, y0, x1 - 1, y1 - 1), fill=(hexc(c) + (255,)) if isinstance(c, str) else c)
LR(lx0 + 3, A + 6, lx1 - 3, 5 * A, (20, 26, 30, 70))                                                          # sombra de la escalerilla en el muro
for xx in (lx0, lx1 - 3): LR(xx, A, xx + 3, 5 * A, "#7c8892"); LR(xx, A, xx + 1, 5 * A, "#a3afb8"); LR(xx + 2, A, xx + 3, 5 * A, "#3a444a")   # largueros
for yy in range(A + 9, 5 * A - 2, 7): LR(lx0 + 3, yy, lx1 - 3, yy + 2, "#9aa6b0"); LR(lx0 + 3, yy + 1, lx1 - 3, yy + 2, "#56626a")      # peldanos
wall.alpha_composite(lad); wd = ImageDraw.Draw(wall)
fade = Image.new("RGBA", (AW, AH), (0, 0, 0, 0)); fdd = ImageDraw.Draw(fade)
for k, yy in enumerate(range(A, 2 * A + 6)):                                                                  # se pierde en la oscuridad al subir
    fdd.line((lx0 - 2, yy, lx1 + 1, yy), fill=(11, 14, 18, int(235 * (1 - k / (A + 6)))))
wall.alpha_composite(fade); wd = ImageDraw.Draw(wall)
WR(lx0 - 2, 0, lx1 + 2, A, "#0b0e12")                                                                         # boca en el techo: por ahi se entra
# registros con cables (MGS1): caja de conexiones en el muro con haces de cables que suben al techo
for (rx, ry) in CABLES:
    X, Y = rx * A + 2, ry * A + 18
    for k, cxx in enumerate((X + 6, X + 11, X + 16, X + 21)):
        WR(cxx, A, cxx + 3, Y, ("#2e353b", "#3a3f2c", "#2e353b", "#40312c")[k]); WR(cxx, A, cxx + 1, Y, "#5a666e")
    WR(X, Y, X + 28, Y + 22, "#3d474e"); WR(X + 1, Y + 1, X + 27, Y + 3, "#76828a"); WR(X, Y + 20, X + 28, Y + 22, "#22282d")
    WR(X + 4, Y + 6, X + 12, Y + 12, "#22282d"); WR(X + 5, Y + 7, X + 11, Y + 9, "#7fbf9a")   # indicador
    for yy in range(Y + 6, Y + 18, 3): WR(X + 15, yy, X + 25, yy + 1, "#2c343a")
# puertas 1 y 2: en el muro norte a la altura del 2F, como las del Sotano B1. Detras del muro estan los almacenes (mismo
# mapa: tools/blocks/hangar_full.py): hueco del alto de Snake (filas 3-4) con el marco grueso de acero, por el que se ve
# el suelo de rejilla del almacen; encima, el muro hace de dintel (prioridad: tapa a Snake al cruzar). La 1 lleva la hoja
# corredera de la puerta de nivel 1 (evento door_b1); la 2 esta abierta (MGS1), con la luz verde, hasta que falta el tanque.
DOOR_COLS = (DOOR1[0], DOOR2[0])
for (dx0, dx1) in (DOOR1, DOOR2):
    X0, X1, Y0, Y1 = dx0 * A, (dx1 + 1) * A, 3 * A, 5 * A
    WR(X0 - 3, Y0, X1 + 3, Y1, "#2a3137")                                                          # marco
    for k, yy in enumerate(range(Y0 + 2, Y1 - 2)):                                                 # el suelo del almacen, al otro lado
        WR(X0, yy, X1, yy + 1, "#535c68")
        for xx in range(X0 + 1, X1, 3): wd.point((xx, yy), fill=hexc("#414953") + (255,))
    for yy in range(Y0 + 2, Y0 + 5):                                                                # sombra del dintel en el hueco
        WR(X0, yy, X1, yy + 1, "#3d454f")
        for xx in range(X0 + 1, X1, 3): wd.point((xx, yy), fill=hexc("#30363e") + (255,))
    for hy in (Y0 + 6, Y1 - 7): WR(X0 - 3, hy, X0 - 1, hy + 3, "#3f494f")                          # bisagras
    WR(X1 + 4, Y0 + 9, X1 + 10, Y0 + 19, "#26323e")                                                # lector de tarjetas: luz roja
    WR(X1 + 5, Y0 + 11, X1 + 9, Y0 + 13, "#e35548" if (dx0, dx1) == DOOR1 or NOTANK else "#6fd08a")   # (cerrada) o verde (la 2, abierta
                                                                                                     # hasta que falta el tanque: nivel 4)
for x0_, x1_ in ((6 * A, 8 * A),):                                       # bajo el 2F, a los dos lados del peldano de
    for k, yy in enumerate(range(6 * A, 7 * A)):                                              # arriba: el macizo que lo sostiene (cara en
        WR(x0_, yy, x1_, yy + 1, lerp("#4a555c", "#30383e", k / (A - 1)))                       # sombra, mas oscura abajo, canto con luz)
    WR(x0_, 6 * A, x1_, 6 * A + 1, "#68747c")
WR(8 * A - 1, 6 * A, 8 * A, 7 * A, "#262d33")
WALL = np.asarray(wall)

# =============================== OBJETOS (capa 2) ===============================
obj = Image.new("RGBA", (AW, AH), (0, 0, 0, 0)); d = ImageDraw.Draw(obj)
def C(c): return (hexc(c) + (255,)) if isinstance(c, str) else (c if len(c) == 4 else c + (255,))
def R(x0, y0, x1, y1, c, img=None):
    img = img or obj; c = C(c)
    if c[3] == 255: ImageDraw.Draw(img).rectangle((x0, y0, x1 - 1, y1 - 1), fill=c); return
    img.alpha_composite(Image.new("RGBA", (x1 - x0, y1 - y0), c), (x0, y0))
# sombras al suelo: bajo las pasarelas (hacia abajo) y de los objetos
shadow = np.zeros((AH, AW), bool)
def cm(cells):
    m = np.zeros((AH, AW), bool)
    for x, y in cells: m[y * A:(y + 1) * A, x * A:(x + 1) * A] = True
    return m
up = cm(UPPER - DECKS) | cm(FACE_N)
shadow |= np.roll(up, 11, 0) & ~up
shadow |= np.roll(cm(DECKS), 16, 0) | cm(DECKS) | cm(SEE_E)                                  # bajo las pasarelas y justo debajo de su canto: en sombra
shadow |= np.roll(cm(DECK_E), -6, 1) & ~cm(UPPER)                                # la pasarela este oscurece el suelo de su lado
CRATE_CELLS = rect_cells(CRATES[0], CRATES[1], CRATES[0] + CRATES[2] - 1, CRATES[1] + CRATES[3] - 1)
shadow |= np.roll(np.roll(cm(BLOCK_OBJ - set(PILLARS) - CRATE_CELLS), 6, 0), 1, 1) & ~cm(BLOCK_OBJ)   # (las cajas llevan su sombra a medida)
shadow[7 * A:7 * A + 5, 6 * A:8 * A] = True                                    # el macizo de bajo el descanso da sombra al suelo
shadow &= cm({c for c in FLOOR if floor_walk(*c) or c in BLOCK_OBJ} | SEE_E)
fringe = ndimage.binary_dilation(shadow, iterations=1) & ~shadow & cm(FLOOR)
a = np.asarray(obj).copy(); a[shadow] = (8, 12, 22, 105); a[fringe] = (8, 12, 22, 50); obj = Image.fromarray(a); d = ImageDraw.Draw(obj)
# (los costados de las pasarelas no se ven en 3/4: la camara mira desde el sur)
# caras de la pasarela norte y de la cornisa (HT alturas): acero en sombra, mas oscuro abajo, con su canto iluminado
for (x0, y0, x1, y1) in FACES:
    fx0, fx1, fy0, fy1 = x0 * A, (x1 + 1) * A, y0 * A, (y1 + 1) * A
    for k, yy in enumerate(range(fy0, fy1)):
        f = k / (fy1 - fy0 - 1); R(fx0, yy, fx1, yy + 1, lerp("#4a555c", "#262d33", f))
    for xx in range(fx0, fx1, 32): R(xx, fy0, xx + 1, fy1 - 3, "#3a444a"); R(xx + 1, fy0, xx + 2, fy1 - 3, "#56626a")
    for yy in range(fy0 + 14, fy1 - 10, 16): R(fx0, yy, fx1, yy + 1, "#323b41")            # juntas horizontales
    for xx in range(fx0 + 8, fx1 - 8, 16): R(xx, fy0 + 12, xx + 8, fy0 + 15, "#1d2328")      # rejillas de ventilacion
    R(fx0, fy0, fx1, fy0 + 2, "#8995a0"); R(fx0, fy1 - 3, fx1, fy1, "#1e2328")
# puerta al Canon (MGS1): compuerta grande en el muro bajo la pasarela norte, a ras de suelo, con marco de aviso
cx0, cx1 = CANYON[0] * A, (CANYON[1] + 1) * A; cy1 = (FACES[0][3] + 1) * A; cy0 = cy1 - 34
R(cx0 - 4, cy0 - 4, cx1 + 4, cy1, "#262d33")
for xx in range(cx0 - 4, cx1 + 4):                                                            # marco con rayas de aviso
    for yy in range(cy0 - 4, cy0):
        d.point((xx, yy), fill=C("#a8913e" if ((xx + yy) // 4) % 2 == 0 else "#1c2026"))
sy1 = cy0 + round((cy1 - cy0) * (1 - GATE / 4))                                             # donde acaba la persiana (sube al abrirse)
if GATE:                                                                                      # por el hueco: oscuro (como las puertas
    for k, yy in enumerate(range(cy0, cy1)):                                                  # del juego), con el suelo de la camara
        R(cx0, yy, cx1, yy + 1, lerp("#101418", "#283036", k / (cy1 - cy0 - 1)))                 # estanca asomando abajo
    R(cx0, cy1 - 7, cx1, cy1, "#3b454a"); R(cx0, cy1 - 7, cx1, cy1 - 6, "#56616a")
    for xx in range(cx0 + 16, cx1, 32): R(xx, cy1 - 6, xx + 1, cy1, "#2f383d")              # (juntas de sus losas)
for k, yy in enumerate(range(cy0, sy1)): R(cx0, yy, cx1, yy + 1, lerp("#5d6873", "#3e4851", (k + cy1 - sy1) / (cy1 - cy0 - 1)))   # compuerta (persiana)
for yy in range(sy1 - 30, sy1 - 1, 5):
    if yy >= cy0: R(cx0 + 2, yy, cx1 - 2, yy + 1, "#2f373e"); R(cx0 + 2, yy + 1, cx1 - 2, yy + 2, "#6d7883")
if sy1 > cy0: R(cx0, sy1 - 3, cx1, sy1, "#20262b")                                          # su canto de abajo
if GATE and sy1 < cy1: R(cx0, sy1, cx1, min(cy1, sy1 + 3), (8, 12, 22, 110))                 # y su sombra en el hueco
R(cx1 + 6, cy0 + 8, cx1 + 12, cy0 + 18, "#26323e"); R(cx1 + 7, cy0 + 10, cx1 + 11, cy0 + 12, "#6fd08a" if GATE else "#e35548")   # lector: verde, abierta
# escaleras (como en el Helipuerto): suben hacia arriba, 4 peldanos por casilla, zancas a los lados
def flight_up(x0, y0, x1, y1, X0=None, X1=None):
    X0, X1, Y0, Y1 = (X0 if X0 is not None else x0 * A), (X1 if X1 is not None else (x1 + 1) * A), y0 * A, (y1 + 1) * A; n = (Y1 - Y0) // 4
    for k in range(n):
        yy = Y0 + k * 4; lit = 1 - k / max(1, n - 1) * 0.35
        sh = lambda c: tuple(int(v * lit) for v in hexc(c))
        R(X0 + 1, yy, X1 - 1, yy + 1, sh("#a6b1c1")); R(X0 + 1, yy + 1, X1 - 1, yy + 2, sh("#c3ccd8"))   # huella con luz y su canto de delante
        R(X0 + 1, yy + 2, X1 - 1, yy + 3, sh("#323a44")); R(X0 + 1, yy + 3, X1 - 1, yy + 4, sh("#4f5965"))   # contrahuella: arriba, en la sombra
                                                                                # del peldano de encima; abajo, algo menos
    R(X1 - 1, Y0, X1, Y1, "#323844")                                            # (a la izquierda, sin canto: llegan a la barandilla)
for s in STAIRS.values(): flight_up(*s, X0=s[0] * A - 7, X1=(s[2] + 1) * A - 2)   # peldanos (13) + barandilla derecha (3): una casilla
def stair_rail_r(x, y0, y1):                                                     # barandilla fina de la escalera por el lado del suelo, dentro
    X0, X1, Y0, Y1 = (x + 1) * A - 3, (x + 1) * A, y0 * A, (y1 + 1) * A          # de la casilla de los peldanos (no se pisa): pasamanos con luz,
    R(X0, Y0, X1, Y1, "#a9b4c3"); R(X0 + 1, Y0, X1, Y1, "#6e7888"); R(X1 - 1, Y0, X1, Y1, "#3a414d")   # su lado en sombra y poste
    R(X0 - 1, Y1 - 5, X1, Y1, "#5d6777"); R(X0 - 1, Y1 - 5, X1, Y1 - 4, "#c3ccd8"); R(X0 - 1, Y1 - 1, X1, Y1, "#3a414d")   # de remate abajo
    R(X0 - 1, Y1, X1 + 1, Y1 + 2, (8, 12, 22, 90))
stair_rail_r(STAIRS["W"][0], STAIRS["W"][1], STAIRS["W"][3])
def stair_rail(x, y0, y1, east):                                                        # barandilla del lado de la escalera que da al suelo:
    X = x * A + (A - 6 if east else 1); Y0, Y1 = y0 * A, (y1 + 1) * A                   # la misma tira que las laterales del 2F, seguida
    R(X, Y0, X + 5, Y1, "#4a5361"); R(X + 1, Y0, X + 3, Y1, "#a9b4c3"); R(X + 3, Y0, X + 4, Y1, "#6e7888")
    R(X + (-1 if east else 5), Y0, X + (0 if east else 6), Y1, (8, 12, 22, 90))
    cx0, cx1 = (X - 1, X + 5) if east else (X - 1, X + 6)                                # (el de la izquierda no tapa los peldanos)
    R(cx0, Y1 - 5, cx1, Y1, "#5d6777"); R(X, Y1 - 5, X + 4, Y1 - 4, "#c3ccd8"); R(cx0, Y1 - 1, cx1, Y1, "#3a414d")   # poste de remate abajo
# (a la izquierda la escalera no lleva barandilla propia: los peldanos llegan hasta la viga de la pasarela)

DUCT_MOUTH = (34, 26)                                                                    # boca del conducto de abajo: muro este, abajo (se ve bien)
dx, dy = DUCT_MOUTH; X, Y = dx * A, dy * A                                               # a ras de suelo, en el canto del muro: marco y hueco oscuro
HY0, HY1 = Y + 4, Y + 17                                                                 # hueco a la altura del cuerpo de Snake gateando (lo que entra en la boca)
R(X, HY0 - 2, X + 12, HY1 + 2, "#6f7a8a"); R(X, HY0 - 2, X + 12, HY0 - 1, "#9aa5b4")             # marco: arriba con luz,
R(X, HY1, X + 12, HY1 + 2, "#566170"); R(X, HY1 + 1, X + 12, HY1 + 2, "#3d4652")                  # abajo el labio (en sombra)
R(X, HY0, X + 10, HY1, "#0d1116"); R(X, HY0, X + 10, HY0 + 3, "#1b2129")                          # hueco oscuro
R(X - 6, HY1 + 1, X, HY1 + 3, (8, 12, 22, 90))
# tanque M1 (MGS1) visto en 3/4: cadenas a los lados, casco con el glacis delante (al sur) y torreta en cuna con el canon
def draw_tank(tx, ty, tw, th):
  X0, Y0, X1, Y1 = tx * A + 1, ty * A - 10, (tx + tw) * A - 1, (ty + th) * A - 1
  TW = 14                                                                                     # ancho de cada cadena
  for cx0 in (X0, X1 - TW):                                                                   # cadenas: guardabarros arriba (con luz), cadena en sombra
      R(cx0, Y0, cx0 + TW, Y1, "#2c2f24"); R(cx0, Y0, cx0 + TW, Y0 + 3, "#5a5f47")
      R(cx0 + 1, Y0 + 3, cx0 + TW - 1, Y1 - 14, "#4f543d"); R(cx0 + 1, Y0 + 3, cx0 + TW - 1, Y0 + 5, "#6e7356")   # faldon (tapa de la cadena)
      for yy in range(Y0 + 12, Y1 - 16, 6): R(cx0 + 2, yy, cx0 + TW - 2, yy + 1, "#444935")
      for yy in range(Y1 - 14, Y1 - 1, 3): R(cx0 + 1, yy, cx0 + TW - 1, yy + 1, "#4a4d3c")   # eslabones a la vista delante
      R(cx0, Y1 - 2, cx0 + TW, Y1, "#1f2119")
  HX0, HX1 = X0 + TW, X1 - TW; GL = Y1 - 22                                                    # casco entre las cadenas; glacis desde GL
  for k, yy in enumerate(range(Y0, GL)):                                                       # techo del casco (con luz, mas claro arriba)
      R(HX0, yy, HX1, yy + 1, lerp("#7a7f5f", "#6a6f52", k / (GL - Y0)))
  for k, yy in enumerate(range(GL, Y1)):                                                       # por debajo del glacis, el casco (costados en sombra):
      R(HX0, yy, HX1, yy + 1, lerp("#474c38", "#2f3326", k / (Y1 - GL)))                       # sin huecos a los lados de la plancha ni de la proa
  for k, yy in enumerate(range(GL, Y1 - 6)):                                                   # glacis: plancha inclinada, a media luz
      R(HX0 + k // 4, yy, HX1 - k // 4, yy + 1, lerp("#868b6a", "#5d6249", k / (Y1 - 6 - GL)))
  R(HX0 + 4, Y1 - 6, HX1 - 4, Y1, "#3a3e2d")                                                   # proa en sombra
  R(HX0, GL, HX1, GL + 1, "#a3a884")                                                           # canto iluminado
  for lx in (HX0 + 8, HX1 - 12): R(lx, Y1 - 10, lx + 4, Y1 - 7, "#d9d2a0")                       # faros
  R(HX0, Y0, HX1, Y0 + 2, "#959a77")
  tcx = (HX0 + HX1) // 2; TY0, TY1 = Y0 + 8, Y0 + 40                                           # torreta en cuna (M1)
  d.polygon([(tcx - 20, TY0), (tcx + 20, TY0), (tcx + 24, TY0 + 18), (tcx + 16, TY1), (tcx - 16, TY1), (tcx - 24, TY0 + 18)], fill=C("#646a4c"), outline=C("#2f3226"))
  d.polygon([(tcx - 18, TY0 + 1), (tcx + 18, TY0 + 1), (tcx + 22, TY0 + 17), (tcx - 22, TY0 + 17)], fill=C("#80866a"))   # techo de la torreta (con luz)
  R(tcx - 22, TY0 + 17, tcx + 22, TY0 + 18, "#a3a884")
  d.ellipse((tcx - 14, TY0 + 4, tcx - 4, TY0 + 10), fill=C("#5a5f47"), outline=C("#3a3e2d")); d.ellipse((tcx + 4, TY0 + 5, tcx + 12, TY0 + 10), fill=C("#5a5f47"), outline=C("#3a3e2d"))   # escotillas
  R(tcx + 14, TY0 + 2, tcx + 16, TY0 + 9, "#3a3e2d")                                           # antena
  R(tcx - 3, TY1 - 2, tcx + 3, Y1 - 3, "#4b5039"); R(tcx - 3, TY1 - 2, tcx - 1, Y1 - 3, "#767b5c"); R(tcx + 2, TY1 - 2, tcx + 3, Y1 - 3, "#33372a")   # canon hacia el sur
  R(tcx - 4, Y1 - 7, tcx + 4, Y1 - 2, "#3a3e2d"); R(tcx - 4, Y1 - 7, tcx + 4, Y1 - 6, "#6e7356")   # bocacha
  d.rectangle((X0, Y0, X1 - 1, Y1 - 1), outline=C("#24271d"))

for t_ in TANKS: draw_tank(*t_)
# cajas de madera apiladas (MGS1): 4, dos de fondo y dos de alto, en una columna. Arriba las dos tapas de tablas (la de
# atras algo mas oscura) con su rotulo; delante, los frentes de listones de las dos de abajo (marco, aspa y huecos oscuros)
kx, ky, kw, kh = CRATES; CW, FH, LH = 30, 17, 11                                                # ancho, alto de frente, fondo de tapa
X0 = kx * A + (kw * A - CW) // 2; X1 = X0 + CW; Y1 = (ky + kh) * A - 1; FT = Y1 - 2 * FH; Y0 = FT - 2 * LH
for n, (ya, base, line) in enumerate(((Y0, "#ad8c58", "#8c6d42"), (Y0 + LH, "#c4a06c", "#a4844f"))):   # tapas
    R(X0, ya, X1, ya + LH, base)
    for yy in range(ya + 2, ya + LH - 1, 3): R(X0 + 1, yy, X1 - 1, yy + 1, line)                   # tablas
    R(X0 + 9, ya + 4, X1 - 9, ya + 6, "#4a3820"); R(X0 + 11, ya + 7, X1 - 11, ya + 8, "#5e4729")      # rotulo
R(X0, Y0 + LH - 1, X1, Y0 + LH, "#5e4729"); R(X0, Y0 + LH, X1, Y0 + LH + 1, "#d6b57f")            # junta entre tapas
R(X0, FT, X1, FT + 2, "#e0c08a")                                                               # canto iluminado
for r_ in range(2):                                                                            # frentes de listones
    by0, by1 = FT + 2 + r_ * FH - (2 if r_ else 0), FT + (r_ + 1) * FH
    R(X0, by0, X1, by1, "#3a3226")                                                             # dentro, en sombra
    for k, yy in enumerate(range(by0, by1)):                                                   # listones verticales (mas oscuros abajo)
        c = lerp("#b48d55", "#8c6a3c", k / max(1, by1 - by0 - 1))
        for sx in (X0 + 2, X0 + 9, X0 + 16, X0 + 23): R(sx, yy, sx + 4, yy + 1, c)
    d.line((X0 + 3, by1 - 3, X1 - 4, by0 + 2), fill=C("#c49a5a"), width=2)                      # aspa
    R(X0, by0, X1, by0 + 2, "#c49a5a"); R(X0, by1 - 2, X1, by1, "#7a5d39")                      # marco
    R(X0, by0, X0 + 2, by1, "#b08a52"); R(X1 - 2, by0, X1, by1, "#7a5d39")
d.rectangle((X0, Y0, X1 - 1, Y1 - 1), outline=C("#3e2f1b"))
R(X0 + 1, Y1, X1 + 1, Y1 + 5, (8, 12, 22, 105)); R(X1, FT + 4, X1 + 2, Y1, (8, 12, 22, 70))  # su sombra, a su medida
for k in range(A + 8):                                                                        # dentro del hueco, entre columnas y bajo el muro: en sombra
    R(13 * A, 5 * A + k, 17 * A, 5 * A + k + 1, (8, 12, 22, int(130 * (1 - k / (A + 8)) ** 1.2)))
wall_base = [x for x in range(2, 34) if floor_walk(x, 6) and (x, 6) not in ALCOVE and (x, 5) not in FLOOR]
for x in wall_base:                                                                            # sombra del muro norte al pie
    R(x * A, 6 * A, (x + 1) * A, 6 * A + 5, (8, 12, 22, 100)); R(x * A, 6 * A + 5, (x + 1) * A, 6 * A + 7, (8, 12, 22, 45))
for (a_, b_) in LIFT_COLS:                                                                    # sombra de las columnas (altas) al suelo
    X0, X1 = a_ * A + (2 if a_ < LIFT[0] else 0), (b_ + 1) * A - (0 if a_ < LIFT[0] else 2)
    R(X0, 7 * A, X1 + 1, 7 * A + 9, (8, 12, 22, 105)); R(X0, 7 * A + 9, X1 + 1, 7 * A + 12, (8, 12, 22, 50))
# pilares bajo la pasarela sur: de la viga al suelo (2 alturas), viga de celosia con luz a la izquierda
for x in sorted({x for x, _ in PILLARS}):
    X, Y0, Y1 = x * A + 2, (GIRDER_Y - 1) * A, (GIRDER_Y + 2) * A               # desde el centro de la pasarela (se ve por la rejilla) al suelo
    R(X, Y0, X + 12, Y1, "#3e484f"); R(X, Y0, X + 3, Y1, "#6d7a82"); R(X + 9, Y0, X + 12, Y1, "#262d33")
    for yy in range(Y0 + 2, Y1 - 6, 8): d.line((X + 3, yy, X + 9, yy + 6), fill=C("#56626a")); d.line((X + 9, yy, X + 3, yy + 6), fill=C("#2f373d"))
    R(X - 2, Y1 - 4, X + 14, Y1, "#2a3137"); R(X - 2, Y1 - 4, X + 14, Y1 - 3, "#5a666e")                   # zapata
    R(X - 1, Y1, X + 15, Y1 + 3, (8, 12, 22, 90))
OBJ = np.asarray(obj)

# =============================== 2F: REJILLA, BARANDILLAS Y PUENTES (capa 3) ===============================
upimg = Image.new("RGBA", (AW, AH), (0, 0, 0, 0)); ud = ImageDraw.Draw(upimg)
def U(x0, y0, x1, y1, c): R(x0, y0, x1, y1, c, upimg)
for (x, y) in UPPER:                                                             # rejilla de la pasarela (como la del Helipuerto)
    X, Y = x * A, y * A
    U(X, Y, X + A, Y + A, "#56606c")                                            # el 2F, mas cerca de la luz: mas claro que el suelo
    for xx in range(X + 1, X + A, 3):
        if (x, y) not in SOLID: ud.rectangle((xx, Y + 1, xx, Y + A - 2), fill=(0, 0, 0, 0))   # en los puentes, huecos de verdad: se ve lo de debajo
        else: U(xx, Y + 1, xx + 1, Y + A - 1, "#444c58")
    if (x, y - 1) not in UPPER: U(X, Y, X + A, Y + 4, (8, 12, 22, 110))         # sombra del muro de detras
    if (x - 1, y) not in UPPER: U(X, Y, X + 2, Y + A - (7 if (x - 1, y + 1) in UPPER else 0), "#6a7482")   # cantos laterales (luz a la izquierda; acaba tras la barandilla de la esquina)
    if (x + 1, y) not in UPPER: U(X + A - 2, Y, X + A, Y + A, "#2f3540")
for (x, y) in DECKS:                                                             # puente: viga del canto que da al Hangar (lado oeste) y su sombra
    if (x - 1, y) not in UPPER and (x - 1, y) in FLOOR:
        X, Y = x * A, y * A
        Ye = Y + A - (7 if (x - 1, y + 1) in UPPER else 0)                      # (acaba detras de la barandilla de la esquina)
        U(X, Y, X + 4, Ye, "#3c464d"); U(X, Y, X + 1, Ye, "#7c8892"); U(X + 3, Y, X + 4, Ye, "#22282d")
for (x, y) in DECKS:                                                             # puente: viga del canto este (pasarela oeste)
    if (x + 1, y) not in UPPER and (x + 1, y) in FLOOR and (x + 1, y) not in STAIR_CELLS:
        X, Y = (x + 1) * A - 4, y * A
        U(X, Y, X + 4, Y + A, "#3c464d"); U(X, Y, X + 1, Y + A, "#7c8892"); U(X + 3, Y, X + 4, Y + A, "#22282d")
for (x, y) in DECKS:                                                             # puente: canto inferior (viga) en sombra
    if (x, y + 1) not in UPPER and (x, y + 1) not in STAIR_CELLS and (x, y) not in LAND_W:   # (el descanso: ligero, sin viga)
        X, Y = x * A, (y + 1) * A                                               # canto de la chapa (fino: sin viga que cruce)
        U(X, Y, X + A, Y + 3, "#3c464d"); U(X, Y, X + A, Y + 1, "#7c8892"); U(X, Y + 2, X + A, Y + 3, "#22282d")
crate_img = Image.new("RGBA", (AW, AH), (0, 0, 0, 0))                            # la tapa que asoma por arriba va aparte, con prioridad
for (x, y, w, h) in NCRATES:                                                     # cajas metalicas (para esconderse): tapa con luz, frente en sombra
    X0, Y0, X1, Y1 = x * A + 1, y * A - 22, (x + w) * A - 1, (y + h) * A - 1
    top = Y0 + 14
    U(X0, Y0, X1, top, "#7d8a86"); U(X0 + 2, Y0 + 2, X1 - 2, top - 2, "#93a09c"); U(X0, top, X1, top + 2, "#b3c0bc")
    for k, yy in enumerate(range(top + 2, Y1)): U(X0, yy, X1, yy + 1, lerp("#5b6764", "#3c4644", k / max(1, Y1 - top - 3)))
    for xx in range(X0 + 3, X1 - 2, 4): U(xx, top + 3, xx + 1, Y1 - 2, (30, 36, 35, 80))
    U(X0, Y1 - 2, X1, Y1, "#2a3130"); ud.rectangle((X0, Y0, X1 - 1, Y1 - 1), outline=hexc("#252b2a") + (255,))
    U(X0, Y1, X1, Y1 + 3, (8, 12, 22, 100))
RL, RM, RD, RP = "#a9b4c3", "#6e7888", "#3a414d", "#5d6777"                   # mismo acero que la barandilla del Helipuerto
OPEN = set()                                                                    # bordes por los que se pasa: escaleras, puertas
for k, (x0, y0, x1, y1) in STAIRS.items():
    for x in range(x0, x1 + 1): OPEN.add(((x, y0 - 1), 2))                      # la pasarela de encima de la escalera
OPEN |= {((x, 5), 8) for x in range(DOOR1[0], DOOR1[1] + 1)} | {((x, 5), 8) for x in range(DOOR2[0], DOOR2[1] + 1)}   # puertas 1 y 2
EDGES = {}                                                                      # (x, y) -> direcciones bloqueadas (2, 4, 6, 8)
for (x, y) in UPPER:
    e = set()
    for dd, (dx, dy) in ((2, (0, 1)), (4, (-1, 0)), (6, (1, 0)), (8, (0, -1))):
        if (x + dx, y + dy) not in UPPER and ((x, y), dd) not in OPEN: e.add(dd)
    EDGES[(x, y)] = e
# barandillas: los tramos se juntan en tiras seguidas (sin cortes entre casillas) y las esquinas empalman: el lateral
# baja (o sube) hasta el pasamanos del tramo de frente, y este se alarga por encima hasta cubrir el lateral
frontimg = Image.new("RGBA", (AW, AH), (0, 0, 0, 0))                          # barandilla delantera: aparte, tapa a quien va por la pasarela
def UF(x0, y0, x1, y1, c): R(x0, y0, x1, y1, c, frontimg)
def rail_h_px(x0, x1, Yb, top):                                                 # de frente: bordillo, postes y pasamanos (top: borde de atras)
    P = U if top else UF
    P(x0, Yb - 4, x1, Yb, "#4a5361"); P(x0, Yb - 5, x1, Yb - 4, "#8d98a8")
    P(x0, Yb - 13, x1, Yb - 11, RL); P(x0, Yb - 11, x1, Yb - 10, RD); P(x0, Yb - 8, x1, Yb - 7, RM)
    for px in range(x0, x1 - 1):
        if px % 8 == 3 and x0 + 6 <= px <= x1 - 10: P(px, Yb - 11, px + 2, Yb - 5, RP); P(px, Yb - 11, px + 1, Yb - 5, "#8d98a8")   # (sin postes pegados a esquinas ni extremos)
def rail_v_px(X, y0, y1, east, cap_top, cap_bot, kerb_end=None, U=U, shadow=True):   # lateral visto en 3/4: una tira continua (bordillo + pasamanos)
    yk = kerb_end or y1
    U(X, y0, X + 5, yk, "#4a5361")                                              # bordillo
    U(X + 1, y0, X + 3, y1, RL); U(X + 3, y0, X + 4, y1, RM)                    # pasamanos (luz arriba-izquierda)
    if shadow: U(X + (5 if not east else -1), y0, X + (6 if not east else 0), yk, (8, 12, 22, 90))   # sombra hacia fuera
    for cap, yy in ((cap_top, y0), (cap_bot, yk - 5)):                          # poste de remate solo en los extremos sueltos
        if cap: U(X - 1, yy, X + 6, yy + 5, RP); U(X, yy, X + 4, yy + 1, "#c3ccd8"); U(X - 1, yy + 4, X + 6, yy + 5, RD)
RAILV = set()                                                                   # casillas con barandilla lateral: no se pisan (no se pega uno a ella)
HRUNS, VRUNS = [], []
for top in (False, True):                                                       # tramos de frente, juntados por filas
    cells = sorted((y, x) for (x, y), e in EDGES.items()
                   if (not top and 2 in e) or (top and 8 in e and (x, y - 1) in FLOOR and (x, y - 1) not in UPPER))
    for y, x in cells:
        Yb = y * A + (6 if top else A)
        if HRUNS and HRUNS[-1]["Yb"] == Yb and HRUNS[-1]["top"] == top and HRUNS[-1]["x1"] == x * A: HRUNS[-1]["x1"] += A
        else: HRUNS.append({"Yb": Yb, "top": top, "x0": x * A, "x1": (x + 1) * A})
for dd, sx, east in ((4, -1, False), (6, 1, True)):                             # tramos laterales, juntados por columnas
    side = lambda x, y: dd in EDGES.get((x, y), ()) and ((x + sx, y) in FLOOR or (x + sx, y) in FACE_N) and (x + sx, y) not in UPPER
    for (x, y) in sorted(c for c in EDGES if side(*c)):
        if (x, y + 1) not in STAIR_CELLS: RAILV.add((x, y))                     # (el descanso de la escalera si se pisa)
        solid = (x, y) not in DECKS and (x + sx, y) in FLOOR and (x + sx, y) not in FACE_N and (x + sx, y) not in STAIR_CELLS   # maciza junto al suelo: en el borde
        X = x * A + ((A - 6 if east else 1) if solid else (1 if east else A - 6))   # si no, por dentro: pegada a quien va por ella
        if solid: RAILV.discard((x, y))
        if VRUNS and VRUNS[-1]["X"] == X and VRUNS[-1]["y1"] == y * A: VRUNS[-1]["y1"] += A
        else:
            y0 = y                                                              # sigue hacia arriba por el borde junto al muro hasta la pared
            while dd in EDGES.get((x, y0 - 1), ()) and (x + sx, y0 - 1) not in FLOOR and (x + sx, y0 - 1) not in UPPER:
                y0 -= 1
                if not solid: RAILV.add((x, y0))
            VRUNS.append({"X": X, "east": east, "y0": y0 * A, "y1": (y + 1) * A, "cx": x, "solid": solid})
for v in VRUNS:                                                                 # la casilla de la barandilla: solo la tira de dentro es
    if v["solid"]: continue                                                     # (en las macizas, toda la casilla es pasarela)
    for y in range(v["y0"] // A, v["y1"] // A):                                 # pasarela (barandilla + viga); el resto, aire: se ve debajo
        x = v["cx"]; Y = y * A
        if v["east"]:
            cut = 10
            ud.rectangle((x * A + cut, Y, (x + 1) * A - 1, Y + A - 1), fill=(0, 0, 0, 0)); gx = x * A + 7
        else:
            ud.rectangle((x * A, Y, (x + 1) * A - 11, Y + A - 1), fill=(0, 0, 0, 0)); gx = (x + 1) * A - 10
        n = (x + (1 if v["east"] else -1), y)
        if (x, y) not in FLOOR and n not in FLOOR and n not in FACE_N:            # junto al muro del fondo: sigue el muro
            sl = WALL[Y:Y + A, (x * A - 6):(x * A)] if not v["east"] else WALL[Y:Y + A, (x + 1) * A:(x + 1) * A + 6]
            upimg.paste(Image.fromarray(np.ascontiguousarray(sl)), (x * A if not v["east"] else x * A + 10, Y))
        U(gx, Y, gx + 3, Y + A, "#3c464d"); U(gx + (2 if v["east"] else 0), Y, gx + (3 if v["east"] else 1), Y + A, "#22282d")
        U(gx + (0 if v["east"] else 2), Y, gx + (1 if v["east"] else 3), Y + A, "#7c8892")
def corner(v, yy):                                                              # tramo de frente que toca este extremo del lateral
    for h in HRUNS:
        if abs(h["Yb"] - yy) <= 10 and h["x0"] - 12 <= v["X"] + 5 and h["x1"] + 12 >= v["X"]: return h   # (la barandilla va por dentro de su casilla)
for v in VRUNS:
    ht, hb = corner(v, v["y0"]), corner(v, v["y1"])
    y0 = ht["Yb"] if ht else v["y0"]                                            # (el trozo de la esquina se pinta aparte, sin sombra)
    y1, yk = (hb["Yb"] - 11, hb["Yb"] - 5) if hb else (v["y1"], v["y1"])
    for h in (ht, hb):
        if h:                                                                   # el tramo de frente acaba justo en el canto del lateral
            if abs(h["x0"] - v["X"]) <= abs(h["x1"] - v["X"] - 5): h["x0"] = v["X"]   # (el extremo del tramo mas cercano)
            else: h["x1"] = v["X"] + 5
    stair = (v["cx"], v["y1"] // A) in STAIR_CELLS                              # sigue por la barandilla de la escalera
    if y1 - y0 < 8: continue                                                    # tramo que no llega a asomar sobre el pasamanos: solo la esquina
    rail_v_px(v["X"], y0, y1, v["east"], not ht and v["y0"] // A > 0 and (v["cx"], v["y0"] // A - 1) in FLOOR, not hb and not stair, yk)
def corner_fix(P, X, Yb, kind, side):                                          # remate de la esquina en L (X: columna del lateral)
    KD, KL = "#4a5361", "#8d98a8"; outer = X if side == "r" else X + 4; inner = X + 4 if side == "r" else X
    if kind == "top":                                                           # el lateral baja desde el tramo de atras (y va delante)
        P(outer, Yb - 13, outer + 1, Yb, KD); P(inner, Yb - 11, inner + 1, Yb - 5, KD)      # contorno del poste de la esquina (fuera, recto)
        P(inner, Yb - 11, inner + 1, Yb - 10, RD); P(inner, Yb - 8, inner + 1, Yb - 7, RM)   # los travesanos llegan hasta el poste
        if side == "r": P(X + 3, Yb - 13, X + 5, Yb - 11, RL)                   # el pasamanos dobla sin costura
        else: P(X, Yb - 13, X + 1, Yb - 11, RL)
        P(inner, Yb - 5, inner + 1, Yb - 4, KL); P(inner, Yb - 4, inner + 1, Yb, KD)   # el bordillo llega hasta el poste
    else:                                                                       # el lateral llega desde atras al tramo de delante
        P(outer, Yb - 13, outer + 1, Yb, KD)                                    # canto de fuera seguido hasta abajo
        P(X + 1, Yb - 11, X + 3, Yb - 5, RL); P(X + 3, Yb - 11, X + 4, Yb - 5, RM)   # poste de la esquina hasta el bordillo
        if side == "l": P(X + 3, Yb - 13, X + 4, Yb - 11, RM); P(X + 3, Yb - 5, X + 4, Yb - 4, RM)   # el lado en sombra del lateral sigue de arriba abajo
LANDING_RUN = None
for h in HRUNS:
    if not h["top"] and h["Yb"] == STAIRS["W"][1] * A and h["x0"] // A == STAIRS["W"][0] + 1:
        h["x0"] = (STAIRS["W"][0] + 1) * A - 3; LX = h["x1"] // A * A - 6; h["x1"] = LX + 5; LANDING_RUN = h   # (acaba en su lateral derecho)
for h in HRUNS: rail_h_px(h["x0"], h["x1"], h["Yb"], h["top"])
if LANDING_RUN:                                                                 # el descanso queda al aire por la derecha: barandilla que
    Yb = LANDING_RUN["Yb"]                                                      # sube por ese lado hasta el muro (L invertida con la de delante)
    rail_v_px(LX, Yb - A, Yb - 11, True, False, False, Yb - 5)
    corner_fix(UF, LX, Yb, "bot", "l")
for h in HRUNS:                                                                 # el frente del descanso dobla en L y baja por la escalera:
    if h is not LANDING_RUN: continue                                           # (la barandilla fina de la escalera, stair_rail_r)
    X = (STAIRS["W"][0] + 1) * A - 3; Yb = h["Yb"]
    UF(X, Yb - 13, X + 3, Yb, "#a9b4c3"); UF(X + 1, Yb - 11, X + 3, Yb, "#6e7888"); UF(X + 2, Yb - 11, X + 3, Yb, "#3a414d")
for v in VRUNS:                                                                 # esquinas de arriba: el lateral (que esta delante) arranca
    for kind, h in (("top", corner(v, v["y0"])), ("bot", corner(v, v["y1"]))):  # del pasamanos, por encima del tramo de frente
        if not h: continue
        P = U if h["top"] else UF; side = "r" if h["x0"] == v["X"] else "l"
        if kind == "top": rail_v_px(v["X"], h["Yb"] - 13, h["Yb"], v["east"], False, False, None, P, False)
        corner_fix(P, v["X"], h["Yb"], kind, side)
UPI = np.asarray(upimg); FRONT = np.asarray(frontimg)
for (x, y, w, h) in NCRATES:                                                     # lo que asoma por encima de su fila, copiado tal cual
    box = (x * A, y * A - 22, (x + w) * A, y * A); crate_img.paste(upimg.crop(box), box[:2])
CRATE_TOP = np.asarray(crate_img)

# =============================== CORTAR EN BLOQUES ===============================
tiles, attrs, index = [], [], {}
def add(t, at):
    if t.shape[2] == 3: t = np.dstack([t, np.full((A, A), 255, np.uint8)])
    if not t[..., 3].any(): return -1
    k = (t.tobytes(), tuple(at))
    if k not in index: index[k] = len(tiles); tiles.append(t); attrs.append(tuple(at))
    return index[k]
BIT = {2: 1, 4: 2, 6: 4, 8: 8}
HIGH = {(x, ty - 1) for tx, ty, tw, th in TANKS for x in range(tx, tx + tw)} | {(x, CRATES[1] - k) for x in range(CRATES[0], CRATES[0] + CRATES[2]) for k in (1, 2)}
layers = [[[-1] * W for _ in range(H)] for _ in range(3)]
base = G.copy(); wm = WALL[..., 3] > 0; base[wm] = WALL[..., :3][wm]
# prioridad de los puentes: el personaje (z = fila*32 + 63) queda tapado por una casilla de la fila t si t + prioridad >
# su fila, asi que el puente y lo que asoma encima van a 2 (tapan cabeza y cuerpo) y la viga de abajo a 1 (delante, no)
for y in range(H):
    for x in range(W):
        walk = floor_walk(x, y) or (x, y) in STAIR_CELLS
        layers[0][y][x] = add(base[y * A:(y + 1) * A, x * A:(x + 1) * A], (0 if walk else 15, 0, 0))
        t = OBJ[y * A:(y + 1) * A, x * A:(x + 1) * A]
        ct = CRATE_TOP[y * A:(y + 1) * A, x * A:(x + 1) * A]
        if ct[..., 3].any() and (x, y) not in NCRATE_CELLS:                     # tapa de las cajas del 2F: tapa a quien pasa detras
            ct = ct.copy(); ct[(ct[..., 3] == 0)] = 0
            layers[1][y][x] = add(ct, (0, 1, 0)); t = t * 0
        if t[..., 3].any():
            pr = 1 if (x, y) in HIGH and (x, y) not in BLOCK_OBJ else 0
            if (x, y) in STAIR_CELLS:                                           # escaleras: no se sale por los lados
                layers[1][y][x] = add(t, (BIT[4] | BIT[6], 0, 0))
            else: layers[1][y][x] = add(t, (0 if walk else 15, pr, 0))
        t = UPI[y * A:(y + 1) * A, x * A:(x + 1) * A]
        if (x, y) in UPPER:
            bits = 15 if (x, y) in NCRATE_CELLS or (x, y) in RAILV else sum(BIT[dd] for dd in EDGES[(x, y)])
            layers[2][y][x] = add(t, (bits, 2 if (x, y) in DECKS or (x, y + 1) in DECKS else 0, BRIDGE))
        elif t[..., 3].any():                                                   # viga bajo el puente: tambien Bridge (se pasa por debajo)
            layers[2][y][x] = add(t, (15, 2 if (x, y + 1) in DECKS else 1, BRIDGE))   # (barandilla que asoma encima: tapa la cabeza)

# el muro norte es la pared de abajo de los almacenes (encima, en el mismo mapa: hangar_full.py, cuya fila 0 es su suelo):
# desde dentro se pasa pegado a el (filas 1-3, tapado: prioridad 2) y solo bloquea su pie (fila 4). En las puertas, ademas,
# el hueco (filas 3-4) se cruza andando y se ve (sin prioridad).
ROOM_X = list(range(1, 11)) + list(range(23, 35))                               # bajo el suelo de cada almacen
for x in ROOM_X:
    for y in range(1, 5):
        hole = x in DOOR_COLS and y >= 3
        if y == 4 and not hole: continue                                        # el pie del muro
        t = base[y * A:(y + 1) * A, x * A:(x + 1) * A]
        layers[0][y][x] = add(t, (0, 0, 0))
        if not hole:
            o = layers[1][y][x]
            if o >= 0:                                                          # (la tapa de la caja de la pasarela asoma aqui: va encima)
                ot = tiles[o]; al = ot[..., 3:4] / 255.0; t = t.copy()
                t[..., :3] = (ot[..., :3] * al + t[..., :3] * (1 - al)).astype(np.uint8)
            layers[1][y][x] = add(t, (0, 2, 0))

for y in range(H):                                                              # barandilla delantera del 2F: capa 2, prioridad 3 (por
    for x in range(W):                                                          # encima de la pasarela, que en modo puente va a z 0, y de
        f = FRONT[y * A:(y + 1) * A, x * A:(x + 1) * A]                         # quien pasa por debajo); se pisa lo de debajo (paso 0)
        if not f[..., 3].any(): continue
        o = layers[1][y][x]
        if o >= 0:                                                              # lo que haya en la capa 2 (suelo bajo el puente) baja a la 1
            assert attrs[o][1] == 0, ("capa 2 con prioridad", x, y)
            g, t = tiles[layers[0][y][x]], tiles[o]; al = t[..., 3:4] / 255.0
            m = g.copy(); m[..., :3] = (t[..., :3] * al + g[..., :3] * (1 - al)).astype(np.uint8)
            layers[0][y][x] = add(m, (attrs[layers[0][y][x]][0] | attrs[o][0], 0, attrs[layers[0][y][x]][2]))
        layers[1][y][x] = add(f, (0, 3 if (x, y) in DECKS else 1, 0))           # (en el 2F macizo basta 1: no tapa a quien va delante)

# =============================== GUARDAR ===============================
cols = 8; rows = (len(tiles) + cols - 1) // cols
ts = Image.new("RGBA", (cols * A, rows * A), (0, 0, 0, 0))
for i, t in enumerate(tiles): ts.paste(Image.fromarray(t, "RGBA"), ((i % cols) * A, (i // cols) * A))
ts.resize((ts.width * 2, ts.height * 2), Image.NEAREST).save(OUT + f"Shadow Moses Hangar Blocks{SUF}.png")
json.dump({"w": W, "h": H, "layers": layers, "attrs": attrs, "tiles": len(tiles), "tileset": f"Shadow Moses Hangar Blocks{SUF}"}, open(OUT + f"hangar{SUF}_blocks.json", "w"))
POINTS = {"upper": sorted(UPPER - DECKS), "arrive": sorted(UPPER), "stairs_top": [(x, s[1]) for s in STAIRS.values() for x in range(s[0], s[2] + 1)],
          "stairs_bottom": [(x, s[3]) for s in STAIRS.values() for x in range(s[0], s[2] + 1)],
          "lift": [(x, 4) for x in range(LIFT[0] + 1, LIFT[1])], "canyon": [(x, FACES[0][3]) for x in range(CANYON[0], CANYON[1] + 1)],
          "door1": [(x, 4) for x in range(DOOR1[0], DOOR1[1] + 1)], "door2": [(x, 4) for x in range(DOOR2[0], DOOR2[1] + 1)], "cameras": CAMERAS, "duct_drop": (LADDER[0], 5), "ladder": [(x, 4) for x in range(LADDER[0], LADDER[1] + 1)], "duct_exit": (DUCT_MOUTH[0] - 1, DUCT_MOUTH[1]), "duct_exit_wall": DUCT_MOUTH}
if not NOTANK: json.dump(POINTS, open(OUT + "hangar_points.json", "w"))
prev = np.zeros((AH, AW, 4), np.uint8); prev[..., 3] = 255
for pri in range(6):                                                            # por prioridad, como en el juego (bajo el puente)
    for li in range(3):
        for y in range(H):
            for x in range(W):
                v = layers[li][y][x]
                if v < 0 or attrs[v][1] != pri: continue
                t = tiles[v]; dst = prev[y * A:(y + 1) * A, x * A:(x + 1) * A]; al = t[..., 3:4] / 255.0
                dst[..., :3] = (t[..., :3] * al + dst[..., :3] * (1 - al)).astype(np.uint8)
Image.fromarray(prev).resize((AW * 2, AH * 2), Image.NEAREST).save(OUT + f"hangar_preview{SUF}.png")
print(f"hangar con bloques: {len(tiles)} tiles")
