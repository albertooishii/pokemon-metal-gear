#!/usr/bin/env python3
"""La Cueva (MGS1, cap. 13), como las cuevas de Blanco/Negro: con la hoja de cueva de Pokemon Anil (Cueva1.png: las piezas sacadas de
B/N por DegelAlex), compuesta como sus mapas (tools/blocks/bw_cave.py: la pared de 4 filas encima de cada sala, 3 columnas a los lados,
1 fila debajo y negro detras), en los colores apagados de Shadow Moses. Plano: work/planos/cueva_plano.py (cueva_mask.txt).
  - suelo de tierra; el cemento de la entrada y la salida, con la tierra que se le mete por los bordes; las linternas colgadas
  - la zona helada (la camara del lago y la subida, como en el original): las mismas piezas en su version helada, fundidas con las normales
  - el lago helado: el aprobado, el estanque de la hoja de ThatsSoWitty helado, con su profundidad, su orilla escarchada y sus rocas de
    hielo (autotile_quad.Pool.FROZEN), con su puzle (tools/cueva_lago.py); el puzle de la roca, el hielo de las cuevas heladas de B/N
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
from sotano import Floor, A, OUT, SLAB, periodic
from paintlib import rng
import bw_cave
from autotile_quad import Pool, _tile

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
import os
_FROST = os.environ.get("CUEVA_HELADA", "A")
from autotile_quad import Pool as _P
_COLD = np.array(_P.FROST_ROCK + _P.ICE[3:], float)                          # (de oscuro a claro: la orilla escarchada y el hielo)
def frost(t):                                                                 # (B: la roca escarchada, en los tonos frios del lago)
    a = np.asarray(t).astype(float); lum = a[..., :3] @ [0.3, 0.59, 0.11]
    k = np.clip((lum - 20) / 150 * (len(_COLD) - 1), 0, len(_COLD) - 1)
    lo = np.floor(k).astype(int); hi = np.minimum(lo + 1, len(_COLD) - 1); f = (k - lo)[..., None]
    a[..., :3] = a[..., :3] * 0.35 + (_COLD[lo] * (1 - f) + _COLD[hi] * f) * 0.65
    return Image.fromarray(a.clip(0, 255).astype(np.uint8))
def TI(i): return frost(T(i + ICY)) if _FROST == "B" and 152 <= i <= 245 else T(i + ICY)
def TT(i, x, y):                                                              # (la pieza i en la casilla x, y: normal, helada o entre las dos)
    w = icy_w(x, y)
    return T(i) if w <= 0 else TI(i) if w >= 1 else Image.blend(T(i), TI(i), w)
DESAT = 0.28                                                                  # (los colores apagados de MGS)
def desat(a):
    a = a.copy(); g_ = a[..., :3].astype(float).mean(2, keepdims=True)
    a[..., :3] = (a[..., :3] * (1 - DESAT) + g_ * DESAT).clip(0, 255); return a
F = Floor(W, H)
AW, AH = F.AW, F.AH
cells_of = lambda keys: {(x, y) for y in range(H) for x in range(W) if K(x, y) in keys}
fl = cells_of(FLOORISH)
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
# el lago helado, el aprobado: el estanque de la hoja de ThatsSoWitty, helado (con su profundidad y su orilla de roca escarchada)
TSW = Image.open("referencias/cuevas_thatssowitty/public_cave_tileset_by_thatssowitty.png").convert("RGB")
LAKE = {(x, y) for x, y in cells_of("i") if x < 50}
img.alpha_composite(Pool(TSW, 0, 1410, **Pool.FROZEN).render([[(x, y) in LAKE for x in range(W)] for y in range(H)]))
LAKE_ROCKS = [_tile(TSW, x, 768) for x in (0, 16, 32)]                      # (sus rocas de hielo, de la misma hoja)
# el del puzle, el de las cuevas heladas de B/N: un bloque de 3x3 con su borde y las esquinas de dentro, compuesto por cuartos segun los
# vecinos (como un autotile); las piedras del puzle (o) llevan hielo debajo
ICE_B = [[2320, 2321, 2322], [2328, 2329, 2330], [2336, 2337, 2338]]
ICE_IN = {"se": 2323, "sw": 2324, "ne": 2331, "nw": 2332}                    # (hielo con el suelo solo en esa diagonal)
F.ice = cells_of("i")
ICEL = cells_of("io") - LAKE
Q = A // 2
def ice_cell(x, y):
    on = lambda a, b: (x + a, y + b) in ICEL
    out = Image.new("RGBA", (A, A))
    for qx, qy in ((0, 0), (1, 0), (0, 1), (1, 1)):
        sx, sy = (-1 if qx == 0 else 1), (-1 if qy == 0 else 1)
        v, h, d = on(0, sy), on(sx, 0), on(sx, sy)
        if v and h: src = ICE_B[1][1] if d else ICE_IN[("n" if sy < 0 else "s") + ("w" if sx < 0 else "e")]
        elif v: src = ICE_B[1][0 if sx < 0 else 2]
        elif h: src = ICE_B[0 if sy < 0 else 2][1]
        else: src = ICE_B[0 if sy < 0 else 2][0 if sx < 0 else 2]
        out.alpha_composite(T(src).crop((qx * Q, qy * Q, qx * Q + Q, qy * Q + Q)), (qx * Q, qy * Q))
    return out
for x, y in ICEL: img.alpha_composite(ice_cell(x, y), (x * A, y * A))
SNOWROCK = 1701                                                               # (la roca nevada pequena de B/N: las del puzle)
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
# bajas, para que se vea que se pasa agachado: la boca de frente, sin sus filas de en medio (3 de alto, al pie de la pared); la de lado,
# entera pero de 4 filas a 3
V_LOW = [33, 35, 36]
def put(t, x, y): img.alpha_composite(TT(t, x, y), (x * A, y * A)); MOUTH.add((x, y))
for g in GAPS:
    (x0, y0), (x1, y1) = g[0], g[-1]
    if x0 == x1:                                                              # vertical: arriba, el borde de la boca de cueva oscura de B/N
        for k, row in enumerate((31, 32)):                                    #   (el agujero, en la fila de suelo y en la pared de la sala de
            for i in range(3): put(row * 8 + 4 + i, x0 - 1 + i, y0 - 1 + k)    #   encima); abajo, su boca, al pie de la pared de la de debajo
        for k, row in enumerate(V_LOW):
            for i in range(3): put(row * 8 + 4 + i, x0 - 1 + i, y1 - len(V_LOW) + 1 + k)
    else:                                                                     # horizontal: una boca de lado en cada pared, abierta cada una a
        for col, xs in ((4, x0), (1, x1 - 2)):                                #   su sala (la de la izquierda, hacia la izquierda)
            blk = Image.new("RGBA", (3 * A, 4 * A))
            for k in range(4):
                for i in range(3): blk.alpha_composite(TT((41 + k) * 8 + col + i, xs + i, y0 - 3 + k), (i * A, k * A))
            img.alpha_composite(blk.resize((3 * A, 3 * A), Image.NEAREST), (xs * A, (y0 - 2) * A))
            MOUTH.update((xs + i, y0 - 2 + k) for i in range(3) for k in range(3))
# =============================== OBJETOS, LOBOS Y ESCENAS ===============================
LAKE_PUZZLE = json.load(open("tools/blocks/cueva_lago.json"))                 # (el puzle del lago, sus rocas y sus dos objetos: tools/cueva_lago.py)
ICE_ROCKS = [tuple(c) for c in LAKE_PUZZLE["rocks"]]
ICE_ITEMS = [tuple(c) for c in LAKE_PUZZLE["items"]]
BARRIER = sorted(cells_of("o")); BOULDER, BOULDER_END = (57, 37), (62, 37)
ITEMS = {"ice": ICE_ITEMS[0], "ice2": ICE_ITEMS[1], "column1": (59, 64), "column2": (63, 64), "rincon": (32, 17)}
# los lobos de Sniper Wolf (cueva_events: wolf): de donde salen y cuantas casillas recorren hacia la derecha (en la camara helada, en el paso
# de arriba, en la gruta y en la bolsa de abajo); y los sitios de las escenas (Meryl, el lobo, el cachorro, el encuentro, la puerta 5)
WOLVES = [(4, 38, 18), (14, 6, 22), (32, 33, 13), (33, 46, 17)]
SCENE = {"meryl_in": (17, 66), "tunnel": (17, 57), "meryl_out": (57, 27), "wolf_out": (58, 26), "pup_out": (57, 28), "meryl_door": (57, 6),
         "exit": (53, 29)}                                                    # (exit: donde el pasillo del puzle llega a la antesala)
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
# work/planos/cueva_plano.py, PUZLE). La roca empieza a la derecha del hielo (BOULDER): en la escena de la entrada, el Arcanine de Meryl
# la empuja y resbala hasta el otro lado (BOULDER_END), tapando el pasillo por el que se sube
for k, (x, y) in enumerate(ICE_ROCKS):
    img.alpha_composite(LAKE_ROCKS[k % 3], (x * A, y * A)); F.blocked.add((x, y))
for x, y in BARRIER:
    img.alpha_composite(T(SNOWROCK), (x * A, y * A)); F.blocked.add((x, y))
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
for x, y in sorted(fl):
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
STAINS = [[3, 4], [11, 12]]                                                   # (las manchas de tierra del suelo, 2x2)
for x, y in sorted(fl):
    cs = [(x + i, y + j) for i in range(2) for j in range(2)]
    if r.random() < 0.012 and free(cs) and not any(K(a, b - 1) == "#" for a, b in cs):
        for i in range(2):
            for j in range(2): img.alpha_composite(TT(STAINS[j][i], x + i, y + j), ((x + i) * A, (y + j) * A))
        DEC.update({c: 0 for c in cs})
# =============================== AL SUELO DEL MAPA (apagado) ===============================
F.G = desat(np.asarray(img.convert("RGB")))
# las grietas tapan a Snake mientras gatea por dentro: su roca va a la capa de objetos, con prioridad (las verticales, 2: tambien al
# moverse entre casillas, con las columnas de sus lados: el sprite gateando mide dos de ancho; las horizontales, 1, y la roca de encima,
# su cabeza, 2). En las casillas de las bocas, lo oscuro a medias: se le ve entrar en la oscuridad
for g in GAPS:
    vert = g[0][0] == g[-1][0]
    for n, (x, y) in enumerate(g):
        end = n in (0, len(g) - 1)
        for cx, cy, pri in ([(x + d, y, 2) for d in (-1, 0, 1)] if vert else [(x, y, 1), (x, y - 1, 2)]):
            t = F.G[cy * A:(cy + 1) * A, cx * A:(cx + 1) * A].astype(int)
            alpha = np.full((A, A), 255, np.uint8)
            if end and (cx, cy) == (x, y): alpha[t @ [3, 6, 1] / 10 < 30] = 150
            F.obj.paste(Image.fromarray(np.dstack([t.astype(np.uint8), alpha])), (cx * A, cy * A))
            F.pri[(cx, cy)] = max(F.pri.get((cx, cy), 0), pri)
# =============================== LOS SALIENTES OSCUROS DE LA ROCA (por encima de todo) ===============================
# los de Anil, con su forma, donde el suelo y la roca de debajo (y la casilla de alrededor) son iguales que donde Anil los pone; pocos y
# separados, enteros sobre suelo o roca (en el negro se veria su corte), nunca sobre las bocas, las puertas, el cemento, el hielo ni los
# adornos
SAL = json.load(open("tools/blocks/anil_salientes.json"))
def ctx(x0, y0, w_, h_): return "|".join("".join("." if isf(x, y) else "#" for x in range(x0 - 1, x0 + w_ + 1)) for y in range(y0 - 1, y0 + h_ + 1))
spots = []
for s in SAL:
    w_, h_ = max(c[0] for c in s["cells"]) + 1, max(c[1] for c in s["cells"]) + 1
    spots += [(x, y, s) for y in range(H - h_) for x in range(W - w_) if ctx(x, y, w_, h_) in s["ctx"]]
r.shuffle(spots)
taken = set()
for x, y, s in spots:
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
from hangar_rooms import Room
WX = sorted({x for x in range(W) for y in range(H) if K(x, y) == "w"}); WY = max(y for y in range(H) for x in range(W) if K(x, y) in "wd")
F.face(WX[0], WX[-1], WY, "steel")
DOOR = sorted({x for x in range(W) if K(x, WY) == "d"})
F.door_gaps([(x, WY) for x in DOOR])
F.obj.paste((0, 0, 0, 0), ((DOOR[0] + 1) * A - 3, (WY - 1) * A + 2, (DOOR[0] + 1) * A + 1, (WY + 1) * A - 2))   # (un solo marco de dos de ancho)
Room.plaque(F, DOOR[0] * A + A - 4, (WY - 2) * A + 3, 5); F.reader((DOOR[-1] + 1) * A + 2, (WY + 1) * A - 27)
for x in DOOR: F.R(x * A, (WY - 1) * A + 2, (x + 1) * A, (WY + 1) * A, (14, 17, 20, 255))   # el hueco de la puerta 5, oscuro
# la entrada: el pasillo de cemento acaba en unas escaleras pequenas que bajan (MGS1: hacia la puerta del pasillo de la Sala del Comandante)
STEPS = sorted(c for c in fl if K(*c) == "s" and c[1] >= H - 2)
for x, y in STEPS:
    k = y - (H - 2)                                                           # (dos escalones de bajada, mas oscuros cuanto mas abajo)
    for j in range(4):
        Y0 = y * A + j * 4
        F.R(x * A, Y0, (x + 1) * A, Y0 + 3, tuple(int(c * (0.78 - 0.16 * k - 0.04 * j)) for c in (128, 136, 136)) + (255,))
        F.R(x * A, Y0 + 3, (x + 1) * A, Y0 + 4, tuple(int(c * (0.5 - 0.12 * k)) for c in (60, 66, 66)) + (255,))
# =============================== GUARDAR ===============================
WALK = ({c for c in fl if K(*c) != "d"} | {(x, WY) for x in DOOR} | F.crawl) - F.blocked
EXIT_S = sorted(c for c in fl if K(*c) == "s" and c[1] == H - 1)             # (al pasillo de la Sala del Comandante)
seen = reach(WALK, EXIT_S[0])
assert seen == WALK, f"casillas sueltas: {sorted(WALK - seen)[:10]}"
n = F.save("cueva", "Shadow Moses Cave", WALK)
json.dump({"south": EXIT_S, "north": [[x, WY] for x in DOOR], "lamps": LAMPS, "ice": sorted(cells_of("i")), "boulder": list(BOULDER),
           "boulder_end": list(BOULDER_END), "items": {k: list(v) for k, v in ITEMS.items()}, "wolves": WOLVES,
           "scene": {k: list(v) for k, v in SCENE.items()}}, open(OUT + "cueva_points.json", "w"))
print(f"cueva: {n} tiles; {len(WALK)} casillas transitables; {len(LAMPS)} linternas; {len(DEC)} adornos; {len(taken)} casillas de salientes")
