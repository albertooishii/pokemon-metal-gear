#!/usr/bin/env python3
"""Isla Akun, piso 3: los tuneles de lava (posjuego, isla de Mewtwo; docs/isla_mewtwo.md; boceto aprobado work/planos/tuneles_plano.py ->
tuneles_mask.txt, 50x42 de lo que se pisa en un mapa de 66x54), como las cuevas de Blanco/Negro, igual que la Cueva (cueva_blocks.py): la
hoja de cueva de Pokemon Anil en su variante volcanica (VOL: 302 filas mas abajo, suelo marron rojizo y roca parda), compuesta como sus
mapas (tools/blocks/bw_cave.py), y sus autotiles de lava en sus colores de verdad:
  - el lago y el rio de abajo, la lava de Anil (Lava); el rio de arriba, que cae por la pared (Lavafall, con su cresta y su pie) y corre
    por la sala (Lava river); la pasarela del lago y los puentes, de roca (el suelo, con la orilla de la lava alrededor)
  - la luz de la lava: un halo calido en el suelo y la roca de alrededor; y en la boca de abajo, la luz del dia del bosque
  - las bocas de la pared de B/N de la hoja: la de la luz de fuera, la salida a las laderas; la oscura, la camara profunda (cerrada)
  - los cristales de obsidiana: los cristales de otra variante de la hoja, en los colores de la obsidiana; las rocas, las de la hoja
  - por el suelo, las manchas de la hoja; por encima, los salientes oscuros de la roca de Anil, donde Anil los pone (anil_salientes.json)
Salida en work/blocks/: tileset, tuneles_blocks.json, tuneles_points.json y la vista previa (work/capturas/tuneles_mapa.png).
Uso: PYTHONPATH=tools/pilfix python3 tools/blocks/tuneles_blocks.py"""
import sys, json
sys.path.insert(0, "tools/blocks")
import numpy as np
from PIL import Image
from scipy import ndimage
from sotano import Floor, A, OUT
from paintlib import rng
import bw_cave

MASK = [list(l) for l in open("work/planos/tuneles_mask.txt").read().split("\n") if l]
H, W = len(MASK), len(MASK[0])
MX, MY = 8, 6                                                                 # (los margenes del boceto)
# sobre el boceto: el lago, con sus esquinas de arriba escalonadas (no un rectangulo); el puente del rio de
# arriba, de una fila (el de roca de la hoja)
for x, y in [(30, 23), (31, 23), (32, 23), (30, 24), (31, 24), (30, 25), (48, 23), (49, 23), (49, 24)]: MASK[y][x] = "."
for x in (24, 25): MASK[10][x] = "~"
MASK = ["".join(l) for l in MASK]
K = lambda x, y: MASK[y][x] if 0 <= x < W and 0 <= y < H else "#"
FLOORISH = set(".s~=or")                                                      # (lo que va a la altura del suelo de las salas)
isf = lambda x, y: K(x, y) in FLOORISH
cells_of = lambda keys: {(x, y) for y in range(H) for x in range(W) if K(x, y) in keys}
VOL = 302 * 8                                                                 # (la variante volcanica de la hoja)
def T(i, vol=True): return Image.fromarray(bw_cave.piece(i + (VOL if vol else 0)))
SHEET = np.asarray(Image.open(bw_cave.SHEET).convert("RGBA"))[::2, ::2]
def cut(x, y, w, h): return Image.fromarray(SHEET[y:y + h, x:x + w].copy())   # (px de arte de la hoja)
r = rng(53)
F = Floor(W, H)
AW, AH = F.AW, F.AH
fl = cells_of(FLOORISH)
def pmask(cs):
    m = np.zeros((AH, AW), bool)
    for x, y in cs: m[y * A:(y + 1) * A, x * A:(x + 1) * A] = True
    return m
def reach(walk, start):
    seen, todo = set(), [start]
    while todo:
        c = todo.pop()
        if c in seen or c not in walk: continue
        seen.add(c); todo += [(c[0] + dx, c[1] + dy) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))]
    return seen
