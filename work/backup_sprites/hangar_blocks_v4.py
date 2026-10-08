#!/usr/bin/env python3
"""Hangar de tanques 1F (MGS1) con BLOQUES, plano work/capturas/hangar_plano_v2.png (tools/hangar_plan.py).
Dos niveles: el suelo y el anillo de pasarelas 2F. Todas las superficies del 2F llevan la etiqueta Bridge: desde el
suelo son muro; con pbBridgeOn (escaleras, llegada desde el conducto, puertas) se pisan, y sus barandillas son bordes
que no se cruzan. La pasarela sur y el tramo este son puentes de verdad (prioridad): por debajo se pasa andando.
  capa 1: suelo (losas, marcas, plataforma giratoria) y muros
  capa 2: objetos (tanque, cajas, grua, pilares, sombras) y escaleras / caras de las pasarelas
  capa 3: superficies del 2F (rejilla + barandillas), etiqueta Bridge
Salida en work/blocks/: tileset, hangar_blocks.json, hangar_points.json y vista previa. Uso: python3 tools/blocks/hangar_blocks.py"""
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
def ramp(*hs): return np.array([hexc(h) for h in hs], dtype=np.uint8)
def periodic(n, seed, sig):
    r = rng(seed); v = sum(ndimage.gaussian_filter(r.random((n, n)), s, mode="wrap") * w for s, w in sig)
    return (v - v.min()) / (v.max() - v.min() + 1e-9)
def rect_cells(x0, y0, x1, y1): return {(x, y) for x in range(x0, x1 + 1) for y in range(y0, y1 + 1)}

# =============================== PLANO ===============================
FLOOR = rect_cells(2, 6, 33, 27)                                                # suelo 1F (debajo de todo)
CAT_W, CAT_N, LAND_W = rect_cells(2, 6, 4, 21), rect_cells(22, 5, 33, 6), rect_cells(5, 6, 6, 6)   # la norte: pasillo de 2 de fondo
BALCONY = rect_cells(29, 7, 30, 10)                                             # balcon para asomarse, a la derecha, delante de la puerta 2
CAT_E = rect_cells(31, 7, 33, 15) | rect_cells(31, 18, 33, 21)
DECK_S, DECK_E = rect_cells(2, 22, 33, 23), rect_cells(31, 16, 33, 17)          # puentes: se pasa por debajo
UPPER = CAT_W | CAT_N | LAND_W | CAT_E | DECK_S | DECK_E | BALCONY               # todo el 2F
DECKS = DECK_S | DECK_E
HT = 3                                                                          # alto del 2F (casillas): caras, pilares y escaleras
FACES = [(22, 7, 28, 9), (29, 11, 30, 13)]                                       # caras (muros) de la pasarela norte y del balcon
FACE_N = set().union(*(rect_cells(*f) for f in FACES))
STAIRS = {"W": (5, 7, 6, 9)}                                                                                  # x0, y0 (arriba), x1, y1 (abajo): suben hacia arriba, HT filas
STAIR_CELLS = set().union(*(rect_cells(*s) for s in STAIRS.values()))
GIRDER_Y = 24                                                                   # viga bajo el canto sur de la pasarela sur
PILLARS = [(x, y) for x in (8, 14, 21, 27) for y in range(24, 24 + HT)]         # pilares bajo la pasarela sur (HT alturas; bloquean abajo)
TANK, CRATES, CRANE = (8, 13, 5, 5), (15, 14, 3, 3), (23, 16, 3, 4)             # x, y, ancho, alto
TURN = (24.5, 18.5, 3.2)                                                        # plataforma giratoria: centro y radio (casillas)
LIFT = (7, 10)                                                                  # ascensor (x0..x1 con su marco, al pie del muro norte; hojas en 8-9)
CANYON = (13, 16)                                                               # puerta al Canon: a nivel del suelo, a la derecha del ascensor, tan ancha como el
LADDER = (26, 27)                                                               # escalerilla que sube al conducto (muro norte, sobre la pasarela)
NCRATES = [(24, 6, 2, 1)]                                                       # caja para esconderse, a la izquierda de la escalerilla, en la fila de abajo
CABLES = [(3, 2), (23, 1), (29, 1)]                                             # registros con cables en el muro norte (x, y de arriba)
DOOR1, DOOR2 = (1, 10), (34, 10)                                                # puertas con tarjeta (muros oeste y este, nivel 2F)
PORTON = (15, 20)                                                               # porton al helipuerto (muro sur)
CAMERAS = [(18, 5), (25, 9)]                                                   # en el muro norte y en la cara de la pasarela norte
NCRATE_CELLS = set().union(*(rect_cells(x, y, x + w - 1, y + h - 1) for x, y, w, h in NCRATES))
BLOCK_OBJ = rect_cells(TANK[0], TANK[1], TANK[0] + TANK[2] - 1, TANK[1] + TANK[3] - 1) | \
            rect_cells(CRATES[0], CRATES[1], CRATES[0] + CRATES[2] - 1, CRATES[1] + CRATES[3] - 1) | \
            rect_cells(CRANE[0], CRANE[1] + 2, CRANE[0] + CRANE[2] - 1, CRANE[1] + CRANE[3] - 1) | set(PILLARS)

