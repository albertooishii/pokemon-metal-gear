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
  - por el suelo, la costra de lava enfriada y las fumarolas con su vapor; por encima, los salientes oscuros de la roca de Anil, donde
    Anil los pone (anil_salientes.json), enteros sobre suelo o roca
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
MASK = ["".join(l) for l in MASK]
K = lambda x, y: MASK[y][x] if 0 <= x < W and 0 <= y < H else "#"
FLOORISH = set(".s~=orcv")                                                    # (c: costra de lava enfriada; v: fumarola)                                                      # (lo que va a la altura del suelo de las salas)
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
RIVER_Y = MY + 15                                                             # (lo de mas arriba: el rio de la sala de arriba y su canal al lago)
RIVER_N = {(x, y) for x, y in LAVA if y < RIVER_Y}                            # (el rio de arriba: corre)
FALL_X = sorted({x for x, _ in RIVER_N}); FALL_TOP = min(y for _, y in RIVER_N)
FALL_WALL = {(x, y) for x in FALL_X for y in range(FALL_TOP - 4, FALL_TOP)}   # (la pared por la que cae: su cascada, encima)
# (la lava, con su borde negro en todo su contorno, tambien contra la roca: el autor)
AUT = "referencias/anil/Pokemon Anil v4.14/Graphics/Autotiles/"
for (x, y), (under, piece) in LAY.items():
    img.alpha_composite(T(under), (x * A, y * A))
    if piece is not None: img.alpha_composite(T(piece), (x * A, y * A))
# =============================== LAS BOCAS DE LA PARED (las de B/N de la hoja) ===============================
# la de la luz de fuera (la salida a las laderas) y la oscura (la camara profunda, cerrada): con su pie en el suelo de la sala, centradas
# en sus casillas del boceto (b y p), y en los colores de la roca volcanica de alrededor (su hueco y su luz, como son: el autor)
MOUTHS = {}
for key, (sx, sw, cx, r0) in {"b": (0, 48, 23, 33), "p": (64, 48, 23, 33)}.items():   # (la oscura, sin la pieza de encima, que sobraba: el autor)
      # (su recorte en la hoja: x, ancho, el centro del
    #                                                                           hueco y su fila de arriba: la de la luz, sin el remate de nieve y su losa)
    cs = sorted(cells_of(key)); x0, x1 = cs[0][0], cs[-1][0]; yb = max(y for _, y in cs) + 1   # (la fila de suelo de debajo)
    m = np.asarray(cut(sx, (302 + r0) * A, sw, (37 - r0) * A)).astype(float)
    X = int((x0 + x1 + 1) / 2 * A) - cx; Y = (yb + 1) * A - m.shape[0] + 1       # (su pie, en la primera fila de suelo)
    around = np.asarray(img)[max(0, Y):Y + m.shape[0], max(0, X - A):X + m.shape[1] + A, :3].reshape(-1, 3).astype(float)
    lum_ = lambda a: a @ [0.3, 0.59, 0.11]
    around = around[np.argsort(lum_(around))]; around = around[lum_(around) > 8]
    ramp = np.array([around[int(q * (len(around) - 1))] for q in (0.05, 0.25, 0.45, 0.65, 0.85, 0.98)])
    vis = m[..., 3] > 0; L = lum_(m[..., :3]); lo, hi = np.percentile(L[vis], 3), np.percentile(L[vis], 99)
    q = np.clip((L - lo) / max(1, hi - lo), 0, 1) * (len(ramp) - 1); i = np.minimum(q.astype(int), len(ramp) - 2); f = (q - i)[..., None]
    hole = (L < 24) | (L > 175)                                                  # (el hueco, negro, y la luz de fuera: se quedan)
    m[..., :3] = np.where((vis & ~hole)[..., None], ramp[i] * (1 - f) + ramp[i + 1] * f, m[..., :3])
    mi = Image.fromarray(m.clip(0, 255).astype(np.uint8))
    img.alpha_composite(mi, (X, Y)); MOUTHS[key] = (X, Y, mi)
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
for src, dst in (("Lava", "Lava isla"),):                                     # (una sola lava, la del lago, en los rios y canales tambien: dos
#                                                                               autotiles juntos se ponian borde entre si: el autor)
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
from orilla import bridge, bridge_ew                                           # (los puentes de madera del bosque: el autor)
BRIDGES = set()
for g in [[c for c in cells_of("=") if c[0] < 25 and c[1] > 20]]:            # el del rio de abajo, de norte a sur (la pasarela del lago, a la
#                                                                               derecha, es un camino de roca: el suelo)
    xs, ys = sorted({c[0] for c in g}), sorted({c[1] for c in g}); y0, y1 = ys[0] - 1, ys[-1] + 1
    bridge(F.R, xs[0] * A, (xs[-1] + 1) * A, y0 * A - 4, (y1 + 1) * A + 4)
    BRIDGES |= {(x, y) for x in xs for y in range(y0, y1 + 1)}; LAVA |= set(g)
