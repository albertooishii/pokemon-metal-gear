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
from orilla import water, water_frame, mgs_water, kit_water, bridge, pond

W, H = 76, 64
MX, MY = 8, 6                                                                   # (el decorado de los lados y de arriba, que no se pisa)
# =============================== PLANO (el boceto, desplazado por los margenes) ===============================
TOP = 10                                                                        # el acantilado de arriba: su cara, filas 7-9; lo bajo, desde la 10
CAVE = 48                                                                       # la boca de los tuneles (4 columnas desde la 48), en su cara
FALL = (10, 13)                                                                 # la cascada (columnas) y, debajo, su poza y el arroyo hasta el rio
RIVER = 29                                                                      # el rio tibio (su fila de en medio), recto de lado a lado
BRIDGE = (36, 39)                                                               # el puente (columnas): el sendero
def oval(cx, cy, rx, ry, seed):                                                 # (una zona redondeada, algo irregular: casillas)
    g = np.random.default_rng(seed).random(8)
    return {(x, y) for x in range(int(cx - rx - 2), int(cx + rx + 3)) for y in range(int(cy - ry - 2), int(cy + ry + 3))
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 < 1 + 0.18 * np.sin(np.arctan2(y - cy, x - cx) * 3 + g[0] * 6)}
Z1, Z2, Z3 = oval(22, 15, 7.5, 5.2, 1), oval(60, 17, 5.8, 6.8, 2), oval(29, 52, 6.5, 4.2, 3)   # las zonas de hierba alta
CLEARING, SPRINGS = oval(52, 41, 9.5, 6.5, 4), oval(22, 40, 7.5, 5.5, 5)
R0 = 42                                                                         # la fila de arriba de las ruinas (todo lo suyo, desde ella)
RUINS_AT = (825, R0 * A + 9)                                                           # las ruinas (px de arte de su esquina: la puerta, entre las columnas
#                                                                                 58 y 59, y su umbral en el borde de la fila 49)
RUINS_Z = {c for c in oval(58.5, 51, 9.2, 5.6, 6) | cells(51, R0, 66, 53) | cells(49, R0 + 1, 50, 54) if c[0] <= 66}   # (el claro de delante, hasta
#                                                                                 los arboles de abajo, fijo; y el paso por su izquierda)
PATHS = (cells(BRIDGE[0], 31, BRIDGE[1], H - 1) | cells(BRIDGE[0], 17, BRIDGE[1], 27)  # el sendero: de la costa (abajo) al puente y de
         | cells(28, 15, 50, 16) | cells(39, 14, 50, 17) | cells(CAVE, TOP, CAVE + 4, 13)   #   el a la boca de los tuneles
         | cells(51, 14, 56, 16) | cells(22, 33, 24, 35) | cells(40, 38, 43, 40) | cells(34, 50, 35, 52))   # y los que llevan a cada zona
