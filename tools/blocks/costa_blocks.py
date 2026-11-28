#!/usr/bin/env python3
"""La costa de la isla de Mewtwo (posjuego, piso 1 de 5; docs/isla_mewtwo.md, boceto aprobado work/planos/isla_mewtwo_plano.py, version 2).
De arriba abajo:
  - la linea de arboles del bosque (los de la vision de Mew, bosque_mew_blocks.py: la hoja de bosque de Pokemon Anil) con el hueco del
    sendero que sube al bosque;
  - el acantilado de basalto en dos escalones, como los de los mapas de Anil (acantilado.anil_band, como la salida en trineo: su bloque de
    roca en el gris pardo del basalto), su cornisa de hierba y las dos escaleras talladas en zigzag; abajo a la izquierda,
    la boca de la cueva marina (el pasadizo reservado: cual y como se entra, por decidir);
  - la playa de arena negra volcanica, con la hierba de playa a los dos lados (la hierba alta del kit B/N, salvajes), el campamento de la
    unidad del Presidente (sus tiendas, carpa.py sin la cruz, y el sitio del helicoptero), el sitio de los restos del barco y, a la derecha,
    las pozas de marea entre rocas (las del kit, en basalto);
  - el mar: el agua del Muelle (su autotile animado, Dock water) y, encima, la orilla de B/N: arena mojada, la espuma y el agua clara de lo
    poco hondo en escalones, con la orilla ondulada (no por casillas); lo hondo, mas oscuro.
El helicoptero y el barco son arte nuevo (Gemini, por aprobar): aqui solo se guarda su sitio.
Salida en work/blocks/: tileset, costa_blocks.json, costa_points.json y la vista previa (work/capturas/costa_mapa.png).
Uso: PYTHONPATH=tools/pilfix python3 tools/blocks/costa_blocks.py"""
import sys, json
sys.path.insert(0, "tools/blocks"); sys.path.insert(0, "tools")
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage
from sotano import Floor, A, cells, OUT, hexc
from acantilado import anil_band, anil_cave, carved_stairs, grass_lip
from nieve import periodic, ramp, tall_grass
from paintlib import dither_levels, rng
from bw_cave import desat
from carpa import med_tent
from foso_metal import compose

W, H = 72, 38
# =============================== PLANO ===============================
# Como en los mapas de Pokemon, lo que se pisa no llega al borde: alrededor, media pantalla de decorado (8 columnas a cada lado, 6 filas
# arriba; abajo, el mar), asi la camara siempre se centra en el jugador. A los lados el acantilado baja recto hasta el mar, que llega a su
# pie: la playa es una cala; arriba, el bosque (el sendero al bosque lo cruza)
MX = 8                                                                          # (las columnas de los lados)
TIER1 = 10                                                                      # la fila donde empieza lo de debajo de la cara de arriba
TIER2 = 15                                                                      # y la del escalon de abajo (a todo lo ancho: a los lados, el mar
#                                                                                 llega a su pie y la cornisa acaba en arboles)
STAIRS = [(41, 42), (28, 29)]                                                   # (columnas de las escaleras: la de arriba, la de abajo)
EXIT = [(41, 0), (42, 0)]                                                       # al bosque (el sendero entre los arboles, sobre la escalera de arriba)
SHORE = [(0, MX - 1, 15), (MX, MX, 17), (MX + 1, MX + 1, 20), (MX + 2, MX + 2, 25), (11, 11, 28), (12, 25, 30), (26, 33, 32), (34, 46, 31),
         (47, 49, 30), (50, 55, 29), (56, 60, 28), (61, 61, 24), (62, 62, 20), (W - MX - 1, W - MX - 1, 17), (W - MX, W - 1, 15)]   # (x0, x1, fila del mar, mas o menos: la