img = Image.new("RGBA", (AW, AH), (0, 0, 0, 255))
# =============================== LA ROCA Y EL SUELO (bw_cave: como los mapas de Anil) ===============================
LAY = bw_cave.layout([[isf(x, y) for x in range(W)] for y in range(H)])
SOLID = fl | {c for c, (u, p) in LAY.items() if p is not None}
LAVA = cells_of("~")
RIVER_N = {(x, y) for x, y in LAVA if y < 20}                                 # (el rio de arriba: corre)
FALL_X = sorted({x for x, _ in RIVER_N}); FALL_TOP = min(y for _, y in RIVER_N)
FALL_WALL = {(x, y) for x in FALL_X for y in range(FALL_TOP - 4, FALL_TOP)}   # (la pared por la que cae: su cascada, encima)
# donde la lava toca una pared con dos casillas de fondo (los lados y la de arriba de las salas), sigue por debajo de la roca: su autotile
# cuenta esas casillas como suyas (autotile_same: sin su borde contra la pared) y, bajo lo transparente del pie de la pared, lava quieta en
# vez de suelo; contra la de abajo, de una fila (detras, el negro), se queda con su borde
wallp = lambda c: c not in fl and LAY.get(c, (0, None))[1] is not None
LIP = {c for x, y in LAVA for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))
       if wallp((x + dx, y + dy)) and wallp((x + 2 * dx, y + 2 * dy)) for c in ((x + dx, y + dy), (x + 2 * dx, y + 2 * dy))} - FALL_WALL
LIP = {(x, y) for x, y in LIP if not any((x + i, y + j) in fl and (x + i, y + j) not in LAVA for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1)))}   # (la
#                                                                               pared que da a suelo que se pisa, no: por sus esquinas se veria)
AUT = "referencias/anil/Pokemon Anil v4.14/Graphics/Autotiles/"
LAVA_FILL = Image.open(AUT + "Lava.png").convert("RGBA").crop((32, 64, 64, 96)).resize((A, A), Image.NEAREST)   # (su casilla de en medio)
for (x, y), (under, piece) in LAY.items():
    img.alpha_composite(LAVA_FILL if (x, y) in LIP else T(under), (x * A, y * A))
    if piece is not None: img.alpha_composite(T(piece), (x * A, y * A))
# =============================== LAS BOCAS DE LA PARED (las de B/N de la hoja) ===============================
# la de la luz de fuera (la salida a las laderas) y la oscura (la camara profunda, cerrada): con su pie en el suelo de la sala, centradas
# en sus casillas del boceto (b y p)
MOUTHS = {}
for key, (sx, sw, cx, r0) in {"b": (0, 48, 23, 33), "p": (64, 48, 23, 32)}.items():   # (su recorte en la hoja: x, ancho, el centro del hueco
    #                                                                           y su fila de arriba: la de la luz, sin el remate de nieve y su losa)
    cs = sorted(cells_of(key)); x0, x1 = cs[0][0], cs[-1][0]; yb = max(y for _, y in cs) + 1   # (la fila de suelo de debajo)
    m = cut(sx, (302 + r0) * A, sw, (37 - r0) * A)
    X = int((x0 + x1 + 1) / 2 * A) - cx; Y = (yb + 1) * A - m.height + 1        # (su pie, en la primera fila de suelo)
    img.alpha_composite(m, (X, Y)); MOUTHS[key] = (X, Y, m)
EXIT_N = [((x0 := sorted(cells_of("b"))[0][0]) + 1, max(y for _, y in cells_of("b"))), (x0 + 1 + 1, max(y for _, y in cells_of("b")))]
# =============================== LA LAVA ===============================
def single_auto(src, dst):                                                    # (una casilla animada, en tira, a un autotile de RMXP: cada fotograma,
    s = Image.open(AUT + src + ".png").convert("RGBA"); n = s.width // 32     #  repetido en su plantilla de 3x4: cualquier patron da la casilla entera)
    out = Image.new("RGBA", (96 * n, 128))
    for k in range(n):
        fr = s.crop((k * 32, 0, k * 32 + 32, 32))
        for i in range(3):
            for j in range(4): out.paste(fr, (k * 96 + i * 32, j * 32))
    out.save(OUT + dst + ".png"); return dst