FOOT = cells(MX, TOP, W - MX - 1, TOP + 1)                                      # (el paso al pie del acantilado)
GRASS = oval(22, 15, 5.5, 3.4, 7) | oval(60, 17, 3.8, 4.8, 8) | oval(29, 52, 4.6, 2.4, 9) | oval(47.5, 40.5, 3.0, 2.3, 10) | oval(55.8, 37.6, 2.9, 1.9, 12)   # (las del
#                                                                                 claro, enteras sobre las ruinas)
SPRING_POOLS = [(22.2, 40.4, 66, 40)]   # la terma (centro en casillas; radios en px), en la que se mete Snake (cura poco a poco: MGHotSpring,
#                                         fumarolas.rb): redondeada e irregular (el autor: los rios, rectos; la terma, como estaba)
TERMA = (17, 37, 27, 43)                # (las casillas de su alrededor: las de su agua)
REMANSO, ISLET = (57, RIVER - 5, 66, RIVER + 5), (60, RIVER - 1, 63, RIVER + 1)   # el remanso del rio y su islote (solo se llega surfeando)
ROCKS = [(16, 38), (26, 37), (28, 41), (17, 42)]                       # rocas alrededor de las termas
MOSS_ROCK = (16, 51)                                                    # la Roca Musgo (Leafeon): en su claro, con su corro de flores (el autor:
GROVE = oval(16, 51.8, 4.4, 4.4, 13) | cells(19, 50, 23, 51)               #   que se vea sagrado), al que se llega por la izquierda del claro de abajo
FLOWERS = [(45, 37), (46, 37), (52, 36), (59, 39), (45, 44), (46, 45), (55, 47), (60, 44), (25, 51), (17, 15), (64, 13), (27, 12)]
PTS = {"exit_costa": [(37, H - 1), (38, H - 1)], "tunnel": [(CAVE + 1, TOP - 1), (CAVE + 2, TOP - 1)], "arrive": (37, H - 2),
       "item": (16, 40), "leaf_stone": (17, 11), "islet_item": (ISLET[0] + 1, RIVER), "soldiers": [(39, 34), (54, 15), (28, 17)], "ruins": [(58, R0 + 4), (59, R0 + 4)], "ruins_door": [(58, R0 + 3), (59, R0 + 3)], "wild": [(22, 15), (60, 17), (29, 52), (48, 41)]}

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
UPPER, POOL, STREAM = (FALL[0], 0, FALL[1], TOP - 4), (FALL[0] - 1, TOP, FALL[1] + 1, TOP + 2), (FALL[0] + 1, TOP + 3, FALL[1] - 1, RIVER - 2)
wet_px = pond(AW, AH, [UPPER, POOL, STREAM, (-1, RIVER - 1, W, RIVER + 1), REMANSO]) & ~pond(AW, AH, [ISLET], 8)
yy, xx = np.mgrid[0:AH, 0:AW]
for cx, cy, rx, ry in SPRING_POOLS:                                           # la terma
    th = np.arctan2((yy - cy * A) / ry, (xx - cx * A) / rx)                     # (redondeada pero irregular: su radio cambia con el angulo)
    wet_px |= ((xx - cx * A) / rx) ** 2 + ((yy - cy * A) / ry) ** 2 < (1 + 0.07 * np.sin(3 * th + 1.3) + 0.04 * np.sin(5 * th + 0.4)) ** 2
GROUND = F.tiled(lawn(muted=True))
# el agua de B/N del kit, en los azules de MGS (orilla.mgs_water): el rio y los arroyos, con su corriente (hacia el este y hacia el sur: se ve
# correr); la poza y las termas, la del mar
SEA_T, _, CUR_E, CUR_S = mgs_water()
def water_tile(c):
    if inr(c, TERMA) or inr(c, POOL, 1) or inr(c, REMANSO, 1): return SEA_T   # (la terma, la poza y el remanso: quietos)
    if c[1] < RIVER - 2: return CUR_S                                         # (los arroyos, bajando)
    return CUR_E                                                              # (el rio)
WATER = water(F, wet_px, GROUND, wet=lambda t: t * [0.58, 0.55, 0.5] + [16, 12, 8], tile=water_tile, tag=7)   # (lo mojado de la orilla: barro)
# las termas se pisan: el agua del mar, aparte y sin bloquear (Puddle: Snake se mete, con el agua por el pecho; MGHotSpring)
HOT = kit_water("Sea without shore", "Terma MGS")
SPRING_WATER = {c for c in WATER if inr(c, TERMA)}
F.autos.update({c: (HOT, (0, 0, 16)) for c in SPRING_WATER}); WATER -= SPRING_WATER
# la cascada: la de cueva de Anil, animada, por encima de la cara del acantilado (por sus huecos, la roca de detras)
ANIL = "referencias/anil/Pokemon Anil v4.14/Graphics/Autotiles/"
CASCADE = "Bosque cascada"; Image.open(ANIL + "catarataCueva.png").save(OUT + CASCADE + ".png")
F.autos_top = {c: (CASCADE, (15, 0, 0)) for c in cells(FALL[0], TOP - 4, FALL[1], TOP)}   # (hasta la poza: cae dentro)