#                                                                                 orilla es una curva, abajo; en las esquinas de la cala, sube)
def shore(x): return next(r for a, b, r in SHORE if a <= x <= b)
POOL_BLOBS = [(51.0, 25.9, 22, 13), (56.5, 25.0, 29, 15), (61.0, 25.0, 19, 12)]  # las pozas de marea (centro en casillas; radios en px)
GRASS = cells(9, 17, 14, 19) | cells(23, 16, 27, 18) | cells(53, 15, 60, 17) | cells(54, 18, 59, 19)   # hierba de playa (salvajes)
TENTS = [((35, 16, 5, 4), (37, 19)), ((42, 16, 5, 4), (44, 19))]                # tiendas de la unidad (x, y, ancho, alto; la entrada)
HELI = (35, 20)                                                                 # el helicoptero de la unidad (Gemini, variante 3: su casilla de
WRECK = (8, 23)                                                                 #   arriba a la izquierda) y los restos del barco (variante 1)
CAVE = (10, 13)                                                                 # la boca de la cueva marina (columnas), en la cara de abajo
ROCKS = [(49, 24), (53, 25), (54, 23), (59, 24), (58, 26), (63, 24), (49, 26)]  # rocas entre las pozas (su casilla)
PEBBLES = [(44, 27), (61, 20), (15, 17), (33, 15), (49, 15), (62, 16), (20, 16)]   # piedras sueltas (y al pie del acantilado)
LOGS = [(47, 27, 2)]                                                            # troncos que ha traido el mar (x, y, largo)
CRATES = [(31, 17, 2, 2), (48, 18, 1, 1)]                                        # cajas de la unidad (x, y, columnas, de alto)
DRUMS = [(49, 21), (50, 21), (49, 22)]                                           # bidones de combustible, junto al helicoptero
PTS = {"exit": EXIT, "arrive": (34, 27), "cave": (12, 15), "ledge_item": (9, 11), "wreck_item": (20, 20),
       "soldiers": [(39, 28), (54, 21)], "wild": [(11, 18), (25, 17), (55, 16)]}

F = Floor(W, H); R, C = F.R, F.C
AW, AH = F.AW, F.AH
yy, xx = np.mgrid[0:AH, 0:AW]
def cmask(cs):
    m = np.zeros((AH, AW), bool)
    for x, y in cs: m[y * A:(y + 1) * A, x * A:(x + 1) * A] = True
    return m

# =============================== SUELO: la arena negra y la hierba de arriba ===============================
# arena volcanica, como la nieve de nieve.py: ruido suave a escalones (dither), con granos claros y oscuros; se repite cada 128 px
SAND = ramp("#4a4643", "#524e4a", "#5b5752", "#64605a")[dither_levels(0.2 + periodic(256, 51, ((26, 1.0), (5, 0.3))) * 0.6, 4, 0.35)].copy()
_sp = rng(52).random((256, 256)); SAND[_sp > 0.985] = hexc("#7a746d"); SAND[_sp > 0.996] = hexc("#9a9389"); SAND[_sp < 0.012] = hexc("#35322f")
LEAF = np.asarray(Image.open("referencias/anil/Pokemon Anil v4.14/Graphics/Tilesets/ExteriorBosqueCeleste.png").convert("RGBA"))[::2, ::2]
def mute(a, k=0.5, mul=(0.9, 0.92, 0.86)):                                      # (los verdes de B/N, en los apagados de MGS)
    a = np.array(a, float); g_ = a[..., :3].mean(2, keepdims=True)
    a[..., :3] = ((a[..., :3] * (1 - k) + g_ * k) * mul).clip(0, 255); return a.astype(np.uint8)
def leaf(x, y, w, h): return mute(desat(LEAF[y:y + h, x:x + w]))               # (la hoja de bosque de Anil, a sus pixeles de arte)
LAWN = leaf(0, 0, 64, 64)[..., :3]
up = yy < (TIER2 - 1) * A                                                       # lo alto, de hierba (por debajo del pie de la cara, arena)
F.G[:] = F.tiled(SAND); F.G[up] = F.tiled(LAWN)[up]

# =============================== EL ACANTILADO ===============================
# dos escalones, como en los mapas de Anil (anil_band: su bloque de roca, en basalto), a todo lo ancho; encima de cada
# cara, donde hay hierba, el borde redondeado de lo alto, y la hierba crece un poco por encima de el (grass_lip: sin rayas rectas); y las
# escaleras
BASALT = ("#262327", "#3a3638", "#544e4c", "#746c66", "#9a9188")
RIMS = np.zeros((AH, AW), bool)
faces = anil_band(F.G, TIER1, BASALT, seed=900, rim=lambda x, y: True, rims=RIMS)
F.stairs |= carved_stairs(R, faces, *STAIRS[0], "#8f877e", "#3d3837", "#544e4c", "#262327")
f2 = anil_band(F.G, TIER2, BASALT, seed=910, rim=lambda x, y: True, rims=RIMS)
F.stairs |= carved_stairs(R, f2, *STAIRS[1], "#8f877e", "#3d3837", "#544e4c", "#262327")
faces |= f2
grass_lip(F.G, RIMS, F.tiled(LAWN), "#%02x%02x%02x" % tuple(np.percentile(LAWN.reshape(-1, 3), 4, 0).astype(int)), seed=920)
anil_cave(F.G, CAVE[0], TIER2, BASALT)                                  # la boca de la cueva marina (la de Anil)

