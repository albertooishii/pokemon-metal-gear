#!/usr/bin/env python3
"""El bosque templado de la isla Akun (posjuego, isla de Mewtwo, piso 2 de 5; docs/isla_mewtwo.md, boceto aprobado
work/planos/isla_mewtwo_plano.py, version 2: 60x52 de lo que se pisa; con los margenes de decorado de los mapas de Pokemon, 76x64). De arriba
abajo: el bosque de lo alto sobre un acantilado de basalto (acantilado.anil_band, con la boca de los tuneles de lava: anil_cave), la cascada
que baja por el a una poza y el arroyo que va al rio tibio, que cruza el mapa (sale por los dos lados), con su puente de madera; el sendero
que sube de la costa hasta los tuneles, las aguas termales (pozas entre rocas), el claro, tres zonas de hierba alta (salvajes) y el sitio de
las ruinas antiguas (arte nuevo, por aprobar). Todo lo demas, bosque (bosque.py: las piezas de la vision de Mew, apagadas como en la costa).
Salida en work/blocks/: tileset, bosque_blocks.json, bosque_points.json y la vista previa (work/capturas/bosque_mapa.png).
Uso: PYTHONPATH=tools/pilfix python3 tools/blocks/bosque_blocks.py"""
import sys, json, os
sys.path.insert(0, "tools/blocks"); sys.path.insert(0, "tools")
import numpy as np
from PIL import Image
from sotano import Floor, A, cells, OUT, hexc
from acantilado import anil_band, anil_cave, grass_lip
from nieve import tall_grass, kit_sprite, evo_rocks, evo_shrine, flower_autotile, autos_top_frame, BASALT
from paintlib import rng
from bw_cave import desat
from bosque import mute, cut, lawn, trees
from orilla import water, water_frame, mgs_water, kit_water, bridge, bridge_ew, pond

W, H = 76, 64
MX, MY = 8, 6                                                                   # (el decorado de los lados y de arriba, que no se pisa)
# =============================== PLANO (el boceto, version 4, work/planos/bosque_plano.py: el autor, 30-nov-2026) ===============================
# la cascada, a la derecha del claro de las ruinas; el claro, arriba a la izquierda, pegado al acantilado y rodeado por el foso (solo se llega
# surfeando), con las ruinas contra la roca: su puerta, a la guarida de Ho-Oh; en el claro del sureste, el santuario de Celebi (el del
# Encinar, de Vitro); y los senderos, laberinticos: se cruza el rio por su puente de la derecha
# (de norte a sur) y se vuelve a la izquierda por el bosque hasta la boca de los tuneles; al oeste, por el puente del arroyo (de este a oeste)
TOP = 10                                                                        # el acantilado de arriba: su cara, filas 7-9; lo bajo, desde la 10
CAVE = 48                                                                       # la boca de los tuneles (4 columnas desde la 48), en su cara
FALL = (30, 32)                                                                 # la cascada (columnas) y, debajo, su poza y el arroyo hasta el rio
RIVER0, RIVER1 = 28, 31                                                         # el rio tibio (sus filas), recto de lado a lado: de 4 de ancho,
#                                                                                 para que sus dos orillas casen con la rejilla de los arboles
BRIDGE = (56, 57)                                                               # el puente del rio (columnas): de norte a sur
BRIDGE_EW = (30, 22, 33, 23)                                                    # el del arroyo (sus casillas, x0 y0 x1 y1): de este a oeste
RC0, R0 = 9, TOP - 3                                                            # las ruinas: su columna de la izquierda y su fila de arriba (16x9:
#                                                                                 incrustadas en la roca, su muro del fondo sobre la cara del
#                                                                                 acantilado, con la puerta al pie, que entra en la montana)
RZ = cells(9, TOP, 25, TOP + 9)                                                 # su claro (solo surfeando: el foso, a su derecha y debajo)
MOAT = [(26, TOP, 27, TOP + 11), (8, TOP + 10, 27, TOP + 11)]                   # (a la derecha y debajo; y, pasado el claro, baja al
#                                                                                 rio: el agua no se queda sin salida, el autor)
def oval(cx, cy, rx, ry, seed):                                                 # (una zona redondeada, algo irregular: casillas)
    g = np.random.default_rng(seed).random(8)
    return {(x, y) for x in range(int(cx - rx - 2), int(cx + rx + 3)) for y in range(int(cy - ry - 2), int(cy + ry + 3))
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 < 1 + 0.18 * np.sin(np.arctan2(y - cy, x - cx) * 3 + g[0] * 6)}
Z1, Z2, Z3 = oval(19, 24.6, 10, 2.6, 1), oval(62, 17, 5, 5.5, 2), oval(31, 55, 3.6, 1.8, 3)   # los claros de hierba alta (oeste, este, abajo)
CLEARING, SPRINGS, NOOK = oval(54, 38, 8, 4, 4), oval(21, 40, 7, 4.6, 5), oval(44.5, 15, 3.2, 2.2, 14)   # el sureste, las termas y el rincon
#                                                                                 del objeto (sin salida)
SHRINE = (58, 49)                                                               # el santuario de Celebi (2 casillas de ancho desde aqui, su pie)
SHRINE_Z = oval(58.5, 50.5, 7.8, 6.2, 6)                                         #   y su claro
PATHS = (cells(37, 48, 38, H - 1) | cells(26, 48, 50, 49) | cells(49, 42, 50, 54)   # los senderos (de 2 de ancho): de la costa hacia arriba,
         | cells(30, 51, 31, 54) | cells(18, 44, 19, 49) | cells(14, 48, 25, 49)     #   el cruce de abajo (termas y Roca Musgo a la izquierda,
         | cells(56, RIVER1 + 2, 57, 41) | cells(56, 20, 57, RIVER0 - 2)             #   el sureste a la derecha), al puente del rio, arriba,
         | cells(35, 20, 57, 21) | cells(58, 20, 60, 21) | cells(44, 16, 45, 19)     #   a la izquierda por el bosque (ramales: la hierba del
         | cells(35, 12, 36, 21) | cells(37, 12, 51, 13) | cells(CAVE, TOP, CAVE + 3, 11)   #   este y el rincon), arriba junto al arroyo y a la
         | cells(34, 22, 36, 23) | cells(14, 22, 29, 23))                           #   derecha hasta la boca; al oeste, por el puente del arroyo;
