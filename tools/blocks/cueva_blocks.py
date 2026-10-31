#!/usr/bin/env python3
"""La Cueva (MGS1, cap. 13), como las cuevas de Blanco/Negro: con la hoja de cueva de Pokemon Anil (Cueva1.png: las piezas sacadas de
B/N por DegelAlex), compuesta como sus mapas (tools/blocks/bw_cave.py: la pared de 4 filas encima de cada sala, 3 columnas a los lados,
1 fila debajo y negro detras), en los colores apagados de Shadow Moses. Plano: work/planos/cueva_plano.py (cueva_mask.txt).
  - suelo de tierra; el cemento de la entrada y la salida, con la tierra que se le mete por los bordes; las linternas colgadas
  - la zona helada (la camara del lago y la subida, como en el original): las mismas piezas en su version helada, fundidas con las normales
  - el hielo (el lago, con su puzle de tools/cueva_lago.py, y el puzle de la roca), el suelo con sus campos de nieve y las rocas nevadas:
    los de la Cueva Glaciada de Anil
  - grietas para gatear, con bocas bajas: la boca de cueva oscura de B/N al pie de la pared de la sala de abajo y su borde de arriba en la
    de la sala de encima (las verticales); una boca de lado en cada pared (la horizontal)
  - las linternas: ninguna alumbra un objeto, y la subida a la grieta va a oscuras (el camino a la vista es el tunel, el de Meryl)
  - por encima, los salientes oscuros de la roca de Anil (tapan a quien pasa por debajo), donde Anil los pone (tools/anil_salientes.py)
Salida en work/blocks/: tileset, cueva_blocks.json, cueva_points.json y vista previa. Uso: python3 tools/blocks/cueva_blocks.py"""
import sys, json
sys.path.insert(0, "tools/blocks")
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage
from sotano import Floor, A, OUT, SLAB, periodic, cells
from paintlib import rng
import bw_cave

