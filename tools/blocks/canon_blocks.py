#!/usr/bin/env python3
"""El Canon (MGS1, cap. 7), con bloques y las texturas del exterior nevado (nieve.py, las del Helipuerto); plano aprobado:
tools/canon_plan.py (work/capturas/canon_plano.png). Un valle de nieve entre paredes de roca: de sur a norte, la salida de
la puerta de carga, las rocas (con los Voltorb enterrados: eventos), el campo nevado con sus lomas y la explanada del
tanque de Vulcan Raven, con el deposito y sus tuberias, dos casetas y la fachada del Almacen de Cabezas Nucleares.
  - suelo: nieve del valle; fuera de el, lo alto del canon (nieve) y, donde el valle queda al sur, la pared de roca
    que baja hasta el (en sombra, mas oscura abajo, con su canto de nieve arriba); a los lados, la roca en sombra
  - objetos (lomas, rocas, deposito, casetas, fachada): tapa con luz, frente en sombra, sombra al suelo; lo que sube por
    encima de su base, con prioridad (Floor.high)
Salida en work/blocks/: tileset, canon_blocks.json, canon_points.json y vista previa. Uso: python3 tools/blocks/canon_blocks.py"""
import sys, json
sys.path.insert(0, "tools/blocks")
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage
from sotano import Floor, A, cells, OUT
from nieve import hexc, periodic, SNOW, snow_grass
from compuerta import gate_swaps
from paintlib import rng

OX = 7                                                                                  # columnas que se anadieron a la izquierda (la zona de
W, H = 34 + OX, 58                                                                      #   captura): lo demas del plano, desplazado
# =============================== PLANO (el aprobado) ===============================
FLOOR = set()
for y in range(7, 23): FLOOR |= cells(OX + 4, y, OX + 29, y)                           # explanada del tanque
for y, (x0, x1) in zip(range(23, 37), [(6, 27), (7, 26), (7, 26), (8, 25), (8, 25), (9, 24), (9, 24), (9, 24), (9, 24),
                                       (8, 25), (8, 25), (7, 26), (6, 27), (6, 27)]):    # campo nevado (se estrecha)
    FLOOR |= cells(OX + x0, y, OX + x1, y)
for y in range(37, 55): FLOOR |= cells(OX + 5, y, OX + 28, y)                          # las rocas
GRASS = cells(2, 41, 6, 51)                                                                   # la zona de captura (hierba alta nevada), a la
FLOOR |= GRASS | cells(7, 44, OX + 5, 48)                                              #   izquierda de las rocas, y el paso hasta ella
FLOOR |= cells(OX + 13, 55, OX + 20, 56) | cells(OX + 15, 57, OX + 18, 57)             # ante la puerta de carga y su hueco
BUILDING = (OX + 9, 1, OX + 24, 6)                                                      # Almacen de Cabezas Nucleares (x0, y0, x1, y1)
DOOR = (OX + 15, OX + 18)                                                               # su puerta (columnas), en la fila de abajo
DEPOT = (OX + 26, 8, OX + 28, 12)                                                               # deposito cilindrico (la base, filas 11-12): con un
CABINET = (OX + 24, OX + 25, 12)                                                                 #   hueco a su derecha (hasta la pared) y por detras (hasta
                                                                                        #   los tubos); el armario de al lado, vertical (columnas,
                                                                                        #   fila de la base)
TOWERS = (OX + 4, OX + 28)                                                                       # torretas de vigilancia, simetricas (columna
TOWER_ROWS = (21, 22)                                                                   #   izquierda de cada una, 2x2 casillas)
CAMERAS = [(OX + 14, 5), (OX + 19, 5), (TOWERS[0] + 1, 21), (TOWERS[1], 21)]                    # camaras (eventos): a los lados de la puerta y
                                                                                        #   colgadas del frente de cada torreta
DRIFTS = [(OX + a, OX + b, y) for a, b, y in [(7, 13, 26), (17, 25, 26), (9, 17, 30), (21, 24, 30), (6, 11, 34), (15, 26, 34)]]   # lomas (x0, x1, fila)
ROCKS = [(OX + a, b, OX + c, d) for a, b, c, d in [(10, 40, 14, 43), (9, 46, 13, 48), (24, 41, 27, 46), (17, 38, 20, 40)]]   # rocas del sur
GATE = (OX + 15, OX + 18)                                                                        # compuerta de la puerta de carga (fila 57)