RIM = np.array([(26, 16, 18), (50, 34, 34), (80, 58, 54), (112, 86, 78)], float)   # (el borde de la lava: el pardo de la roca volcanica)
for src, dst in (("Lava", "Lava isla"), ("Lava river", "Rio de lava isla")):
    a = np.asarray(Image.open(AUT + src + ".png").convert("RGBA")).astype(float); rr, gg, bb = a[..., 0], a[..., 1], a[..., 2]
    rim = (a[..., 3] > 0) & ~((rr > gg + 40) & (rr > bb + 40))                  # (lo que no es lava: su borde de roca)
    q = np.clip((a[..., :3] @ [0.3, 0.59, 0.11]) / 150, 0, 1) * (len(RIM) - 1); i = np.minimum(q.astype(int), len(RIM) - 2); f = (q - i)[..., None]
    a[rim, :3] = (RIM[i] * (1 - f) + RIM[i + 1] * f)[rim]
    Image.fromarray(a.astype(np.uint8)).save(OUT + dst + ".png")
FALL, CREST, FOOT = single_auto("Lavafall", "Cascada de lava"), single_auto("Lavafall crest", "Cascada de lava cresta"), single_auto("Lavafall bottom", "Cascada de lava pie")
# los puentes de roca de los rios: los de madera de la hoja, en la piedra de la roca volcanica (el del rio de abajo, de norte a sur, 2x3:
# sus extremos en el suelo y el tramo de en medio repetido sobre la lava; el de arriba, de este a oeste, de una fila); la lava sigue por
# debajo y se pisan (en la capa de encima, sin prioridad)
STONE = np.array([(40, 32, 34), (66, 56, 56), (96, 86, 84), (128, 118, 114), (162, 152, 144)], float)
def stone(im):
    a = np.asarray(im).astype(float); vis = a[..., 3] > 0; L = a[..., :3] @ [0.3, 0.59, 0.11]
    lo, hi = np.percentile(L[vis], 2), np.percentile(L[vis], 99); q = np.clip((L - lo) / max(1, hi - lo), 0, 1) * (len(STONE) - 1)
    i = np.minimum(q.astype(int), len(STONE) - 2); f = (q - i)[..., None]; a[..., :3] = STONE[i] * (1 - f) + STONE[i + 1] * f
    return Image.fromarray(a.astype(np.uint8))
BRIDGE_V = [stone(cut(3 * A, (302 + 16 + j) * A, 2 * A, A)) for j in range(3)]   # (arriba, en medio, abajo)
BRIDGE_H = [stone(cut(i * A, (302 + 17) * A, A, A)) for i in range(3)]          # (izquierda, en medio, derecha)
BRIDGES = set()
for g in [[c for c in cells_of("=") if c[0] < 25 and c[1] > 20]]:            # el del rio de abajo (vertical; la pasarela del lago, a la
#                                                                               derecha, es un camino de roca: el suelo)
    xs, ys = sorted({c[0] for c in g}), sorted({c[1] for c in g}); y0, y1 = ys[0] - 1, ys[-1] + 1
    for y in range(y0, y1 + 1):
        F.obj.alpha_composite(BRIDGE_V[0 if y == y0 else 2 if y == y1 else 1], (xs[0] * A, y * A)); BRIDGES |= {(x, y) for x in xs}
    LAVA |= set(g)
for y in sorted({c[1] for c in cells_of("=") if c[1] < 20}):                  # el del rio de arriba (horizontal)
    x0, x1 = FALL_X[0] - 1, FALL_X[-1] + 1
    for x in range(x0, x1 + 1):
        F.obj.alpha_composite(BRIDGE_H[0 if x == x0 else 2 if x == x1 else 1], (x * A, y * A)); BRIDGES.add((x, y))
    LAVA |= {(x, y) for x in FALL_X}