#                                                                                 del claro del sureste al del santuario
GRASS = (cells(15, 24, 23, 24) | cells(13, 25, 25, 26)    # (la del oeste: cada columna de 2 filas o mas: la hierba del kit no tiene pieza para
         | oval(62, 17, 3.5, 4, 8) | oval(31, 55, 2.8, 1.3, 9) | oval(51, 38.5, 3.5, 2.2, 10))   #   una sola fila, y se veia rota)
SPRING_POOLS = [(22.2, 40.4, 66, 40)]   # la terma (centro en casillas; radios en px), en la que se mete Snake (cura poco a poco: MGHotSpring,
#                                         fumarolas.rb): redondeada e irregular (el autor: los rios, rectos; la terma, como estaba)
TERMA = (17, 37, 27, 43)                # (las casillas de su alrededor: las de su agua)
ROCKS = [(16, 38), (26, 37), (28, 41), (17, 42)]                       # rocas alrededor de las termas
MOSS_ROCK = (16, 51)                                                    # la Roca Musgo (Leafeon): en su claro, con su corro de flores (el autor:
GROVE = oval(16, 51.8, 4.4, 4.4, 13) | cells(19, 50, 23, 51)               #   que se vea sagrado), al que se llega por la izquierda del cruce de abajo
FLOWERS = [(58, 36), (59, 36), (60, 39), (47, 37), (52, 54), (53, 55), (64, 52), (63, 55), (21, 24), (11, 24), (64, 13), (43, 14)]
PTS = {"exit_costa": [(37, H - 1), (38, H - 1)], "tunnel": [(CAVE + 1, TOP - 1), (CAVE + 2, TOP - 1)], "arrive": (37, H - 2),
       "item": (16, 40), "leaf_stone": (44, 15), "islet_item": (RC0 + 1, TOP + 9), "shrine": [SHRINE, (SHRINE[0] + 1, SHRINE[1])], "soldiers": [(56, 37), (40, 20), (40, 12)],
       "ruins": [(RC0 + 7, R0 + 4), (RC0 + 8, R0 + 4)], "ruins_door": [(RC0 + 7, R0 + 3), (RC0 + 8, R0 + 3)],
       "wild": [(15, 25), (62, 17), (31, 55), (51, 38)]}