ys = sorted({c[1] for c in cells_of("=") if c[1] < RIVER_Y})                  # el del rio de arriba, de este a oeste
x0, x1 = FALL_X[0] - 1, FALL_X[-1] + 1
bridge_ew(F.R, x0 * A, (x1 + 1) * A, ys[0] * A + 4, (ys[-1] + 1) * A - 2)
BRIDGES |= {(x, y) for x in range(x0, x1 + 1) for y in ys}; LAVA |= {(x, y) for x in FALL_X for y in ys}
lava_name = lambda c: "Lava isla"
# la lava, en el mapa, un autotile vacio (solo su paso: no se pisa); la pinta debajo calor_horno.rb (MGHeat), en su capa, que ondula con el
# calor, como el metal del alto horno (el autor): sus fotogramas, tuneles_lava_0..3 (aqui abajo, al guardar)
HIDDEN = "Lava oculta isla"; Image.new("RGBA", (96, 128), (0, 0, 0, 0)).save(OUT + HIDDEN + ".png")
LAVA_ALL = set(LAVA) | FALL_WALL                                              # (bajo la cascada, la lava sigue: sin borde)
F.autos.update({c: (HIDDEN, (15, 0, 0)) for c in LAVA_ALL})
# la cascada: por la pared de encima del rio de arriba, de su borde de arriba a su pie
F.autos_top = {(x, y): (CREST if y == FALL_TOP - 4 else FOOT if y == FALL_TOP - 1 else FALL, (15, 0, 0)) for x, y in FALL_WALL}
# =============================== CRISTALES DE OBSIDIANA Y ROCAS ===============================
OBS = np.array([(12, 9, 18), (24, 18, 34), (40, 34, 58), (72, 66, 102), (150, 146, 186)], float)   # (negro violaceo, con su brillo)
CRYSTAL = bw_cave.crystals(OBS)                                              # (los cristales turquesa de la hoja, a la obsidiana)
DEC = {}
def blob_groups(cs):                                                          # (las manchas del boceto, sueltas)
    lab, n = ndimage.label(np.array([[(x, y) in cs for x in range(W)] for y in range(H)]))
    return [sorted((x, y) for y in range(H) for x in range(W) if lab[y, x] == k) for k in range(1, n + 1)]
SHADOWS = []                                                                  # (sus sombras al suelo: ovalos grises azulados de borde suave, bajo
def shadow(x0, y1, w): SHADOWS.append(((x0 + w / 2) * A, (y1 + 1) * A - 2, w * A / 2 + 2, 5))   #  la base; se pintan con la luz)
PIECES = []                                                                   # (cada mancha, en piezas: 2x2 grandes, 1x2 medianos y sueltos
for g in blob_groups(cells_of("o")):                                          #  pequenos; asi las barras del laberinto de la gruta)
    gs, done = set(g), set()
    for x, y in sorted(g, key=lambda c: (c[1], c[0])):
        if (x, y) in done: continue
        if {(x + 1, y), (x, y + 1), (x + 1, y + 1)} <= gs - done: PIECES.append(("grande", x, y + 1, 2)); done |= {(x, y), (x + 1, y), (x, y + 1), (x + 1, y + 1)}
        elif (x, y + 1) in gs - done: PIECES.append(("mediano", x, y + 1, 1)); done |= {(x, y), (x, y + 1)}
        else: PIECES.append(("pequeno", x, y, 1)); done.add((x, y))
    F.blocked |= gs; DEC.update({c: 1 for c in gs})