def floor_walk(x, y):                                                           # se pisa a nivel del suelo
    if (x, y) not in FLOOR or (x, y) in BLOCK_OBJ or (x, y) in FACE_N: return False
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
cx, cy, r = TURN[0] * A, TURN[1] * A, TURN[2] * A
gd.ellipse((cx - r, cy - r * 0.78, cx + r, cy + r * 0.78), fill=(62, 72, 76, 255), outline=(30, 36, 39, 255), width=2)   # plataforma giratoria
gd.ellipse((cx - r + 3, cy - r * 0.78 + 3, cx + r - 3, cy + r * 0.78 - 3), outline=(112, 122, 128, 255), width=2)
gd.ellipse((cx - r * 0.55, cy - r * 0.43, cx + r * 0.55, cy + r * 0.43), outline=(84, 94, 100, 255), width=1)
for k in range(8):                                                              # costuras radiales
    a = k * np.pi / 4; gd.line((cx + np.cos(a) * r * 0.56, cy + np.sin(a) * r * 0.44, cx + np.cos(a) * (r - 4), cy + np.sin(a) * (r * 0.78 - 4)), fill=(50, 58, 62, 255))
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
panel_face(2 * A, 1 * A, 22 * A, 6 * A)                                         # muro norte (a la altura del suelo)
panel_face(22 * A, 1 * A, 34 * A, 5 * A)                                        # muro norte sobre la pasarela norte
WR(0, 0, AW, A, "#151a1f"); WR(0, A - 2, AW, A, "#2a3137")                      # techo
for X0, X1 in ((0, 2 * A), (34 * A, AW)):                                       # muros laterales: tapa (en sombra) con su canto
    WR(X0, 0, X1, 28 * A, "#232a30")
    WR(X0 + (X1 - X0 - 3) if X0 == 0 else X0, A, X0 + (X1 - X0) if X0 == 0 else X0 + 3, 28 * A, "#4a555c")