F = Floor(W, H); R, C = F.R, F.C
AW, AH = F.AW, F.AH

# =============================== SUELO, EL ACANTILADO Y EL AGUA ===============================
F.paint(cells(0, 0, W - 1, H - 1), lawn(muted=True))
RIMS = np.zeros((AH, AW), bool)
fall_cols = set(range(FALL[0], FALL[1] + 1))
faces = anil_band(F.G, TOP, BASALT, seed=930, rim=lambda x, y: x not in fall_cols, rims=RIMS)
grass_lip(F.G, RIMS, F.tiled(lawn(muted=True)), "#%02x%02x%02x" % tuple(np.percentile(lawn(muted=True).reshape(-1, 3), 4, 0).astype(int)), seed=931)
anil_cave(F.G, CAVE, TOP, BASALT)                                               # la boca de los tuneles de lava
# el agua (orilla.py: el agua animada del Muelle con su orilla, aqui de barro), como en Pokemon (Anil, B/N: el autor): por la cuadricula, en
# tramos rectos de ancho fijo con las esquinas redondeadas: el arroyo de lo alto, que viene de fuera entre los arboles; la poza al pie de la
# cascada y el arroyo que baja recto de ella al rio; el rio, recto de lado a lado, que a la derecha se abre en un remanso con su islote; y
# la terma, como estaba (redondeada)
inr = lambda c, r, m=0: r[0] - m <= c[0] <= r[2] + m and r[1] - m <= c[1] <= r[3] + m
UPPER, POOL, STREAM = (FALL[0], 0, FALL[1], TOP - 4), (FALL[0] - 3, TOP, FALL[1], TOP + 2), (FALL[0] + 1, TOP + 2, FALL[1], RIVER0)   # (el arroyo, metido una
#   fila en la poza y en el rio: sin las esquinas redondeadas de la union, que hacian un entrante en la orilla; el autor)
MOAT.append((8, TOP + 10, 9, RIVER0))                                           # (la bajada del foso al rio, por la izquierda)
# (la poza, solo al pie de la cascada, sin el trozo de la derecha: el autor)
wet_px = pond(AW, AH, [UPPER, POOL, STREAM, (-1, RIVER0, W, RIVER1)] + MOAT)   # (y el foso del claro de las ruinas)
yy, xx = np.mgrid[0:AH, 0:AW]
for cx, cy, rx, ry in SPRING_POOLS:                                           # la terma
    th = np.arctan2((yy - cy * A) / ry, (xx - cx * A) / rx)                     # (redondeada pero irregular: su radio cambia con el angulo)
    wet_px |= ((xx - cx * A) / rx) ** 2 + ((yy - cy * A) / ry) ** 2 < (1 + 0.07 * np.sin(3 * th + 1.3) + 0.04 * np.sin(5 * th + 0.4)) ** 2
GROUND = F.tiled(lawn(muted=True))
# el agua de B/N del kit, en los azules de MGS (orilla.mgs_water): el rio y los arroyos, con su corriente (hacia el este y hacia el sur: se ve
# correr); la poza y las termas, la del mar
SEA_T, _, CUR_E, CUR_S = mgs_water()
def water_tile(c):
    if inr(c, TERMA) or inr(c, POOL, 1) or any(inr(c, m) for m in MOAT): return SEA_T   # (la terma, la poza y el foso: quietos)
    if c[1] < RIVER0 - 1: return CUR_S                                         # (los arroyos, bajando)
    return CUR_E                                                              # (el rio)
