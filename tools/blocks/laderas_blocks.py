#!/usr/bin/env python3
"""Isla Akun, piso 4: las laderas altas (posjuego, isla de Mewtwo; docs/isla_mewtwo.md; boceto aprobado work/planos/laderas_plano.py ->
laderas_mask.txt, 54x58 con los margenes de pinos y riscos), con las piezas de los exteriores nevados:
  - la nieve (nieve.SNOW) y, arriba, la explanada del jefe de la unidad, de nieve pisada
  - los riscos (acantilado.cliff_walls, los acantilados nevados del Canon, en la roca de MGS): el de la cima, cruzado por su camino; el de la
    gruta de hielo (su boca, cerrada) y, abajo, el de la boca de los tuneles, que se rodea (sus bocas, acantilado.anil_cave)
  - las tres cornisas: las lomas de nieve que se bajan saltando (nieve.drift, las del Canon y el campo nevado), con sus pasos para subir
  - los pinos nevados de los bordes (pino.pine), la hierba alta nevada (nieve.snow_grass) y el hielo (el de la Cueva Glaciada de Anil)
  - el campamento de avanzada de la unidad del Presidente: sus carpas (carpa.med_tent, con nieve y sin la cruz), sus cajas de madera y sus
    bidones, como el de la costa
Salida en work/blocks/: tileset, laderas_blocks.json, laderas_points.json y la vista previa (work/capturas/laderas_mapa.png).
Uso: PYTHONPATH=tools/pilfix python3 tools/blocks/laderas_blocks.py"""
import sys, json
sys.path.insert(0, "tools/blocks"); sys.path.insert(0, "tools")
import numpy as np
from PIL import Image
from scipy import ndimage
from sotano import Floor, A, OUT, cells
from nieve import SNOW, periodic, snow_grass, MGS_ROCK, snow_ledge, ledge_shadows, ground_shadow, drum, hexc
from acantilado import cliff_walls, anil_cave
from pino import pine
from carpa import med_tent
from hangar_rooms import Room
import bw_cave

MASK = [list(l) for l in open("work/planos/laderas_mask.txt").read().split("\n") if l]
H, W = len(MASK), len(MASK[0])
MX, MY = 8, 6
# sobre el boceto: el pie de los riscos de arriba no es recto (salientes de una fila sobre la explanada)
for x0, x1 in ((10, 14), (19, 22), (30, 33)):
    for x in range(x0, x1 + 1): MASK[6][x] = "R"
MASK = ["".join(l) for l in MASK]
K = lambda x, y: MASK[y][x] if 0 <= x < W and 0 <= y < H else "p"
cells_of = lambda keys: {(x, y) for y in range(H) for x in range(W) if K(x, y) in keys}
F = Floor(W, H); R = F.R; C = F.C
AW, AH = F.AW, F.AH
def cmask(cs):
    m = np.zeros((AH, AW), bool)
    for x, y in cs: m[y * A:(y + 1) * A, x * A:(x + 1) * A] = True
    return m
F.paint(cells(0, 0, W - 1, H - 1), SNOW)