WR(0, 28 * A, AW, AH, "#0b0e12"); WR(2 * A, 28 * A, 34 * A, 28 * A + 6, "#2a3137"); WR(2 * A, 28 * A, 34 * A, 28 * A + 2, "#4a555c")   # muro sur, fino
X0, X1 = PORTON[0] * A, (PORTON[1] + 1) * A                                     # porton al helipuerto (cerrado): rayas de aviso
for xx in range(X0, X1):
    for yy in range(27 * A + 8, 28 * A + 6): wd.point((xx, yy), fill=(hexc("#a8913e") if ((xx + yy) // 4) % 2 == 0 else hexc("#1c2026")) + (255,))
# ascensor: hueco en el muro con dos hojas, luces encima y el indicador 1 / B1 / B2
lx0, lx1 = LIFT[0] * A, (LIFT[1] + 1) * A; ly0, ly1 = 2 * A + 6, 6 * A
WR(lx0 - 8, ly0 - 6, lx1 + 8, ly1, "#2a3137"); WR(lx0 - 6, ly0 - 4, lx1 + 6, ly1, "#4f5b63")
WR(lx0, ly0 + 8, lx1, ly1, "#3d4950")
mid = (lx0 + lx1) // 2
for hx0, hx1 in ((lx0 + 1, mid - 1), (mid + 1, lx1 - 1)):
    WR(hx0, ly0 + 10, hx1, ly1 - 1, "#6a777f"); WR(hx0, ly0 + 10, hx1, ly0 + 12, "#8c99a1")
    for yy in range(ly0 + 16, ly1 - 4, 10): WR(hx0 + 3, yy, hx1 - 3, yy + 1, "#56636b")
WR(mid - 1, ly0 + 10, mid + 1, ly1, "#262c32")
for lxx in (lx0 + 6, lx1 - 22): WR(lxx, ly0 - 2, lxx + 16, ly0 + 4, "#bfe8e4"); WR(lxx, ly0 + 3, lxx + 16, ly0 + 5, "#5e8f8c")   # luces
ix = lx1 + 12
for k, c in enumerate(("#d8f0ec", "#7aa0c8", "#7aa0c8")): WR(ix, ly0 + 12 + k * 10, ix + 10, ly0 + 20 + k * 10, c); WR(ix, ly0 + 19 + k * 10, ix + 10, ly0 + 20 + k * 10, "#2a3137")
WR(lx0 - 6, ly1 - 3, lx1 + 6, ly1, "#22282d")
# puerta al Canon: marco con tarjeta, hoja cerrada (nivel 2F)
cx0, cx1 = CANYON[0] * A, (CANYON[1] + 1) * A; cy0, cy1 = 2 * A + 14, 6 * A
WR(cx0 - 4, cy0 - 4, cx1 + 4, cy1, "#2a3137"); WR(cx0, cy0, cx1, cy1, "#58515f"); WR(cx0, cy0, cx1, cy0 + 2, "#7a7184")
for yy in range(cy0 + 6, cy1 - 2, 6): WR(cx0 + 3, yy, cx1 - 3, yy + 1, "#47404d")
WR(cx1 + 6, cy0 + 14, cx1 + 14, cy0 + 26, "#26323e"); WR(cx1 + 8, cy0 + 16, cx1 + 12, cy0 + 19, "#e35548")   # lector de tarjetas
# escalerilla que sube al conducto: largueros y peldanos sobre el muro hasta el techo; arriba, la boca oscura por donde se entra
lx0, lx1 = LADDER[0] * A + 6, (LADDER[1] + 1) * A - 6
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
# puertas 1 y 2: huecos en los muros laterales, a la altura de las pasarelas
for (dx, dy), east in ((DOOR1, False), (DOOR2, True)):
    X = dx * A; Y = dy * A
    WR(X + (0 if east else 6), Y - 10, X + (10 if east else 16), Y + A, "#0d1116")
    WR(X + (0 if east else 14), Y - 12, X + (2 if east else 16), Y + A, "#8f6058"); WR(X + (2 if east else 6), Y - 12, X + (10 if east else 14), Y - 10, "#8f6058")
WALL = np.asarray(wall)

# =============================== OBJETOS (capa 2) ===============================
obj = Image.new("RGBA", (AW, AH), (0, 0, 0, 0)); d = ImageDraw.Draw(obj)
def C(c): return (hexc(c) + (255,)) if isinstance(c, str) else (c if len(c) == 4 else c + (255,))
def R(x0, y0, x1, y1, c, img=None):
    img = img or obj; c = C(c)
    if c[3] == 255: ImageDraw.Draw(img).rectangle((x0, y0, x1 - 1, y1 - 1), fill=c); return
    img.alpha_composite(Image.new("RGBA", (x1 - x0, y1 - y0), c), (x0, y0))
def lerp(c0, c1, f): return tuple(int(a * (1 - f) + b * f) for a, b in zip(hexc(c0), hexc(c1)))
# sombras al suelo: bajo las pasarelas (hacia abajo) y de los objetos
shadow = np.zeros((AH, AW), bool)
def cm(cells):
    m = np.zeros((AH, AW), bool)
    for x, y in cells: m[y * A:(y + 1) * A, x * A:(x + 1) * A] = True
    return m
up = cm(UPPER - DECKS) | cm(FACE_N)
shadow |= np.roll(up, 11, 0) & ~up
shadow |= np.roll(cm(DECKS), 16, 0) & ~cm(DECKS)
CRANE_CELLS = rect_cells(CRANE[0], CRANE[1] + 2, CRANE[0] + CRANE[2] - 1, CRANE[1] + CRANE[3] - 1)
shadow |= np.roll(np.roll(cm(BLOCK_OBJ - set(PILLARS) - CRANE_CELLS), 6, 0), 1, 1) & ~cm(BLOCK_OBJ)   # la grua es un tripode: sin sombra en bloque
shadow &= cm({c for c in FLOOR if floor_walk(*c) or c in BLOCK_OBJ})
fringe = ndimage.binary_dilation(shadow, iterations=1) & ~shadow & cm(FLOOR)
a = np.asarray(obj).copy(); a[shadow] = (8, 12, 22, 105); a[fringe] = (8, 12, 22, 50); obj = Image.fromarray(a); d = ImageDraw.Draw(obj)
# costados de las pasarelas que dan al suelo por el lado: el muro de debajo, visto de canto (a media luz), y su sombra
for (x, y) in UPPER - DECKS:
    for dx, east in ((1, True), (-1, False)):
        if (x + dx, y) in FLOOR and (x + dx, y) not in UPPER and (x + dx, y) not in STAIR_CELLS and (x + dx, y) not in FACE_N:
            SW = 8                                                              # el muro de debajo, visto de canto (3 alturas)
            X = (x + 1) * A if east else x * A - SW; Y = y * A
            R(X, Y, X + SW, Y + A, "#465158"); R(X + (SW - 1 if east else 0), Y, X + (SW if east else 1), Y + A, "#262d33")
            R(X + (0 if east else SW - 2), Y, X + (2 if east else SW), Y + A, "#5a666e")
            for yy in range(Y + 3, Y + A, 8): R(X + 2, yy, X + SW - 2, yy + 1, "#39434a")
            R((X + SW) if east else (X - 8), Y, (X + SW + 8) if east else X, Y + A, (8, 12, 22, 80))
# caras de la pasarela norte y de la cornisa (HT alturas): acero en sombra, mas oscuro abajo, con su canto iluminado
for (x0, y0, x1, y1) in FACES:
    fx0, fx1, fy0, fy1 = x0 * A, (x1 + 1) * A, y0 * A, (y1 + 1) * A
    for k, yy in enumerate(range(fy0, fy1)):
        f = k / (fy1 - fy0 - 1); R(fx0, yy, fx1, yy + 1, lerp("#4a555c", "#262d33", f))
    for xx in range(fx0, fx1, 32): R(xx, fy0, xx + 1, fy1 - 3, "#3a444a"); R(xx + 1, fy0, xx + 2, fy1 - 3, "#56626a")
    for yy in range(fy0 + 14, fy1 - 10, 16): R(fx0, yy, fx1, yy + 1, "#323b41")            # juntas horizontales
    for xx in range(fx0 + 8, fx1 - 8, 16): R(xx, fy0 + 12, xx + 8, fy0 + 15, "#1d2328")      # rejillas de ventilacion
    R(fx0, fy0, fx1, fy0 + 2, "#8995a0"); R(fx0, fy1 - 3, fx1, fy1, "#1e2328")
# escaleras (como en el Helipuerto): suben hacia arriba, 4 peldanos por casilla, zancas a los lados
def flight_up(x0, y0, x1, y1):
    X0, X1, Y0, Y1 = x0 * A, (x1 + 1) * A, y0 * A, (y1 + 1) * A; n = (Y1 - Y0) // 4
    for k in range(n):
        yy = Y0 + k * 4; lit = 1 - k / max(1, n - 1) * 0.35
        R(X0 + 3, yy, X1 - 3, yy + 2, tuple(int(v * lit) for v in hexc("#a6b1c1"))); R(X0 + 3, yy + 2, X1 - 3, yy + 4, tuple(int(v * lit) for v in hexc("#59636f")))
    R(X0, Y0, X0 + 3, Y1, "#8692a4"); R(X0, Y0, X0 + 1, Y1, "#b6c1cf"); R(X1 - 3, Y0, X1, Y1, "#4b5464"); R(X1 - 1, Y0, X1, Y1, "#323844")
for s in STAIRS.values(): flight_up(*s)
def stair_rail(x, y0, y1, east):                                                        # barandilla del lado de la escalera que da al suelo
    X = x * A + (A - 4 if east else 0)
    R(X, y0 * A - 6, X + 4, (y1 + 1) * A, "#5d6777"); R(X + (3 if east else 0), y0 * A - 6, X + (4 if east else 1), (y1 + 1) * A, "#a9b4c3")
    for yy in range(y0 * A, (y1 + 1) * A, 8): R(X, yy, X + 4, yy + 2, "#8d98a8")
stair_rail(6, 7, 8, True)                                                               # escalera oeste: su lado derecho da al suelo
dx, dy = 34, 17                                                                         # boca del conducto de abajo en el muro este (bajo el puente)
R(dx * A, dy * A + 2, dx * A + 8, (dy + 1) * A, "#0d1116"); R(dx * A + 6, dy * A, dx * A + 8, (dy + 1) * A, "#6f7a8a"); R(dx * A, dy * A, dx * A + 8, dy * A + 2, "#6f7a8a")
# tanque M1 (MGS1) visto en 3/4: cadenas a los lados, casco con el glacis delante (al sur) y torreta en cuna con el canon
tx, ty, tw, th = TANK; X0, Y0, X1, Y1 = tx * A + 1, ty * A - 10, (tx + tw) * A - 1, (ty + th) * A - 1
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
# cajas de madera apiladas (MGS1): tapa con luz, frente con tablas y aspas, en sombra
kx, ky, kw, kh = CRATES; X0, Y0, X1, Y1 = kx * A + 1, ky * A - 14, (kx + kw) * A - 1, (ky + kh) * A - 1
TOPY = Y0 + 16
R(X0, Y0, X1, TOPY, "#a8875a"); R(X0 + 2, Y0 + 2, X1 - 2, TOPY - 2, "#bf9c6a")
for xx in range(X0 + 4, X1 - 2, 6): R(xx, Y0 + 2, xx + 1, TOPY - 2, "#a07f52")
R(X0, TOPY, X1, TOPY + 2, "#d6b57f")
for k, yy in enumerate(range(TOPY + 2, Y1)):
    f = k / (Y1 - TOPY - 3); R(X0, yy, X1, yy + 1, lerp("#8a6a42", "#5e4729", f))
nb = 2; bh = (Y1 - TOPY - 2) // nb                                                           # dos cajas de alto: tablas y aspas
for b in range(nb):
    by = TOPY + 2 + b * bh; be = by + bh - 1
    R(X0, by, X1, by + 2, "#4a3820")
    d.line((X0 + 3, by + 4, X1 - 4, be - 2), fill=C("#6e5333"), width=2); d.line((X1 - 4, by + 4, X0 + 3, be - 2), fill=C("#6e5333"), width=2)
    for xx in (X0 + 1, X1 - 3): R(xx, by + 2, xx + 2, be, "#4a3820")
d.rectangle((X0, Y0, X1 - 1, Y1 - 1), outline=C("#3e2f1b"))
# grua sobre la plataforma giratoria (MGS1): tripode de vigas de celosia, mastil y brazo con el gancho (asoma 2 filas)
gx, gy, gw, gh = CRANE; GX0, GX1 = gx * A, (gx + gw) * A; GY0, GY1 = (gy - 2) * A + 6, (gy + gh) * A - 4
gcx = (GX0 + GX1) // 2; top = (gcx, GY0 + 22)
feet = [(GX0 + 3, GY1), (GX1 - 3, GY1), (gcx + 2, GY1 - 18)]
for (lx, ly) in sorted(feet, key=lambda f: f[1]):                                           # patas (la de atras primero)
    for w_, c_ in ((5, "#3c3a42"), (3, "#6a6672"), (1, "#a29eac")): d.line((top[0], top[1], lx, ly), fill=C(c_), width=w_)
    R(lx - 5, ly - 3, lx + 5, ly + 1, "#2e2c33"); R(lx - 5, ly - 3, lx + 5, ly - 2, "#6a6672")   # zapatas
R(gcx - 4, GY0, gcx + 4, top[1] + 2, "#5d5a64"); R(gcx - 4, GY0, gcx - 2, top[1] + 2, "#9894a2"); R(gcx + 3, GY0, gcx + 4, top[1] + 2, "#2e2c33")   # mastil
R(gcx - 22, GY0 - 4, gcx + 10, GY0 + 2, "#8c5a46"); R(gcx - 22, GY0 - 4, gcx + 10, GY0 - 3, "#b27a62"); R(gcx - 22, GY0 + 1, gcx + 10, GY0 + 2, "#5a382c")   # brazo
R(gcx - 21, GY0 + 2, gcx - 20, GY0 + 22, "#3a3840"); R(gcx - 24, GY0 + 22, gcx - 17, GY0 + 26, "#4a4752"); R(gcx - 24, GY0 + 22, gcx - 17, GY0 + 23, "#7a7684")   # cable y gancho
# pilares bajo la pasarela sur: de la viga al suelo (2 alturas), viga de celosia con luz a la izquierda
for x in sorted({x for x, _ in PILLARS}):
    X, Y0, Y1 = x * A + 2, GIRDER_Y * A + 14, (GIRDER_Y + HT) * A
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
    for xx in range(X + 1, X + A, 3): U(xx, Y + 1, xx + 1, Y + A - 1, "#444c58")
    if (x, y - 1) not in UPPER: U(X, Y, X + A, Y + 4, (8, 12, 22, 110))         # sombra del muro de detras
    if (x - 1, y) not in UPPER: U(X, Y, X + 2, Y + A, "#6a7482")                # cantos laterales (luz a la izquierda)
    if (x + 1, y) not in UPPER: U(X + A - 2, Y, X + A, Y + A, "#2f3540")
for (x, y) in DECKS:                                                             # puente: canto inferior (viga) en sombra
    if (x, y + 1) not in UPPER:
        X, Y = x * A, (y + 1) * A
        U(X, Y, X + A, Y + 14, "#3c464d"); U(X, Y, X + A, Y + 2, "#7c8892"); U(X, Y + 12, X + A, Y + 14, "#22282d")
        U(X, Y + 7, X + A, Y + 8, "#2f373d")
        for rx in (X + 3, X + 11): U(rx, Y + 4, rx + 1, Y + 5, "#a3afb8"); U(rx, Y + 10, rx + 1, Y + 11, "#a3afb8")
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
def rail_h(x, y, top):                                                          # de frente: bordillo, postes y pasamanos (top: borde de atras)
    X = x * A; Yb = y * A + (6 if top else A)
    U(X, Yb - 4, X + A, Yb, "#4a5361"); U(X, Yb - 5, X + A, Yb - 4, "#8d98a8")
    U(X, Yb - 13, X + A, Yb - 11, RL); U(X, Yb - 11, X + A, Yb - 10, RD); U(X, Yb - 8, X + A, Yb - 7, RM)
    for k in (3, 11): U(X + k, Yb - 11, X + k + 2, Yb - 5, RP); U(X + k, Yb - 11, X + k + 1, Yb - 5, "#8d98a8")
def rail_v(x, y, east):                                                         # visto desde arriba, en el borde izquierdo o derecho
    X = x * A + (A - 6 if east else 1); Y = y * A
    U(X, Y, X + 5, Y + A, "#4a5361"); U(X, Y, X + 1, Y + A, "#8d98a8"); U(X + 1, Y, X + 3, Y + A, RL); U(X + 3, Y, X + 4, Y + A, RD)
    for k in (3, 11): U(X, Y + k, X + 5, Y + k + 3, RP); U(X, Y + k, X + 5, Y + k + 1, RL)
OPEN = set()                                                                    # bordes por los que se pasa: escaleras, puertas
for k, (x0, y0, x1, y1) in STAIRS.items():
    for x in range(x0, x1 + 1): OPEN.add(((x, y0 - 1), 2))                      # la pasarela de encima de la escalera
OPEN |= {((2, 10), 4), ((33, 10), 6)}                                           # puertas 1 y 2
EDGES = {}                                                                      # (x, y) -> direcciones bloqueadas (2, 4, 6, 8)
for (x, y) in UPPER:
    e = set()
    for dd, (dx, dy) in ((2, (0, 1)), (4, (-1, 0)), (6, (1, 0)), (8, (0, -1))):
        if (x + dx, y + dy) not in UPPER and ((x, y), dd) not in OPEN: e.add(dd)
    EDGES[(x, y)] = e
for (x, y), e in EDGES.items():                                                 # barandilla en cada borde que da al vacio
    if 2 in e and ((x, y), 2) not in OPEN: rail_h(x, y, False)
    if 8 in e and (x, y - 1) in FLOOR and (x, y - 1) not in UPPER and ((x, y), 8) not in OPEN: rail_h(x, y, True)
    if 4 in e and (x - 1, y) in FLOOR and (x - 1, y) not in UPPER: rail_v(x, y, False)
    if 6 in e and (x + 1, y) in FLOOR and (x + 1, y) not in UPPER: rail_v(x, y, True)
UPI = np.asarray(upimg)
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
HIGH = {(x, TANK[1] - 1) for x in range(TANK[0], TANK[0] + TANK[2])} | {(x, CRATES[1] - 1) for x in range(CRATES[0], CRATES[0] + CRATES[2])}
HIGH |= {(x, y) for x in range(CRANE[0], CRANE[0] + CRANE[2]) for y in range(CRANE[1] - 2, CRANE[1] + 2)}
layers = [[[-1] * W for _ in range(H)] for _ in range(3)]
base = G.copy(); wm = WALL[..., 3] > 0; base[wm] = WALL[..., :3][wm]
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
            bits = 15 if (x, y) in NCRATE_CELLS else sum(BIT[dd] for dd in EDGES[(x, y)])
            layers[2][y][x] = add(t, (bits, 1 if (x, y) in DECKS else 0, BRIDGE))
        elif t[..., 3].any():                                                   # viga bajo el puente: tambien Bridge (se pasa por debajo)
            layers[2][y][x] = add(t, (15, 1, BRIDGE))

# =============================== GUARDAR ===============================
cols = 8; rows = (len(tiles) + cols - 1) // cols
ts = Image.new("RGBA", (cols * A, rows * A), (0, 0, 0, 0))
for i, t in enumerate(tiles): ts.paste(Image.fromarray(t, "RGBA"), ((i % cols) * A, (i // cols) * A))
ts.resize((ts.width * 2, ts.height * 2), Image.NEAREST).save(OUT + "Shadow Moses Hangar Blocks.png")
json.dump({"w": W, "h": H, "layers": layers, "attrs": attrs, "tiles": len(tiles), "tileset": "Shadow Moses Hangar Blocks"}, open(OUT + "hangar_blocks.json", "w"))
POINTS = {"upper": sorted(UPPER - DECKS), "stairs_top": [(x, s[1]) for s in STAIRS.values() for x in range(s[0], s[2] + 1)],
          "stairs_bottom": [(x, s[3]) for s in STAIRS.values() for x in range(s[0], s[2] + 1)],
          "lift": [(x, 5) for x in range(LIFT[0] + 1, LIFT[1])], "canyon": [(x, 5) for x in range(CANYON[0] + 1, CANYON[1])],
          "door1": DOOR1, "door2": DOOR2, "cameras": CAMERAS, "duct_drop": (LADDER[0], 5), "ladder": [(x, 4) for x in range(LADDER[0], LADDER[1] + 1)], "duct_exit": (33, 17), "duct_exit_wall": (34, 17)}
json.dump(POINTS, open(OUT + "hangar_points.json", "w"))
prev = np.zeros((AH, AW, 4), np.uint8); prev[..., 3] = 255
for pri in (False, True):
    for li in range(3):
        for y in range(H):
            for x in range(W):
                v = layers[li][y][x]
                if v < 0 or (attrs[v][1] > 0) != pri: continue
                t = tiles[v]; dst = prev[y * A:(y + 1) * A, x * A:(x + 1) * A]; al = t[..., 3:4] / 255.0
                dst[..., :3] = (t[..., :3] * al + dst[..., :3] * (1 - al)).astype(np.uint8)
Image.fromarray(prev).resize((AW * 2, AH * 2), Image.NEAREST).save(OUT + "hangar_preview.png")
print(f"hangar con bloques: {len(tiles)} tiles")