for kind, x, yb, w_ in sorted(PIECES, key=lambda p: p[2]):                    # (de atras adelante)
    im = CRYSTAL[kind]; shadow(x, yb, w_); F.obj.alpha_composite(im, (x * A + (w_ * A - im.width) // 2, (yb + 1) * A - im.height))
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
# =============================== LA COSTRA DE LAVA ENFRIADA ===============================
# placas de basalto oscuro, con el borde suave, partidas por grietas en las que aun brilla la lava (se pisa)
CRUST = pmask(cells_of("c"))
yy, xx = np.mgrid[0:AH, 0:AW]
noise_ = rng(77).random((AH, AW))
cm = (ndimage.gaussian_filter(CRUST.astype(float), 4) + (ndimage.gaussian_filter(noise_, 2.5) - 0.5) * 1.6 > 0.5) & pmask(fl)   # (su borde, suave
#                                                                               e irregular: sin cantos rectos)
gi = np.asarray(img).copy()
base = np.array([52, 42, 43]) + (ndimage.gaussian_filter(noise_, 1.2)[..., None] * 26 - 8).astype(int)
gi[cm, :3] = base[cm].clip(0, 255)
pys, pxs = np.nonzero(cm); pick = rng(78).choice(len(pys), max(6, len(pys) // 130), replace=False)   # (las placas: una por cada ~130 px)
d1 = np.full((AH, AW), 1e9); d2 = np.full((AH, AW), 1e9)
for k in pick:
    dd = np.hypot(xx - pxs[k], yy - pys[k]); d2 = np.where(dd < d1, d1, np.minimum(d2, dd)); d1 = np.minimum(d1, dd)
crack = cm & (d2 - d1 < 1.1)
edge_ = cm & (d2 - d1 < 2.6) & ~crack
gi[edge_, :3] = (gi[edge_, :3] * 0.78).astype(np.uint8)                          # (el canto de cada placa, en sombra)
lit = cm & ~crack & np.roll(crack, 1, 0) ; gi[lit, :3] = (gi[lit, :3] * 1.3).clip(0, 255).astype(np.uint8)   # (y su borde de arriba, con luz)
gi[crack, :3] = np.array([150, 58, 30]); gi[crack & (noise_ > 0.7), :3] = np.array([222, 128, 56])          # (la grieta, con su brillo)
rim = cm & ~ndimage.binary_erosion(cm, iterations=1); gi[rim, :3] = (gi[rim, :3] * 0.85 + np.array([60, 46, 44]) * 0.15).astype(np.uint8)
# la pasarela del lago: roca de basalto que sobresale de la lava (no el suelo de la cueva): mas oscura, con su veta, el canto de arriba con
# luz y el de abajo en sombra (se pisa)
WALKWAY = {c for c in cells_of("=") if c not in BRIDGES}
wm_ = pmask(WALKWAY)
stn = np.array([40, 33, 34]) + (ndimage.gaussian_filter(noise_, 1.0)[..., None] * 30 - 10).astype(int)   # (oscura: la luz de la lava la aclara)
gi[wm_, :3] = stn[wm_].clip(0, 255)
up_ = wm_ & ~np.roll(wm_, 1, 0); dn_ = wm_ & ~np.roll(wm_, -1, 0)
gi[up_, :3] = (gi[up_, :3] * 1.35).clip(0, 255).astype(np.uint8); gi[np.roll(up_, 1, 0) & wm_, :3] = (gi[np.roll(up_, 1, 0) & wm_, :3] * 1.15).clip(0, 255).astype(np.uint8)
for k in range(1, 4): gi[np.roll(dn_, -k + 1, 0) & wm_, :3] = (gi[np.roll(dn_, -k + 1, 0) & wm_, :3] * (0.6 + 0.1 * k)).astype(np.uint8)
lf_ = wm_ & ~np.roll(wm_, 1, 1); rt_ = wm_ & ~np.roll(wm_, -1, 1)
gi[lf_ | rt_, :3] = (gi[lf_ | rt_, :3] * 0.8).astype(np.uint8)
img = Image.fromarray(gi)
CRACK_PX = crack
# =============================== LA LUZ: el halo de la lava y la luz del dia por la boca de abajo ===============================
G = np.asarray(img.convert("RGB")).astype(float)
lava_px = pmask(set(F.autos) - BRIDGES) | pmask(F.autos_top.keys())
glow_cr = (np.exp(-ndimage.distance_transform_edt(~CRACK_PX) / 5.0) * 0.18)[..., None] * (~CRACK_PX)[..., None]   # (el brillo de las grietas)
d = ndimage.distance_transform_edt(~lava_px)
glow = (np.exp(-d / 26.0) * 0.38)[..., None] * (~lava_px)[..., None]
yy, xx = np.mgrid[0:AH, 0:AW]
sh = np.zeros((AH, AW))
for cx, cy, rx, ry in SHADOWS: sh = np.maximum(sh, np.clip(1.15 - np.hypot((xx - cx) / rx, (yy - cy) / ry), 0, 1))
sh = (ndimage.gaussian_filter(sh, 1.2) * 0.42)[..., None]
G = G * (1 - sh) + np.array([22, 20, 34]) * sh
def light(G):                                                                 # (la misma luz en el suelo y en lo de encima)
    G = G * (1 - glow * 0.25) + np.array([255, 120, 50]) * glow                # (calido, mas cerca de la lava)
    G = G * (1 - glow_cr * 0.3) + np.array([255, 120, 50]) * glow_cr
    return G * (1 - day) + np.array([236, 240, 226]) * day
EXIT_S = sorted(c for c in cells_of("s") if c[1] == H - 1)
# (la luz del dia que entra por la boca de abajo: mas fuerte abajo y en medio del pasillo, y se pierde hacia dentro y hacia los lados)
sx = (EXIT_S[0][0] + EXIT_S[-1][0] + 1) / 2 * A; sy0 = (min(y for _, y in cells_of("s")) - 2) * A
day = (np.clip((yy - sy0) / (AH - sy0), 0, 1) ** 0.8 * np.exp(-((xx - sx) / (1.6 * A)) ** 2) * 0.6)[..., None]
F.G = light(bw_cave.desat(G.clip(0, 255).astype(np.uint8)).astype(float)).clip(0, 255).astype(np.uint8)
O = np.asarray(F.obj).copy(); O[..., :3] = light(O[..., :3].astype(float)).clip(0, 255).astype(np.uint8); F.obj = Image.fromarray(O)
# =============================== LAS FUMAROLAS (nieve.fumarole: su vapor, fumarolas.rb) ===============================
from nieve import fumarole
from PIL import ImageDraw
F.d = ImageDraw.Draw(F.obj)                                                   # (sobre la capa de encima de ahora: la de antes se cambio con la luz)
VENTS = sorted(cells_of("v"))
for x, y in VENTS: fumarole(F, x, y)
# =============================== LOS SALIENTES OSCUROS DE LA ROCA (por encima de todo: tapan a quien pasa por debajo) ===============================
# los de Anil, donde el suelo y la roca de debajo (y la casilla de alrededor) son iguales que donde Anil los pone, como en la Cueva: pocos y
# separados; cuelgan de las paredes y asoman sobre el suelo (al menos dos casillas), para tapar a quien pasa por debajo, nunca sobre el negro de dentro de
# los entrantes de roca (se veian sueltos: el autor)
SAL = json.load(open("tools/blocks/anil_salientes.json"))
def ctx(x0, y0, w_, h_): return "|".join("".join("." if isf(x, y) else "#" for x in range(x0 - 1, x0 + w_ + 1)) for y in range(y0 - 1, y0 + h_ + 1))
spots = []
for s in SAL:
    w_, h_ = max(c[0] for c in s["cells"]) + 1, max(c[1] for c in s["cells"]) + 1
    spots += [(x, y, s, w_, h_) for y in range(H - h_) for x in range(W - w_) if ctx(x, y, w_, h_) in s["ctx"]]
r.shuffle(spots)
taken = set()
mouth_cells = {(x, y) for key, (X, Y, m) in MOUTHS.items() for x in range(X // A - 1, (X + m.width) // A + 2) for y in range(Y // A - 1, (Y + m.height) // A + 2)}
def thin(c):                                                                   # (roca estrecha, con suelo a los dos lados a menos de 7 casillas:
    x, y = c                                                                    #  un entrante de roca o la rendija entre dos salas; los salientes
    if isf(x, y): return False                                                  #  cuelgan de las paredes de fuera, con el negro ancho detras, como
    near = lambda dx, dy: any(isf(x + dx * k, y + dy * k) for k in range(1, 7))   #  en la Cueva; ahi se veian sueltos: el autor)
    return near(1, 0) and near(-1, 0)                                         # (las paredes largas entre dos salas, de arriba abajo, si)
GL = np.asarray(F.G).astype(float) @ [0.3, 0.59, 0.11]
def black(c):                                                                   # (y nada sobre el negro de las rendijas de dentro del mapa:
    x, y = c                                                                    #  ahi apuntaban de lado hacia el hueco; el negro de fuera, el de
    if thin(c): return True                                                     #  los margenes, si: el autor)
    if MX <= x < W - MX and MY <= y < H - MY:
        return (GL[y * A:(y + 1) * A, x * A:(x + 1) * A] < 10).mean() > 0.5
    return False
for x, y, s, w_, h_ in spots:
    cs = {(x + c[0], y + c[1]) for c in s["cells"]}
    if {(a + i, b + j) for a, b in cs for i in range(-4, 5) for j in range(-4, 5)} & taken or any(black(c) for c in cs) or \
       not any(c in fl for c in cs) or \
       any(c in mouth_cells or c in DEC or c not in SOLID or c in F.autos or c in F.autos_top or c in BRIDGES or K(*c) in "~=scv" for c in cs): continue
    for cx, cy, t in s["cells"]: F.air.alpha_composite(T(t), ((x + cx) * A, (y + cy) * A))
    taken |= cs
F.air = Image.fromarray(bw_cave.desat(np.asarray(F.air)))
F.obj = Image.fromarray(np.asarray(F.obj))
# =============================== LO QUE SE PISA Y GUARDAR ===============================
WALK = (cells_of(".=sc") | BRIDGES) - F.blocked - (LAVA - BRIDGES)
ARRIVE = (MX + 32, MY + 54)
seen = reach(WALK, EXIT_S[0])
PTS = {"south": EXIT_S, "north": EXIT_N, "arrive": ARRIVE, "deep": sorted(cells_of("p")), "soldiers": [(MX + 12, MY + 24), (MX + 34, MY + 33)],
       "items": [(MX + 60, MY + 2), (MX + 3, MY + 53), (MX + 37, MY + 25), (MX + 13, MY + 16), (MX + 60, MY + 43)],   # (sala de arriba, ala
       #                                                                        oeste, pasarela del lago, gruta y galeria del vapor)
       "vents": [[(x * A + 8) * 2, (y * A + 4) * 2, 10, 6] for x, y in VENTS]}   # (el vapor de las fumarolas: fumarolas.rb, en px del juego)
for k in ("arrive", "soldiers", "items"):
    for c in (PTS[k] if isinstance(PTS[k], list) else [PTS[k]]): assert tuple(c) in seen, f"no se llega a {k} {c}"
for x, y in EXIT_N: assert (x, y + 1) in seen, f"no se llega a la boca de arriba {(x, y)}"
loose = WALK - seen
assert not loose, f"casillas sueltas: {sorted(loose)[:10]}"
edge = sorted(c for c in WALK if (c[0] < MX or c[0] >= W - MX or c[1] < MY or c[1] >= H - MY) and K(*c) != "s")
assert not edge, f"lo que se pisa llega al margen: {edge[:10]}"
n = F.save("tuneles", "Akun Island Lava Tunnels", WALK)
json.dump(PTS, open(OUT + "tuneles_points.json", "w"))
# =============================== EL CALOR (calor_horno.rb): la lava en su capa y su resplandor ===============================
from orilla import water_frame
from PIL import ImageFilter
EDGE = np.array([26, 16, 18], float)                                          # (fuera de la lava, el negro de su borde: al ondular, lo que asoma)
for k in range(4):
    a = water_frame({c: "Lava isla" for c in LAVA_ALL}, W, H, k).astype(float)
    al = a[..., 3:4] / 255.0; rgb = (a[..., :3] * al + EDGE * (1 - al)).astype(np.uint8)
    Image.fromarray(rgb).resize((AW * 2, AH * 2), Image.NEAREST).save(OUT + f"tuneles_lava_{k}.png")
lm = pmask(LAVA_ALL).astype(np.uint8) * 255                                   # el resplandor: la luz de la lava en lo de alrededor, difuminada
blur = np.array(Image.fromarray(lm).filter(ImageFilter.GaussianBlur(15)), float) / 255.0
gl = np.zeros((AH, AW, 4), np.uint8); gl[..., 0], gl[..., 1], gl[..., 2] = 255, 140, 56
gl[..., 3] = (blur * (1 - lm / 255) * 0.34 * 255).astype(np.uint8)
Image.fromarray(gl).save(OUT + "tuneles_resplandor.png")
print(f"tuneles: {n} baldosas; {len(WALK)} casillas transitables; {len(taken)} casillas de salientes, {len(taken & WALK)} sobre lo que se pisa")

def preview(k=0):                                                             # (la vista previa con la lava en su fotograma k: las capas,
    from orilla import water_frame                                            #  con los autotiles debajo de lo de encima)
    lay = json.load(open(OUT + "tuneles_blocks.json")); ts = Image.open(OUT + "Akun Island Lava Tunnels.png").convert("RGBA")
    ts = ts.resize((ts.width // 2, ts.height // 2), Image.NEAREST); cols = ts.width // A
    tile = lambda v: ts.crop(((v % cols) * A, (v // cols) * A, (v % cols + 1) * A, (v // cols + 1) * A))
    out = Image.new("RGBA", (AW, AH), (0, 0, 0, 255))
    out.alpha_composite(Image.fromarray(water_frame({c: ("Lava isla" if n == HIDDEN else n) for c, (n, _) in F.autos.items()}, W, H, k)))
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
