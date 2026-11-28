#!/usr/bin/env python3
"""Ruta de escape de Shadow Moses (MGS1, cap. 26-27; fiel al mapa de VGCartography 11 Escape Route.png):
  1. escape_tunel (mapa 132, 24x120 vertical Norte -> Sur): pasillo desde 130 (oeste) -> aparcamiento subterraneo con los Jeeps ->
     tunel recto hacia el Sur con 2 controles y, entre ellos, un tramo libre en el que conduce el jugador (garita central, franjas STOP y bidones), tramo estrecho de roca derrumbada,
     tramo dividido con mediana de hormigon y boca de salida al amanecer.
  2. escape_salida (mapa 133, 30x36): fachada B-03 y carretera exterior al amanecer arriba -> cornisa nevada del choque ->
     acantilado rocoso con sendero nevado en zigzag a la izquierda -> planicie helada abajo con la motonieve.
Uso: PYTHONPATH=tools/pilfix python3 tools/blocks/escape_blocks.py"""
import sys, json
sys.path.insert(0, "tools/blocks"); sys.path.insert(0, "tools")
import numpy as np
from PIL import Image, ImageDraw
from sotano import Floor, A, cells, OUT, lerp, hexc, SLAB
from subterraneo import cap_union
from paintlib import dither_levels, rng
from nieve import SNOW, drum, periodic, ramp
import montacargas as mc

# ==================== 1. TUNEL DE ESCAPE (132, NORTE -> SUR, CON BUCLE INFINITO SIN COSTURAS) ====================
# La calzada, de 11 casillas (columnas LX..RX): caben tres carriles del jeep (LANES; el jeep mide 3 casillas de ancho, JEEP_HALF a cada lado de
# su centro) sin tocar bordillos, muros, mediana, garitas ni rocas (se comprueba abajo). Los controles: la garita en su isleta, en medio (en
# el carril de en medio, como la mediana), y una barrera a cada lado (las pone escape.rb, que las abre); el jeep va por la izquierda. La
# mediana cierra el carril de en medio y el derrumbe, el de la derecha
S = 24                                                                          # (el tramo libre entre los dos controles: filas de mas)
W, H = 24, 96 + S
F = Floor(W, H); R, d, C = F.R, F.d, F.C
LX, RX = 8, 18                                                                  # (la calzada: columnas 8 a 18)
LANES, JEEP_HALF, JEEP_LEN = (10.5, 13.5, 16.5), 1.55, 4.5                      # (los carriles; el jeep: medio ancho y largo, en casillas)
CPS = (20, 30 + S)                                                                 # (la fila de la barrera de cada control)
PY0 = 61 + S                                                                      # (el derrumbe: filas PY0..PY0+6)
CHASE = (42 + S, 54 + S)                                                              # (el tramo de la persecucion, que se repite: 12 filas)
VIEW_UP, VIEW_DOWN = 8.4, 2.6                                                   # (lo que se ve por encima y por debajo del jeep: escape.rb, camera y CAM_Y)
MEDIANS = ((71 + S, 76 + S), (81 + S, 86 + S))
MED_X = (13.5 - 0.62, 13.5 + 0.62)                                              # (la mediana, centrada en el carril de en medio)
ROCK_X = 15.3                                                                   # (el derrumbe, de aqui a la derecha: el carril de la derecha)

CORR = cells(0, 7, 7, 9)
GARAGE = cells(8, 4, 21, 10)
ROAD = cells(LX, 11, RX, H - 1)
ISLE_X = (13.5 - 0.9, 13.5 + 0.9)                                              # (la isleta de cada garita, en el carril de en medio)

F.paint(CORR | GARAGE, SLAB)
asphalt = np.clip(SLAB.astype(int) * 0.72 + np.array([-4, -2, 2]), 0, 255).astype(np.uint8)
F.paint(ROAD, asphalt)

# muros del fondo del pasillo (y=4..6) y del aparcamiento (y=0..3)
F.face(0, 7, 6, "steel", top=False, rows=3)
F.face(8, 21, 3, "steel", top=False, rows=4)
mc.wall_lamps(F, [10 * A + 4, 14 * A + 4, 18 * A + 4], 14)