F = Floor(W, H)
AW, AH = W * A, H * A
def tiled(t): return np.tile(t, (AH // t.shape[0] + 1, AW // t.shape[1] + 1, 1))[:AH, :AW]
def cmask(cs):
    m = np.zeros((AH, AW), bool)
    for x, y in cs: m[y * A:(y + 1) * A, x * A:(x + 1) * A] = True
    return m
def lerp(c0, c1, f): return tuple(int(a * (1 - f) + b * f) for a, b in zip(hexc(c0), hexc(c1)))
R, d, C = F.R, F.d, F.C

# =============================== SUELO: valle, paredes y lo alto ===============================
SN = tiled(SNOW)
G = SN.copy()
fl = cmask(FLOOR)
nz = np.tile(periodic(64, 41, ((3, 1.0),)), (AH // 64 + 1, AW // 64 + 1))[:AH, :AW]
soft = ndimage.gaussian_filter(fl.astype(float), 9.0) + (nz - 0.5) * 0.08                # bordes en curva, sin escalones: el
valley = soft > 0.22                                                                    #   valle se abre un poco por fuera del suelo
valley |= fl | cmask(cells(OX + 13, 55, OX + 20, H - 1))                                         # (todo lo pisable; la salida, recta hasta el borde)
# cara de acantilado del kit Essentials-BW (Outdoor_winter: la del bloque elevado, dos niveles de roca con vetas), en sus
# pixeles reales (van al doble) y pasada a la roca gris azulada de MGS segun su luz; se repite cada casilla
KIT = Image.open("referencias/essentials_bw/Outdoor_winter.png").convert("RGBA")
bw = np.asarray(KIT).astype(float)[5520 + 112:5520 + 198:2, 96:128:2, :3]              # 43 x 16 px de arte
lum = (0.3 * bw[..., 0] + 0.59 * bw[..., 1] + 0.11 * bw[..., 2] - 58) / 70
STOPS = [hexc(h) for h in ("#232c3e", "#3c4862", "#5c6a84", "#8290a8", "#aab6c8")]
def recolor(l):
    l = np.clip(l, 0, 1) * (len(STOPS) - 1); i = np.minimum(l.astype(int), len(STOPS) - 2); f = (l - i)[..., None]
    return np.array(STOPS)[i] * (1 - f) + np.array(STOPS)[i + 1] * f
FACE_TILE = recolor(lum)                                                                # (43, 16, 3)
FT_H = FACE_TILE.shape[0]
# las paredes del canon, como los acantilados de Pokemon B/N: lo alto, de nieve (con su canto); donde el valle queda al
# sur, la cara de roca del kit; a los lados, una tira de esa roca en sombra
out = ~valley
dist_valley = ndimage.distance_transform_edt(out)                                       # (px hasta el valle)
SW = 28                                                                                 # ancho de las paredes de los lados (px)
base = ndimage.binary_dilation(valley, structure=np.ones((1, 2 * SW + 1), bool))        # el valle y sus paredes de los lados: sobre
FH = FT_H + 3                                                                           #   todo ello sube la cara (asi dobla la esquina)
face = np.zeros((AH, AW), bool); depth = np.zeros((AH, AW), int)                       # (canto de nieve + la cara del kit)
for k in range(1, FH + 1):
    m = np.roll(base, -k, 0) & ~base & ~face; face |= m; depth[m] = k
ys, xs = np.nonzero(face)
row = FH - depth[ys, xs] - 3                                                            # fila de la cara (0 arriba)
inside = row >= 0
G[ys[inside], xs[inside]] = FACE_TILE[row[inside], xs[inside] % 16].astype(np.uint8)
G[ys[~inside], xs[~inside]] = np.array(hexc("#eef3f9"))                                 # canto de nieve
G[ys[row == -1], xs[row == -1]] = np.array(hexc("#c3cddb"))
side = np.zeros((AH, AW), int)                                                          # los lados: la pared que cae al valle, en roca                                                          #   (px hasta el valle, 1..SW), mas oscura abajo
for k in range(SW, 0, -1):
    for sx in (1, -1): side[np.roll(valley, sx * k, 1) & out & ~face] = k
sy, sx_ = np.nonzero(side)
G[sy, sx_] = (FACE_TILE[sy % FT_H, (sx_ + sy // FT_H * 5) % 16] * (0.6 + 0.4 * side[sy, sx_] / SW)[:, None]).astype(np.uint8)
rim = out & ~face & (side == 0) & ndimage.binary_dilation(side > 0, iterations=1); G[rim] = hexc("#eef3f9")   # su canto de nieve
foot = valley & np.roll(face, 1, 0); G[foot] = hexc("#4b5872")                         # el pie de la pared
for k in range(1, 5):
    sh = valley & np.roll(face, k, 0) & ~foot; G[sh] = (G[sh] * (0.84 + 0.035 * k)).astype(np.uint8)   # su sombra al suelo
low = valley & ~np.roll(valley, -1, 0) & ~face; low[-1] = False                                         # donde lo alto queda al sur: su canto
G[np.roll(low, 1, 0) & out] = hexc("#eef3f9"); G[np.roll(low, 2, 0) & out] = hexc("#c3cddb")
F.G[:] = G

# =============================== OBJETOS ===============================
def shadow(X0, Y, X1, h=6): R(X0, Y, X1, Y + h - 2, (24, 34, 58, 70)); R(X0, Y + h - 2, X1, Y + h, (24, 34, 58, 32))
def ground_shadow(ellipses):                                                            # sombra suave al suelo de varias piezas, de
    sh = Image.new("L", F.obj.size, 0); sd = ImageDraw.Draw(sh)                           #   una vez (sin que se sumen donde se tocan)
    for e in ellipses: sd.ellipse(e, fill=255)
    F.obj.alpha_composite(Image.merge("RGBA", (*[Image.new("L", sh.size, v) for v in (24, 34, 58)], sh.point(lambda v: v * 70 // 255))))
def block(x0, y0, x1, y1, rise_rows=0):
    F.blocked |= cells(x0, y0, x1, y1)
    F.high |= cells(x0, y0 - rise_rows, x1, y0 - 1) if rise_rows else set()

# lomas: monticulos de nieve bajos y alargados, con el borde de arriba irregular; tapa con luz que se oscurece hacia el
# frente, sombra al suelo
def drift(x0, x1, y):
    X0, X1, Y1 = x0 * A + 2, (x1 + 1) * A - 2, (y + 1) * A - 1
    r = rng(x0 * 7 + y); ph = r.random() * 6
    for xx in range(X0, X1):
        f = (xx - X0) / (X1 - X0 - 1)
        end = min(1.0, min(f, 1 - f) * 7) ** 0.7                                        # los extremos, mas bajos y redondeados
        hh = min(15, int((13 + 2 * np.sin(xx * 0.06 + ph) + 1.2 * np.sin(xx * 0.23 + ph * 2)) * end))   # (sin salirse de su fila)
        if hh < 2: continue
        for k in range(hh):
            g = k / max(1, hh - 1)                                                       # 0 arriba, 1 al pie
            col = lerp("#eef3f9", "#cdd7e6", g / 0.5) if g < 0.5 else lerp("#cdd7e6", "#9fadc4", (g - 0.5) / 0.5)
            F.obj.putpixel((xx, Y1 - hh + k), col + (255,))
    F.ledges |= cells(x0, y, x1, y)                                                     # (un salto de Pokemon: se baja saltando)
ground_shadow([(x0 * A + 4, (y + 1) * A - 5, (x1 + 1) * A - 4, (y + 1) * A + 4) for x0, x1, y in DRIFTS])   # (debajo de ellas)
for dr in DRIFTS: drift(*dr)

# rocas del kit Essentials-BW (Outdoor_winter: la roca gris de montana con su base de escarcha, y la pequena), en sus pixeles
# reales; las rocas grandes del plano son un roquedal de varias, las de atras primero; las pequenas adornan lo alto
def kit_sprite(box):
    a = np.asarray(KIT.crop(box))[::2, ::2].copy()
    water = (a[..., 2].astype(int) > a[..., 0].astype(int) + 60) & (a[..., 2] > 150)     # (sin el agua de al lado en el kit)
    a[water] = 0
    rgb = a[..., :3].astype(int)
    a[(rgb[..., 1] > rgb[..., 0] + 6) & (a[..., 3] > 0)] = 0                              # (ni su escarcha verdosa)
    l = (0.3 * rgb[..., 0] + 0.59 * rgb[..., 1] + 0.11 * rgb[..., 2] - 60) / 150         # a la roca gris azulada de MGS
    a[..., :3] = recolor(l).astype(np.uint8)
    return Image.fromarray(a)
BIG, SMALL = kit_sprite((128, 6300, 192, 6368)), kit_sprite((128, 6368, 160, 6400))      # 32x34 y 16x16 px de arte
def boulders(x0, y0, x1, y1, seed):                                                     # roquedal: rocas apinadas (rejilla con algo
    r = rng(seed); X0, X1 = x0 * A, (x1 + 1) * A                                         #   de desorden), de atras a delante; la
    spots = []                                                                          #   colision, la de lo dibujado
    for k, by in enumerate(range((y0 + 1) * A, (y1 + 1) * A + 1, 15)):
        for bx in range(X0 + (8 if k % 2 else 0), X1 - BIG.width + 1, 22):
            spots.append((bx + int(r.integers(-3, 4)), by + int(r.integers(-2, 3))))
    sx = (X0 + int(r.integers(0, max(1, X1 - X0 - 16)))) // A * A                     # una pequena delante (en su casilla)
    ground_shadow([(bx + 1, by - 6, bx + BIG.width - 1, by + 3) for bx, by in spots] + [(sx + 1, (y1 + 2) * A - 5, sx + 15, (y1 + 2) * A + 2)])
    for bx, by in spots:
        F.obj.alpha_composite(BIG, (bx, by - BIG.height))
        cx0, cx1, cy = (bx + 6) // A, (bx + BIG.width - 7) // A, (by - 4) // A          # su base: bloquea
        F.blocked |= cells(cx0, cy, cx1, cy)
        F.high |= cells(cx0, (by - BIG.height + 6) // A, cx1, cy - 1)                  # lo que sube: tapa a quien pasa detras
    F.obj.alpha_composite(SMALL, (sx, (y1 + 1) * A)); F.blocked |= {(sx // A, y1 + 1)}
for i, rk in enumerate(ROCKS): boulders(*rk, seed=60 + i)
r_ = rng(77)                                                                            # en lo alto de las paredes, alguna roca suelta
placed = []
for _ in range(400):
    x, y = int(r_.integers(0, AW - 16)), int(r_.integers(0, AH - 16))
    if dist_valley[y:y + 16, x:x + 16].min() < 26 or face[y:y + 24, x:x + 16].any() or any(abs(x - px) < 40 and abs(y - py) < 40 for px, py in placed): continue
    F.obj.alpha_composite(SMALL, (x, y)); placed.append((x, y))
    if len(placed) >= 26: break

# tuberias que se meten en la roca: tubo de acero con luz arriba y, al entrar en la pared, su collarin en sombra
def hpipe(x0, x1, y):
    R(x0, y, x1, y + 4, "#8a96a6"); R(x0, y, x1, y + 1, "#c4ccd6"); R(x0, y + 3, x1, y + 4, "#5b6573")
    R(x1 - 4, y - 1, x1, y + 5, "#4b5462"); R(x1 - 4, y - 1, x1, y, "#7a8692")
def vpipe(x, y0, y1):                                                                   # (y0 arriba: entra en la roca)
    R(x, y0, x + 4, y1, "#8a96a6"); R(x, y0, x + 1, y1, "#c4ccd6"); R(x + 3, y0, x + 4, y1, "#5b6573")
    R(x - 1, y0, x + 5, y0 + 4, "#4b5462"); R(x - 1, y0, x + 5, y0 + 1, "#7a8692")
def wall_x(y, x, step):                                                                 # primer pixel de roca desde x, hacia un lado
    while valley[y, x]: x += step
    return x

# torretas de vigilancia (MGS1): torre de hormigon de 2x2 casillas, alta, con tapa (nieve y barandilla), ventanuco de
# observacion y dos tuberias que se meten en la pared del canon; simetricas (su camara es un evento: CAMERAS)
TH = 64                                                                                 # alto del frente (px de arte)
def tower(x0, wall):                                                                    # wall: 1 si la pared queda a la derecha
    X0, X1, Y1 = x0 * A, (x0 + 2) * A, (TOWER_ROWS[1] + 1) * A
    Y0 = Y1 - TH - A                                                                    # (la tapa: la casilla de fondo)
    shadow(X0 - 2, Y1, X1 + 2, 6)
    for py in (Y0 + 24, Y0 + 34):                                                       # tuberias a la pared
        xe = wall_x(Y1 - 8, X1 if wall > 0 else X0 - 1, wall) + 10 * wall
        hpipe(X1, xe, py) if wall > 0 else hpipe_l(xe, X0, py)
    for k, yy in enumerate(range(Y0, Y0 + A - 2)): R(X0, yy, X1, yy + 1, lerp("#e6edf5", "#b9c4d4", k / (A - 2)))   # tapa
    for xx in range(X0 + 2, X1 - 1, 5): R(xx, Y0 - 5, xx + 1, Y0 + 1, "#7f8b9a")       # barandilla
    R(X0 + 1, Y0 - 5, X1 - 1, Y0 - 4, "#9aa5b4")
    R(X0, Y0 + A - 2, X1, Y0 + A, "#e8eef5")                                            # canto
    for k, yy in enumerate(range(Y0 + A, Y1)): R(X0, yy, X1, yy + 1, lerp("#7a8594", "#4b5462", k / (Y1 - Y0 - A)))   # frente
    R(X0, Y0 + A, X0 + 1, Y1, "#8d98a6"); R(X1 - 1, Y0 + A, X1, Y1, "#8d98a6")          # aristas
    for sx in (X0 + 10, X1 - 11): R(sx, Y0 + A + 14, sx + 1, Y1 - 3, "#5b6573"); R(sx + 1, Y0 + A + 14, sx + 2, Y1 - 3, "#8d98a6")   # juntas
    wx = X1 - 16 if wall > 0 else X0 + 3                                               # ventanuco (en la mitad de fuera: en la otra
    R(wx, Y0 + A + 4, wx + 13, Y0 + A + 10, "#2f3a44"); R(wx, Y0 + A + 4, wx + 13, Y0 + A + 5, "#8fa0ad")   #   cuelga la camara)
    R(X0, Y0 + A + 26, X1, Y0 + A + 28, "#596372")                                      # junta
    R(X0, Y1 - 3, X1, Y1, "#363d47")
    block(x0, TOWER_ROWS[1] - (TH + A) // A + 1, x0 + 1, TOWER_ROWS[1])                   # (pegada a la pared: no se rodea, maciza)
def hpipe_l(x0, x1, y):                                                                 # (hacia la izquierda: el collarin a la izquierda)
    R(x0, y, x1, y + 4, "#8a96a6"); R(x0, y, x1, y + 1, "#c4ccd6"); R(x0, y + 3, x1, y + 4, "#5b6573")
    R(x0, y - 1, x0 + 4, y + 5, "#4b5462"); R(x0, y - 1, x0 + 4, y, "#7a8692")
tower(TOWERS[0], -1); tower(TOWERS[1], 1)

# deposito (MGS1): cilindro de pie (tapa eliptica con nieve, cuerpo sombreado de izquierda a derecha, aros en curva) en el
# rincon, pegado a la roca, y a su lado un armario de acero vertical; los unen tuberias y de ellos salen otras que se meten
# en la roca del fondo; por detras y a la derecha (hasta la pared) se pasa
def depot(x0, y0, x1, y1, cx0, cx1, cy):
    X0, X1 = x0 * A + 2, (x1 + 1) * A - 2; Y0, Y1 = y0 * A - 6, (y1 + 1) * A - 2; w = X1 - X0
    KX0, KX1, KY1 = cx0 * A + 4, (cx1 + 1) * A - 2, (cy + 1) * A - 2; KY0 = KY1 - 58        # armario
    ground_shadow([(X0 - 2, Y1 - 8, X1 + 4, Y1 + 4), (KX0 - 2, KY1 - 5, KX1 + 2, KY1 + 4)])  # sus sombras (debajo)
    for k, (vx, top) in enumerate(((X0 + 14, Y0 + 8), (X0 + 24, Y0 + 8), (KX0 + 6, KY0 + 4))):   # del deposito y del armario, a la pared del fondo
        yy = top
        while valley[yy, vx] or not face[yy, vx]: yy -= 1
        vpipe(vx, yy - 8, top)
        rows = range((yy - 8) // A, top // A + 1)
        if k < 2: F.high |= {(vx // A, r) for r in rows}                         # los del deposito van por el aire: tapan a quien pasa
        else: F.blocked |= {(vx // A, r) for r in range((yy - 8) // A, cy)}      #   por detras; el del armario, a ras del suelo, hace de
                                                                                #   pared (por detras se entra rodeando por la derecha)
    for xx in range(X0, X1):
        f = (xx - X0) / (w - 1); lit = 1.0 - abs(f - 0.3) * 1.3
        bot = Y1 - 6 + int(6 * (1 - (2 * f - 1) ** 2) ** 0.5)                                # (el borde de abajo, en curva)
        R(xx, Y0 + 8, xx + 1, bot, lerp("#5f6874", "#c4ccd6", max(0, min(1, lit))))
        R(xx, bot - 1, xx + 1, bot, lerp("#4a525d", "#8a94a2", max(0, min(1, lit))))
        for hy in range(Y0 + 22, Y1 - 10, 18): R(xx, hy + bot - Y1 + 6, xx + 1, hy + bot - Y1 + 8, (40, 46, 56, 120))   # aros (en curva)
    d.ellipse((X0, Y0, X1 - 1, Y0 + 16), fill=C("#dfe6ef"), outline=C("#8a96a6"))       # tapa (con nieve)
    d.ellipse((X0 + 6, Y0 + 3, X0 + 18, Y0 + 9), fill=C("#f2f6fb"))
    # armario: tapa con nieve, frente de acero con dos puertas y rejilla, aristas
    R(KX0, KY0, KX1, KY0 + 8, "#d6dee8"); R(KX0, KY0 + 8, KX1, KY0 + 10, "#eef3f9")
    for k, yy in enumerate(range(KY0 + 10, KY1)): R(KX0, yy, KX1, yy + 1, lerp("#7c8693", "#4f5762", k / (KY1 - KY0 - 10)))
    R(KX0, KY0 + 10, KX0 + 1, KY1, "#8d98a6"); R(KX1 - 1, KY0 + 10, KX1, KY1, "#3e4651")
    mx = (KX0 + KX1) // 2; R(mx, KY0 + 13, mx + 1, KY1 - 3, "#3e4651")                   # junta de las puertas
    for yy in range(KY0 + 15, KY0 + 25, 3): R(KX0 + 4, yy, mx - 3, yy + 1, "#3e4651")    # rejilla
    R(mx + 3, KY0 + 26, mx + 5, KY0 + 30, "#a3aebb")                                    # tirador
    R(KX0, KY1 - 2, KX1, KY1, "#363d47")
    for py in (KY0 + 18, KY0 + 30): hpipe(KX1, X0 + 6, py)                               # tuberias entre los dos
    block(x0, y1 - 1, x1, y1, rise_rows=y1 - y0)                                        # la base; lo de encima tapa a quien pasa por detras
    block(cx0, cy, cx1, cy, rise_rows=(KY1 - KY0) // A)
depot(*DEPOT, *CABINET)

# fachada del Almacen de Cabezas Nucleares (MGS1): tejado con barandilla y nieve, frente de paneles de hormigon, la gran
# puerta con su marco (sus dos camaras son eventos: CAMERAS)
def building(x0, y0, x1, y1, d0, d1):
    X0, X1, Y0, Y1 = x0 * A, (x1 + 1) * A, y0 * A, (y1 + 1) * A
    ry = Y0 + 26
    for k, yy in enumerate(range(Y0, ry)): R(X0, yy, X1, yy + 1, lerp("#cfd8e4", "#aab5c5", k / 26))   # tejado
    for xx in range(X0 + 4, X1 - 3, 8): R(xx, Y0 + 2, xx + 1, Y0 + 10, "#7f8b9a")           # barandilla
    R(X0 + 3, Y0 + 2, X1 - 3, Y0 + 3, "#9aa5b4")
    R(X0, ry, X1, ry + 3, "#e8eef5")                                                     # canto
    for k, yy in enumerate(range(ry + 3, Y1)): R(X0, yy, X1, yy + 1, lerp("#7a8594", "#4b5462", k / (Y1 - ry - 3)))   # frente
    for xx in range(X0 + 24, X1 - 8, 32): R(xx, ry + 4, xx + 2, Y1 - 4, "#5b6573"); R(xx + 2, ry + 4, xx + 3, Y1 - 4, "#8d98a6")   # pilares
    R(X0, ry + 24, X1, ry + 26, "#596372")                                               # junta
    R(X0, Y1 - 3, X1, Y1, "#363d47")
    shadow(X0, Y1, X1, 6)
    block(x0, y0, x1, y1)
building(*BUILDING, *DOOR)
# su puerta: la compuerta del Hangar (compuerta.py), cerrada; se abre con la tarjeta de nivel 3 (fotogramas: tools/canon_events.rb)
DOOR_CELLS = cells(DOOR[0] - 1, BUILDING[3] - 2, DOOR[1] + 1, BUILDING[3])           # (con el marco y el lector)
swaps = gate_swaps(F, DOOR[0] * A, (DOOR[1] + 1) * A, (BUILDING[3] + 1) * A, DOOR_CELLS)

# la puerta de carga (al sur), como la salida de un interior de Pokemon: su muro de acero visto desde arriba (con nieve) y, en
# medio, la compuerta abierta (hueco oscuro) con el felpudo de rayas de aviso delante; se sale pulsando abajo desde el
gx0, gx1, gy = GATE[0] * A, (GATE[1] + 1) * A, (H - 1) * A
for cx0, cx1 in ((OX + 13, GATE[0] - 1), (GATE[1] + 1, OX + 20)):
    X0, X1 = cx0 * A, (cx1 + 1) * A
    R(X0, gy, X1, gy + A, "#5d6873"); R(X0, gy, X1, gy + 5, "#e8eef5"); R(X0, gy + 5, X1, gy + 6, "#aeb9c7")   # tapa con nieve
    R(X0, gy + 6, X1, gy + 7, "#7a8692")
    F.blocked |= cells(cx0, H - 1, cx1, H - 1)
for k, yy in enumerate(range(gy, gy + A)): R(gx0, yy, gx1, yy + 1, lerp("#2b3338", "#0d1116", k / (A - 1)))
R(gx0 - 3, gy, gx0, gy + A, "#3c464d"); R(gx1, gy, gx1 + 3, gy + A, "#3c464d")
for xx in range(gx0, gx1):
    for yy in range(gy - 7, gy):
        d.point((xx, yy), fill=C("#9c8740" if ((xx + yy) // 4) % 2 == 0 else "#2a2e2c"))
R(gx0, gy - 8, gx1, gy - 7, "#6b777c")

# se pisa lo que se ve de valle (casi entera la casilla), no lo tapado
cov = valley.reshape(H, A, W, A).mean(axis=(1, 3))
walk = {(x, y) for y in range(H) for x in range(W) if cov[y, x] >= 0.75} - F.blocked
F.grass = snow_grass(GRASS, A)
F.save("canon", "Shadow Moses Canyon", walk, swaps=swaps)
json.dump({"floor": sorted(map(list, FLOOR)), "arrive": [16, 56], "gate": [[x, H - 1] for x in range(GATE[0], GATE[1] + 1)],
           "door": [[x, BUILDING[3]] for x in range(DOOR[0], DOOR[1] + 1)], "door_cells": sorted(DOOR_CELLS), "cameras": CAMERAS, "ox": OX},
          open(OUT + "canon_points.json", "w"))
print("canon listo")