# =============================== LA ORILLA Y EL MAR ===============================
# el agua: el autotile del Muelle (animado). Encima (capa de objetos), la orilla de B/N, en escalones y ondulada: la arena sigue unos px
# dentro de las casillas de agua (tapa su borde de autotile), luego la arena mojada, la espuma y el agua clara de lo poco hondo, que deja ver
# el agua de debajo; lo hondo, mas oscuro. En las casillas de arena, lo mismo pero en el suelo (la arena mojada)
WATER = "Dock water"
Xs = np.arange(AW)
curve = ndimage.gaussian_filter1d(np.array([shore(X // A) * A for X in Xs], float), 24, mode="nearest") \
    + 7 * np.sin(Xs / 29.0) + 3 * np.sin(Xs / 11.0 + 1.3) - 2                    # la orilla (px), ondulada; nunca por encima del pie
side_px = (Xs < MX * A) | (Xs >= (W - MX) * A)
curve[side_px] = TIER2 * A + 2                                                #   del acantilado; a los lados, el mar llega a su pie
curve = np.maximum(curve, TIER2 * A + 2)
wet_px = yy >= curve[None, :]
for cx, cy, rx, ry in POOL_BLOBS:
    wet_px |= ((xx - cx * A) / rx) ** 2 + ((yy - cy * A) / ry) ** 2 + np.sin(xx / 5.0) * np.cos(yy / 4.0) * 0.12 < 1
cover = wet_px.reshape(H, A, W, A).mean((1, 3))
SEA = {(x, y) for x in range(W) for y in range(H) if cover[y, x] > 0.15}         # las casillas de agua: las que moja (asi la de arena, seca:
#                                                                                 la orilla es la curva, sin dientes de casilla)
F.autos = {c: (WATER, (15, 0, 16)) for c in SEA}
land_c = cmask(set(cells(0, 0, W - 1, H - 1)) - SEA)
wob = np.tile(periodic(128, 61, ((5, 1.0), (2, 0.3))), (AH // 128 + 1, AW // 128 + 1))[:AH, :AW] - 0.5
wob2 = np.tile(periodic(128, 62, ((7, 1.0),)), (AH // 128 + 1, AW // 128 + 1))[:AH, :AW] - 0.5
land = ~wet_px | land_c | (ndimage.distance_transform_edt(~land_c) <= 3)        # (siempre 3 px de arena: el borde del autotile, tapado)
land = ndimage.binary_opening(land, np.ones((3, 3), bool)) | land_c | (ndimage.distance_transform_edt(~land_c) <= 3)
d_sea = ndimage.distance_transform_edt(~land); d_land = ndimage.distance_transform_edt(land)
d2 = d_sea + wob2 * 10
over = np.zeros((AH, AW, 4), np.uint8)
def band(m, c, a=255): over[m] = (*hexc(c), a)
sand_t = F.tiled(SAND)
over[land & ~land_c] = np.dstack([sand_t, np.full((AH, AW), 255, np.uint8)])[land & ~land_c]
wet = land & (d_land <= 5 + wob * 6)
wet_c = (sand_t * [0.74, 0.76, 0.8] + [0, 3, 8]).clip(0, 255).astype(np.uint8)
over[wet & ~land_c, :3] = wet_c[wet & ~land_c]; F.G[wet & land_c] = wet_c[wet & land_c]
sea = ~land
band(sea & (d_sea <= 3), "#cfdedb"); band(sea & (d_sea > 3) & (d_sea <= 4), "#a6cccc")   # la espuma
band(sea & (d_sea > 4) & (d2 <= 12), "#97c6c8", 190)                              # lo poco hondo, en escalones
band(sea & (d2 > 12) & (d2 <= 22), "#86bec2", 120)
band(sea & (d2 > 22) & (d2 <= 34), "#7db6bb", 60)
band(sea & (d2 > 56) & (d2 <= 84), "#0e2a36", 70)                                 # lo hondo
band(sea & (d2 > 84), "#0c2430", 110)
seam = cmask(SEA)
F.obj.alpha_composite(Image.fromarray(np.where(seam[..., None], over, 0).astype(np.uint8), "RGBA"))

# =============================== ARRIBA: los arboles del bosque ===============================
ROUND, PINE = leaf(64, 660, 32, 60), leaf(96, 660, 32, 60)                       # (el redondo y el abeto sueltos de la hoja)
r = rng(1972)
side = lambda x: x < MX or x + 1 >= W - MX                                       # (en los lados)
TREES = [(x, y) for y in (0, 2, 4) for x in range(-1 + (y // 2) % 2, W, 2)] + \
        [(x, y) for y in (5, TIER1) for x in range(-1, W, 2) if side(x) or side(x + 1)]   # (las filas de 2 en 2, como en B/N; a los
#                                                                                 lados, una mas y otra en la cornisa, al filo del acantilado)
for x, y in TREES:                                                              # de arriba abajo: cada fila tapa el pie de la de detras
    if any((x + i, 0) in EXIT for i in (0, 1)) and not side(x):                # (el sendero: el arbol que lo pisa, una columna hacia fuera;
        if x == EXIT[0][0]: continue                                             #   el que cae justo en el, fuera)
        x += -1 if x < EXIT[0][0] else 1
    t = Image.fromarray(ROUND if r.random() < 0.5 else PINE)                   # (el pie en la fila y + 1; la copa se sale por arriba)
    Y = (y + 2) * A - t.height
    F.obj.alpha_composite(t, (max(0, x * A), max(0, Y)), (max(0, -x * A), max(0, -Y)))
    F.blocked |= {(x + i, y + j) for i in (0, 1) for j in (0, 1)}

# =============================== LA PLAYA ===============================
def ground_shadow(ellipses):                                                    # sombra suave al suelo, de una vez (sin que se sumen)
    sh = Image.new("L", F.obj.size, 0); sd = ImageDraw.Draw(sh)
    for e in ellipses: sd.ellipse(e, fill=255)
    F.obj.alpha_composite(Image.merge("RGBA", (*[Image.new("L", sh.size, v) for v in (14, 18, 30)], sh.point(lambda v: v * 80 // 255))))
F.grass = tall_grass(GRASS, "referencias/essentials_bw/repo/Graphics/Tilesets/Outdoor_summer.png",
                     lambda a: mute(desat(a), 0.62, (1.0, 0.93, 0.66)))            # (la hierba de las dunas: amarillenta)

# las tiendas de la unidad: la carpa del Helipuerto sin la cruz ni la nieve, con sus vientos
for (tx, ty, tw, th), door in TENTS:
    ground_shadow([(tx * A + 2, (ty + th) * A - 4, (tx + tw) * A - 2, (ty + th) * A + 5)])
    med_tent(R, lambda x0, y0, x1, y1, c, w=1: F.d.line((x0, y0, x1, y1), fill=C(c), width=w), (tx, ty, tw, th), door, snow=False, cross=False)
    F.blocked |= cells(tx, ty, tx + tw - 1, ty + th - 1); F.high |= cells(tx, ty - 1, tx + tw - 1, ty - 1)

# rocas del kit (Outdoor_winter: la roca de montana y la pequena, como en el Canon), en el basalto de la cara
KIT = Image.open("referencias/essentials_bw/Outdoor_winter.png").convert("RGBA")
ST = np.array([hexc(h) for h in ("#262327", "#3a3638", "#544e4c", "#746c66", "#9a9188")], float)
def kit_rock(box):
    a = np.asarray(KIT.crop(box))[::2, ::2].copy(); rgb = a[..., :3].astype(int)
    a[(rgb[..., 2] > rgb[..., 0] + 60) & (rgb[..., 2] > 150)] = 0                # (sin el agua de su base)
    a[(rgb[..., 1] > rgb[..., 0] + 6) & (a[..., 3] > 0)] = 0
    l = np.clip((0.3 * rgb[..., 0] + 0.59 * rgb[..., 1] + 0.11 * rgb[..., 2] - 60) / 150, 0, 1) * (len(ST) - 1)
    i = np.minimum(l.astype(int), len(ST) - 2); f = (l - i)[..., None]
    a[..., :3] = (ST[i] * (1 - f) + ST[i + 1] * f).astype(np.uint8)
    return Image.fromarray(a)
BIG, SMALL = kit_rock((128, 6300, 192, 6368)), kit_rock((128, 6368, 160, 6400))
ground_shadow([(x * A - 6, (y + 1) * A - 6, (x + 1) * A + 6, (y + 1) * A + 3) for x, y in ROCKS] +
              [(x * A + 2, (y + 1) * A - 4, (x + 1) * A - 2, (y + 1) * A + 2) for x, y in PEBBLES])
for x, y in sorted(ROCKS, key=lambda c: c[1]):
    F.obj.alpha_composite(BIG, (x * A + (A - BIG.width) // 2, (y + 1) * A - BIG.height + 2))
    F.blocked.add((x, y)); F.high.add((x, y - 1))
for x, y in PEBBLES: F.obj.alpha_composite(SMALL, (x * A, y * A)); F.blocked.add((x, y))

# troncos que ha traido el mar: madera gris clara, con luz arriba, la corteza en sombra abajo y sus anillos; su sombra al suelo
def log(x, y, n):
    X0, X1, Y = x * A + 3, (x + n) * A - 3, (y + 1) * A - 4
    ground_shadow([(X0, Y - 2, X1 + 2, Y + 4)])
    R(X0, Y - 9, X1, Y, "#4b443e"); R(X0, Y - 9, X1, Y - 7, "#a39a8c"); R(X0, Y - 7, X1, Y - 4, "#857c70"); R(X0, Y - 4, X1, Y - 1, "#625a51")
    for k in range(X0 + 5, X1 - 3, 7): R(k, Y - 6, k + 3, Y - 5, "#6d655b")       # (vetas)
    R(X1 - 1, Y - 9, X1 + 2, Y, "#3e3833"); R(X1, Y - 7, X1 + 2, Y - 2, "#b3a998")    # (el corte, con sus anillos)
    R(X0 + 9, Y - 12, X0 + 11, Y - 8, "#625a51")                                    # (una rama rota)
    F.blocked |= cells(x, y, x + n - 1, y)
for lg in LOGS: log(*lg)
# las cajas de la unidad (las de madera de MGS1) y sus bidones de combustible (los del Muelle)
from hangar_rooms import Room
for x, y, c_, h_ in CRATES: Room.wood_crates(F, x, y, c_, 1, stack=h_)
from nieve import drum
ground_shadow([(x * A, (y + 1) * A - 4, (x + 1) * A, (y + 1) * A + 3) for x, y in DRUMS])
for x, y in sorted(DRUMS, key=lambda c: c[1]):
    drum(F.d, C, x * A + 1, (x + 1) * A - 2, (y + 1) * A - 24, (y + 1) * A - 2); F.blocked.add((x, y)); F.high.add((x, y - 1))
# el helicoptero de la unidad y los restos del barco (arte de Gemini, elegido por el autor: el pixel art sacado de su rejilla, sin emborronar,
# tools/gemini/grid_sample.py): lo macizo (el fuselaje, el casco) bloquea; lo fino que sobresale (las palas del rotor, el mastil y sus cabos),
# se pisa por debajo y tapa a quien pasa; su sombra al suelo, la de lo macizo
from gemini.grid_sample import sample
def gem(path, block):
    im, _ = sample(path, block); return im.crop(im.getbbox())
def prop(img, X, Y):
    a = np.asarray(img)[..., 3] > 0
    solid = ndimage.binary_opening(a, np.ones((6, 6), bool))                    # (sin lo fino)
    sh = np.zeros((AH, AW), bool); sh[Y + 6:Y + 6 + a.shape[0], X + 3:X + 3 + a.shape[1]] = solid
    F.obj.alpha_composite(Image.merge("RGBA", (*[Image.new("L", F.obj.size, v) for v in (14, 18, 30)], Image.fromarray((sh * 80).astype(np.uint8)))))
    F.obj.alpha_composite(img, (X, Y))
    cs = range(X // A, (X + img.width - 1) // A + 1); rs = range(Y // A, (Y + img.height - 1) // A + 1)
    sl = lambda cx, cy: (slice(max(0, cy * A - Y), max(0, min(img.height, (cy + 1) * A - Y))), slice(max(0, cx * A - X), max(0, min(img.width, (cx + 1) * A - X))))
    mine = {(cx, cy) for cx in cs for cy in rs if solid[sl(cx, cy)].sum() > 0.3 * A * A}
    F.blocked |= mine
    for cx in cs:                                                               # lo fino: detras de lo macizo (encima en pantalla), tapa a quien
        for cy in rs:                                                           #   pasa, segun lo que sube; delante, no (se pisa por encima); al
            if (cx, cy) in mine or not a[sl(cx, cy)].any(): continue            #   lado, solo a quien esta en su casilla
            if any((cx, y) in mine for y in range(cy + 1, rs[-1] + 1)): F.high.add((cx, cy))
            elif not any((cx, y) in mine for y in range(rs[0], cy)): F.pri[(cx, cy)] = 1
HELI_IMG = gem("work/gemini/heli_unidad/3.png", 4.7)
WRECK_IMG = gem("work/gemini/barco_varado/1.png", 3.5)
prop(HELI_IMG, HELI[0] * A, HELI[1] * A)
WX = WRECK[0] * A + 6; prop(WRECK_IMG, WX, int(curve[WX + WRECK_IMG.width // 2]) + 4 - WRECK_IMG.height)   # (encallado: el casco, en la espuma)

# algas que ha dejado la marea, en la arena mojada
r = rng(7)
for _ in range(40):
    X = int(r.integers(8, AW - 20)); Y = int(curve[X]) - 3 - int(r.integers(0, 6))
    if F.blocked & {(X // A, Y // A)} or wet_px[Y + 6, X] and Y // A + 1 < H and (X // A, Y // A + 1) not in SEA: continue
    for k in range(int(r.integers(5, 11))): R(X + k, Y + int(1.5 * np.sin(k * 0.9 + X)), X + k + 1, Y + 1 + int(1.5 * np.sin(k * 0.9 + X)), "#3d4630" if k % 3 else "#56603f")

# =============================== LO QUE SE PISA ===============================
for x in range(W):
    for y in range(H):
        if (x, y) in F.stairs: continue
        if (x, y) in SEA or faces[y * A:(y + 1) * A, x * A:(x + 1) * A].mean() > 0.35: F.blocked.add((x, y))
F.blocked |= {(x, TIER2 - 1) for x in range(CAVE[0], CAVE[1] + 1)}
WALK = {(x, y) for x in range(W) for y in range(H)} - F.blocked
seen, todo = set(), [EXIT[0]]
while todo:
    c = todo.pop()
    if c in seen or c not in WALK: continue
    seen.add(c); todo += [(c[0] + dx, c[1] + dy) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))]
for k, v in PTS.items():
    for c in (v if isinstance(v, list) else [v]): assert tuple(c) in seen, f"no se llega a {k} {c}"
pocket = WALK - seen                                                            # (los rincones que encierran el barco, el borde y el agua: no se
assert len(pocket) <= 15, f"demasiadas casillas sueltas: {sorted(pocket)}"      #   llega, se bloquean)
F.blocked |= pocket; WALK -= pocket

n = F.save("costa", "Mewtwo Island Coast", WALK)
json.dump(PTS, open(OUT + "costa_points.json", "w"))

# la vista previa: el agua (su primer fotograma, compuesta como el autotile de RMXP) y encima todo lo demas
fr = np.array(Image.open(f"game/Graphics/Autotiles/{WATER}.png").convert("RGBA"))[::2, ::2][:, :48]
g = F.G.copy(); wat = compose(SEA, fr, W, H); g[seam] = wat[..., :3][seam]
prev = Image.fromarray(g).convert("RGBA")
for (x, y), t in F.grass.items(): prev.alpha_composite(Image.fromarray(t), (x * A, y * A))
for layer in (F.obj, F.up, F.air, F.front): prev.alpha_composite(layer)
prev.resize((AW * 2, AH * 2), Image.NEAREST).save("work/capturas/costa_mapa.png")
print(f"costa: {n} baldosas; {len(WALK)} casillas transitables")