# =============================== EL PUENTE ===============================
# tablas de madera de lado a lado (con su veta y las juntas en sombra), sus largueros con luz arriba a los dos lados y su sombra en el agua
BY0, BY1 = RIVER - 2, RIVER + 2                                                  # (las filas del rio bajo el puente y su orilla)
X0, X1, Y0, Y1 = BRIDGE[0] * A, (BRIDGE[1] + 1) * A, BY0 * A - 4, (BY1 + 1) * A + 4
bridge(R, X0, X1, Y0, Y1)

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
BANKS = {(x, y) for x in range(18, 61) for y in range(RIVER - 4, RIVER + 5) if (x, y) not in WATER}   # (las orillas del rio, que se pisan)
OPEN = Z1 | Z2 | Z3 | CLEARING | SPRINGS | RUINS_Z | PATHS | FOOT | BANKS | GROVE
busy = OPEN | WATER | cells(*ISLET) | cells(FALL[0] - 1, TOP - 4, FALL[1] + 1, TOP) | cells(CAVE, TOP - 4, CAVE + 3, TOP) | cells(MX, TOP - 3, W - MX - 1, TOP - 1)
grid = lambda odd: [(x, y) for y in range(-1 if odd else 0, H, 2) for x in range((-1 if odd else 0) + (y // 2) % 2, W, 2)]
fits = lambda x, y: not any((x + i, y + j) in busy for i in (0, 1) for j in (0, 1))
TREES = [c for c in grid(True) if fits(*c)]
covered = {(x + i, y + j) for x, y in TREES for i in (0, 1) for j in (0, 1)}
for x, y in grid(False):                                                        # (los huecos de una fila que deja la rejilla: otra pasada
    if fits(x, y) and any((x + i, y + j) not in covered for i in (0, 1) for j in (0, 1)):   #   una fila mas abajo)
        TREES.append((x, y)); covered |= {(x + i, y + j) for i in (0, 1) for j in (0, 1)}
margin = lambda x, y: x < MX or x >= W - MX or y < MY or y >= H - MY
for x in range(W):                                                              # (y en el decorado de los bordes, ningun hueco: un arbol en
    for y in range(H):                                                          #   cada uno, aunque pise un poco al de al lado)
        if margin(x, y) and (x, y) not in covered and (x, y) not in busy and fits(x, y):
            TREES.append((x, y)); covered |= {(x + i, y + j) for i in (0, 1) for j in (0, 1)}
TREES.append((ISLET[2] - 1, ISLET[1]))                                          # (el arbol del islote)
trees(F, TREES, rng(2000), muted=True)
for c in OPEN:                                                                  # (las copas que caen sobre lo que se pisa tapan a quien pasa)
    x, y = c
    if 0 <= x < W and 0 <= y < H and np.asarray(F.obj)[y * A:(y + 1) * A, x * A:(x + 1) * A, 3].any(): F.high.add(c)

# =============================== LAS RUINAS ===============================
# un santuario antiguo en ruinas (Gemini, work/gemini/ruinas/6.png, la C que eligio el autor; sus pixeles, con grid_sample, y apagado como el
# bosque), entero en el suelo con su sombra; encima, en la capa de objetos, solo lo que se alza (columnas, bloques), que tapa a quien pasa por
# detras. Su plataforma se pisa, subiendo por la escalinata de delante; de cada pieza se bloquea su base (la casilla que pisa con 6 px de ancho o
# mas); de la columna caida, todo lo que ocupa; el muro del fondo, con su puerta (el pasadizo: docs/isla_mewtwo.md), y los bordes, tambien
from gemini.grid_sample import sample
RU, _ = sample("work/gemini/ruinas/6.png", 5.0); RU = RU.crop(RU.getbbox())
RU = mute(np.asarray(RU), 0.25, (0.95, 0.96, 0.92)); RX, RY = RUINS_AT; rh, rw = RU.shape[:2]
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
RUIN_STAIRS = cells(58, R0 + 7, 59, R0 + 8)
RUIN_BASES = {(x, y) for x in range(51, 67) for y in range(R0 + 4, R0 + 7) if foot(low, x, y)[0] >= 6 and foot(low, x, y)[1] >= 5}
RUIN_SOLID = (cells(51, R0, 66, R0 + 3) | cells(51, R0 + 4, 51, R0 + 8) | cells(66, R0 + 4, 66, R0 + 8) | (cells(52, R0 + 7, 65, R0 + 8) - RUIN_STAIRS)
              | RUIN_BASES)
F.high |= {(x, y) for x in range(52, 66) for y in range(R0 + 4, R0 + 7) if (x, y) not in RUIN_SOLID and foot(up, x, y)[0] >= 3}   # (detras de lo que se alza)
for c in cells(51, R0, 66, R0 + 8): F.grass.pop(c, None)                              # (la hierba alta del claro no se mete en ellas)

# =============================== LO QUE SE PISA ===============================
for x in range(W):
    for y in range(H):
        if faces[y * A:(y + 1) * A, x * A:(x + 1) * A].mean() > 0.35: F.blocked.add((x, y))
F.blocked |= WATER | RUIN_SOLID
F.blocked -= cells(BRIDGE[0], BY0, BRIDGE[1], BY1)                               # (el puente)
WALK = {(x, y) for x in range(W) for y in range(H)} - F.blocked
seen, todo = set(), [PTS["arrive"]]
while todo:
    c = todo.pop()
    if c in seen or c not in WALK: continue
    seen.add(c); todo += [(c[0] + dx, c[1] + dy) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))]
for k, v in PTS.items():
    if k in ("ruins_door", "islet_item"): continue
    for c in (v if isinstance(v, list) else [v]):
        c = tuple(c); assert c in seen or (k == "tunnel" and (c[0], c[1] + 1) in seen), f"no se llega a {k} {c}"
assert PTS["islet_item"] in WALK and any((PTS["islet_item"][0] + a, PTS["islet_item"][1] + b) in WATER for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))) \
    or any((x, y) in WALK and any((x + a, y + b) in WATER for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))) for x, y in cells(*ISLET)), "al islote no se llega surfeando"