WATER = water(F, wet_px, GROUND, wet=lambda t: t * [0.58, 0.55, 0.5] + [16, 12, 8], tile=water_tile, tag=7)   # (lo mojado de la orilla: barro)
# las termas se pisan: el agua del mar, aparte y sin bloquear (Puddle: Snake se mete, con el agua por el pecho; MGHotSpring)
HOT = kit_water("Sea without shore", "Terma MGS")
SPRING_WATER = {c for c in WATER if inr(c, TERMA)}
F.autos.update({c: (HOT, (0, 0, 16)) for c in SPRING_WATER}); WATER -= SPRING_WATER
# la cascada: la de cueva de Anil, animada, por encima de la cara del acantilado (por sus huecos, la roca de detras)
ANIL = "referencias/anil/Pokemon Anil v4.14/Graphics/Autotiles/"
from orilla import MGS_BLUES
CASCADE = kit_water(ANIL + "catarataCueva.png", "Bosque cascada", MGS_BLUES[2:] + ("#d4e4e4",))   # (en los azules de MGS, como el resto del
#                                                                                 agua, los claros: el agua que cae, con su espuma; el autor)
F.autos_top = {c: (CASCADE, (15, 0, 0)) for c in cells(FALL[0], TOP - 4, FALL[1], TOP)}   # (hasta la poza: cae dentro)
# integrada en el acantilado: la roca de sus lados, mojada (mas oscura y fria cuanto mas cerca del agua)
for side, x0 in ((-1, FALL[0] * A), (1, (FALL[1] + 1) * A)):
    for k in range(8):
        xx = x0 - 1 - k if side < 0 else x0 + k
        f = 0.6 + 0.05 * k
        sl = F.G[(TOP - 3) * A:TOP * A, xx]; sl[:] = (sl * [f, f * 1.03, f * 1.1]).clip(0, 255).astype(np.uint8)

# =============================== EL PUENTE ===============================
# tablas de madera de lado a lado (con su veta y las juntas en sombra), sus largueros con luz arriba a los dos lados y su sombra en el agua
BY0, BY1 = RIVER0 - 1, RIVER1 + 1                                                  # (las filas del rio bajo el puente y su orilla)
X0, X1, Y0, Y1 = BRIDGE[0] * A, (BRIDGE[1] + 1) * A, BY0 * A - 4, (BY1 + 1) * A + 4
bridge(R, X0, X1, Y0, Y1)
EX0, EY0, EX1, EY1 = BRIDGE_EW                                                   # el del arroyo, de este a oeste (orilla.bridge_ew)
bridge_ew(R, EX0 * A, (EX1 + 1) * A, EY0 * A + 4, (EY1 + 1) * A - 2)