lava_name = lambda c: "Rio de lava isla" if c[1] < 20 else "Lava isla"
F.autos.update({c: (lava_name(c), (15, 0, 0)) for c in LAVA})
F.autos.update({c: ("Rio de lava isla", (15, 0, 0)) for c in FALL_WALL})       # (bajo la cascada, la lava sigue: sin borde)
# la cascada: por la pared de encima del rio de arriba, de su borde de arriba a su pie
F.autos_top = {(x, y): (CREST if y == FALL_TOP - 4 else FOOT if y == FALL_TOP - 1 else FALL, (15, 0, 0)) for x, y in FALL_WALL}
# =============================== CRISTALES DE OBSIDIANA Y ROCAS ===============================
OBS = np.array([(12, 9, 18), (24, 18, 34), (40, 34, 58), (72, 66, 102), (150, 146, 186)], float)   # (negro violaceo, con su brillo)
def obsidian(im):                                                             # (los cristales turquesa de la hoja, por su luz, a la obsidiana)
    a = np.asarray(im).astype(float); L = a[..., :3] @ [0.3, 0.59, 0.11]; vis = a[..., 3] > 0
    lo, hi = np.percentile(L[vis], 3), np.percentile(L[vis], 99); q = np.clip((L - lo) / max(1, hi - lo), 0, 1) * (len(OBS) - 1)
    i = np.minimum(q.astype(int), len(OBS) - 2); f = (q - i)[..., None]
    a[..., :3] = OBS[i] * (1 - f) + OBS[i + 1] * f
    return Image.fromarray(a.astype(np.uint8))
CRYSTAL = {"grande": obsidian(cut(2 * A, 599 * A, 2 * A, 2 * A)), "mediano": obsidian(cut(1 * A, 599 * A, A, 2 * A)), "pequeno": obsidian(cut(0, 600 * A, A, A))}
DEC = {}
def blob_groups(cs):                                                          # (las manchas del boceto, sueltas)
    lab, n = ndimage.label(np.array([[(x, y) in cs for x in range(W)] for y in range(H)]))
    return [sorted((x, y) for y in range(H) for x in range(W) if lab[y, x] == k) for k in range(1, n + 1)]
SHADOWS = []                                                                  # (sus sombras al suelo: ovalos grises azulados de borde suave, bajo
def shadow(x0, y1, w): SHADOWS.append(((x0 + w / 2) * A, (y1 + 1) * A - 2, w * A / 2 + 2, 5))   #  la base; se pintan con la luz)
for g in blob_groups(cells_of("o")):
    xs, ys = [c[0] for c in g], [c[1] for c in g]; w_, h_ = max(xs) - min(xs) + 1, max(ys) - min(ys) + 1
    im = CRYSTAL["grande" if (w_, h_) == (2, 2) else "mediano" if h_ == 2 else "pequeno"]
    shadow(min(xs), max(ys), w_); F.obj.alpha_composite(im, (min(xs) * A, (max(ys) + 1) * A - im.height))
    F.blocked |= set(g); DEC.update({c: 1 for c in g})
BOULDER, PEBBLE = cut(6 * A, (302 + 16) * A, 2 * A, 3 * A), cut(5 * A, (302 + 17) * A, A, 2 * A)   # (la roca grande, 2x2 con su copa; la pequena)
for g in blob_groups(cells_of("r")):
    xs, ys = [c[0] for c in g], [c[1] for c in g]
    if len(g) == 4: parts = [(BOULDER, min(xs), max(ys), 2)]
    else: parts = [(PEBBLE, x, y, 1) for x, y in g]
    for im, x, y, w_ in parts:
        shadow(x, y, w_); F.obj.alpha_composite(im, (x * A, (y + 1) * A - im.height))
        top = (im.height + A - 1) // A
        for j in range(1, top):                                               # (lo que sube por encima de su base, tapa a quien pasa por detras)
            for i in range(w_): F.pri[(x + i, y - j)] = max(F.pri.get((x + i, y - j), 0), j)
    F.blocked |= set(g); DEC.update({c: 1 for c in g})