# =============================== LOS RISCOS ===============================
# lo alto (los riscos) y lo bajo (todo lo demas: la ladera, el camino y los pinos); sus bordes en curva, sin escalones, como en el Canon
WALKISH = cells_of(".ceLhitklf")
low = cmask(cells_of(".ceLhitkplf"))
nz = np.tile(periodic(64, 43, ((3, 1.0),)), (AH // 64 + 1, AW // 64 + 1))[:AH, :AW]
valley = (ndimage.gaussian_filter(low.astype(float), 7.0) + (nz - 0.5) * 0.08 > 0.5) | cmask(WALKISH)
G = F.G.copy()
face, side = cliff_walls(G, valley, MGS_ROCK, seed=74)
# las bocas, en la cara de su risco: la de los tuneles (abajo) y la de la gruta de hielo (cerrada); 4 de ancho, con el suelo de delante
def mouth(key):
    cs = sorted(cells_of(key)); x0 = cs[0][0] - (2 - (cs[-1][0] - cs[0][0] + 1) // 2); ty = max(y for _, y in cs) + 1
    anil_cave(G, x0, ty, MGS_ROCK); return x0, ty
TUNNEL = mouth("b"); GROTTO = mouth("g")
F.G[:] = G

# =============================== LA EXPLANADA: nieve pisada ===============================
ex = ndimage.gaussian_filter(cmask(cells_of("e")).astype(float), 5.0)
k = (np.clip((ex - 0.25) / 0.5, 0, 1) * 0.32)[..., None]
F.G[:] = (F.G * (1 - k) + np.array(hexc("#aeb8c8")) * k).astype(np.uint8)

# =============================== EL HIELO (el de la Cueva Glaciada de Anil): la placa pequena y el lago ===============================
ICE = cells_of("il")
ICE_B = [[2320, 2321, 2322], [2328, 2329, 2330], [2336, 2337, 2338]]
ICE_IN = {"se": 2323, "sw": 2324, "ne": 2331, "nw": 2332}
img = Image.fromarray(F.G).convert("RGBA")
for x, y in ICE: img.alpha_composite(bw_cave.blob(ICE, ICE_B, ICE_IN, x, y), (x * A, y * A))
g = np.asarray(img.convert("RGB")).astype(float); im_ = cmask(ICE); L = g @ [0.3, 0.59, 0.11]
rim = im_ & (L < 150)                                                           # (su borde de roca, el verde de la cueva: a la roca de MGS)
st = np.array([hexc(h) for h in MGS_ROCK], float); q = np.clip((L - 30) / 120, 0, 1) * (len(st) - 1)
i = np.minimum(q.astype(int), len(st) - 2); f = (q - i)[..., None]; g[rim] = (st[i] * (1 - f) + st[i + 1] * f)[rim]
F.G[:] = g.astype(np.uint8)
F.ice |= ICE

# =============================== LA HIERBA NEVADA Y LAS CORNISAS ===============================
F.grass.update(snow_grass(cells_of("h"), A))
LEDGES = []
for y in sorted({y for _, y in cells_of("L")}):
    xs = sorted(x for x, yy in cells_of("L") if yy == y)
    run = [xs[0]]
    for x in xs[1:] + [None]:
        if x is not None and x == run[-1] + 1: run.append(x); continue
        LEDGES.append((run[0], run[-1], y)); run = [x]
ROCKY = True                                                                     # (la B, con su veta de roca: el autor)
ledge_shadows(F, LEDGES)
for dr in LEDGES: snow_ledge(F, *dr, rocky=ROCKY)

# =============================== EL CAMPAMENTO DE AVANZADA ===============================
TENTS = []
for x0 in sorted({x for x, _ in cells_of("t") if (x - 1, _) not in cells_of("t")}):
    cs = sorted(c for c in cells_of("t") if x0 <= c[0] <= x0 + 6 and all((xx, c[1]) in cells_of("t") for xx in range(x0, c[0] + 1)))
    tx0, ty0 = cs[0]; tx1, ty1 = cs[-1]; TENTS.append(((tx0, ty0, tx1 - tx0 + 1, ty1 - ty0 + 1), ((tx0 + tx1) // 2, ty1)))
for (tx, ty, tw, th), door in TENTS:
    ground_shadow(F, [(tx * A + 2, (ty + th) * A - 4, (tx + tw) * A - 2, (ty + th) * A + 5)])
    med_tent(R, lambda x0, y0, x1, y1, c, w=1: F.d.line((x0, y0, x1, y1), fill=C(c), width=w), (tx, ty, tw, th), door, snow=True, cross=False)
    F.blocked |= cells(tx, ty, tx + tw - 1, ty + th - 1); F.high |= cells(tx, ty - 1, tx + tw - 1, ty - 1)
GROUPS = []                                                                     # (las cajas de cada grupo del boceto, juntas: cada una mide
for x, y in sorted(cells_of("k"), key=lambda c: (c[1], c[0])):                  #  22 px, mas que una casilla)
    if GROUPS and GROUPS[-1][1] == y and GROUPS[-1][0] + GROUPS[-1][2] == x: GROUPS[-1][2] += 1
    else: GROUPS.append([x, y, 1])
for x, y, n in GROUPS: Room.wood_crates(F, x, y, n, 1, stack=1)                 # (bloquea lo que ocupan)
DRUMS = [(x + (n * 22 + 11) // A, y) for x, y, n in GROUPS[:1]]                # (un bidon de combustible, junto a las primeras)
ground_shadow(F, [(x * A, (y + 1) * A - 4, (x + 1) * A, (y + 1) * A + 3) for x, y in DRUMS])
for x, y in DRUMS: drum(F.d, C, x * A + 1, (x + 1) * A - 2, (y + 1) * A - 24, (y + 1) * A - 2); F.blocked.add((x, y)); F.high.add((x, y - 1))

# =============================== EL LAGO HELADO: su puzle (rocas nevadas y un objeto) ===============================
# como los de hielo de Pokemon: al pisarlo se resbala hasta chocar con una roca o el objeto, o hasta salir a la nieve. El objeto, en medio
# del hielo, solo se alcanza encadenando resbaladas (no hace falta para pasar: el lago se rodea). Las rocas, buscadas con una semilla fija:
# las que piden mas resbaladas, sin atascos (desde todo sitio al que se llega se vuelve a la nieve)
import random
LAKE = cells_of("l"); LAND = WALKISH - LAKE - ICE
DIRS = ((1, 0), (-1, 0), (0, 1), (0, -1))
def slide(p, d, block):
    x, y = p
    while True:
        n = (x + d[0], y + d[1])
        if n in block: return (x, y)
        if n in LAKE: x, y = n; continue
        return "L" if n in LAND else (x, y)
ENTRY = [(c, d) for c in sorted(LAKE) for d in DIRS if (c[0] - d[0], c[1] - d[1]) in LAND]
def solve(block, item):                                                         # (resbaladas hasta junto al objeto; None si no se llega o hay atascos)
    G = {}
    todo, seen, dist = ["L"], {"L"}, {"L": 0}
    while todo:
        s_ = todo.pop(0)
        nx = [slide(c, d, block) for c, d in ENTRY if c not in block] if s_ == "L" else [slide(s_, d, block) for d in DIRS]
        G[s_] = nx
        for n in nx:
            if n not in seen: seen.add(n); dist[n] = dist[s_] + 1; todo.append(n)
    back = {"L"}; changed = True                                                # (desde cada sitio, se vuelve a la nieve)
    while changed:
        changed = False
        for s_, nx in G.items():
            if s_ not in back and any(n in back for n in nx): back.add(s_); changed = True
    if seen - back: return None
    near = [dist[s_] for s_ in seen if s_ != "L" and abs(s_[0] - item[0]) + abs(s_[1] - item[1]) == 1]
    return min(near) if near else None
# su orilla, de rocas nevadas, con dos huecos por los que se entra (abajo y a la derecha, por donde se llega): asi no se sale a la nieve a
# cada resbalada (como los de Pokemon, cerrados)
PERIM = {c for c in LAKE if any((c[0] + a, c[1] + b) not in LAKE for a, b in DIRS)}
bot, right = max(y for _, y in LAKE), max(x for x, _ in LAKE)
GAPS = {(min(x for x, y in LAKE if y == bot) + 6, bot), (right, min(y for x, y in LAKE if x == right) + 2)}
SHORE = PERIM - GAPS
inner = sorted(LAKE - PERIM)
rnd = random.Random(1405); best = (0, None, None)
for _ in range(40):
    item = rnd.choice(inner); rocks = set(rnd.sample([c for c in inner if c != item], 7))
    sc = solve(SHORE | rocks | {item}, item) or 0
    for _ in range(300):                                                        # (escalada: mueve una roca si no empeora)
        r_ = rocks.copy(); r_.remove(rnd.choice(sorted(r_))); r_.add(rnd.choice([c for c in inner if c != item and c not in r_]))
        s2 = solve(SHORE | r_ | {item}, item)
        if s2 and sc <= s2 <= 10: rocks, sc = r_, s2                            # (hasta 10: que se pueda, sin eternizarse)
    if sc > best[0]: best = (sc, item, rocks)
LAKE_MOVES, LAKE_ITEM, LAKE_ROCKS = best
assert LAKE_MOVES >= 4, f"el puzle del lago es demasiado facil: {LAKE_MOVES} resbaladas"
SNOWSMALL = [[1693], [1701]]                                                     # (la roca nevada pequena de la Cueva: su copa y su base)
def mgs_rock(a):                                                                 # (su roca, de la gris verdosa de la cueva a la de MGS; la nieve, igual)
    a = a.astype(float); L = a[..., :3] @ [0.3, 0.59, 0.11]; rk = (a[..., 3] > 0) & (L < 170)
    st = np.array([hexc(h) for h in MGS_ROCK], float); q = np.clip((L - 20) / 140, 0, 1) * (len(st) - 1)
    i = np.minimum(q.astype(int), len(st) - 2); f = (q - i)[..., None]; a[rk, :3] = (st[i] * (1 - f) + st[i + 1] * f)[rk]
    return Image.fromarray(a.astype(np.uint8))
ROCK_TOP, ROCK_BASE = (mgs_rock(bw_cave.piece(t[0])) for t in SNOWSMALL)
from nieve import kit_sprite
BOULDER = kit_sprite((128, 6300, 192, 6368))
def small_rock(x, y):
    F.obj.alpha_composite(ROCK_TOP, (x * A, (y - 1) * A)); F.pri[(x, y - 1)] = max(F.pri.get((x, y - 1), 0), 1)
    F.obj.alpha_composite(ROCK_BASE, (x * A, y * A))
def snow_mound(x, y):                                                            # (un montoncito de nieve redondeado: luz arriba, en sombra al pie)
    X, Y = x * A, (y + 1) * A - 1
    for xx in range(X, X + A):
        u = (xx - X - 7.5) / 8.0; h = int(round(8 * max(0.0, 1 - u * u) ** 0.5 + 0.6 * np.sin(xx * 0.9 + y)))
        for k in range(h):
            g = k / max(1, h - 1)                                                 # (0 el pie, 1 arriba)
            c = "#ffffff" if k == h - 1 else "#eef3f9" if g > 0.6 else "#cfd9e7" if g > 0.3 else "#a7b5ca"
            F.obj.putpixel((xx, Y - k), hexc(c) + (255,))
# la orilla, variada (rocas, algun penasco y montoncitos de nieve), de arriba abajo; el puzle, rocas pequenas
r2 = random.Random(77); last_big = None
ground_shadow(F, [(x * A - 2, (y + 1) * A - 4, (x + 1) * A + 2, (y + 1) * A + 3) for x, y in SHORE | LAKE_ROCKS])
for x, y in sorted(SHORE, key=lambda c: (c[1], c[0])):
    k = r2.random()
    if k < 0.18 and (last_big is None or abs(last_big[0] - x) + abs(last_big[1] - y) > 3):
        F.obj.alpha_composite(BOULDER, (x * A + (A - BOULDER.width) // 2, (y + 1) * A - BOULDER.height + 2)); F.high.add((x, y - 1)); last_big = (x, y)
    elif k < 0.62: small_rock(x, y)
    else: snow_mound(x, y)
for x, y in sorted(LAKE_ROCKS, key=lambda c: c[1]): small_rock(x, y)
LAKE_ROCKS = LAKE_ROCKS | SHORE
F.blocked |= LAKE_ROCKS

# =============================== LA FOGATA APAGADA, entre las carpas ===============================
# un corro de piedras con nieve encima, ceniza y tres lenos quemados cruzados; su sombra al suelo
for x, y in cells_of("f"):
    cx, cy = x * A + 8, y * A + 8
    ground_shadow(F, [(cx - 13, cy - 1, cx + 13, cy + 9)])
    F.d.ellipse((cx - 9, cy - 5, cx + 9, cy + 5), fill=C("#3a3436")); F.d.ellipse((cx - 7, cy - 4, cx + 7, cy + 3), fill=C("#6b6466"))   # la ceniza
    F.d.ellipse((cx - 4, cy - 2, cx + 3, cy + 1), fill=C("#9a9496"))
    for a, b, c0, c1 in ((-8, -2, 6, 3), (-6, 3, 6, -4), (-1, -5, 1, 4)):                                          # los lenos quemados
        F.d.line((cx + a, cy + b, cx + c0, cy + c1), fill=C("#1c1816"), width=3); F.d.line((cx + a, cy + b - 1, cx + c0, cy + c1 - 1), fill=C("#3a302a"), width=1)
        F.d.rectangle((cx + c0 - 1, cy + c1 - 1, cx + c0, cy + c1), fill=C("#b8b0aa"))                             # (su punta, en ceniza)
    for k in range(12):                                                                                           # las piedras del corro, con nieve
        t = k / 12 * 2 * np.pi; px, py = cx + 11 * np.cos(t), cy + 6.5 * np.sin(t)
        F.d.ellipse((px - 3, py - 2, px + 3, py + 2), fill=C("#3c4862")); F.d.ellipse((px - 2, py - 2, px + 2, py + 1), fill=C("#7a88a2"))
        F.d.line((px - 2, py - 2, px + 1, py - 2), fill=C("#eef3f9"))
    F.blocked.add((x, y))

# =============================== LOS PINOS (los bordes) ===============================
PINES = cells_of("p")
spots = []
for y in range(0, H + 2, 2):                                                   # (en filas de 2 en 2, al tresbolillo, como un bosque de B/N)
    for x in range(-1 + (y // 2) % 2, W, 2):
        inp = lambda c: c in PINES or c[1] >= H                                 # (mas alla del borde de abajo, bosque: que no asome la nieve)
        if inp((x, y)) and inp((x + 1, y)) or (x < 0 and inp((0, y))) or (x + 1 >= W and inp((x, y))): spots.append((x, y))
TOPS = [(x, 1) for x in range(9, 24, 3)] + [(x, 1) for x in range(30, 45, 3)] + [(38, 7), (42, 6)]   # (en lo alto de los riscos: como
spots += [c for c in TOPS if all(K(c[0] + i, c[1]) == "R" for i in (0, 1))]       #   en las montanas de B/N)
SLOPE_PINES = [(9, 10), (43, 17)]                                     # (sueltos por la ladera, junto a los bordes)
spots += SLOPE_PINES
for x, y in sorted(spots, key=lambda c: c[1]): pine(F, x, y)
F.blocked |= PINES                                                              # (todo el bosque de los bordes: no se pisa)
# rocas sueltas por la ladera (la roca de montana del kit, en la de MGS: como en el Canon), sin cerrar ningun paso
from nieve import kit_sprite
BIG = kit_sprite((128, 6300, 192, 6368))
BOULDERS = [(12, 11), (40, 13), (16, 29), (41, 30), (36, 46)]
ground_shadow(F, [(x * A - 6, (y + 1) * A - 6, (x + 1) * A + 6, (y + 1) * A + 3) for x, y in BOULDERS])
for x, y in sorted(BOULDERS, key=lambda c: c[1]):
    F.obj.alpha_composite(BIG, (x * A + (A - BIG.width) // 2, (y + 1) * A - BIG.height + 2)); F.blocked.add((x, y)); F.high.add((x, y - 1))

# =============================== LO QUE SE PISA ===============================
SOLID = cells_of("Rpbg")
for x in range(W):
    for y in range(H):
        if face[y * A:(y + 1) * A, x * A:(x + 1) * A].mean() > 0.35 or side[y * A:(y + 1) * A, x * A:(x + 1) * A].astype(bool).mean() > 0.5: SOLID.add((x, y))
F.blocked |= SOLID - cells_of("c")
WALK = {(x, y) for x in range(W) for y in range(H)} - F.blocked
def reach(start, jump=True):                                                    # (de start, andando; jump: saltando las cornisas hacia abajo)
    seen, todo = set(), [start]
    while todo:
        c = todo.pop()
        if c in seen or c not in WALK: continue
        seen.add(c); x, y = c
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            n = (x + dx, y + dy)
            if n in F.ledges: (todo.append((n[0], n[1] + 1)) if jump and dy == 1 else None)
            else: todo.append(n)
    return seen
ARRIVE = [(TUNNEL[0] + 1, TUNNEL[1]), (TUNNEL[0] + 2, TUNNEL[1])]
NORTH = sorted(c for c in cells_of("c") if c[1] == 0)
PTS = {"arrive": ARRIVE, "tunnel": [(x, y - 1) for x, y in ARRIVE], "north": NORTH, "grotto": [(GROTTO[0] + 1, GROTTO[1] - 1), (GROTTO[0] + 2, GROTTO[1] - 1)],
       "boss": (27, 3 + MY), "soldiers": [(35, 24 + MY), (24, 35 + MY), (40, 40 + MY)], "items": [(12, 20 + MY)], "lake_item": LAKE_ITEM}
up = reach(ARRIVE[0], jump=False)
for kk in ("north", "boss", "soldiers", "items"):
    for c in (PTS[kk] if isinstance(PTS[kk], list) else [PTS[kk]]): assert tuple(c) in up, f"no se llega subiendo a {kk} {c}"
for c in PTS["grotto"]: assert (c[0], c[1] + 1) in up, f"no se llega a la gruta {c}"
loose = WALK - reach(ARRIVE[0]) - F.ledges
assert not loose, f"casillas sueltas: {sorted(loose)[:12]}"
edge = sorted(c for c in WALK if (c[0] < MX or c[0] >= W - MX or c[1] < MY or c[1] >= H - MY) and K(*c) != "c")
assert not edge, f"lo que se pisa llega al margen: {edge[:12]}"
n = F.save("laderas", "Akun Island Slopes", WALK)
json.dump(PTS, open(OUT + "laderas_points.json", "w"))
Image.open(OUT + "laderas_preview.png").save("work/capturas/laderas_mapa.png")
print(f"laderas: {n} baldosas; {len(WALK)} casillas transitables; {len(spots)} pinos; lago: objeto en {LAKE_ITEM}, {LAKE_MOVES} resbaladas")