# =============================== LAS TERMAS, LAS ROCAS Y LAS FLORES ===============================
BIG = kit_sprite((128, 6300, 192, 6368), BASALT)            # (la roca del kit, en el basalto)
for x, y in sorted(ROCKS, key=lambda c: c[1]):
    R(x * A - 4, (y + 1) * A - 5, (x + 1) * A + 4, (y + 1) * A + 2, (14, 18, 30, 70))
    F.obj.alpha_composite(BIG, (x * A + (A - BIG.width) // 2, (y + 1) * A - BIG.height + 2)); F.blocked.add((x, y)); F.high.add((x, y - 1))
FLOWERS_LIVE = [flower_autotile(src, name, lambda a: mute(desat(a))) for src, name in (('florAmarilla', 'Flor amarilla MGS'), ('florAzul', 'Flor azul MGS'))]
evo_shrine(F, evo_rocks()[0], *MOSS_ROCK, FLOWERS_LIVE, "#e8e2b0")         # (la luz del sol, que entra por el claro)
FL = [cut(96, 32, A, A, True), cut(96, 48, A, A, True), cut(80, 48, A, A, True), cut(64, 48, A, A, True)]
r = rng(1999)
for x, y in FLOWERS:
    t = FL[int(r.integers(0, 4))]; m = t[..., 3:4] / 255.0; reg = F.G[y * A:(y + 1) * A, x * A:(x + 1) * A]
    reg[:] = (t[..., :3] * m + reg * (1 - m)).astype(np.uint8)
F.grass = tall_grass(GRASS, "referencias/essentials_bw/repo/Graphics/Tilesets/Outdoor_summer.png", lambda a: mute(desat(a)))

# =============================== EL BOSQUE ===============================
# todo lo que no es claro, agua, acantilado ni ruinas: arboles en filas de 2 en 2, como en B/N (cada fila tapa el pie de la de detras); delante
# de la cara del acantilado, solo en los lados (en lo que se juega, se ve la roca, con su paso al pie)
OPEN = Z1 | Z2 | Z3 | CLEARING | SPRINGS | NOOK | RZ | SHRINE_Z | PATHS | GROVE | cells(*BRIDGE_EW)
busy = (OPEN | WATER | {(x + i, y + j) for x, y in ROCKS for i in (-1, 0, 1) for j in (-1, 0, 1, 2)}   # (ni sobre ni delante de las rocas de las termas)
        | cells(FALL[0] - 1, TOP - 4, FALL[1] + 1, TOP) | cells(CAVE, TOP - 4, CAVE + 3, TOP) | cells(MX, TOP - 3, W - MX - 1, TOP - 1))
fits = lambda x, y: not any((x + i, y + j) in busy for i in (0, 1) for j in (0, 1))
# los arboles, todos en la rejilla al tresbolillo de B/N (de 2x2, en las filas pares: casa con el pie del acantilado, los senderos y las
# orillas del rio), sin pisarse nunca (uno a media fila de otro asomaba medio pino por detras: el autor). Lo que queda entre la rejilla y un
# sendero o un claro (los bordes al tresbolillo) es hierba que se pisa; en el decorado de los bordes, no
TREES = [(x, y) for y in range(0, H, 2) for x in range(-1 + (y // 2) % 2, W, 2) if fits(x, y)]
covered = {(x + i, y + j) for x, y in TREES for i in (0, 1) for j in (0, 1)}
margin = lambda x, y: x < MX or x >= W - MX or y < MY or y >= H - MY
GAPS = {(x, y) for x in range(W) for y in range(H) if (x, y) not in covered and (x, y) not in busy}
F.blocked |= {c for c in GAPS if margin(*c)}
_pre = np.asarray(F.obj)[..., 3].copy()
trees(F, TREES, rng(2000), muted=True)
# unido sin carga a la costa por debajo (tools/bosque.rb), por su sendero: la copa de los arboles de su primera fila, que se sale por arriba
# de ella, aqui, sobre el pie de los de abajo del bosque (como en B/N, cada fila tapa el pie de la de detras)
COSTA_PTS = json.load(open(OUT + "costa_points.json"))
DX_COSTA = PTS["exit_costa"][0][0] - COSTA_PTS["exit"][0][0]
for cx, round_ in COSTA_PTS["seam_trees"]:
    trees(F, [(cx + DX_COSTA, H)], type("Kind", (), {"random": lambda self, r_=round_: 0.0 if r_ else 1.0})(), muted=True)
F.blocked = {c for c in F.blocked if 0 <= c[1] < H}
_crowns = np.asarray(F.obj)[..., 3] > _pre                                      # (solo lo que han pintado los arboles: no las orillas de las termas)
for c in (OPEN - cells(*BRIDGE_EW)) | (GAPS - F.blocked):                         # (el puente, no: lo tapaba a el; el autor)                                             # (las copas que caen sobre lo que se pisa tapan a quien pasa,
#                                                                                   tambien en los huecos entre los arboles; las orillas, no: el autor)
    x, y = c
    if 0 <= x < W and 0 <= y < H and _crowns[y * A:(y + 1) * A, x * A:(x + 1) * A].any(): F.high.add(c)

# =============================== LAS RUINAS ===============================
# un santuario antiguo en ruinas (Gemini, work/gemini/ruinas/6.png, la C que eligio el autor; sus pixeles, con grid_sample, y apagado como el
# bosque), entero en el suelo con su sombra; encima, en la capa de objetos, solo lo que se alza (columnas, bloques), que tapa a quien pasa por
# detras. Su plataforma se pisa, subiendo por la escalinata de delante; de cada pieza se bloquea su base (la casilla que pisa con 6 px de ancho o
# mas); de la columna caida, todo lo que ocupa; el muro del fondo, con su puerta (el pasadizo: docs/isla_mewtwo.md), y los bordes, tambien
from gemini.grid_sample import sample
RU, _ = sample("work/gemini/ruinas/6.png", 5.0); RU = RU.crop(RU.getbbox())
RU = mute(np.asarray(RU), 0.25, (0.95, 0.96, 0.92)); RX, RY = RC0 * A + 9, R0 * A + 9; rh, rw = RU.shape[:2]
ra = RU[..., 3] > 0
sh = np.zeros((AH, AW), bool); sh[RY + 6:RY + 6 + rh, RX + 3:RX + 3 + rw] = ra   # (la sombra al suelo, de una vez)
F.G[sh] = (F.G[sh] * 0.73 + np.array([14, 18, 30]) * 0.27).astype(np.uint8)
reg = F.G[RY:RY + rh, RX:RX + rw]; m = RU[..., 3:4] / 255.0; reg[:] = (RU[..., :3] * m + reg * (1 - m)).astype(np.uint8)
# sus piezas, en px de arte de la imagen (medidas sobre su rejilla): (lo que se alza, su base) de las columnas; lo que yace, entero
PILLARS = [((11, 0, 27, 48), (9, 48, 29, 56)), ((10, 64, 25, 88), (9, 88, 28, 102)), ((44, 64, 61, 88), (43, 88, 62, 102)),
           ((80, 76, 97, 90), (77, 90, 97, 102)), ((78, 29, 91, 56), (75, 56, 95, 70)), ((146, 40, 161, 57), (145, 57, 161, 70)),
           ((176, 80, 195, 90), (176, 90, 195, 102)), ((213, 63, 227, 88), (211, 88, 230, 102)), ((213, 17, 229, 47), (210, 47, 230, 56)),
           ((27, 64, 45, 72), (27, 72, 45, 80)), ((201, 55, 217, 62), (201, 62, 217, 70)), ((192, 71, 209, 79), (192, 79, 209, 87))]   # (y los bloques)
from PIL import ImageDraw
up = Image.new("L", (rw, rh)); du = ImageDraw.Draw(up); low = Image.new("L", (rw, rh)); dl = ImageDraw.Draw(low)
for (ux0, uy0, ux1, uy1), (bx0, by0, bx1, by1) in PILLARS:
    du.rectangle((ux0, uy0, ux1 - 1, by0 - 1), 255); dl.rectangle((bx0, by0, bx1 - 1, by1 - 1), 255)
FALLEN = [(134, 78), (170, 62), (185, 53), (193, 62), (190, 71), (160, 83), (140, 93), (134, 89)]   # (la columna caida, en diagonal: entera)
dl.polygon(FALLEN, 255)
up, low = (np.asarray(up) > 0) & ra, (np.asarray(low) > 0) & ra
lay = np.zeros((AH, AW, 4), np.uint8); lay[RY:RY + rh, RX:RX + rw][up] = RU[up]  # (lo que se alza, a la capa de objetos)
F.obj.alpha_composite(Image.fromarray(lay))
def foot(mask, x, y):                                                           # (los px de la casilla que ocupa: de ancho y de alto)
    c = mask[max(0, y * A - RY):max(0, (y + 1) * A - RY), max(0, x * A - RX):max(0, (x + 1) * A - RX)]
    return (c.any(0).sum(), c.any(1).sum()) if c.size else (0, 0)
RC1 = RC0 + 15                                                                  # (su columna de la derecha)
RUIN_STAIRS = cells(RC0 + 7, R0 + 7, RC0 + 8, R0 + 8)
RUIN_BASES = {(x, y) for x in range(RC0, RC1 + 1) for y in range(R0 + 4, R0 + 7) if foot(low, x, y)[0] >= 6 and foot(low, x, y)[1] >= 5}
RUIN_SOLID = (cells(RC0, R0, RC1, R0 + 3) | cells(RC0, R0 + 4, RC0, R0 + 8) | cells(RC1, R0 + 4, RC1, R0 + 8) | (cells(RC0 + 1, R0 + 7, RC1 - 1, R0 + 8) - RUIN_STAIRS)
              | RUIN_BASES)
F.high |= {(x, y) for x in range(RC0 + 1, RC1) for y in range(R0 + 4, R0 + 7) if (x, y) not in RUIN_SOLID and foot(up, x, y)[0] >= 3}   # (detras de lo que se alza)
for c in cells(RC0, R0, RC1, R0 + 8): F.grass.pop(c, None)                       # (la hierba alta no se mete en ellas)

# =============================== EL SANTUARIO DE CELEBI ===============================
# el del Encinar de Pokemon GS Vitro (V-Exterior 2: su santuario de madera con el tejado rojo, entero, sin el poste de al lado de la hoja), apagado
# como el bosque, con su sombra; se pisa su pie (2x2: sus patas) y lo que sube tapa a quien pasa por detras
VITRO = "referencias/GS Vitro[1.2.3]/Pokemon GS Vitro/Graphics/Tilesets/V-Exterior 2.png"
VS = np.asarray(Image.open(VITRO).convert("RGBA"))[::2, ::2]
sh_ = VS[1584:1680, 80:128].copy()
sat = sh_[..., :3].max(2).astype(int) - sh_[..., :3].min(2)
yy_, xx_ = np.mgrid[0:sh_.shape[0], 0:sh_.shape[1]]
sh_[(sat < 40) & (xx_ < 17) & (yy_ < 44), 3] = 0; sh_[(sat < 25) & (yy_ < 44) & (xx_ >= 17), 3] = 0   # (el poste y su sombra, fuera)
roof = VS[1660:1680, 64:80]; m_ = roof[..., 3] > 0; sh_[28:48, 0:16][m_] = roof[m_]   # (la falda izquierda del tejado, que la hoja guarda
#                                                                                 suelta a la izquierda de sus patas: el autor)
sh_ = Image.fromarray(mute(sh_, 0.25, (0.95, 0.96, 0.92)))
SX, SY = (SHRINE[0] + 1) * A - sh_.width // 2, (SHRINE[1] + 1) * A - sh_.height
F.shadow(SX + 6, (SHRINE[1] + 1) * A - 4, SX + sh_.width + 2, 6)
F.obj.alpha_composite(sh_, (SX, SY))
SHRINE_BASE = cells(SHRINE[0], SHRINE[1] - 1, SHRINE[0] + 1, SHRINE[1])
for x in range(SX // A, (SX + sh_.width - 1) // A + 1):                          # (lo que sube, con prioridad creciente)
    for y in range(SY // A, SHRINE[1] - 1):
        if (x, y) not in SHRINE_BASE: F.pri[(x, y)] = max(F.pri.get((x, y), 0), SHRINE[1] - 1 - y)
for c in SHRINE_BASE: F.grass.pop(c, None)

# =============================== LO QUE SE PISA ===============================
for x in range(W):
    for y in range(H):
        if faces[y * A:(y + 1) * A, x * A:(x + 1) * A].mean() > 0.35: F.blocked.add((x, y))
F.blocked |= WATER | RUIN_SOLID | SHRINE_BASE
F.blocked -= cells(BRIDGE[0], BY0, BRIDGE[1], BY1) | cells(*BRIDGE_EW)           # (los puentes)
WALK = {(x, y) for x in range(W) for y in range(H)} - F.blocked
seen, todo = set(), [PTS["arrive"]]
while todo:
    c = todo.pop()
    if c in seen or c not in WALK: continue
    seen.add(c); todo += [(c[0] + dx, c[1] + dy) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))]
for k, v in PTS.items():
    if k in ("ruins_door", "islet_item", "ruins", "shrine"): continue
    for c in (v if isinstance(v, list) else [v]):
        c = tuple(c)
        if not (c in seen or (k == "tunnel" and (c[0], c[1] + 1) in seen)):
            for y in range(6, 60): print(f"{y:3d} " + "".join("o" if (x, y) in seen else "." if (x, y) in WALK else "~" if (x, y) in WATER else "#" for x in range(W)))
            raise SystemExit(f"no se llega a {k} {c}")
surf, todo = set(), [PTS["arrive"]]                                             # (surfeando: tambien por el agua, menos la del margen, surf.rb)
while todo:
    c = todo.pop()
    if c in surf or not (c in WALK or (c in WATER and not margin(*c))): continue
    surf.add(c); todo += [(c[0] + dx, c[1] + dy) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))]
for c in [PTS["islet_item"]] + PTS["ruins"]:                                    # (al claro de las ruinas, solo surfeando)
    assert c in surf and c not in seen, f"al claro de las ruinas tiene que llegarse solo surfeando: {c}"
for x, y in PTS["shrine"]: assert (x, y + 1) in seen, f"no se llega al santuario {(x, y)}"   # (se le habla desde delante)
loose = WALK - seen - (surf & RZ)                                               # (huecos entre arboles a los que no se llega, y los rincones de las
#                                                                                 ruinas entre sus piezas: no se pisan)
inner = {c for c in loose if c[1] >= TOP and not any((c[0] + a, c[1] + b) in busy - OPEN for a in (-1, 0, 1) for b in (-1, 0, 1))}
assert len(inner) <= 12, f"casillas sueltas en medio del bosque: {sorted(inner)}"   # (las de junto al agua o al acantilado, que no se
#                                                                                 pisan, son su orilla; por encima del acantilado, decorado)
F.blocked |= loose; WALK -= loose
edge = sorted(c for c in WALK if (c[0] < MX or c[0] >= W - MX or c[1] < MY) and c not in PTS["exit_costa"] and c[0] not in range(36, 40))
assert not edge, f"lo que se pisa llega al margen: {edge[:20]}"
for (x, y) in cells(BRIDGE[0], BY0, BRIDGE[1], BY1):
    if x == BRIDGE[0]: F.edge_bits[(x, y)] = F.edge_bits.get((x, y), 0) | 2   # (del puente no se baja al rio por los lados)
    if x == BRIDGE[1]: F.edge_bits[(x, y)] = F.edge_bits.get((x, y), 0) | 4
for (x, y) in cells(*BRIDGE_EW):                                                # (ni del del arroyo, por arriba ni por abajo)
    F.edge_bits[(x, y)] = F.edge_bits.get((x, y), 0) | (8 if y == BRIDGE_EW[1] else 1)

n = F.save("bosque", "Akun Island Forest", WALK)
json.dump(PTS | {"vents": [[cx * A * 2, cy * A * 2, rx * 2, ry * 2] for cx, cy, rx, ry in SPRING_POOLS]},   # (su vapor: fumarolas.rb, en
          open(OUT + "bosque_points.json", "w"))                                #   px del juego)
from foso_metal import compose
wm = np.zeros((AH, AW), bool)
for x, y in WATER: wm[y * A:(y + 1) * A, x * A:(x + 1) * A] = True
fc = np.array(Image.open(OUT + CASCADE + ".png").convert("RGBA"))[::2, ::2][:, :48]
def preview(k=0):                                                               # (con el agua en su fotograma k, la hierba alta y la cascada)
    g = F.G.copy(); g[wm] = water_frame({c: F.autos[c][0] for c in WATER}, W, H, k)[..., :3][wm]
    g = Image.fromarray(g).convert("RGBA")
    for (x, y), t in F.grass.items(): g.alpha_composite(Image.fromarray(t), (x * A, y * A))
    for layer in (F.obj, F.up, F.air, F.front): g.alpha_composite(layer)
    g.alpha_composite(Image.fromarray(compose({c for c, (n, _) in F.autos_top.items() if n == CASCADE}, fc[:, (k % (fc.shape[1] // 48)) * 48:][:, :48], W, H)))
    autos_top_frame(g, F, k % 4, 1)                                             # (las flores del corro de la Roca Musgo)
    return g
preview().resize((AW * 2, AH * 2), Image.NEAREST).save("work/capturas/bosque_mapa.png")
if os.environ.get("GIF"):                                                       # (el rio y el puente, moviendose)
    fs = [preview(k).crop((20 * A, 6 * A, 40 * A, 26 * A)).resize((20 * A * 2, 20 * A * 2), Image.NEAREST) for k in range(8)]
    fs[0].save("work/capturas/bosque_agua.gif", save_all=True, append_images=fs[1:], duration=120, loop=0)
print(f"bosque: {n} baldosas; {len(WALK)} casillas transitables")