# =============================== MANCHAS DEL SUELO Y ROCAS SUELTAS CONTRA LAS PAREDES ===============================
POINTS_RAW = {}
busy = LAVA | BRIDGES | cells_of("=s") | {(x + dx, y + dy) for x, y in LAVA for dx in (-1, 0, 1) for dy in (-1, 0, 1)}
def free(cs): return all(c in fl and K(*c) == "." and c not in busy and c not in DEC and not any((c[0] + a, c[1] + b) in DEC for a in (-1, 0, 1) for b in (-1, 0, 1)) for c in cs)
STAINS = [[3, 4], [11, 12]]
for x, y in sorted(fl):
    cs = [(x + i, y + j) for i in range(2) for j in range(2)]
    if r.random() < 0.014 and free(cs) and not any(K(a, b - 1) == "#" for a, b in cs):
        for i in range(2):
            for j in range(2): img.alpha_composite(T(STAINS[j][i]), ((x + i) * A, (y + j) * A))
        DEC.update({c: 0 for c in cs})
# =============================== LA LUZ: el halo de la lava y la luz del dia por la boca de abajo ===============================
G = np.asarray(img.convert("RGB")).astype(float)
lava_px = pmask(set(F.autos) - BRIDGES) | pmask(F.autos_top.keys())
d = ndimage.distance_transform_edt(~lava_px)
glow = (np.exp(-d / 26.0) * 0.38)[..., None] * (~lava_px)[..., None]
yy, xx = np.mgrid[0:AH, 0:AW]
sh = np.zeros((AH, AW))
for cx, cy, rx, ry in SHADOWS: sh = np.maximum(sh, np.clip(1.15 - np.hypot((xx - cx) / rx, (yy - cy) / ry), 0, 1))
sh = (ndimage.gaussian_filter(sh, 1.2) * 0.42)[..., None]
G = G * (1 - sh) + np.array([22, 20, 34]) * sh
def light(G):                                                                 # (la misma luz en el suelo y en lo de encima)
    G = G * (1 - glow * 0.25) + np.array([255, 120, 50]) * glow                # (calido, mas cerca de la lava)
    return G * (1 - day) + np.array([236, 240, 226]) * day
EXIT_S = sorted(c for c in cells_of("s") if c[1] == H - 1)
# (la luz del dia que entra por la boca de abajo: mas fuerte abajo y en medio del pasillo, y se pierde hacia dentro y hacia los lados)
sx = (EXIT_S[0][0] + EXIT_S[-1][0] + 1) / 2 * A; sy0 = (min(y for _, y in cells_of("s")) - 2) * A
day = (np.clip((yy - sy0) / (AH - sy0), 0, 1) ** 0.8 * np.exp(-((xx - sx) / (1.6 * A)) ** 2) * 0.6)[..., None]
F.G = light(bw_cave.desat(G.clip(0, 255).astype(np.uint8)).astype(float)).clip(0, 255).astype(np.uint8)
O = np.asarray(F.obj).copy(); O[..., :3] = light(O[..., :3].astype(float)).clip(0, 255).astype(np.uint8); F.obj = Image.fromarray(O)
# =============================== LOS SALIENTES OSCUROS DE LA ROCA (por encima de todo) ===============================
SAL = json.load(open("tools/blocks/anil_salientes.json"))
def ctx(x0, y0, w_, h_): return "|".join("".join("." if isf(x, y) else "#" for x in range(x0 - 1, x0 + w_ + 1)) for y in range(y0 - 1, y0 + h_ + 1))
spots = []
for s in SAL:
    w_, h_ = max(c[0] for c in s["cells"]) + 1, max(c[1] for c in s["cells"]) + 1
    spots += [(x, y, s, w_, h_) for y in range(H - h_) for x in range(W - w_) if ctx(x, y, w_, h_) in s["ctx"]]