# ---------- los muros del tunel: dos casillas de hormigon junto a la calzada (con sus costillas cada tramo, sus tubos y sus lamparas) y, detras,
# la roca en la que esta excavado; el muro del pasillo y del aparcamiento, de una pieza (cap_union) ----------
WALLS = (cells(0, 0, 7, 3) | cells(0, 10, LX - 1, H - 1) | cells(22, 0, 23, H - 1) | cells(RX + 1, 11, 21, H - 1)) - CORR - GARAGE - ROAD
cap_union(F, WALLS)
STONE = ramp("#22272a", "#2a2f33", "#333a3e", "#3d4448")[dither_levels(
    np.tile(periodic(64, 77, ((3, 1.0), (1, 0.4))), (H * A // 64 + 1, W * A // 64 + 1))[:H * A, :W * A], 4, 0.6)]
for x, y in WALLS:
    if y < 11 or LX - 2 <= x <= RX + 2: continue                                # lejos de la calzada: la roca (en sombra)
    F.R(x * A, y * A, (x + 1) * A, (y + 1) * A, (0, 0, 0, 0)); F.G[y * A:(y + 1) * A, x * A:(x + 1) * A] = STONE[y * A:(y + 1) * A, x * A:(x + 1) * A]
F.d = ImageDraw.Draw(F.obj)
for y in range(11, H):
    R((LX - 2) * A - 2, y * A, (LX - 2) * A + 2, (y + 1) * A, "#3c464d")       # (el canto del hormigon contra la roca, a 2 casillas de la calzada)
    R((RX + 3) * A - 2, y * A, (RX + 3) * A + 2, (y + 1) * A, "#3c464d")
    if y % 6 == 3:                                                             # las costillas del tunel: una banda de hormigon de lado a lado
        for lx0, lx1 in ((LX - 2, LX), (RX + 1, RX + 3)):
            R(lx0 * A, y * A + 2, lx1 * A, y * A + 9, "#3d464c"); R(lx0 * A, y * A + 2, lx1 * A, y * A + 3, "#5b666d")
            R(lx0 * A, y * A + 9, lx1 * A, y * A + 11, (8, 12, 22, 90))
# los tubos de la pared izquierda (racimo de grosores distintos, con sus abrazaderas) y la bandeja de cables de la derecha (salvo en las garitas
# y en el derrumbe)
for y in range(11, H):
    PX = LX * A - 13
    for off, w, base, lite in ((0, 5, "#55606a", "#8a96a0"), (6, 3, "#6a5a44", "#a08a64"), (10, 2, "#4c565e", "#7c8890")):
        R(PX + off, y * A, PX + off + w, (y + 1) * A, base); R(PX + off, y * A, PX + off + 1, (y + 1) * A, lite)
    if y % 6 == 0: R(PX - 1, y * A + 6, PX + 13, y * A + 9, "#2e353b"); R(PX - 1, y * A + 6, PX + 13, y * A + 7, "#6c7880")
    if PY0 <= y <= PY0 + 6: continue
    BX = (RX + 1) * A + 3
    R(BX, y * A, BX + 8, (y + 1) * A, "#2a3035"); R(BX + 1, y * A, BX + 7, (y + 1) * A, "#3a4248")
    for k, col in ((2, "#7a3a2c"), (4, "#3c5a3c"), (6, "#4a4f8a")): R(BX + k, y * A, BX + k + 1, (y + 1) * A, col)   # (los cables)
# las lamparas (cada 6 filas, a los dos lados) con su charco de luz en el asfalto
yy_, xx_ = np.mgrid[0:F.AH, 0:F.AW]
light = np.zeros((F.AH, F.AW))
for y in range(12, 91 + S, 6):
    for X in [LX * A - 2] + ([] if PY0 <= y <= PY0 + 6 else [(RX + 1) * A - 2]):
        R(X - 1, y * A + 2, X + 5, y * A + 14, "#2a3136"); R(X, y * A + 3, X + 4, y * A + 13, "#9fd8f0"); R(X + 1, y * A + 4, X + 3, y * A + 12, "#e6fbff")
        light += np.clip(1 - np.hypot((xx_ - X) / 64, (yy_ - (y * A + 8)) / 30), 0, 1) ** 1.6
road_m = np.zeros((F.AH, F.AW), bool)
for x, y in ROAD: road_m[y * A:(y + 1) * A, x * A:(x + 1) * A] = True
L = np.clip(light, 0, 1)[..., None] * road_m[..., None]
F.G[:] = np.clip(F.G.astype(float) + L * np.array([26, 32, 36]), 0, 255).astype(np.uint8)
F.d = ImageDraw.Draw(F.obj)

# ---------- la calzada: bordillos, lineas de borde, las dos que separan los carriles, el desgaste de las ruedas, juntas y alguna mancha ----------
def in_median(y): return any(m0 <= y <= m1 for m0, m1 in MEDIANS)
for y in range(11, H):
    broken = PY0 <= y <= PY0 + 6                                                     # (el derrumbe se lleva el bordillo y la linea de la derecha)
    for X0_, X1_ in ((LX * A, LX * A + 6),) + (() if broken else (((RX + 1) * A - 6, (RX + 1) * A),)):   # el bordillo: tapa clara, cara en sombra
        R(X0_, y * A, X1_, (y + 1) * A, "#5d686f")
    R(LX * A + 1, y * A, LX * A + 3, (y + 1) * A, "#7c8890"); R(LX * A + 6, y * A, LX * A + 8, (y + 1) * A, (8, 12, 22, 70))
    if not broken: R((RX + 1) * A - 6, y * A, (RX + 1) * A - 4, (y + 1) * A, "#7c8890"); R((RX + 1) * A - 12, y * A, (RX + 1) * A - 10, (y + 1) * A, "#b9c0c4")
    R(LX * A + 10, y * A, LX * A + 12, (y + 1) * A, "#b9c0c4")                 # lineas de borde
    for cx in LANES:                                                           # el desgaste de las ruedas, por carril
        R(int(cx * A) - 18, y * A, int(cx * A) - 14, (y + 1) * A, (6, 10, 14, 26)); R(int(cx * A) + 14, y * A, int(cx * A) + 18, (y + 1) * A, (6, 10, 14, 26))
    if y % 12 == 7 and 11 < y < 90 + S: R(LX * A + 12, y * A, (RX + 1) * A - 12, y * A + 1, (8, 12, 22, 60))   # juntas de la losa
    if y % 2 == 0 and 13 < y < 91 + S and not broken and not in_median(y) and not any(cy - 2 <= y <= cy + 1 for cy in CPS):
        for xl in (12.0, 15.0):                                                # las lineas discontinuas entre carriles
            R(int(xl * A) - 1, y * A + 3, int(xl * A) + 2, (y + 1) * A - 3, "#c8cfd4")
for x, y, rx_, ry_ in ((10.5, 29, 9, 5), (10.5, 41, 9, 5), (16.5, 47 + S, 7, 4), (10.5, 73 + S, 8, 4), (16.5, 85 + S, 6, 3)):   # manchas de aceite (en su sitio del tramo: el
    F.d.ellipse((x * A - rx_, y * A + 8 - ry_, x * A + rx_, y * A + 8 + ry_), fill=(10, 12, 16, 70))   #   bucle repite cada 12 filas igual)
F.d = ImageDraw.Draw(F.obj)

# ---------- el aparcamiento: plazas pintadas, el rotulo y la flecha del tunel ----------
for bx in (10, 13, 16, 19, 22):
    X_ = bx * A if bx < 22 else 22 * A - 4                                     # (la ultima, la de cierre, contra el muro de la derecha)
    R(X_, 4 * A + 4, X_ + 2, 7 * A, "#b9a24c")                                 # las lineas de las plazas (arriba, contra el muro)
R(10 * A, 4 * A + 4, 22 * A - 2, 4 * A + 6, "#b9a24c")
from hangar_rooms import Room
F.GLYPHS = Room.GLYPHS                                                         # (los rotulos de plantilla de las salas)
Room.sign(F, 12 * A + 6, 1 * A + 10, "B-03")
Room.sign(F, 4 * A, 4 * A + 14, "B-03")
AX = int(13.5 * A)
R(AX - 2, 12 * A + 2, AX + 2, 13 * A + 6, "#c8cfd4")                           # la flecha pintada al empezar el tunel (hacia abajo)
for k in range(8): R(AX - 8 + k, 13 * A + 6 + k, AX + 8 - k, 13 * A + 7 + k, "#c8cfd4")

# ---------- los dos controles: la linea de STOP de lado a lado y, en medio, la garita en su isleta (con su franja de aviso, su ventana y su luz),
# con el poste de cada barrera a sus lados (los brazos, los de escape.rb) ----------
for cy in CPS:
    R(LX * A + 12, (cy - 2) * A + 4, (RX + 1) * A - 12, (cy - 2) * A + 9, "#c8cfd4")   # la linea de STOP
    IX0, IX1, IY0, IY1 = int(ISLE_X[0] * A), int(ISLE_X[1] * A), (cy - 1) * A, (cy + 1) * A + 4   # la isleta: bordillo y franja de aviso
    R(IX0 + 2, IY0 + 4, IX1 + 3, IY1 + 4, (8, 12, 22, 80))
    R(IX0, IY0, IX1, IY1, "#5d686f"); R(IX0 + 2, IY0 + 2, IX1 - 2, IY1 - 4, "#7c8890")
    for yy in range(IY0 + 2, IY1 - 4):
        col = "#b9a24c" if (yy // 4) % 2 == 0 else "#33393c"
        R(IX0 + 2, yy, IX0 + 4, yy + 1, col); R(IX1 - 4, yy, IX1 - 2, yy + 1, col)
    for k, yy in enumerate(range(IY1 - 4, IY1)): R(IX0, yy, IX1, yy + 1, lerp("#5d686f", "#363e44", k / 3))
    GX0, GX1, GY0 = IX0 + 5, IX1 - 5, IY0 + 2                                    # la garita: techo con luz, frente con su ventana y su puerta
    R(GX0 - 1, GY0 - 8, GX1 + 1, GY0 + 4, "#8a969e"); R(GX0 - 1, GY0 - 8, GX1 + 1, GY0 - 7, "#b0bcc4")
    for k, yy in enumerate(range(GY0 + 4, GY0 + 2 * A - 6)): R(GX0, yy, GX1, yy + 1, lerp("#4a545b", "#2f373c", k / (2 * A - 11)))
    R(GX0 + 3, GY0 + 8, GX1 - 3, GY0 + 16, "#6da8b8"); R(GX0 + 4, GY0 + 9, GX0 + 7, GY0 + 12, "#b8dde8")
    R(GX0 + 6, GY0 + 18, GX1 - 6, GY0 + 2 * A - 6, "#262d33")
    R(GX1 - 5, GY0 - 12, GX1 - 1, GY0 - 8, "#d97a2b"); R(GX1 - 4, GY0 - 11, GX1 - 2, GY0 - 10, "#ffd27a")   # (su luz de aviso)
    F.shadow(GX0, GY0 + 2 * A - 6, GX1, 3)
    for PX_ in (IX0 - 4, IX1 + 1):                                              # los postes de las barreras, a los lados de la isleta
        R(PX_, cy * A - 12, PX_ + 4, cy * A + 8, "#3a434a"); R(PX_ + 1, cy * A - 11, PX_ + 3, cy * A - 7, "#8a969e")
    F.blocked |= cells(13, cy - 1, 13, cy)

# ---------- el derrumbe (filas PY0..PY0+6, a la derecha): el muro reventado y rocas de distintos tamanos en 3/4 que cierran el carril de la derecha ----------
PINCH = cells(15, PY0, RX, PY0 + 6)
F.blocked |= PINCH
R((RX + 1) * A, PY0 * A, (RX + 4) * A, (PY0 + 7) * A, (0, 0, 0, 0))
F.G[PY0 * A:(PY0 + 7) * A, (RX + 1) * A:(RX + 4) * A] = STONE[PY0 * A:(PY0 + 7) * A, (RX + 1) * A:(RX + 4) * A]   # (el muro, reventado: la roca de detras)
for yy in range(PY0 * A, (PY0 + 7) * A):                                         #   sus bordes rotos
    t_ = (yy - PY0 * A) / (7 * A)
    if t_ < 0.08 or t_ > 0.92: continue
    e = int(3 * np.sin(yy * 0.9) + 2 * np.cos(yy * 0.37))
    R((RX + 1) * A + e, yy, (RX + 1) * A + e + 3, yy + 1, "#4a555c")
rocks = [(x, PY0 + dy, r) for x, dy, r in ((18.2, 1.2, 26), (16.9, 2.6, 19), (18.4, 3.8, 23), (16.4, 4.4, 14), (17.6, 5.6, 18), (16.0, 2.0, 10),
                                            (16.1, 5.9, 9), (18.7, 6.3, 12), (16.8, 0.7, 11))]
ROCK_C = ("#3a3734", "#4e4a46", "#64605a", "#7d7870", "#9a948a")              # (gris pardo apagado, como la roca del Canon)
from contextlib import contextmanager
@contextmanager
def on(img, fl=None):
    """dibujar en img (del tamano del mapa) en vez de en el mapa (F, u otro: fl): R mezcla lo semitransparente en su .obj"""
    fl = fl or F; obj0 = fl.obj; fl.obj = img; fl.d = ImageDraw.Draw(img)
    try: yield
    finally: fl.obj = obj0; fl.d = ImageDraw.Draw(obj0)
def boulder(cx, cy, r, seed):
    """una roca en 3/4 de caras planas: el contorno irregular (contorno oscuro de la propia roca), la cara de delante en sombra, la de un lado a
    media luz y la tapa con luz; alguna grieta"""
    g = rng(seed).random(16)
    ang = np.linspace(0, 2 * np.pi, 9)[:-1] + g[:8] * 0.35
    rad = r * (0.78 + 0.3 * g[8:16])
    pts = [(cx + np.cos(a) * rr, cy + np.sin(a) * rr * 0.78) for a, rr in zip(ang, rad)]
    F.d.polygon(pts, fill=C(ROCK_C[0]))
    inner = [(cx + (x - cx) * 0.9, cy + (y - cy) * 0.9 - 1) for x, y in pts]
    F.d.polygon(inner, fill=C(ROCK_C[1]))                                       # la cara de delante (en sombra)
    top = [(cx + (x - cx) * 0.82, cy - r * 0.18 + (y - cy) * 0.55) for x, y in pts]
    F.d.polygon(top, fill=C(ROCK_C[3]))                                         # la tapa (con luz)
    side = [top[3], top[2], inner[2], inner[3]]                                 # un lado, a media luz
    F.d.polygon(side, fill=C(ROCK_C[2]))
    F.d.line([top[6], top[7], top[0]], fill=C(ROCK_C[4]), width=1)              # (el canto de arriba, con mas luz)
    F.d.line((cx - r * 0.1, cy, cx + r * 0.25, cy + r * 0.4), fill=C(ROCK_C[0]), width=1)
def rocks_on(img, road=False):
    """el derrumbe (su sombra, las rocas y las piedrecitas sueltas) sobre img, del tamano del mapa; road: su sombra, solo en la calzada (suelto,
    contra el muro entero)"""
    sh = Image.new("L", img.size, 0); sd = ImageDraw.Draw(sh)
    for cx_, cy_, r_ in rocks: sd.ellipse((cx_ * A - r_ + 3, cy_ * A + r_ * 0.3, cx_ * A + r_ + 6, cy_ * A + r_ * 0.7 + 5), fill=255)
    if road: sd.rectangle(((RX + 1) * A, 0, img.width, img.height), fill=0)
    img.alpha_composite(Image.merge("RGBA", (*[Image.new("L", sh.size, v) for v in (8, 12, 22)], sh.point(lambda v: v * 90 // 255))))
    with on(img):
        for k, (cx_, cy_, r_) in enumerate(sorted(rocks, key=lambda r: r[1])): boulder(cx_ * A, cy_ * A, r_, 900 + k)
        for k in range(26):                                                      # piedrecitas sueltas, junto a las rocas
            r_ = rng(500 + k).random(3)
            X_, Y_ = int(ROCK_X * A + r_[0] * 3.2 * A), int((PY0 - 0.4) * A + r_[1] * 7.6 * A)
            R(X_, Y_, X_ + 2 + int(r_[2] * 2), Y_ + 2, ROCK_C[2]); R(X_, Y_ + 2, X_ + 2 + int(r_[2] * 2), Y_ + 3, ROCK_C[0])
rocks_on(F.obj)
ROCK_SPAN = (min(cx - r / A for cx, _, r in rocks), PY0 - 0.6, PY0 + 7.2)                 # (lo que ocupan las rocas: x minima, filas)

# ---------- la mediana: barrera de hormigon en 3/4 (tapa con luz, cara en sombra) con chevrones en sus extremos, en el carril de en medio ----------
def median_on(img, m0, m1):
    """un tramo de mediana, de la fila m0 a la m1, sobre img, del tamano del mapa"""
    with on(img):
        MX0, MX1 = int(MED_X[0] * A), int(MED_X[1] * A)
        R(MX0 + 2, m0 * A + 4, MX1 + 3, (m1 + 1) * A + 4, (8, 12, 22, 80))                # (su sombra, abajo a la derecha)
        R(MX0, m0 * A, MX1, (m1 + 1) * A, "#4b555c")
        R(MX0 + 2, m0 * A, MX1 - 2, (m1 + 1) * A - 6, "#7c8890"); R(MX0 + 3, m0 * A, MX0 + 5, (m1 + 1) * A - 6, "#a3afb7")   # su tapa
        for k, yy in enumerate(range((m1 + 1) * A - 6, (m1 + 1) * A)): R(MX0, yy, MX1, yy + 1, lerp("#5d686f", "#363e44", k / 5))   # su frente
        for yy in range(m0 * A + 12, (m1 + 1) * A - 8, 2 * A): R(MX0 + 2, yy, MX1 - 2, yy + 1, "#5d686f")   # (juntas)
        for yb in (m0 * A + 2, (m1 + 1) * A - 14):                                                         # chevrones de aviso
            for k in range(8):
                for xx in range(MX0 + 2, MX1 - 2):
                    if ((xx - MX0 + k) // 3) % 2 == 0: R(xx, yb + k, xx + 1, yb + k + 1, "#b9a24c")
for m0, m1 in MEDIANS:
    median_on(F.obj, m0, m1); F.blocked |= cells(13, m0, 13, m1)

# ---------- la boca del sur: la claridad del amanecer, que entra desde bastante antes y va a mas (sin corte), y algo de nieve fundida en ella ----------
yy, xx = np.mgrid[0:F.AH, 0:F.AW]
glow_t = np.clip((yy - (84 + S) * A) / (11 * A), 0, 1) ** 1.8                         # (de la fila 84 a la boca, cada vez mas: despues de la persecucion)
in_tunnel = np.clip(1 - np.maximum(0, np.abs(xx - 13.5 * A) - 5.5 * A) / (2.5 * A), 0, 1) * 0.75 + 0.25
dawn = np.zeros((F.AH, F.AW, 4), np.uint8)
dawn[..., :3] = (236, 228, 212); dawn[..., 3] = (glow_t * in_tunnel * 205).astype(np.uint8)
F.obj.alpha_composite(Image.fromarray(dawn, "RGBA"))
SN_T = np.tile(SNOW, (F.AH // 128 + 1, F.AW // 128 + 1, 1))[:F.AH, :F.AW].astype(float)
side_ = np.minimum(xx - LX * A, (RX + 1) * A - xx) / A
snow_a = np.clip((yy - ((91.5 + S) * A - 26 * np.exp(-np.clip(side_, 0, None) * 1.3))) / (2.2 * A), 0, 1) * ((xx >= LX * A) & (xx < (RX + 1) * A))   # (mas junto a las paredes)
F.G[:] = (F.G * (1 - snow_a[..., None] * 0.85) + SN_T * snow_a[..., None] * 0.85).astype(np.uint8)
F.d = ImageDraw.Draw(F.obj)

# ---------- el jeep no toca nada: por la izquierda hasta cada control (para delante de la barrera) y del ultimo a la persecucion; en la
# persecucion, por los tres carriles del tramo que se repite; y al final, por el de la izquierda hasta la boca ----------
CURB = (LX + 0.4, RX + 1 - 0.4)
def hits(cx, base):
    x0, x1, y0, y1 = cx - JEEP_HALF, cx + JEEP_HALF, base - JEEP_LEN, base
    if x0 < CURB[0] or x1 > CURB[1]: return "el bordillo"
    if any(y1 > m0 and y0 < m1 + 1 for m0, m1 in MEDIANS) and x1 > MED_X[0] and x0 < MED_X[1]: return "la mediana"
    if y1 > ROCK_SPAN[1] and y0 < ROCK_SPAN[2] and x1 > ROCK_SPAN[0]: return "las rocas"
    if any(y1 > cy - 1 and y0 < cy + 1.3 for cy in CPS) and x1 > ISLE_X[0] and x0 < ISLE_X[1]: return "una garita"
    return None
JEEP_STOPS = [cy - 2.6 for cy in CPS]                                          # (donde para el jeep, antes de cada barrera)
for base in np.arange(12.0, CHASE[0] + 0.01, 0.25):                                       # el camino, por la izquierda (las barreras, abiertas al pasar)
    h = hits(LANES[0], base); assert not h, f"el jeep, por la izquierda en la fila {base}, toca {h}"
for cy, stop in zip(CPS, JEEP_STOPS): assert stop < cy, "el jeep tiene que parar antes de la barrera"
FREE = (CPS[0] + 1.3 + JEEP_LEN, CPS[1] - 10.0)
assert FREE[1] + 3 < CPS[1] - 6, "al volver a la izquierda, el jeep pasaria por encima de los soldados del segundo control (filas cy-5 y cy-3)"
FREE_LOOP = (30, 42)                                                            # (y, mientras dura, el tramo libre se repite: estas 12 filas)
assert CPS[0] + 1.3 < FREE_LOOP[0] - VIEW_UP and CPS[1] - 2 > FREE_LOOP[1] + VIEW_DOWN, "en el bucle del tramo libre se ve un control"                                 # entre los controles conduce el jugador, por los tres carriles (escape.rb,
for lane in LANES:                                                               #   free_drive; luego, en medio segundo, vuelve a la izquierda)
    for base in np.arange(FREE[0], FREE[1] + 3.01, 0.25):
        h = hits(lane, base); assert not h, f"el jeep, en el carril {lane} del tramo libre (fila {base}), toca {h}"
VIEW = (CHASE[0] - VIEW_UP, CHASE[1] + VIEW_DOWN)                               # lo que se ve en la persecucion: nada que no se repita
assert all(cy + 1.3 < VIEW[0] for cy in CPS), f"en la persecucion se ve un control (lo que se ve: filas {VIEW})"
assert ROCK_SPAN[1] > VIEW[1] and all(m0 > VIEW[1] for m0, _ in MEDIANS), f"en la persecucion asoman las rocas o la mediana (filas {VIEW})"
for lane in LANES:                                                               # la persecucion
    for base in np.arange(CHASE[0], CHASE[1] + 0.01, 0.25):
        h = hits(lane, base); assert not h, f"el jeep, en el carril {lane} de la persecucion (fila {base}), toca {h}"
for base in np.arange(CHASE[1], 92.6 + S, 0.25):                                       # la salida, por la izquierda
    h = hits(LANES[0], base); assert not h, f"el jeep, saliendo por la izquierda (fila {base}), toca {h}"
assert hits(LANES[1], MEDIANS[0][0] + 3) == "la mediana" and hits(LANES[2], PY0 + 3) == "las rocas" and hits(LANES[1], CPS[0] + 1) == "una garita", \
    "la mediana, el derrumbe y las garitas tienen que cerrar su carril"
import re                                                                       # el plugin (escape.rb) lleva las mismas filas: que casen
PLUG = open("game/Plugins/[MG] Metal Gear/escape.rb").read()
assert re.search(r"ROWS = 132, \[(\d+), (\d+)\]", PLUG).groups() == tuple(map(str, CPS)), "MGBarrier::ROWS (escape.rb) no son los CPS"
assert re.search(r"LOOP = \[([\d.]+), ([\d.]+)\]", PLUG).groups() == tuple(f"{v:.1f}" for v in CHASE), "MGEscape::LOOP (escape.rb) no es CHASE"
assert re.search(r"FREE_LOOP, FREE_SECS = \[([\d.]+), ([\d.]+)\]", PLUG).groups() == tuple(f"{v:.1f}" for v in FREE_LOOP), "MGEscape::FREE_LOOP (escape.rb) no es FREE_LOOP"
assert f"py >= {92.5 + S}" in PLUG, "la boca de final_run (escape.rb) no es la de \"exit\""

# ---------- las piezas de las fases de la persecucion (escape.rb): el derrumbe y un tramo de mediana del mapa, sueltos, para que vayan apareciendo
# en el tramo que se repite segun le quede vida a Liquid. Sus recortes (casillas): el derrumbe, columnas 14-21 (contra el muro) y filas PY0-1 a PY0+8; la
# mediana, columnas 12-15 y de su primera fila a 2 por debajo de la ultima (su sombra) ----------
PIECES = {"rocas": (lambda im: rocks_on(im, road=True), (14, PY0 - 1, 21, PY0 + 8)), "mediana": (lambda im: median_on(im, *MEDIANS[0]), (12, MEDIANS[0][0], 15, MEDIANS[0][1] + 2))}
for name, (draw_, (x0_, y0_, x1_, y1_)) in PIECES.items():
    im = Image.new("RGBA", F.obj.size, (0, 0, 0, 0)); draw_(im)
    bb = im.getbbox()
    pc = im.crop((x0_ * A, y0_ * A, x1_ * A, y1_ * A)); assert x0_ * A <= bb[0] and bb[2] <= x1_ * A and y0_ * A <= bb[1] and bb[3] <= y1_ * A, f"{name}: se sale de su recorte"
    pc.resize((pc.width * 2, pc.height * 2), Image.NEAREST).save(f"game/Graphics/Pictures/escape_{name}.png")
assert ROCK_SPAN[0] > LANES[1] + JEEP_HALF and MED_X[0] > LANES[0] + JEEP_HALF and MED_X[1] < LANES[2] - JEEP_HALF, "cada pieza cierra solo su carril"

WALK = ((CORR | GARAGE | ROAD) - F.blocked)
n1 = F.save("escape_tunel", "Shadow Moses Escape Tunnel", WALK)
Image.open(OUT + "escape_tunel_preview.png").save("work/capturas/escape_tunel_mapa.png")

# ==================== 2. SALIDA EXTERIOR AL AMANECER (133) ====================
# De arriba abajo: el cielo del amanecer; el edificio B-03 (techo nevado, nieve.snow_building) con la boca del tunel; la carretera con sus
# montones de nieve y el guardarrail, roto por donde se salieron los jeeps; la cornisa nevada del choque, con sus rodadas; el acantilado de
# roca como los de B/N (acantilado.anil_band, las piezas de roca de Pokemon Anil) con el sendero en zigzag tallado y sus escalones
# arriba; y la llanura nevada con rocas (y el trineo: su evento). A los lados, OX columnas mas del mismo terreno que no se pisan, tras una
# barrera de rocas nevadas: lo que se pisa no llega al borde (como en Pokemon; en un mapa unido la camara no se para en el borde)
from scipy import ndimage
from acantilado import carved_stairs, cliff_walls
from pino import pine
from nieve import snow_building
OX, PW = 8, 30                                                                  # (el margen de cada lado y el ancho de lo que se pisa)
EW, EH = PW + 2 * OX, 44
E = Floor(EW, EH); ER = E.R
GROUND = cells(0, 0, EW - 1, EH - 1)
SN_E = np.tile(SNOW, (E.AH // 128 + 1, E.AW // 128 + 1, 1))[:E.AH, :E.AW]
E.G[:] = SN_E
for y in range(0, A):                                                          # el cielo del amanecer, por encima del edificio
    ER(0, y, E.AW, y + 1, lerp("#bfb3c9", "#ead7cb", y / (A - 1)))
E.G[:A] = np.array(Image.fromarray(E.G[:A]).convert("RGB"))
for y in range(0, A): E.G[y, :] = lerp("#bfb3c9", "#ead7cb", y / (A - 1))
E.obj.paste((0, 0, 0, 0), (0, 0, E.AW, A)); E.d = ImageDraw.Draw(E.obj)
# el edificio B-03: techo nevado (filas 1-2) y su frente (filas 3-4), con la boca del tunel (columnas 11-16) y su rotulo
snow_building(E, 0, 1, EW - 1, 4, wall=2)
MX0, MX1 = (OX + 11) * A, (OX + 17) * A
E.obj.paste((0, 0, 0, 0), (MX0, 2 * A + 6, MX1, 5 * A))
for k, yy in enumerate(range(2 * A + 6, 5 * A)): E.G[yy, MX0:MX1] = lerp("#0d1013", "#2a3238", k / (3 * A - 7))   # la boca: oscuro, con algo de
ER(MX0 - 4, 2 * A + 2, MX1 + 4, 2 * A + 8, "#7c8890"); ER(MX0 - 4, 2 * A + 2, MX1 + 4, 2 * A + 3, "#b4bfc6")        #   luz abajo; su dintel
ER(MX0 - 4, 2 * A + 8, MX0, 5 * A, "#5d686f"); ER(MX1, 2 * A + 8, MX1 + 4, 5 * A, "#46515a")                       #   y sus jambas
for xx in range(MX0, MX1):                                                      # (la franja de aviso del dintel)
    for k in range(3): E.d.point((xx, 2 * A + 9 + k), fill=E.C("#b9a24c" if ((xx + k) // 4) % 2 == 0 else "#33393c"))
E.GLYPHS = Room.GLYPHS; Room.sign(E, (OX + 7) * A + 4, 3 * A + 4, "B-03")
mc.wall_lamps(E, [(OX + 10) * A + 2, (OX + 17) * A + 6], 3 * A)
E.blocked |= cells(0, 0, EW - 1, 7)                                             # (el edificio y la carretera: no se vuelve al tunel)
# la carretera (filas 5-7): asfalto con su linea, montones de nieve en los bordes y el guardarrail del sur, roto (9-12) por el choque
E.paint(cells(0, 5, EW - 1, 7), asphalt)
for x in range(0, EW, 2): ER(x * A + 3, 6 * A + 7, (x + 1) * A - 3, 6 * A + 9, "#c4ccd0")
bank = np.zeros((E.AH, E.AW), bool); xs_ = np.arange(E.AW)
for yb, sgn, amp in ((5 * A, 1, 6), (8 * A, -1, 7)):                           # (de la nieve hacia la calzada, en curva)
    h = (amp + 3 * np.sin(xs_ * 0.05) + 2 * np.sin(xs_ * 0.17)).astype(int)
    for x in range(E.AW):
        a_, b_ = (yb, yb + h[x]) if sgn > 0 else (yb - h[x], yb)
        bank[a_:b_, x] = True
E.G[bank] = SN_E[bank]
# (el guardarrail, al final: entero en el mapa y roto aparte, rail)
# la montana, en terrazas en U (el autor): bajo la cornisa del choque, el terreno baja en terrazas de nieve a distintos niveles; cada borde
# de terraza es una curva en U, que en el centro va mas abajo y hacia los lados sube (la cara de roca, la
# del Canon: acantilado.cliff_walls, una por nivel, de la mas alta a la mas baja). Por el
# centro, el sendero de nieve pisada baja en zigzag de terraza en terraza por las escaleras talladas en cada cara, entre rocas; al fondo de
# la U, la llanura del trineo (sin la cueva de MGS1, donde estaba la motonieve: nuestro trineo espera fuera)
ROCK_STOPS = ("#232c3e", "#3c4862", "#5c6a84", "#8290a8", "#aab6c8")             # (la roca del Canon)
CX, RISE = EW / 2, 5.0                                                          # (el centro de la U y cuanto suben las terrazas hasta el borde)
TIERS = [17, 22, 27, 32, 37]                                                    # (en el centro, la fila donde empieza cada terraza bajo su cara)
def curve(k, x): return TIERS[k] - RISE * ((x - CX) / CX) ** 2                  # (en casillas: el borde de la terraza k, en la columna x: una U, que
#                                                                                 en el centro va mas abajo y hacia los lados sube)
xs_px = (np.arange(E.AW) + 0.5) / A
PAD = 4 * A
faces = np.zeros((E.AH, E.AW), bool); face_k = []
for k in range(len(TIERS)):                                                     # de la mas alta a la mas baja
    vp = (np.arange(E.AH + PAD)[:, None] + 0.5) / A > curve(k, xs_px)[None, :]   # (la curva sigue por debajo del mapa: si se repitiera la
    Gp = np.concatenate([E.G, np.repeat(E.G[-1:], PAD, 0)])                     #   ultima fila, la cara se cortaba en vertical en las esquinas)
    f_, _ = cliff_walls(Gp, vp, ROCK_STOPS, seed=330 + k); E.G[:] = Gp[:-PAD]; f_ = f_[:-PAD]
    faces |= f_; face_k.append(f_)
def level(x, y): return sum((y + 0.5) > curve(k, x + 0.5) for k in range(len(TIERS)))   # (0: la cornisa del choque; 5: la llanura)
def is_face(x, y): return faces[y * A:(y + 1) * A, x * A:(x + 1) * A].mean() > 0.3
# el sendero: un tramo por terraza (nivel, x0, x1) y, entre una y otra, la escalera tallada en la cara (columnas)
STAIRS_E = [(OX + 10, OX + 11), (OX + 2, OX + 3), (OX + 11, OX + 12), (OX + 3, OX + 4), (OX + 9, OX + 10)]
PATH = [(1, OX + 2, OX + 11), (2, OX + 2, OX + 12), (3, OX + 3, OX + 12), (4, OX + 3, OX + 10)]
for k, (x0, x1) in enumerate(STAIRS_E):
    st_ = carved_stairs(ER, face_k[k], x0, x1, "#e6edf5", "#5c6a84", "#3c4862", "#232c3e"); E.stairs |= st_
PLAIN_Y = max(y for _, y in st_) + 1                                            # (la primera fila de la llanura, al pie de la ultima escalera)
cells_lvl = lambda lv, xa, xb: {(x, y) for x in range(xa, xb + 1) for y in range(8, EH) if level(x, y) == lv and not is_face(x, y)}
PATH_CELLS = set().union(*(cells_lvl(lv, x0, x1) for lv, x0, x1 in PATH))
# el sendero, de nieve pisada (algo mas gris azulada, con su borde blando), para que se lea por donde se baja
yy_px = (np.arange(E.AH)[:, None] + 0.5); xx_px = np.arange(E.AW)[None, :] + 0.5
FACE_PX = 3 * A + 3                                                             # (lo que sube una cara: cliff_walls)
trod = np.zeros((E.AH, E.AW), bool)
for lv, x0, x1 in PATH:                                                         # (por pixeles, siguiendo la curva de la terraza entre sus dos caras;
    top = curve(lv - 1, xx_px / A) * A + 3; bot = curve(lv, xx_px / A) * A - FACE_PX - 3   #   los extremos, redondeados)
    ends = np.minimum(xx_px - x0 * A, (x1 + 1) * A - xx_px)
    trod |= (yy_px > top) & (yy_px < bot) & (ends > 4) & ((ends > 12) | (np.abs(yy_px - (top + bot) / 2) < (bot - top) / 2 - (12 - ends) * 0.8))
for k, (x0, x1) in enumerate(STAIRS_E):                                         # (y bajo cada escalera, de lado a lado y en el alto de su cara, como
    ys_ = np.nonzero(face_k[k][:, x0 * A + 8])[0]                              #   la tallada (carved_stairs): las une; sin salirse a la cornisa)
    trod[ys_.min():ys_.max() + 3, x0 * A + 3:(x1 + 1) * A - 3] = True
soft_t = ndimage.gaussian_filter(trod.astype(float), 2.2) * (0.88 + 0.24 * rng(77).random((E.AH, E.AW)))
k_ = (np.clip(soft_t, 0, 1) * 0.62 * ~faces)[..., None]
E.G[:] = (E.G * (1 - k_) + np.array(hexc("#aebdd2")) * k_).astype(np.uint8)
edge_t = (soft_t > 0.25) & (soft_t < 0.45) & ~faces; E.G[edge_t] = (E.G[edge_t] * 0.93).astype(np.uint8)   # (su borde, un poco hundido)
# rocas nevadas
def snow_rock(cx, cy, r, seed):
    g = rng(seed).random(16)
    ang = np.linspace(0, 2 * np.pi, 9)[:-1] + g[:8] * 0.35; rad = r * (0.78 + 0.3 * g[8:16])
    pts = [(cx + np.cos(a) * rr, cy + np.sin(a) * rr * 0.75) for a, rr in zip(ang, rad)]
    E.d.ellipse((cx - r + 3, cy + r * 0.3, cx + r + 6, cy + r * 0.75 + 4), fill=(24, 34, 58, 70))
    E.d.polygon(pts, fill=E.C("#2c3548")); E.d.polygon([(cx + (x - cx) * 0.9, cy + (y - cy) * 0.9 - 1) for x, y in pts], fill=E.C("#46536e"))
    top = [(cx + (x - cx) * 0.82, cy - r * 0.2 + (y - cy) * 0.5) for x, y in pts]
    E.d.polygon(top, fill=E.C("#eef3f9")); E.d.line(top[4:7], fill=E.C("#c3cddb"), width=1)   # (nieve encima, su borde en sombra)
rb = rng(910)
def rock_in(x, y, r_=(12, 17), seed=0):                                         # una roca en la casilla (x, y), con su sombra dentro de su fila
    r = int(rb.integers(*r_)); cy = min(y * A + 9 + int(rb.integers(-2, 3)), (y + 1) * A - 3 - (r * 3) // 4)   # (que no flote sobre el canto
    snow_rock(x * A + 8 + int(rb.integers(-2, 3)), cy, r, seed)                                                   #   de la cara de debajo)
def wall_of_rocks(cs, out, seed):                                               # una barrera por las casillas cs: una roca en cada una (sin
    for x, y in sorted(cs, key=lambda c: c[1]):                                 #   huecos: un hueco pareceria un paso) y a veces otra, hacia fuera
        rock_in(x, y, seed=seed + y)
        if rb.random() < 0.5 and not is_face(x + out, y): rock_in(x + out, y, (8, 13), seed + 500 + y)
LEDGE = cells_lvl(0, OX, OX + PW - 1)                                           # lo que se pisa: la cornisa del choque, el sendero y la llanura
PLAIN = {(x, y) for x, y in cells_lvl(5, OX, OX + PW - 1) if y >= PLAIN_Y}
WALK = LEDGE | PATH_CELLS | PLAIN
for lv, x0, x1 in PATH:                                                         # (cada tramo, entre rocas: no se sigue por la terraza)
    wall_of_rocks(cells_lvl(lv, x0 - 1, x0 - 1), -1, 2000 + lv * 37); wall_of_rocks(cells_lvl(lv, x1 + 1, x1 + 1), 1, 2100 + lv * 37)
for side, (xin, xout) in enumerate(((OX - 1, -1), (OX + PW, 1))):               # la barrera de los lados de la cornisa y de la llanura
    wall_of_rocks(cells_lvl(0, xin, xin), xout, 940 + side * 97)
    wall_of_rocks({(x, y) for x, y in cells_lvl(5, xin, xin) if y >= PLAIN_Y}, xout, 1940 + side * 97)
TERR = [c for lv in range(1, 5) for c in sorted(cells_lvl(lv, 0, EW - 1) - PATH_CELLS)]   # (las terrazas que no se pisan: rocas sueltas y
for n in range(70):                                                             #   algun pino, la montana)
    x, y = TERR[int(rb.integers(0, len(TERR)))]
    if any(abs(x - px) < 2 and abs(y - py) < 2 for px, py in PATH_CELLS): continue
    rock_in(x, y, (9, 15), 2500 + n * 13)
for x, y in ((OX - 5, 21), (OX + 24, 22), (OX + 29, 18), (OX - 3, 32), (OX + 33, 29), (OX + 20, 27)):
    if level(x, y) and not is_face(x, y) and not is_face(x + 1, y) and level(x + 1, y) == level(x, y): pine(E, x, y)
for k, (x, y, r) in enumerate(((5, 42, 14), (27, 41, 15), (14, 43, 11))):     # (alguna en la llanura)
    snow_rock((OX + x) * A + 8, y * A + 8, r, 700 + k); WALK.discard((OX + x, y))

# (donde estaba la motonieve de MGS1 espera el trineo de los Sawsbuck: su evento, tools/escape.rb, y trineo.rb)
WALK -= cells(OX + 5, 11, OX + 7, 12) | cells(OX + 16, 11, OX + 18, 12)        # (los dos jeeps volcados del choque, en la cornisa: su sitio)
SLED = (OX + 22, EH - 2)                                                   # (el trineo del final: su evento, en la punta de sus varas)
WALK -= cells(SLED[0] - 1, SLED[1] - 5, SLED[0] + 1, SLED[1])                  # (lo que tapa su dibujo, 102 x 200 px: no se pasa por debajo)
EWALK = (WALK | E.stairs) - E.blocked
E.blocked |= GROUND - EWALK
seen, todo = set(), [(OX + 13, 10)]                                             # (de la cornisa del choque se baja andando a la llanura)
while todo:
    c = todo.pop()
    if c in seen or c not in EWALK: continue
    seen.add(c); todo += [(c[0] + dx, c[1] + dy) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))]
for c in ((STAIRS_E[-1][0], PLAIN_Y), (SLED[0] - 2, SLED[1] - 3), (SLED[0] + 2, SLED[1] - 3)): assert c in seen, f"no se llega a {c} desde la cornisa"
E.blocked |= EWALK - seen; EWALK = seen                                        # (lo que la curva de una cara deja suelto, aparte: no se pisa)
assert not any(x < OX or x >= OX + PW for x, _ in seen), "lo que se pisa llega a los lados"
# el guardarrail del sur (postes cada casilla y la viga con luz arriba): en el mapa, entero; roto (el hueco GR_GAP, con sus cabos doblados hacia
# fuera y las rodadas del jeep de Snake hasta donde se para), aparte: Pictures/escape_guardarrail_roto, el recorte RAIL_CUT (casillas), que pone
# escape.rb (MGCrashSite) cuando el jeep lo rompe, encima del suelo y debajo de los personajes
GR_GAP, RAIL_CUT = ((OX + 9) * A, (OX + 13) * A), (OX + 4, 7, OX + 15, 12)
def rail(broken):
    for x in range(0, E.AW):
        if broken and GR_GAP[0] <= x < GR_GAP[1]: continue
        if x % A == 4: ER(x, 7 * A + 6, x + 3, 8 * A + 4, "#4c565e"); ER(x, 7 * A + 6, x + 1, 8 * A + 4, "#8a96a0")
    for x0, x1 in (((0, GR_GAP[0]), (GR_GAP[1], E.AW)) if broken else ((0, E.AW),)):
        ER(x0, 7 * A + 6, x1, 7 * A + 11, "#7c8890"); ER(x0, 7 * A + 6, x1, 7 * A + 7, "#c3cdd3"); ER(x0, 7 * A + 11, x1, 7 * A + 13, (8, 12, 22, 70))
    if not broken: return
    for k_off in (-7, 7):                                                       # las rodadas: del hueco hasta el jeep de Snake (abajo a la izquierda)
        E.d.line([((OX + 11) * A + k_off, 8 * A), ((OX + 10) * A + k_off, 9 * A + 8), ((OX + 8) * A + k_off, 11 * A)], fill=E.C("#9aa8bc"), width=3)
    E.d.line((GR_GAP[0], 7 * A + 8, GR_GAP[0] + 10, 8 * A + 6), fill=E.C("#7c8890"), width=3)   # (los cabos rotos, doblados hacia fuera)
    E.d.line((GR_GAP[1] - 1, 7 * A + 8, GR_GAP[1] - 12, 8 * A + 8), fill=E.C("#7c8890"), width=3)
    crash_debris()
def crash_debris():                                                             # los restos del choque en el hueco (se ve que no se pasa): el tramo
    g0, g1, yr = GR_GAP[0], GR_GAP[1], 7 * A + 6                                #   arrancado del guardarrail, tumbado de lado, una rueda suelta y
    C_ = E.C                                                                    #   chapas del jeep, con su sombra al suelo
    E.d.ellipse((g0 + 24, yr - 3, g0 + 40, yr + 3), fill=(16, 18, 22, 140))     # (aceite en el asfalto)
    x0, x1, y0, y1 = g0 + 3, g1 - 12, yr + 1, yr + 6                            # el tramo: de lado, algo torcido (de y0 a y1)
    E.d.polygon([(x0 + 2, y0 + 8), (x1 + 3, y1 + 8), (x1 + 1, y1 + 11), (x0, y0 + 11)], fill=(8, 12, 22, 70))   # (su sombra, en la nieve)
    E.d.polygon([(x0, y0), (x1, y1), (x1, y1 + 3), (x0, y0 + 3)], fill=C_("#b4bfc6"))   # (la tapa, con luz)
    E.d.polygon([(x0, y0 + 3), (x1, y1 + 3), (x1, y1 + 7), (x0, y0 + 7)], fill=C_("#6e7a82"))   # (la cara, en sombra)
    E.d.line((x0, y0 + 5, x1, y1 + 5), fill=C_("#5a656d"))                      # (su onda)
    E.d.line((x0, y0 - 1, x1, y1 - 1), fill=C_("#3a4249")); E.d.line((x0, y0 + 8, x1, y1 + 8), fill=C_("#2f363c"))   # (contorno)
    E.d.line((x0 - 1, y0, x0 - 1, y0 + 7), fill=C_("#3a4249")); E.d.line((x1 + 1, y1, x1 + 1, y1 + 7), fill=C_("#3a4249"))
    E.d.line((x0, y0, x0 + 5, y0 + 0), fill=C_("#dfe6ea"))                      # (un brillo)
    px_, py_ = x0 + 12, y0 + 2                                                  # un poste, doblado, aun cogido
    E.d.line((px_, py_, px_ - 4, py_ - 6), fill=C_("#3a4249"), width=3); E.d.line((px_, py_, px_ - 4, py_ - 6), fill=C_("#8a96a0"))
    cx, cy = g1 - 9, yr + 1                                                     # una aleta del jeep, arrancada y abollada (verde oliva: no se sabe
    E.d.ellipse((cx - 8, cy + 6, cx + 9, cy + 10), fill=(8, 12, 22, 80))        #   de cual; a los jeeps no les falta nada que se vea), contra el cabo
    E.d.polygon([(cx - 7, cy + 5), (cx - 5, cy - 2), (cx, cy - 4), (cx + 6, cy - 2), (cx + 8, cy + 6), (cx + 3, cy + 4), (cx - 1, cy + 6)], fill=C_("#2f3324"))
    E.d.polygon([(cx - 6, cy + 4), (cx - 4, cy - 1), (cx, cy - 3), (cx + 5, cy - 1), (cx + 7, cy + 5), (cx + 3, cy + 3), (cx - 1, cy + 5)], fill=C_("#6f6c48"))
    E.d.polygon([(cx - 4, cy - 1), (cx, cy - 3), (cx + 5, cy - 1), (cx + 1, cy)], fill=C_("#a9a57a"))   # (su luz, arriba)
    E.d.line((cx - 1, cy + 1, cx + 3, cy + 3), fill=C_("#4b4a30")); E.d.point((cx - 3, cy + 2), fill=C_("#4b4a30"))   # (abolladuras)
    E.d.arc((cx - 5, cy - 4, cx + 6, cy + 3), 200, 300, fill=C_("#eef3f9"))     # (nieve encima)
    for x_, y_ in ((g0 + 22, yr + 12), (g0 + 46, yr + 13), (g0 - 2, yr + 14)):   # chapas del jeep (verde oliva), con su canto
        E.d.polygon([(x_, y_), (x_ + 5, y_ + 1), (x_ + 4, y_ + 3), (x_, y_ + 2)], fill=C_("#6f6c48"))
        E.d.line((x_, y_, x_ + 5, y_ + 1), fill=C_("#a9a57a")); E.d.line((x_, y_ + 3, x_ + 4, y_ + 4), fill=(8, 12, 22, 90))
roto = E.obj.copy()
with on(roto, E): rail(True)
rail(False)
x0_, y0_, x1_, y1_ = RAIL_CUT
pc = Image.fromarray(E.G).convert("RGBA"); pc.alpha_composite(roto); pc = pc.crop((x0_ * A, y0_ * A, x1_ * A, y1_ * A))
pc.resize((pc.width * 2, pc.height * 2), Image.NEAREST).save("game/Graphics/Pictures/escape_guardarrail_roto.png")
n2 = E.save("escape_salida", "Shadow Moses Escape Exit", EWALK)
Image.open(OUT + "escape_salida_preview.png").save("work/capturas/escape_salida_mapa.png")

json.dump({
    "tunel": {
        "arrive": [1, 8], "jeep_parked": [11, 7], "lanes": list(LANES), "checkpoints": list(CPS), "stops": JEEP_STOPS, "free": list(FREE),
        "loop_a": list(CHASE), "exit": [LANES[0], 92.5 + S]
    },
    "salida": {"ox": OX, "rail_cut": list(RAIL_CUT[:2]), "arrive": [OX + 13, 10], "jeep_player": [OX + 6, 12], "jeep_liquid": [OX + 17, 12],
               "liquid": [OX + 15, 11], "plain": [STAIRS_E[-1][0], PLAIN_Y], "plain_y": PLAIN_Y, "sled": list(SLED)}
}, open(OUT + "escape_points.json", "w"))
print(f"escape_tunel: {n1} baldosas; escape_salida: {n2} baldosas")