loose = WALK - seen - cells(*ISLET)                                             # (huecos entre arboles a los que no se llega, y los rincones de las
#                                                                                 ruinas entre sus piezas: no se pisan)
assert len(loose) <= 36, f"casillas sueltas: {sorted(loose)[:30]}"
F.blocked |= loose; WALK -= loose
edge = sorted(c for c in WALK if (c[0] < MX or c[0] >= W - MX or c[1] < MY) and c not in PTS["exit_costa"] and c[0] not in range(36, 40))
assert not edge, f"lo que se pisa llega al margen: {edge[:20]}"
for (x, y) in cells(BRIDGE[0], BY0, BRIDGE[1], BY1):
    if x == BRIDGE[0]: F.edge_bits[(x, y)] = F.edge_bits.get((x, y), 0) | 2   # (del puente no se baja al rio por los lados)
    if x == BRIDGE[1]: F.edge_bits[(x, y)] = F.edge_bits.get((x, y), 0) | 4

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
    fs = [preview(k).crop((28 * A, 22 * A, 48 * A, 36 * A)).resize((20 * A * 2, 14 * A * 2), Image.NEAREST) for k in range(8)]
    fs[0].save("work/capturas/bosque_agua.gif", save_all=True, append_images=fs[1:], duration=120, loop=0)
print(f"bosque: {n} baldosas; {len(WALK)} casillas transitables")