r.shuffle(spots)
taken = set()
mouth_cells = {(x, y) for key, (X, Y, m) in MOUTHS.items() for x in range(X // A - 1, (X + m.width) // A + 2) for y in range(Y // A - 1, (Y + m.height) // A + 2)}
for x, y, s, w_, h_ in spots:
    cs = {(x + c[0], y + c[1]) for c in s["cells"]}
    if {(a + i, b + j) for a, b in cs for i in range(-4, 5) for j in range(-4, 5)} & taken or \
       any(c in mouth_cells or c in DEC or c not in SOLID or c in F.autos or c in F.autos_top or c in BRIDGES or K(*c) in "~=s" for c in cs): continue
    for cx, cy, t in s["cells"]: F.air.alpha_composite(T(t), ((x + cx) * A, (y + cy) * A))
    taken |= cs
F.air = Image.fromarray(bw_cave.desat(np.asarray(F.air)))
F.obj = Image.fromarray(np.asarray(F.obj))
# =============================== LO QUE SE PISA Y GUARDAR ===============================
WALK = (cells_of(".=s") | BRIDGES) - F.blocked - (LAVA - BRIDGES)
ARRIVE = (MX + 24, MY + 40)
seen = reach(WALK, EXIT_S[0])
PTS = {"south": EXIT_S, "north": EXIT_N, "arrive": ARRIVE, "deep": sorted(cells_of("p")), "soldiers": [(MX + 6, MY + 15), (MX + 30, MY + 37)],
       "items": [(MX + 44, MY + 2), (MX + 2, MY + 39), (MX + 44, MY + 27)]}
for k in ("arrive", "soldiers", "items"):
    for c in (PTS[k] if isinstance(PTS[k], list) else [PTS[k]]): assert tuple(c) in seen, f"no se llega a {k} {c}"
for x, y in EXIT_N: assert (x, y + 1) in seen, f"no se llega a la boca de arriba {(x, y)}"
loose = WALK - seen
assert not loose, f"casillas sueltas: {sorted(loose)[:10]}"
edge = sorted(c for c in WALK if (c[0] < MX or c[0] >= W - MX or c[1] < MY or c[1] >= H - MY) and K(*c) != "s")
assert not edge, f"lo que se pisa llega al margen: {edge[:10]}"
n = F.save("tuneles", "Akun Island Lava Tunnels", WALK)
J = json.load(open(OUT + "tuneles_blocks.json"))                              # (la lava bajo la roca: casillas que su autotile cuenta como suyas)
J["autotile_same"] = {nm: [list(c) for c in sorted(LIP) if lava_name(c) == nm] for nm in ("Lava isla", "Rio de lava isla")}
json.dump(J, open(OUT + "tuneles_blocks.json", "w"))
json.dump(PTS, open(OUT + "tuneles_points.json", "w"))
print(f"tuneles: {n} baldosas; {len(WALK)} casillas transitables; {len(taken)} casillas de salientes")

def preview(k=0):                                                             # (la vista previa con la lava en su fotograma k: las capas,
    from orilla import water_frame                                            #  con los autotiles debajo de lo de encima)
    lay = json.load(open(OUT + "tuneles_blocks.json")); ts = Image.open(OUT + "Akun Island Lava Tunnels.png").convert("RGBA")
    ts = ts.resize((ts.width // 2, ts.height // 2), Image.NEAREST); cols = ts.width // A
    tile = lambda v: ts.crop(((v % cols) * A, (v // cols) * A, (v % cols + 1) * A, (v // cols + 1) * A))
    out = Image.new("RGBA", (AW, AH), (0, 0, 0, 255))
    out.alpha_composite(Image.fromarray(water_frame({**{c: lava_name(c) for c in LIP}, **{c: n for c, (n, _) in F.autos.items()}}, W, H, k)))
    for li in (0, 2):
        for y in range(H):
            for x in range(W):
                v = lay["layers"][li][y][x]
                if v >= 0: out.alpha_composite(tile(v), (x * A, y * A))
    out.alpha_composite(Image.fromarray(water_frame({c: n for c, (n, _) in F.autos_top.items()}, W, H, k)))
    for y in range(H):
        for x in range(W):
            v = lay["layers"][1][y][x]
            if v >= 0: out.alpha_composite(tile(v), (x * A, y * A))
    return out.convert("RGB")
preview().resize((AW * 2, AH * 2), Image.NEAREST).save("work/capturas/tuneles_mapa.png")