MASK = [l for l in open("work/planos/cueva_mask.txt").read().split("\n") if l]
H, W = len(MASK), len(MASK[0])
K = lambda x, y: MASK[y][x] if 0 <= x < W and 0 <= y < H else "#"
FLOORISH = set(".icsdo")                                                      # (lo que se ve como suelo)
isf = lambda x, y: K(x, y) in FLOORISH
r = rng(37)
ART = np.asarray(Image.open(bw_cave.SHEET).convert("RGBA"))[::2, ::2]        # (la hoja esta a x2: sus pixeles de arte, 16 por casilla)
def T(i): return Image.fromarray(ART[i // 8 * A:(i // 8 + 1) * A, i % 8 * A:(i % 8 + 1) * A].copy())
# la zona helada (como en el original: la camara del lago, con sus paredes, y la subida a la grieta): las mismas piezas en la version
# helada de la hoja de Anil (194 filas mas abajo); se funde con la normal en 3 casillas
ICY_CORE = [(0, 27, 13, 46), (2, 17, 44, 54)]                               # (x0, x1, y0, y1)
ICY = 194 * 8
def icy_w(x, y): return max(0.0, 1 - min(max(x0 - x, x - x1, y0 - y, y - y1, 0) for x0, x1, y0, y1 in ICY_CORE) / 3)
def TT(i, x, y):                                                              # (la pieza i en la casilla x, y: normal, helada o entre las dos)
    w = icy_w(x, y)
    return T(i) if w <= 0 else T(i + ICY) if w >= 1 else Image.blend(T(i), T(i + ICY), w)
DESAT = 0.28                                                                  # (los colores apagados de MGS)
def desat(a):
    a = a.copy(); g_ = a[..., :3].astype(float).mean(2, keepdims=True)
    a[..., :3] = (a[..., :3] * (1 - DESAT) + g_ * DESAT).clip(0, 255); return a
F = Floor(W, H)
AW, AH = F.AW, F.AH
cells_of = lambda keys: {(x, y) for y in range(H) for x in range(W) if K(x, y) in keys}
fl = cells_of(FLOORISH)
# el cemento que se quito al acortar la salida (filas 5-10) y su pared de acero de antes (2-4): para el azar de los adornos y los
# salientes cuenta como si siguiera ahi (las mismas tiradas, sin dibujar nada), asi el resto del mapa no cambia
OLD = {**{(x, y): "c" for x in range(53, 65) for y in range(5, 11)}, **{(x, y): "d" if x in (58, 59) else "w" for x in range(53, 65) for y in range(2, 5)}}
K0 = lambda x, y: OLD.get((x, y)) or K(x, y)
GHOST = {c for c, k in OLD.items() if k in FLOORISH} - fl
def pmask(cs):
    m = np.zeros((AH, AW), bool)
    for x, y in cs: m[y * A:(y + 1) * A, x * A:(x + 1) * A] = True
    return m
def nz(seed, scale): return np.tile(periodic(128, seed, ((scale, 1.0), (scale / 3, 0.35))), (AH // 128 + 1, AW // 128 + 1))[:AH, :AW]
def reach(walk, start):
    seen, todo = set(), [start]
    while todo:
        c = todo.pop()
        if c in seen or c not in walk: continue
        seen.add(c); todo += [(c[0] + dx, c[1] + dy) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))]
    return seen
img = Image.new("RGBA", (AW, AH), (0, 0, 0, 255))
# =============================== LA ROCA Y EL SUELO (bw_cave: como los mapas de Anil) ===============================
LAY = bw_cave.layout([[isf(x, y) and K(x, y) != "d" for x in range(W)] for y in range(H)])   # (la puerta 5 va en la pared de acero: roca)
SOLID = fl | {c for c, (u, p) in LAY.items() if p is not None}                 # (lo que no es negro: el suelo y la roca)
for (x, y), (under, piece) in LAY.items():
    img.alpha_composite(TT(under, x, y), (x * A, y * A))
    if piece is not None: img.alpha_composite(TT(piece, x, y), (x * A, y * A))
# el cemento (entrada y salida), con la tierra que se le mete por los bordes: mezcla por distancia al borde, con ruido
G = np.asarray(img.convert("RGB")).astype(float)
cm = pmask(cells_of("csd"))
din = ndimage.distance_transform_edt(cm) - ndimage.distance_transform_edt(~cm)   # (px dentro del cemento; negativo fuera)
cmix = (din + (ndimage.gaussian_filter(nz(61, 6), 2) - 0.5) * 60 + (np.indices((AH, AW)).sum(0) % 2) * 2 > 6) | pmask(cells_of("sd"))
cmix = ndimage.binary_opening(cmix, np.ones((2, 2))) & pmask(fl)                # (borde irregular, de casi dos casillas, sin escalones)
G[cmix] = F.tiled(SLAB).astype(float)[cmix]
img = Image.fromarray(np.dstack([G.clip(0, 255).astype(np.uint8), np.full((AH, AW), 255, np.uint8)]))
# =============================== EL HIELO (el lago y el puzle de la roca) ===============================
# el de la Cueva Glaciada de Anil: un bloque de 3x3 con su borde y las esquinas de dentro, compuesto por cuartos segun los vecinos (como un
# autotile); las piedras del puzle de la roca (o) llevan hielo debajo
LAKE = {(x, y) for x, y in cells_of("i") if x < 50}
ICE_B = [[2320, 2321, 2322], [2328, 2329, 2330], [2336, 2337, 2338]]
ICE_IN = {"se": 2323, "sw": 2324, "ne": 2331, "nw": 2332}                    # (hielo con el suelo solo en esa diagonal)
F.ice = cells_of("i")
ICEL = cells_of("io")
Q = A // 2
def blob(cells, B, IN, x, y):                                                 # (una casilla de una mancha de 3x3 con esquinas de dentro: la pieza
    on = lambda a, b: (x + a, y + b) in cells                                 #  entera, como en Anil; por cuartos, solo donde no hay pieza)
    n, s_, w, e = on(0, -1), on(0, 1), on(-1, 0), on(1, 0)
    if (n or s_) and (w or e):
        row, col = (0 if not n else 2 if not s_ else 1), (0 if not w else 2 if not e else 1)
        miss = [k for k, (a, b) in (("nw", (-1, -1)), ("ne", (1, -1)), ("sw", (-1, 1)), ("se", (1, 1))) if not on(a, b)]
        if (row, col) != (1, 1):
            if all(on(a, b) for a, b in {(0, 0): [(1, 1)], (0, 2): [(-1, 1)], (2, 0): [(1, -1)], (2, 2): [(-1, -1)]}.get((row, col), [])) and \
               not (row == 1 and any(not on(sx, sy) for sx in ((1,) if col == 0 else (-1,)) for sy in (-1, 1))) and \
               not (col == 1 and any(not on(sx, sy) for sy in ((1,) if row == 0 else (-1,)) for sx in (-1, 1))):
                return T(B[row][col])
        elif not miss: return T(B[1][1])
        elif len(miss) == 1: return T(IN[miss[0]])
    out = Image.new("RGBA", (A, A))
    for qx, qy in ((0, 0), (1, 0), (0, 1), (1, 1)):
        sx, sy = (-1 if qx == 0 else 1), (-1 if qy == 0 else 1)
        v, h, d = on(0, sy), on(sx, 0), on(sx, sy)
        if v and h: src = B[1][1] if d else IN[("n" if sy < 0 else "s") + ("w" if sx < 0 else "e")]
        elif v: src = B[1][0 if sx < 0 else 2]
        elif h: src = B[0 if sy < 0 else 2][1]
        else: src = B[0 if sy < 0 else 2][0 if sx < 0 else 2]
        out.alpha_composite(T(src).crop((qx * Q, qy * Q, qx * Q + Q, qy * Q + Q)), (qx * Q, qy * Q))
    return out
for x, y in ICEL: img.alpha_composite(blob(ICEL, ICE_B, ICE_IN, x, y), (x * A, y * A))
# las rocas nevadas de la Cueva Glaciada: la grande, 2x3 (su copa, arriba, tapa a quien pasa por detras; pisa 2x2) y la pequena, 1x2
# (copa arriba; pisa 1)
SNOWBIG = [[1686, 1687], [1694, 1695], [1702, 1703]]
SNOWSMALL = [[1693], [1701]]
def snowrock(kind, x, y, block=True):                                         # (x, y: la casilla de arriba a la izquierda de lo que pisa)
    rows = SNOWBIG if kind == "grande" else SNOWSMALL
    for j, row in enumerate(rows):
        for i, t in enumerate(row):
            c = (x + i, y + j - 1)
            if j == 0: F.obj.alpha_composite(T(t), (c[0] * A, c[1] * A)); F.pri[c] = max(F.pri.get(c, 0), 1)
            else:
                img.alpha_composite(T(t), (c[0] * A, c[1] * A))
                if block: F.blocked.add(c)
# =============================== GRIETAS PARA GATEAR: sus bocas ===============================
F.crawl = cells_of("g")
GAPS = []                                                                     # (cada grieta: sus casillas, en orden)
for c in sorted(F.crawl):
    if any(c in g for g in GAPS): continue
    step = (0, 1) if (c[0], c[1] + 1) in F.crawl else (1, 0)
    g = [c]
    while (g[-1][0] + step[0], g[-1][1] + step[1]) in F.crawl: g.append((g[-1][0] + step[0], g[-1][1] + step[1]))
    GAPS.append(g)
MOUTH = set()                                                                 # (casillas de las bocas: nada de adornos ni salientes encima)
# la boca de frente, baja para que se vea que se pasa agachado: sin sus filas de en medio (3 de alto, al pie de la pared)
V_LOW = [33, 35, 36]
def put(t, x, y): img.alpha_composite(TT(t, x, y), (x * A, y * A)); MOUTH.add((x, y))
for g in GAPS:
    (x0, y0), (x1, y1) = g[0], g[-1]
    if x0 == x1:                                                              # vertical: arriba, el borde de la boca de cueva oscura de B/N
        for k, row in enumerate((31, 32)):                                    #   (el agujero, en la fila de suelo y en la pared de la sala de
            for i in range(3): put(row * 8 + 4 + i, x0 - 1 + i, y0 - 1 + k)    #   encima); abajo, su boca, al pie de la pared de la de debajo
        for k, row in enumerate(V_LOW):
            for i in range(3): put(row * 8 + 4 + i, x0 - 1 + i, y1 - len(V_LOW) + 1 + k)
    else:                                                                     # horizontal: la boca de lado de B/N en cada pared, entera y como
        for col, xs in ((4, x0 - 1), (0, x1 - 2)):                            #   la pone Anil: 4x4 por encima de las 3 columnas de la pared y la
            for k in range(4):                                                #   de suelo de su lado; el agujero, en sus dos filas del medio, al
                for i in range(4): put((41 + k) * 8 + col + i, xs + i, y0 - 2 + k)   #   ras del suelo por el que se gatea
# =============================== OBJETOS, LOBOS Y ESCENAS ===============================
LAKE_PUZZLE = json.load(open("tools/blocks/cueva_lago.json"))                 # (el puzle del lago, sus rocas y sus dos objetos: tools/cueva_lago.py)
ICE_ROCKS = [tuple(c) for c in LAKE_PUZZLE["rocks"]]                         # (las pequenas, 1 casilla; las grandes, 2x2 desde su esquina)
ICE_BIG = [tuple(c) for c in LAKE_PUZZLE.get("big", [])]
ICE_ITEMS = [tuple(c) for c in LAKE_PUZZLE["items"]]
BARRIER = sorted(cells_of("o")); BOULDER, BOULDER_END = (57, 37), (62, 37)
ITEMS = {"ice": ICE_ITEMS[0], "ice2": ICE_ITEMS[1], "column1": (59, 64), "column2": (63, 64), "rincon": (32, 17)}
# los lobos de Sniper Wolf (cueva_events: wolf): de donde salen y cuantas casillas recorren hacia la derecha (en la camara helada, en el paso
# de arriba, en la gruta y en la bolsa de abajo); y los sitios de las escenas (Meryl al llegar, detras de Snake, y adonde sube el; al otro
# lado, junto a la puerta 5, Meryl y, a su izquierda, el corro de 3x2 casillas en el que juegan el lobo, el cachorro y su Arcanine)
WOLVES = [(4, 38, 18), (14, 6, 22), (32, 33, 13), (33, 46, 17)]
SCENE = {"meryl_in": (17, 71), "snake_in": (18, 68), "meryl_out": (60, 12), "play": (56, 12)}
# =============================== LINTERNAS (MGS1: la poca luz de la cueva) ===============================
# colgadas del pie de las paredes de arriba, espaciadas; ninguna alumbra un objeto (se ven de cerca o con las gafas de vision nocturna) y
# la subida a la grieta, a oscuras: el camino a la vista es el tunel, el de Meryl
LAMPS = []
DARK = lambda x, y: x <= 22 and y >= 42
for x, y in sorted(fl, key=lambda c: (c[1], c[0])):
    if K(x, y) == "." and K(x, y - 1) == "#" and all((x + dx, y - 1) not in MOUTH for dx in range(-2, 3)) and isf(x - 1, y) and isf(x + 1, y) \
       and all(abs(x - a) + abs(y - b) > 12 for a, b in LAMPS) and not DARK(x, y) and all(max(abs(x - a), abs(y - b)) > 5 for a, b in ITEMS.values()):
        if r.random() < 0.3: LAMPS.append((x, y))
# =============================== LOS PUZLES ===============================
# en el lago helado, rocas nevadas y un objeto en medio, al que solo se llega resbalando desde la orilla de la izquierda por la fila de la
# roca de la derecha y luego hacia arriba; entre la antesala y la columna, el de la roca de Fuerza (una sala de hielo con piedras, o:
# work/planos/cueva_plano.py, PUZLE). La roca empieza a la derecha del hielo (BOULDER): tras la escena de la entrada queda al otro lado
# (BOULDER_END: la empuja, fuera de camara, el Arcanine de Meryl), tapando el pasillo por el que se sube
for x, y in ICE_BIG: snowrock("grande", x, y)                                 # (las rocas del lago: grandes y pequenas)
for x, y in ICE_ROCKS: snowrock("pequena", x, y)
for x, y in BARRIER: snowrock("pequena", x, y)                               # (las piedras del puzle de la roca: las pequenas; la copa de las
#                                                                               grandes taparia la fila de hielo por la que resbala la roca)
# =============================== ADORNOS: rocas sueltas y manchas del suelo de Anil ===============================
busy = set(LAMPS) | set(ITEMS.values()) | MOUTH | {(x, y) for x in range(51, 66) for y in range(29, 46)} | \
       {(x + i, y + j) for x, y, n in WOLVES for i in range(n + 1) for j in (-1, 0, 1)} | {(x + i, y + j) for x, y in SCENE.values() for i in (-1, 0, 1) for j in (-1, 0, 1)} | \
       {(x + dx, y + dy) for x, y in F.crawl for dx in range(-3, 4) for dy in range(-3, 4)} | \
       {(x + dx, y + dy) for x, y in LAKE for dx in (-1, 0, 1) for dy in (-1, 0, 1)} | \
       {c for c in fl if DARK(*c)}                                            # (la orilla del lago, libre: por ahi se entra al puzle; la subida,
                                                                              #  estrecha, tambien)
# las rocas (la grande, 2x3: arriba su copa, que tapa a quien pasa por detras; la pequena, 1x2), sobre todo contra las paredes
ROCKS = {"grande": [[134, 135], [142, 143], [150, 151]], "pequena": [[141], [149]]}
DEC = {}
def free(cs): return all(c in fl and K(*c) == "." and c not in busy and c not in DEC and not any((c[0] + a, c[1] + b) in DEC for a in (-1, 0, 1) for b in (-1, 0, 1)) for c in cs)
for x, y in sorted(fl | GHOST):
    if (x, y) in GHOST: r.random(); r.random(); continue
    kind = "grande" if r.random() < 0.4 else "pequena"
    w_, h_ = len(ROCKS[kind][0]), len(ROCKS[kind])
    foot = [(x + i, y + h_ - j) for i in range(w_) for j in ((1, 2) if kind == "grande" else (1,))]   # (lo que pisa: la grande, sus dos filas de abajo)
    top = [(x + i, y + j) for i in range(w_) for j in range(h_) if (x + i, y + j) not in foot]
    wall = any(K(x + i, y - 1) == "#" for i in range(w_)) or K(x - 1, y + h_ - 1) == "#" or K(x + w_, y + h_ - 1) == "#"
    if r.random() > (0.06 if wall else 0.006) or not free(foot + top): continue
    trial = (fl - F.blocked - set(foot)) | F.crawl
    if len(reach(trial, sorted(trial)[0])) != len(trial): continue            # (que no cierre ningun paso)
    for j, row in enumerate(ROCKS[kind]):
        for i, t in enumerate(row):
            c = (x + i, y + j); DEC[c] = t
            if c in foot: img.alpha_composite(TT(t, *c), (c[0] * A, c[1] * A)); F.blocked.add(c)
            else: F.obj.alpha_composite(TT(t, *c), (c[0] * A, c[1] * A)); F.pri[c] = 1   # (la copa: tapa a quien pasa por detras)
# en la zona helada, el frio de las cuevas heladas de Anil: montones de roca helada (2x2), manchas de nieve, charcos helados y montoncitos
# de nieve por el suelo
import random
pr = random.Random(41)
ICY_FLOOR = [c for c in sorted(fl) if K(*c) == "." and icy_w(*c) >= 1 and c not in busy and c not in DEC]
for x, y in ICY_FLOOR:                                                        # (los montones: contra las paredes, sin cerrar ningun paso)
    cs = [(x + i, y + j) for j in range(2) for i in range(2)]
    if pr.random() < 0.05 and free(cs) and any(K(x + i, y - 1) == "#" for i in range(2)):
        trial = (fl - F.blocked - set(cs)) | F.crawl
        if len(reach(trial, sorted(trial)[0])) != len(trial): continue
        for c, t in zip(cs, (1668, 1669, 1676, 1677)): img.alpha_composite(T(t), (c[0] * A, c[1] * A)); DEC[c] = t
        F.blocked |= set(cs)
SNOW_B = [[2360, 2361, 2362], [2368, 2369, 2370], [2376, 2377, 2378]]
SNOW_IN = {"se": 2363, "sw": 2364, "ne": 2371, "nw": 2372}
SNOW = set()                                                                  # (campos de nieve como los de la Cueva Glaciada: rectangulos y eles;
SNOWABLE = [c for c in sorted(fl) if K(*c) == "." and icy_w(*c) >= 1 and c not in MOUTH and c not in LAMPS and c not in DEC]   # se pisan)
for _ in range(600):
    if len(SNOW) > 0.28 * len(SNOWABLE): break
    x, y = pr.choice(SNOWABLE); w_, h_ = pr.randint(3, 7), pr.randint(2, 4)
    rect = {(x + i, y + j) for i in range(w_) for j in range(h_)}
    if all(c in SNOWABLE and c not in DEC for c in rect) and not any((a, b) in SNOW for a, b in rect): SNOW |= rect
for x, y in SNOW: img.alpha_composite(blob(SNOW, SNOW_B, SNOW_IN, x, y), (x * A, y * A))
for x, y in ICY_FLOOR:                                                        # (charcos helados y montoncitos de nieve, sueltos)
    if (x, y) in SNOW or (x, y) in DEC: continue
    k = pr.random()
    if k < 0.012: img.alpha_composite(T(pr.choice((1670, 1678))), (x * A, y * A)); DEC[(x, y)] = 0
    elif k < 0.04: img.alpha_composite(T(pr.choice((2339, 2340, 2344, 2352))), (x * A, y * A)); DEC[(x, y)] = 0
STAINS = [[3, 4], [11, 12]]                                                   # (las manchas de tierra del suelo, 2x2)
for x, y in sorted(fl | GHOST):
    if (x, y) in GHOST: r.random(); continue
    cs = [(x + i, y + j) for i in range(2) for j in range(2)]
    if r.random() < 0.012 and free(cs) and not any(K(a, b - 1) == "#" for a, b in cs):
        for i in range(2):
            for j in range(2): img.alpha_composite(TT(STAINS[j][i], x + i, y + j), ((x + i) * A, (y + j) * A))
        DEC.update({c: 0 for c in cs})
# =============================== AL SUELO DEL MAPA (apagado) ===============================
F.G = desat(np.asarray(img.convert("RGB")))
# las grietas tapan a Snake mientras gatea por dentro: su roca va a la capa de objetos, con prioridad (las verticales, 2: tambien al
# moverse entre casillas, con las columnas de sus lados: el sprite gateando mide dos de ancho; las horizontales, 1, y la roca de encima,
# su cabeza, 2). En la boca de abajo de las verticales, sin prioridad: Snake tapa siempre la entrada (si no, se le come la cabeza); en
# las bocas de las horizontales, solo su roca, con la de la grieta (le tapa el brazo al meterlo), y lo oscuro del agujero, debajo de el
for g in GAPS:
    vert = g[0][0] == g[-1][0]
    for n, (x, y) in enumerate(g):
        mouth = vert and n == len(g) - 1 and isf(x, y + 1)
        for cx, cy, pri in ([(x + d, y, 2) for d in (-1, 0, 1)] if vert else [(x, y, 1), (x, y - 1, 2)]):
            t = F.G[cy * A:(cy + 1) * A, cx * A:(cx + 1) * A].astype(int)
            alpha = np.full((A, A), 255, np.uint8)
            if not vert and n in (0, len(g) - 1): alpha[t @ [3, 6, 1] / 10 < 30] = 0
            if vert and n == len(g) - 2 and isf(x, y + 2) and cx == x:          # (la primera de dentro desde abajo: lo oscuro, de medio
                ramp = np.linspace(255, 70, A).astype(np.uint8)[:, None].repeat(A, 1)   #  transparente abajo a opaco arriba: se le
                alpha = np.where(t @ [3, 6, 1] / 10 < 30, ramp, alpha).astype(np.uint8)   #  ve meterse en lo oscuro poco a poco)
            F.obj.paste(Image.fromarray(np.dstack([t.astype(np.uint8), alpha])), (cx * A, cy * A))
            F.pri[(cx, cy)] = max(F.pri.get((cx, cy), 0), 0 if mouth else pri)
# =============================== LOS SALIENTES OSCUROS DE LA ROCA (por encima de todo) ===============================
# los de Anil, con su forma, donde el suelo y la roca de debajo (y la casilla de alrededor) son iguales que donde Anil los pone; pocos y
# separados, enteros sobre suelo o roca (en el negro se veria su corte), nunca sobre las bocas, las puertas, el cemento, el hielo ni los
# adornos
SAL = json.load(open("tools/blocks/anil_salientes.json"))
def ctx(x0, y0, w_, h_, k=K): return "|".join("".join("." if k(x, y) in FLOORISH else "#" for x in range(x0 - 1, x0 + w_ + 1)) for y in range(y0 - 1, y0 + h_ + 1))
spots = []
for s in SAL:
    w_, h_ = max(c[0] for c in s["cells"]) + 1, max(c[1] for c in s["cells"]) + 1
    spots += [(x, y, s, w_, h_) for y in range(H - h_) for x in range(W - w_) if ctx(x, y, w_, h_, K0) in s["ctx"]]   # (con el plano de antes: OLD)
r.shuffle(spots)
taken = set()
for x, y, s, w_, h_ in spots:
    if ctx(x, y, w_, h_) not in s["ctx"]: continue                            # (donde el plano ha cambiado alrededor, ya no casa)
    cs = {(x + c[0], y + c[1]) for c in s["cells"]}
    if {(a + i, b + j) for a, b in cs for i in range(-4, 5) for j in range(-4, 5)} & taken or \
       any(K(*c) in "csdwio" or c in MOUTH or c in DEC or c in LAMPS or c not in SOLID for c in cs): continue
    for cx, cy, t in s["cells"]: F.air.alpha_composite(TT(t, x + cx, y + cy), ((x + cx) * A, (y + cy) * A))
    taken |= cs
F.air = Image.fromarray(desat(np.asarray(F.air)))
F.obj = Image.fromarray(desat(np.asarray(F.obj))); F.d = ImageDraw.Draw(F.obj)
# =============================== LINTERNAS: dibujo ===============================
for x, y in LAMPS:                                                            # (ya en sus colores)
    X, Y = x * A + 5, y * A - 12
    F.R(X - 6, Y - 4, X + 12, Y + 20, (255, 210, 120, 26)); F.R(X - 3, Y - 1, X + 9, Y + 15, (255, 210, 120, 34))
    F.R(X + 2, Y - 3, X + 4, Y, "#3a3a34")                                     # gancho
    F.R(X, Y, X + 6, Y + 2, "#55524a"); F.R(X, Y + 7, X + 6, Y + 9, "#3e3c36")  # tapa y base
    F.R(X + 1, Y + 2, X + 5, Y + 7, "#f2cf7a"); F.R(X + 2, Y + 3, X + 4, Y + 6, "#fff2c4")   # el cristal con la llama
    F.R(X - 4, (y + 1) * A - 6, X + 10, (y + 1) * A - 2, (255, 214, 140, 30))  # su luz en el suelo
# =============================== LA SALIDA AL NORTE: pared de acero con la puerta 5 ===============================
# la puerta 5, una compuerta como la del almacen del Canon (compuerta.py: la persiana sube al abrirse con la tarjeta de nivel 5; sus
# fotogramas, al json: gate_frames de cueva_events) y, a su izquierda, la del laboratorio secreto del posjuego (Mewtwo:
# docs/diseno_pendiente.md), de nivel 7 y de tarjeta como las del B1 (su hueco con marco de acero; la hoja door_b1, un evento), cerrada
from hangar_rooms import Room
from compuerta import gate_swaps
WX = sorted({x for x in range(W) for y in range(H) if K(x, y) == "w"}); WY = max(y for y in range(H) for x in range(W) if K(x, y) in "wd")
F.face(WX[0], WX[-1], WY, "steel")
DOOR = sorted({x for x in range(W) if K(x, WY) == "d"})
LAB_DOOR = DOOR[0] - 4
DOOR_CELLS = sorted(cells(DOOR[0] - 1, WY - 2, DOOR[1] + 1, WY))                # (con el marco y el lector)
swaps = gate_swaps(F, DOOR[0] * A, (DOOR[1] + 1) * A, (WY + 1) * A, DOOR_CELLS)
Room.plaque(F, DOOR[0] * A + A - 4, (WY + 1) * A - 47, 5)                     # (encima de su marco)
F.door_gaps([(LAB_DOOR, WY)])
F.R(LAB_DOOR * A, (WY - 1) * A + 2, (LAB_DOOR + 1) * A, (WY + 1) * A, (14, 17, 20, 255))   # (su hueco, oscuro: lo tapa la hoja)
Room.plaque(F, LAB_DOOR * A + 4, (WY - 2) * A + 3, 7); F.reader((LAB_DOOR + 1) * A + 2, (WY + 1) * A - 34)   # (el lector, a la altura del de la compuerta)
# la entrada: el pasillo de cemento acaba en unas escaleras pequenas que bajan (MGS1: hacia la puerta del pasillo de la Sala del Comandante)
STEPS = sorted(c for c in fl if K(*c) == "s" and c[1] >= H - 2)
for x, y in STEPS:
    k = y - (H - 2)                                                           # (dos escalones de bajada, mas oscuros cuanto mas abajo)
    for j in range(4):
        Y0 = y * A + j * 4
        F.R(x * A, Y0, (x + 1) * A, Y0 + 3, tuple(int(c * (0.78 - 0.16 * k - 0.04 * j)) for c in (128, 136, 136)) + (255,))
        F.R(x * A, Y0 + 3, (x + 1) * A, Y0 + 4, tuple(int(c * (0.5 - 0.12 * k)) for c in (60, 66, 66)) + (255,))
# =============================== GUARDAR ===============================
WALK = ({c for c in fl if K(*c) != "d"} | F.crawl) - F.blocked
EXIT_S = sorted(c for c in fl if K(*c) == "s" and c[1] == H - 1)             # (al pasillo de la Sala del Comandante)
seen = reach(WALK, EXIT_S[0])
assert seen == WALK, f"casillas sueltas: {sorted(WALK - seen)[:10]}"
n = F.save("cueva", "Shadow Moses Cave", WALK, swaps=swaps)
json.dump({"south": EXIT_S, "north": [[x, WY] for x in DOOR], "door_cells": DOOR_CELLS, "lab_door": [LAB_DOOR, WY], "lamps": LAMPS, "ice": sorted(cells_of("i")), "boulder": list(BOULDER),
           "boulder_end": list(BOULDER_END), "items": {k: list(v) for k, v in ITEMS.items()}, "wolves": WOLVES,
           "scene": {k: list(v) for k, v in SCENE.items()}}, open(OUT + "cueva_points.json", "w"))
print(f"cueva: {n} tiles; {len(WALK)} casillas transitables; {len(LAMPS)} linternas; {len(DEC)} adornos; {len(taken)} casillas de salientes")
