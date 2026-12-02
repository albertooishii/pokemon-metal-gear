#!/usr/bin/env python3
"""Isla Akun, piso 4: las laderas altas (posjuego, isla de Mewtwo; docs/isla_mewtwo.md), rehechas en grande (el autor, 28-nov-2026: como el
bosque, con muchos mas detalles y un sitio reservado para la Roca Hielo; boceto aprobado work/planos/laderas_plano.py -> laderas_mask.txt,
76x64 con los margenes). Cuatro alturas separadas por cornisas que se bajan saltando (y se suben por sus pasos), de abajo arriba:
  1. la llegada, delante de la boca de los tuneles en su risco; la poza tibia de las fumarolas (el volcan: por eso su arroyo no se hiela),
     con su vapor, y el arroyo con su puente de madera; hierba nevada
  2. el santuario de la Roca Hielo: un claro entre pinos, con la roca en medio de su corro de flores heladas (nieve.evo_shrine); la placa de
     hielo; el campamento de la unidad del Presidente: tres carpas, cajas, un bidon, la fogata apagada, el generador y la antena de radio
  3. el lago helado con su puzle (rocas nevadas y un objeto) y la cascada helada que cae a el del risco; un bosquete; la gruta de hielo en
     su risco, con sus cristales de hielo delante
  4. la explanada del jefe de la unidad y el camino a la cima
Piezas: nieve.py (la nieve, las cornisas, las rocas, la hierba nevada), acantilado.cliff_walls (los riscos, como en el Canon) y anil_cave
(sus bocas), pino.pine, carpa.med_tent, Room.wood_crates, orilla (el agua de B/N en los azules de MGS y el puente) y el hielo y los
cristales de la Cueva Glaciada de Anil.
Salida en work/blocks/: tileset, laderas_blocks.json, laderas_points.json y la vista previa (work/capturas/laderas_mapa.png).
Uso: PYTHONPATH=tools/pilfix python3 tools/blocks/laderas_blocks.py"""
import sys, json, random
sys.path.insert(0, "tools/blocks"); sys.path.insert(0, "tools")
import numpy as np
from PIL import Image
from scipy import ndimage
from sotano import Floor, A, OUT, cells
from nieve import (SNOW, periodic, snow_grass, MGS_ROCK, BASALT, snow_ledge, ground_shadow, drum, hexc, kit_sprite, evo_rocks, evo_shrine,
                   flower_autotile, autos_top_frame, fumarole)
from acantilado import cliff_walls, anil_cave, carved_stairs
from pino import pine
from carpa import med_tent
from hangar_rooms import Room
from orilla import water, water_frame, mgs_water, kit_water, bridge, pond
import bw_cave

MASK = [l for l in open("work/planos/laderas_mask.txt").read().split("\n") if l]
H, W = len(MASK), len(MASK[0])
MX, MY = 8, 6
K = lambda x, y: MASK[y][x] if 0 <= x < W and 0 <= y < H else "p"
cells_of = lambda keys: {(x, y) for y in range(H) for x in range(W) if K(x, y) in keys}
F = Floor(W, H); R = F.R; C = F.C
AW, AH = F.AW, F.AH
def cmask(cs):
    m = np.zeros((AH, AW), bool)
    for x, y in cs: m[y * A:(y + 1) * A, x * A:(x + 1) * A] = True
    return m
def tone(L, stops):                                                             # (una luz 0..1 a los colores stops, mezclando)
    st = np.array([hexc(h) for h in stops], float); q = np.clip(L, 0, 1) * (len(st) - 1); i = np.minimum(q.astype(int), len(st) - 2)
    f = (q - i)[..., None]; return st[i] * (1 - f) + st[i + 1] * f
ICE_TONES = ("#3d5f7a", "#6f97b3", "#a7cbe0", "#dcf0f8", "#ffffff")              # (el hielo: la Roca Hielo, la cascada, los cristales)
F.paint(cells(0, 0, W - 1, H - 1), SNOW)

# =============================== LOS RISCOS ===============================
# lo alto (los riscos, la cascada y las bocas) y lo bajo (todo lo demas); sus bordes en curva, sin escalones, como en el Canon
WALKISH = cells_of(".ceLhixsfr=")
low = cmask({(x, y) for y in range(H) for x in range(W) if K(x, y) not in "RbgwSm"})   # (S: el camino a la cima, por lo alto del risco)
nz = np.tile(periodic(64, 43, ((3, 1.0),)), (AH // 64 + 1, AW // 64 + 1))[:AH, :AW]
valley = (ndimage.gaussian_filter(low.astype(float), 7.0) + (nz - 0.5) * 0.08 > 0.5) | cmask(WALKISH)
G = F.G.copy()
ROCK = BASALT                                                                   # (la roca de los riscos: el basalto del crater, que casa con el en la union:
face, side = cliff_walls(G, valley, ROCK, seed=74)                              #   el autor, la isla es un volcan)
def mouth(key, draw=True):                                                      # (una boca en la cara de su risco: 4 de ancho, con el suelo delante)
    cs = sorted(cells_of(key)); x0 = cs[0][0] - (2 - (cs[-1][0] - cs[0][0] + 1) // 2); ty = max(y for _, y in cs) + 1
    if draw: anil_cave(G, x0, ty, ROCK)
    return x0, ty
TUNNEL = mouth("b"); GROTTO = mouth("g", False)                                 # (la de la gruta de hielo, la cara lisa: ahi, la grieta a la guarida
#                                                                                 de Articuno, tools/grietas.rb)
F.G[:] = G

# =============================== LA EXPLANADA: nieve pisada ===============================
ex = ndimage.gaussian_filter(cmask(cells_of("e")).astype(float), 5.0)
k = (np.clip((ex - 0.25) / 0.5, 0, 1) * 0.32)[..., None]
F.G[:] = (F.G * (1 - k) + np.array(hexc("#aeb8c8")) * k).astype(np.uint8)

SPRING = (20, 3, 24, 5)                                                          # el manantial, en lo alto del risco, al pie del crater (unido
#   sin carga encima): mana, corre y cae al lago, y todo esta helado, del mismo hielo y seguido (el autor): el manantial, su arroyo, la
#   cascada por la cara del risco y el lago, sin bordes ni cambios de tono entre ellos
FX0, FX1 = 21 * A, 24 * A                                                        # (las columnas del arroyo y de su cascada)

# =============================== EL HIELO (el de la Cueva Glaciada de Anil): la placa y el lago ===============================
STREAM = {c for c in cells_of("w") if face[c[1] * A:(c[1] + 1) * A, c[0] * A:(c[0] + 1) * A].mean() <= 0.35} | set(cells(*SPRING))   # (el
#   manantial y su arroyo, helados: se pisan y se resbala)
FALL = {(x, y) for x in range(FX0 // A, FX1 // A) for y in range(H) if face[y * A:(y + 1) * A, x * A:(x + 1) * A].mean() > 0.35 and
        any((x, yy) in STREAM for yy in range(y))}                               # (la cascada: la cara del risco bajo el arroyo)
ICE = cells_of("il") | STREAM
ICE_B = [[2320, 2321, 2322], [2328, 2329, 2330], [2336, 2337, 2338]]
ICE_IN = {"se": 2323, "sw": 2324, "ne": 2331, "nw": 2332}
img = Image.fromarray(F.G).convert("RGBA")
LTOP_ = min(y for _, y in cells_of("l"))
# al pie de la cascada, el lago sube a la cara del risco igual a los dos lados (el autor: la nieve de abajo acaba antes de la cascada por
# los dos, como a la derecha): a la izquierda, sus dos casillas en espejo de las de la derecha (el puzle, abajo, se busca sin ellas)
BUMP = {(2 * (FX0 // A + 1) - x, LTOP_) for x, y in cells_of("l") if y == LTOP_ and x >= FX1 // A}
ICE |= BUMP
NB = ICE | FALL | {(x, LTOP_ - 1) for x, y in cells_of("l") | BUMP if y == LTOP_}   # (sin borde del arroyo a la cascada ni de ella al
#                                                                                 lago, que llega al pie de la cara del risco)
for x, y in ICE - STREAM: img.alpha_composite(bw_cave.blob(NB, ICE_B, ICE_IN, x, y), (x * A, y * A))   # (el manantial y su arroyo, abajo)
g = np.asarray(img.convert("RGB")).astype(float); im_ = cmask(ICE); L = g @ [0.3, 0.59, 0.11]
rim = im_ & (L < 150)                                                           # (su borde de roca, el verde de la cueva: a la roca de MGS)
st = np.array([hexc(h) for h in ROCK], float); qq = np.clip((L - 30) / 120, 0, 1) * (len(st) - 1)
i = np.minimum(qq.astype(int), len(st) - 2); f = (qq - i)[..., None]; g[rim] = (st[i] * (1 - f) + st[i + 1] * f)[rim]
F.G[:] = g.astype(np.uint8)
F.ice |= ICE
LAKE_C = cells_of("l")
TILE_ = np.asarray(bw_cave.blob(NB, ICE_B, ICE_IN, *next(c for c in sorted(LAKE_C) if all((c[0] + a, c[1] + b) in ICE for a in (-1, 0, 1) for b in (-1, 0, 1)))).convert("RGB")).astype(float)
ICE_T = [np.array(hexc(h), float) for h in ("#56708f", "#7690b0", "#90a8c4", "#a3b8d2", "#b8c9de", "#d4e0ee", "#f0f5fb")]   # (los del hielo del
#   lago, de sombra a luz)
def tone_(v):                                                                   # (una luz 0..1 a esos tonos)
    q = min(max(v, 0), 0.999) * (len(ICE_T) - 1); i = int(q); return ICE_T[i] * (1 - (q - i)) + ICE_T[i + 1] * (q - i)
yy_, xx_ = np.mgrid[0:AH, 0:AW]
G2 = F.G.astype(float)
icetex = TILE_[yy_ % A, xx_ % A]                                                 # (el hielo del lago, en su misma fase)
# el manantial y su arroyo, helados (el autor: todo seguido, del mismo hielo): una sola forma, la poza redondeada que se estrecha en el arroyo
# con las uniones en curva, del hielo del lago y con su canto de roca desigual, como su orilla; llega al borde del risco y se derrama
SX0_, SX1_ = FX0 // A, FX1 // A - 1
fy0 = min(int(np.where(face[:, x * A + 8])[0].min()) for x in range(SX0_, SX1_ + 1))   # (el borde del risco, con su canto)
fy1 = max(int(np.where(face[:, x * A + 8])[0].max()) for x in range(SX0_, SX1_ + 1)) + 1   # (el pie de su cara)
ix0, ix1 = SX0_ * A + 3, (SX1_ + 1) * A - 3                                    # (el ancho del arroyo, y de la cascada arriba)
mid_ = (ix0 + ix1) / 2; sy1_ = (SPRING[3] + 1) * A                               # (el arroyo: de la poza al borde, con una curva suave
t_ = np.clip((yy_ - sy1_) / max(1, fy0 - 12 - sy1_), 0, 1)                        #   que se endereza al llegar al borde, para casar con
cxc = mid_ + 5 * np.sin(t_ * np.pi) * (1 - t_ ** 3)                               #   la cascada; su ancho, desigual)
hw = (ix1 - ix0) / 2 + 2.5 * np.sin(yy_ / 9.0) * (1 - t_ ** 3)
ch_ = (np.abs(xx_ - cxc) < hw) & (yy_ >= SPRING[1] * A + 8)
nzp = np.tile(periodic(64, 92, ((4, 1.0), (2, 0.4))), (AH // 64 + 1, AW // 64 + 1))[:AH, :AW] - 0.5
pool_ = ndimage.distance_transform_edt(pond(AW, AH, [SPRING], 22)) + nzp * 7 > 3   # (la poza, desigual)
sm_ = ndimage.gaussian_filter((pool_ | (ch_ & (yy_ < fy0))).astype(float), 3.5) > 0.5
sm_ = (sm_ & (yy_ < fy0 - 6)) | ((xx_ >= ix0) & (xx_ < ix1) & (yy_ >= fy0 - 8) & (yy_ < fy0 + 2))   # (recto en el borde: alli sigue la cascada)
dd_ = ndimage.distance_transform_edt(sm_ | (yy_ >= fy0))                         # (sin canto donde se derrama)
do_ = ndimage.distance_transform_edt(~sm_)
up_ = sm_ & (yy_ < fy0)
G2[up_] = icetex[up_]
m_ = up_ & (dd_ <= 1.5); G2[m_] = ICE_T[1]                                       # (su orilla: el hielo, hundido en la nieve: un canto en
m_ = up_ & (dd_ > 1.5) & (dd_ <= 3.5); G2[m_] = G2[m_] * 0.5 + ICE_T[2] * 0.5    #   sombra por dentro, y la nieve de fuera, con luz,
m_ = ~sm_ & (do_ <= 1.5) & (yy_ < fy0 - 2); G2[m_] = hexc("#f2f6fb")             #   que lo rodea)
# la cascada helada: el arroyo se derrama por el borde, abombado y con luz, y baja por la cara del risco en columnas de hielo de anchos
# distintos (luz a la izquierda, sombra a la derecha, en sombra hacia abajo, como las caras), con sus cantos desiguales y abriendose un poco;
# al pie se tuerce en una falda de hielo que se funde con el lago, sin orilla; y del canto del risco, a sus lados, cuelgan carambanos
POOL_Y = (min(y for _, y in LAKE_C) + 1) * A + 6                                 # (hasta dentro de la primera fila del lago)
rf_ = random.Random(77)
wob = lambda y, s: int(round(1.2 * np.sin(y * 0.45 + s) + 0.6 * np.sin(y * 1.3 + 2 * s)))
cols_ = []; x_ = ix0 - 10
while x_ < ix1 + 10:
    w_ = rf_.choice((3, 4, 5, 5, 6)); cols_.append((x_, w_, rf_.random())); x_ += w_
G0_ = G2.copy()
KNEE = fy1 - 3                                                                  # (donde la caida se tuerce hacia el lago)
for y in range(fy0, POOL_Y):
    k = min(1, (y - fy0) / max(1, KNEE - fy0))
    sk = max(0, y - KNEE)                                                       # (la falda: se abre en curva)
    spread = int(round(2 * k + (sk ** 1.35) * 0.9))
    xa_, xb_ = ix0 - spread + wob(y, 1.0), ix1 + spread + wob(y, 2.7)
    xa_, xb_ = max(xa_, ix0 - 3), min(xb_, ix1 + 3)                             # (la falda, igual a los dos lados: el autor)
    b_ = min(1, sk / max(1, POOL_Y - KNEE))                                     # (0: la caida; 1: ya es lago)
    for cx, cw, sd in cols_:
        for x in range(max(cx, xa_), min(cx + cw, xb_)):
            u = (x - cx) / max(1, cw - 1)
            v = 0.56 - 0.14 * k + 0.1 * (sd - 0.5)
            if u < 0.25: v += 0.2                                               # (la luz, a la izquierda)
            elif u > 0.8: v -= 0.16                                             # (la sombra, a la derecha)
            if abs(y - KNEE - 1) <= 1: v += 0.16                                # (el codo, donde se tuerce, con luz)
            c = tone_(v) * 0.85 + icetex[y, x] * 0.15
            if y - fy0 < 7: t = (y - fy0) / 7; c = icetex[y, x] * (1 - t) + c * t   # (arriba sigue el hielo del arroyo, sin canto: el autor)
            if x in (xa_, xb_ - 1): c = tone_(0.1) if sk == 0 else tone_(0.75)  # (sus cantos: oscuros en la caida, claros en la falda)
            if y >= LTOP_ * A and G0_[y, x] @ [0.3, 0.59, 0.11] < 150 and G0_[y, x][0] >= G0_[y, x][2]: continue   # (el canto de roca del lago,
            #                                                                     pardo, nitido; el pie de la cara, azulado, no)
            G2[y, x] = c * (1 - b_ ** 1.5) + G0_[y, x] * (b_ ** 1.5)          # (y se funde con el lago de debajo)
for x0_, ln in ((ix0 - 9, 6), (ix0 - 5, 9), (ix1 + 3, 7), (ix1 + 7, 4)):          # (carambanos del canto del risco, a los lados)
    for d in range(ln):
        w_ = 2 if d < ln - 2 else 1
        for x in range(x0_, x0_ + w_): G2[fy0 + 3 + d, x] = tone_(0.85 if x == x0_ else 0.6)
F.G[:] = G2.clip(0, 255).astype(np.uint8)

# =============================== LA POZA TIBIA Y SU ARROYO ===============================
# el agua de B/N en los azules de MGS (orilla): la poza, la del mar; el arroyo, con su corriente (al oeste, de la poza, y al sur, al
# bosque de abajo: se ve correr); su orilla, nieve mojada con un canto de escarcha. Bajo el puente, el arroyo sigue
SEA_T, _, _, CUR_S = mgs_water()
WEST = kit_water("Water current east", "Corriente MGS oeste")                   # (la corriente al este, con sus fotogramas al reves)
wa = np.asarray(Image.open(OUT + WEST + ".png")); n_ = wa.shape[1] // 32
Image.fromarray(np.concatenate([wa[:, k_ * 32:(k_ + 1) * 32] for k_ in reversed(range(n_))], 1)).save(OUT + WEST + ".png")
yy, xx = np.mgrid[0:AH, 0:AW]
# como en Pokemon (Anil, B/N: el autor): por la cuadricula, en tramos rectos de ancho fijo con las esquinas redondeadas. La poza, con su
# islote (solo se llega surfeando); el arroyo, de 2 de ancho, al oeste con un escalon y, en su codo, al sur, al bosque de abajo
POOL_R, ISLET = (58, 45, 64, 50), (60, 47, 61, 47)                             # (la poza, 7x6: mas cuadrada; el autor)
inr = lambda c, r, m=0: r[0] - m <= c[0] <= r[2] + m and r[1] - m <= c[1] <= r[3] + m
wet_px = pond(AW, AH, [POOL_R, (50, 49, 58, 50), (41, 50, 50, 51), (41, 51, 42, H)]) & ~pond(AW, AH, [ISLET], 6)   # (cada tramo,
#   metido una casilla en el siguiente: el agua sigue sin orilla en las uniones, que las esquinas redondeadas cortaban; el autor)
PCX, PCY = (POOL_R[0] + POOL_R[2] + 1) / 2 * A, (POOL_R[1] + POOL_R[3] + 1) / 2 * A
def water_tile(c):
    if inr(c, POOL_R, 1) and c[0] >= POOL_R[0]: return SEA_T                  # (la poza; el arroyo, con su corriente hasta ella)
    return CUR_S if c[0] <= 42 else WEST
WATER = water(F, wet_px, F.G.copy(), wet=lambda t: t * [0.82, 0.86, 0.92], foam=("#eef5fa", "#c4dbe8"), tile=water_tile, pad=0, tag=7)   # (sin
#   borde en el agua sin orilla del kit: la orilla, recta y con sus esquinas redondeadas, sin escalones)
BRX = (47, 48)                                                                  # el puente: de orilla a orilla, donde el arroyo va al oeste
cols = wet_px[:, BRX[0] * A:(BRX[1] + 1) * A].any(1); wy = np.where(cols & (np.arange(AH) > 45 * A) & (np.arange(AH) < 53 * A))[0]
BY0, BY1 = int(wy.min()) - 7, int(wy.max()) + 7
bridge(R, BRX[0] * A, (BRX[1] + 1) * A, BY0, BY1, snow=True)
BRIDGE = sorted(cells(BRX[0], BY0 // A, BRX[1], (BY1 - 1) // A))
for x, y in BRIDGE:                                                             # (del puente no se baja al agua por los lados)
    if (x, y) in WATER:
        if x == BRX[0]: F.edge_bits[(x, y)] = F.edge_bits.get((x, y), 0) | 2
        if x == BRX[1]: F.edge_bits[(x, y)] = F.edge_bits.get((x, y), 0) | 4

# =============================== LAS FUMAROLAS ===============================
# un monticulo de roca volcanica con su boca (de la que sale el vapor: fumarolas.rb) y el azufre alrededor; la nieve, derretida y mojada
VENTS = [(56, 45), (65, 44), (66, 50), (60, 52)]                                 # (alrededor de la poza)
for x, y in VENTS: fumarole(F, x, y)

# =============================== LA HIERBA NEVADA Y LAS CORNISAS ===============================
F.grass.update(snow_grass(cells_of("h"), A))
LEDGES = []
for y in sorted({y for _, y in cells_of("L")}):
    xs = sorted(x for x, yy in cells_of("L") if yy == y)
    run = [xs[0]]
    for x in xs[1:] + [None]:
        if x is not None and x == run[-1] + 1: run.append(x); continue
        LEDGES.append((run[0], run[-1], y)); run = [x]
for dr in LEDGES: snow_ledge(F, *dr)

# =============================== EL CAMPAMENTO DE LA UNIDAD ===============================
TENTS = []
tc = cells_of("t")
for x0 in sorted({x for x, y in tc if (x - 1, y) not in tc}):
    cs = sorted((c for c in tc if x0 <= c[0] <= x0 + 6 and all((xx, c[1]) in tc for xx in range(x0, c[0] + 1))), key=lambda c: (c[1], c[0]))
    tx0, ty0 = cs[0]; tx1, ty1 = cs[-1]; TENTS.append(((tx0, ty0, tx1 - tx0 + 1, ty1 - ty0 + 1), ((tx0 + tx1) // 2, ty1)))
TENTS.sort(key=lambda t: t[0][0])                                               # (de izquierda a derecha: el barracon, la de mando y la medica,
for k_, ((tx, ty, tw, th), door) in enumerate(TENTS):                            #  con su cruz; se entra en las tres: el autor)
    ground_shadow(F, [(tx * A + 2, (ty + th) * A - 4, (tx + tw) * A - 2, (ty + th) * A + 5)])
    med_tent(R, lambda x0, y0, x1, y1, c, w=1: F.d.line((x0, y0, x1, y1), fill=C(c), width=w), (tx, ty, tw, th), door, snow=True, cross=k_ == 2)
    F.blocked |= cells(tx, ty, tx + tw - 1, ty + th - 1); F.high |= cells(tx, ty - 1, tx + tw - 1, ty - 1)
CRATES = [(44, 33, 2), (64, 33, 2), (51, 35, 1)]                                 # (cajas de madera, a los lados de las carpas: cada una mide
for x, y, n in CRATES: Room.wood_crates(F, x, y, n, 1, stack=1)                  #  22 px, mas que una casilla; bloquea lo que ocupan)
DRUMS = [(59, 35), (60, 35)]
ground_shadow(F, [(x * A, (y + 1) * A - 4, (x + 1) * A, (y + 1) * A + 3) for x, y in DRUMS])
for x, y in DRUMS: drum(F.d, C, x * A + 1, (x + 1) * A - 2, (y + 1) * A - 24, (y + 1) * A - 2); F.blocked.add((x, y)); F.high.add((x, y - 1))
# la fogata apagada: un corro de piedras con nieve encima, ceniza y tres lenos quemados cruzados; su sombra al suelo
for x, y in cells_of("o"):
    cx, cy = x * A + 8, y * A + 8
    ground_shadow(F, [(cx - 13, cy - 1, cx + 13, cy + 9)])
    F.d.ellipse((cx - 9, cy - 5, cx + 9, cy + 5), fill=C("#3a3436")); F.d.ellipse((cx - 7, cy - 4, cx + 7, cy + 3), fill=C("#6b6466"))   # la ceniza
    F.d.ellipse((cx - 4, cy - 2, cx + 3, cy + 1), fill=C("#9a9496"))
    for a, b, c0, c1 in ((-8, -2, 6, 3), (-6, 3, 6, -4), (-1, -5, 1, 4)):                                          # los lenos quemados
        F.d.line((cx + a, cy + b, cx + c0, cy + c1), fill=C("#1c1816"), width=3); F.d.line((cx + a, cy + b - 1, cx + c0, cy + c1 - 1), fill=C("#3a302a"), width=1)
        F.d.rectangle((cx + c0 - 1, cy + c1 - 1, cx + c0, cy + c1), fill=C("#b8b0aa"))                             # (su punta, en ceniza)
    for k_ in range(12):                                                                                          # las piedras del corro, con nieve
        t = k_ / 12 * 2 * np.pi; px, py = cx + 11 * np.cos(t), cy + 6.5 * np.sin(t)
        F.d.ellipse((px - 3, py - 2, px + 3, py + 2), fill=C("#3c4862")); F.d.ellipse((px - 2, py - 2, px + 2, py + 1), fill=C("#7a88a2"))
        F.d.line((px - 2, py - 2, px + 1, py - 2), fill=C("#eef3f9"))
    F.blocked.add((x, y))
# el generador de campana: una caja verde oliva en su bastidor de tubo, con su panel (pilotos y reloj), las lamas del lado, el escape con
# hollin y nieve en la tapa
gx0, gy1 = min(x for x, _ in cells_of("G")), max(y for _, y in cells_of("G"))
X0, X1, Y1 = gx0 * A + 2, (gx0 + 2) * A - 2, (gy1 + 1) * A - 2; FT, TP = Y1 - 13, Y1 - 21     # (el frente, desde FT; la tapa, desde TP)
ground_shadow(F, [(X0 - 3, Y1 - 5, X1 + 4, Y1 + 4)])
for k_, yy in enumerate(range(TP, FT)): R(X0, yy, X1, yy + 1, tuple(int(v) for v in np.array(hexc("#9aa070")) * (1 - k_ / 18)) + (255,))
R(X0, FT, X1, Y1, "#5c6340"); R(X0, FT, X1, FT + 1, "#7d8457"); R(X0, Y1 - 3, X1, Y1, "#454b30")
R(X0 + 3, FT + 3, X0 + 13, Y1 - 4, "#2f3326"); R(X0 + 4, FT + 4, X0 + 6, FT + 6, "#7ec07a"); R(X0 + 8, FT + 4, X0 + 10, FT + 6, "#d8a948")
F.d.ellipse((X0 + 4, FT + 7, X0 + 9, Y1 - 5), fill=C("#c9c7b0")); F.d.line((X0 + 6, FT + 9, X0 + 8, FT + 8), fill=C("#3a2e22"))
for xx in range(X0 + 16, X1 - 3, 3): R(xx, FT + 3, xx + 2, Y1 - 4, "#3f4530"); R(xx, FT + 3, xx + 2, FT + 4, "#7d8457")
for xx in (X0 - 1, X1 - 1):                                                     # (el bastidor de tubo, en sus esquinas)
    R(xx, TP - 1, xx + 2, Y1 + 1, "#3b3f40"); R(xx, TP - 1, xx + 1, Y1 + 1, "#6c7274")
R(X0 - 1, TP - 1, X1 + 1, TP + 1, "#4c5254"); R(X0 - 1, TP - 1, X1 + 1, TP, "#8a9092")
R(X1 - 8, TP - 9, X1 - 5, TP + 2, "#4a4c4e"); R(X1 - 8, TP - 9, X1 - 7, TP + 2, "#7c8082"); R(X1 - 9, TP - 10, X1 - 4, TP - 8, "#1c1a1a")   # el escape
F.d.ellipse((X0 + 3, TP - 2, X1 - 12, TP + 4), fill=C("#eef3f9")); F.d.line((X0 + 4, TP + 3, X1 - 13, TP + 3), fill=C("#c3cddb"))           # su nieve
F.blocked |= {(gx0, gy1), (gx0 + 1, gy1)}; F.pri.update({(gx0, gy1 - 1): 1, (gx0 + 1, gy1 - 1): 1})
# la antena de radio: el mastil de celosia en su dado de hormigon, con sus vientos y, arriba, el latiguillo y la luz roja (con su halo)
ax, ay1 = min(x for x, _ in cells_of("a")), max(y for _, y in cells_of("a"))
cx, BY = ax * A + 8, (ay1 + 1) * A - 4; TOPY = BY - 72
for gxw in (cx - 34, cx + 26):                                                  # (los vientos, a sus anclajes)
    F.d.line((cx, TOPY + 14, gxw, BY + 1), fill=(60, 66, 74, 150)); R(gxw - 1, BY, gxw + 2, BY + 2, "#3a414d")
ground_shadow(F, [(cx - 9, BY - 3, cx + 9, BY + 4)])
R(cx - 6, BY - 6, cx + 6, BY + 1, "#8a94a2"); R(cx - 6, BY - 8, cx + 6, BY - 6, "#eef3f9"); R(cx - 6, BY - 1, cx + 6, BY + 1, "#5c6676")
for xx in (cx - 3, cx + 2):
    R(xx, TOPY, xx + 2, BY - 7, "#4a535f"); R(xx, TOPY, xx + 1, BY - 7, "#8a94a2")
for yy in range(TOPY + 3, BY - 9, 6):
    F.d.line((cx - 2, yy, cx + 2, yy + 5), fill=C("#3f4852")); F.d.line((cx + 2, yy, cx - 2, yy + 5), fill=C("#3f4852"))
R(cx - 5, TOPY + 10, cx + 6, TOPY + 12, "#5c6676"); R(cx - 5, TOPY + 10, cx + 6, TOPY + 11, "#9aa4b2")   # (sus brazos)
R(cx, TOPY - 16, cx + 1, TOPY, "#3a414d"); R(cx - 1, TOPY - 2, cx + 2, TOPY + 1, "#c43a3a"); R(cx, TOPY - 2, cx + 1, TOPY - 1, "#ff9a8a")   # la luz
halo = np.zeros((AH, AW), float); yy_, xx_ = np.mgrid[TOPY - 12:TOPY + 10, cx - 11:cx + 12]
halo[TOPY - 12:TOPY + 10, cx - 11:cx + 12] = np.exp(-((xx_ - cx) ** 2 + (yy_ - TOPY + 1) ** 2) / 30.0) * 110
F.air.alpha_composite(Image.merge("RGBA", (Image.new("L", (AW, AH), 230), Image.new("L", (AW, AH), 90), Image.new("L", (AW, AH), 80),
                                           Image.fromarray(halo.astype(np.uint8)))))
F.blocked.add((ax, ay1))
for j in range(1, (BY - TOPY + 16) // A + 1): F.pri[(ax, ay1 - j)] = max(F.pri.get((ax, ay1 - j), 0), j)

# =============================== EL LAGO HELADO: su puzle (rocas nevadas y un objeto) ===============================
# como los de hielo de Pokemon: al pisarlo se resbala hasta chocar con una roca o el objeto, o hasta salir a la nieve. El objeto, en medio
# del hielo, solo se alcanza encadenando resbaladas (no hace falta para pasar: el lago se rodea). Las rocas, buscadas con una semilla fija:
# las que piden mas resbaladas, sin atascos (desde todo sitio al que se llega se vuelve a la nieve)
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
    G_ = {}
    todo, seen, dist = ["L"], {"L"}, {"L": 0}
    while todo:
        s_ = todo.pop(0)
        nx = [slide(c, d, block) for c, d in ENTRY if c not in block] if s_ == "L" else [slide(s_, d, block) for d in DIRS]
        G_[s_] = nx
        for n in nx:
            if n not in seen: seen.add(n); dist[n] = dist[s_] + 1; todo.append(n)
    back = {"L"}; changed = True                                                # (desde cada sitio, se vuelve a la nieve)
    while changed:
        changed = False
        for s_, nx in G_.items():
            if s_ not in back and any(n in back for n in nx): back.add(s_); changed = True
    if seen - back: return None
    near = [dist[s_] for s_ in seen if s_ != "L" and abs(s_[0] - item[0]) + abs(s_[1] - item[1]) == 1]
    return min(near) if near else None
# su orilla, de rocas nevadas (solo rocas: el autor), con dos huecos por los que se entra (abajo y a la derecha, por donde se llega): asi no se sale a la nieve a
# cada resbalada (como los de Pokemon, cerrados). Al pie de la cascada, su monton de hielo
PERIM = {c for c in LAKE if any((c[0] + a, c[1] + b) not in LAKE for a, b in DIRS)}
lbot, lright = max(y for _, y in LAKE), max(x for x, _ in LAKE)
GAPS = {(min(x for x, y in LAKE if y == lbot) + 6, lbot), (lright, min(y for x, y in LAKE if x == lright) + 2)}
FOOT = {c for c in PERIM if FX0 // A <= c[0] <= (FX1 - 1) // A and c[1] == min(y for _, y in LAKE)}
SHORE = PERIM - GAPS
inner = sorted(LAKE - PERIM)
rnd = random.Random(1405); best = (0, None, None)
for _ in range(40):
    item = rnd.choice(inner); rocks = set(rnd.sample([c for c in inner if c != item], 9))
    sc = solve(SHORE | rocks | {item}, item) or 0
    sc = sc if sc <= 10 else 0                                                  # (hasta 10, tambien al empezar)
    for _ in range(300):                                                        # (escalada: mueve una roca si no empeora)
        r_ = rocks.copy(); r_.remove(rnd.choice(sorted(r_))); r_.add(rnd.choice([c for c in inner if c != item and c not in r_]))
        s2 = solve(SHORE | r_ | {item}, item)
        if s2 and sc <= s2 <= 10: rocks, sc = r_, s2                            # (hasta 10: que se pueda, sin eternizarse)
    if sc > best[0]: best = (sc, item, rocks)
LAKE_MOVES, LAKE_ITEM, LAKE_ROCKS = best
SHORE0 = SHORE                                                                  # (y ahora, con las casillas del pie de la izquierda: las
LAKE = LAKE | BUMP; LAND = LAND - BUMP                                          #   mismas rocas; su orilla, de nuevo)
PERIM = {c for c in LAKE if any((c[0] + a, c[1] + b) not in LAKE for a, b in DIRS)}
SHORE = PERIM - GAPS; FOOT = {c for c in PERIM if FX0 // A <= c[0] <= (FX1 - 1) // A and c[1] == LTOP_}
ENTRY[:] = [(c, d) for c in sorted(LAKE) for d in DIRS if (c[0] - d[0], c[1] - d[1]) in LAND]
LAKE_MOVES = solve(SHORE | LAKE_ROCKS | {LAKE_ITEM}, LAKE_ITEM)
assert LAKE_MOVES and LAKE_MOVES >= 6, f"el puzle del lago, con el pie de la cascada: {LAKE_MOVES}"
assert LAKE_MOVES >= 6, f"el puzle del lago es demasiado facil: {LAKE_MOVES} resbaladas"
SNOWSMALL = [[1693], [1701]]                                                     # (la roca nevada pequena de la Cueva: su copa y su base)
def mgs_rock(a):                                                                 # (su roca, de la gris verdosa de la cueva a la de MGS; la nieve, igual)
    a = a.astype(float); L = a[..., :3] @ [0.3, 0.59, 0.11]; rk = (a[..., 3] > 0) & (L < 170)
    st = np.array([hexc(h) for h in MGS_ROCK], float); q_ = np.clip((L - 20) / 140, 0, 1) * (len(st) - 1)
    i = np.minimum(q_.astype(int), len(st) - 2); f = (q_ - i)[..., None]; a[rk, :3] = (st[i] * (1 - f) + st[i + 1] * f)[rk]
    return Image.fromarray(a.astype(np.uint8))
ROCK_TOP, ROCK_BASE = (mgs_rock(bw_cave.piece(t[0])) for t in SNOWSMALL)
BOULDER = kit_sprite((128, 6300, 192, 6368))
def small_rock(x, y):
    F.obj.alpha_composite(ROCK_TOP, (x * A, (y - 1) * A)); F.pri[(x, y - 1)] = max(F.pri.get((x, y - 1), 0), 1)
    F.obj.alpha_composite(ROCK_BASE, (x * A, y * A))
def snow_mound(x, y, ice=False):                                                 # (un montoncito de nieve redondeado: luz arriba, en sombra al pie;
    X, Y = x * A, (y + 1) * A - 1                                                #  ice: de hielo, el de la cascada)
    for xx in range(X, X + A):
        u = (xx - X - 7.5) / 8.0; h = int(round((10 if ice else 8) * max(0.0, 1 - u * u) ** 0.5 + 0.6 * np.sin(xx * 0.9 + y)))
        for k_ in range(h):
            g_ = k_ / max(1, h - 1)                                               # (0 el pie, 1 arriba)
            c = (("#ffffff", "#dcf0f8", "#a7cbe0", "#6f97b3") if ice else ("#ffffff", "#eef3f9", "#cfd9e7", "#a7b5ca"))[
                0 if k_ == h - 1 else 1 if g_ > 0.6 else 2 if g_ > 0.3 else 3]
            F.obj.putpixel((xx, Y - k_), hexc(c) + (255,))
r2 = random.Random(77); last_big = None
# a los lados del pie de la cascada, en la orilla, sus rocas en espejo (el autor: simetrico): la pequena junto a ella y la grande
FOOT_SIDE = {(FX1 // A, LTOP_): "small", (FX1 // A + 1, LTOP_): "big", (FX0 // A - 1, LTOP_): "small", (FX0 // A - 2, LTOP_): "big"}
assert set(FOOT_SIDE) <= SHORE, "las rocas del pie de la cascada"
ground_shadow(F, [(x * A - 2, (y + 1) * A - 4, (x + 1) * A + 2, (y + 1) * A + 3) for x, y in SHORE | LAKE_ROCKS])
for x, y in sorted(SHORE0 | SHORE, key=lambda c: (c[1], c[0])):
    k_ = r2.random() if (x, y) in SHORE0 else None                              # (la misma suerte que antes para las de siempre)
    kind = FOOT_SIDE.get((x, y))
    if (x, y) in FOOT or (x, y) not in SHORE: pass                              # (el pie de la cascada, su monton de hielo, arriba; y las
    #                                                                             que ya no son orilla)
    elif kind == "small": small_rock(x, y)
    elif kind == "big" or (k_ < 0.18 and (last_big is None or abs(last_big[0] - x) + abs(last_big[1] - y) > 3)):
        F.obj.alpha_composite(BOULDER, (x * A + (A - BOULDER.width) // 2, (y + 1) * A - BOULDER.height + 2)); F.high.add((x, y - 1)); last_big = (x, y)
    else: small_rock(x, y)                                                      # (rocas: un monton de nieve parecia que se pisaba; el autor)
for x, y in sorted(LAKE_ROCKS, key=lambda c: c[1]): small_rock(x, y)
LAKE_ROCKS = LAKE_ROCKS | SHORE
F.blocked |= LAKE_ROCKS

# =============================== LOS CRISTALES DE HIELO, delante de la gruta ===============================
# los cristales de la hoja de cueva de Anil (los turquesa de los tuneles, alli en obsidiana), por su luz, a los azules del hielo
CRYSTAL = bw_cave.crystals(ICE_TONES, 0.92, 0.06)
CRYSTALS = [("grande", 52, 22), ("mediano", 56, 23), ("pequeno", 54, 24), ("grande", 61, 22), ("pequeno", 59, 21), ("mediano", 64, 21),
            ("pequeno", 62, 24), ("pequeno", 13, 31), ("pequeno", 21, 37)]   # (y dos pequenos en el santuario, junto a los pinos)
def put_crystal(kind, x, y):
    im = CRYSTAL[kind]; w_ = im.width // A
    ground_shadow(F, [(x * A - 2, (y + 1) * A - 4, (x + w_) * A + 2, (y + 1) * A + 3)])
    F.obj.alpha_composite(im, (x * A, (y + 1) * A - im.height))
    F.blocked |= {(x + i, y) for i in range(w_)}
    for j in range(1, (im.height + A - 1) // A):                                # (lo que sube por encima de su base tapa a quien pasa por detras)
        for i in range(w_): F.pri[(x + i, y - j)] = max(F.pri.get((x + i, y - j), 0), j)
for kind, x, y in sorted(CRYSTALS, key=lambda c: c[2]): put_crystal(kind, x, y)

# =============================== EL SANTUARIO DE LA ROCA HIELO ===============================
# la Roca Hielo (Glaceon y Crabominable; la ficha del mapa, Flags = IceRock) en medio de su claro, con su corro de flores heladas (la flor
# azul de Anil, por su luz, en los azules del hielo, con escarcha arriba) y un halo frio en la nieve (el autor: que se vea sagrado)
def frost(a):
    L = a[..., :3].astype(float) @ [0.3, 0.59, 0.11] / 255
    a[..., :3] = tone(L, ("#1f3550", "#3e6585", "#6f9cbd", "#a9d0e6", "#e8f6fc")).astype(np.uint8)
    on = a[..., 3] > 0; cap = on & ~np.vstack([np.zeros((2, on.shape[1]), bool), on[:-2]])   # (lo de arriba de cada flor: 1 px de arte)
    a[cap, :3] = hexc("#f2faff"); return a
ICE_ROCK = sorted(cells_of("r"))[0]
evo_shrine(F, evo_rocks()[1], *ICE_ROCK, [flower_autotile("florAzul", "Flor helada MGS", frost)], "#9cc6e4")

# =============================== LOS PINOS ===============================
PINES = cells_of("p")
spots = []
for y in range(0, H + 2, 2):                                                   # (en filas de 2 en 2, al tresbolillo, como un bosque de B/N)
    for x in range(-1 + (y // 2) % 2, W, 2):
        inp = lambda c: c in PINES or c[1] >= H                                 # (mas alla del borde de abajo, bosque: que no asome la nieve)
        if inp((x, y)) and inp((x + 1, y)) or (x < 0 and inp((0, y))) or (x + 1 >= W and inp((x, y))): spots.append((x, y))
# en lo alto de los riscos, sueltos (como en las montanas de B/N): donde su base y la fila de debajo son risco, lejos de la cara y de la cascada
qp = random.Random(140)
for y in range(1, H, 3):
    for x in range(9 + (y % 2) * 2, W - 10, 4):
        x_ = x + qp.randint(-1, 1)
        ok = y >= 3 and all(K(x_ + i, y + j) in "Rm" for i in (0, 1) for j in (0, 1)) and not face[max(0, (y - 2) * A):(y + 3) * A, x_ * A:(x_ + 2) * A].any()
        if ok and not side[y * A:(y + 2) * A, x_ * A:(x_ + 2) * A].any() and not (FX0 // A - 2 <= x_ <= FX1 // A + 1 and y < 14) and qp.random() < 0.55:
            spots.append((x_, y))
SLOPE_PINES = [(44, 46), (43, 40), (31, 55)]                           # (sueltos por la ladera, junto a los bordes)
spots += SLOPE_PINES
for x, y in sorted(spots, key=lambda c: c[1]): pine(F, x, y)
# los pinares no se pisan donde hay un pino (su pie y su copa), en los margenes ni por dentro; en su borde, donde el boceto pone pinar y no
# cae ningun pino, nieve que se pisa (sin muros invisibles; y sin colarse por dentro de un pinar de una altura a otra)
covered = set().union(*(cells(x, y - 2, x + 1, y) for x, y in spots))
rim_p = {(x, y) for x, y in PINES if any((x + a, y + b) not in PINES for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))}
lab, _ = ndimage.label(np.array([[(x, y) in PINES for x in range(W)] for y in range(H)]))
big = {(x, y) for x, y in PINES if (lab == lab[y, x]).sum() >= 80}             # (los pinares grandes, cerrados por dentro; los bosquetes, no)
F.blocked |= {c for c in PINES if c in covered or (c in big and c not in rim_p) or c[0] < MX or c[0] >= W - MX or c[1] < MY or c[1] >= H - MY}

# =============================== ROCAS, TRONCOS Y MONTONCITOS SUELTOS ===============================
# la roca de montana del kit en la de MGS (como en el Canon), las pequenas nevadas de la Cueva y troncos caidos con su nieve, sin cerrar
# ningun paso
BOULDERS = [(21, 47), (37, 45), (66, 47), (29, 38), (45, 35), (10, 22), (37, 21), (49, 15), (32, 8), (47, 7), (24, 56)]
ground_shadow(F, [(x * A - 6, (y + 1) * A - 6, (x + 1) * A + 6, (y + 1) * A + 3) for x, y in BOULDERS])
for x, y in sorted(BOULDERS, key=lambda c: c[1]):
    F.obj.alpha_composite(BOULDER, (x * A + (A - BOULDER.width) // 2, (y + 1) * A - BOULDER.height + 2)); F.blocked.add((x, y)); F.high.add((x, y - 1))
SMALL = [(19, 50), (33, 47), (62, 45), (50, 56), (28, 31), (42, 29), (66, 31), (14, 25), (34, 14), (66, 25), (31, 10), (48, 10)]
for x, y in sorted(SMALL, key=lambda c: c[1]):
    ground_shadow(F, [(x * A - 2, (y + 1) * A - 4, (x + 1) * A + 2, (y + 1) * A + 3)]); small_rock(x, y); F.blocked.add((x, y))
LOGS = [(14, 55, 3), (39, 23, 3), (58, 40, 2)]                                   # (troncos caidos: x, y, largo)
def log(x, y, n):
    X0_, X1_, Yb = x * A + 2, (x + n) * A - 3, (y + 1) * A - 3
    ground_shadow(F, [(X0_ - 2, Yb - 3, X1_ + 4, Yb + 4)])
    for k_, c in enumerate(("#3e3022", "#5e4a33", "#6e5840", "#7a6248", "#6e5840", "#5e4a33", "#4a3a28", "#3e3022", "#33281c")):
        R(X0_, Yb - 9 + k_, X1_, Yb - 8 + k_, c)                                 # (el tronco, redondo: luz arriba)
    for xx in range(X0_ + 4, X1_ - 4, 7): R(xx, Yb - 6 + (xx // 7) % 3, xx + 3, Yb - 5 + (xx // 7) % 3, "#33281c")   # (su corteza)
    F.d.ellipse((X1_ - 4, Yb - 10, X1_ + 3, Yb), fill=C("#b49670")); F.d.ellipse((X1_ - 2, Yb - 8, X1_ + 1, Yb - 3), fill=C("#8c6f4c"))   # el corte
    for xx in range(X0_ + 1, X1_ - 2):                                          # (su nieve, encima, en un canto ondulado)
        hh = 3 + int(1.5 * np.sin(xx / 5.0 + y))
        R(xx, Yb - 9 - hh, xx + 1, Yb - 9, "#eef3f9"); R(xx, Yb - 9 - hh, xx + 1, Yb - 8 - hh, "#ffffff")
    F.blocked |= {(x + i, y) for i in range(n)}
for x, y, n in LOGS: log(x, y, n)
MOUNDS = [(18, 46), (40, 48), (63, 54), (30, 41), (50, 37), (12, 20), (45, 13), (35, 10)]
for x, y in MOUNDS: snow_mound(x, y)

# el pie de la cara de la terraza de abajo del crater, que acaba en la union (unido sin carga encima: crater_blocks.py, antes que este, guarda
# donde), y su sombra en lo alto de la meseta, como el de todas las caras (acantilado.cliff_walls); sobre la cara del risco, no (siguen las dos)
cols = np.array([X for a, b in json.load(open(OUT + "crater_points.json"))["seam_face"] for X in range(max(0, a), min(AW, b)) if not face[0, X]], int)
if len(cols):
    F.G[0, cols] = hexc("#4b5872")
    for k in range(2, 5): F.G[k - 1, cols] = (F.G[k - 1, cols] * (0.84 + 0.035 * k)).astype(np.uint8)

# =============================== LO QUE SE PISA ===============================
SOLID = cells_of("Rbgw")                                                       # (los pinares, arriba: donde hay pino)
for x in range(W):
    for y in range(H):
        if face[y * A:(y + 1) * A, x * A:(x + 1) * A].mean() > 0.35 or side[y * A:(y + 1) * A, x * A:(x + 1) * A].astype(bool).mean() > 0.5: SOLID.add((x, y))
for y0_ in sorted({y for _, y in cells_of("S")} & {0, 10}):                    # (las escaleras talladas en las caras: la del camino a la cima y
    SX = sorted({x for x, y in cells_of("S") if y == y0_})                      #   la de la meseta del manantial), cada una solo en la cara de
    y1_ = max(y for x, y in cells_of("S") if x in SX)                           #   su risco (en su columna hay mas caras, abajo)
    fm = np.zeros_like(face); fm[max(0, y0_ * A - 8):(y1_ + 1) * A] = face[max(0, y0_ * A - 8):(y1_ + 1) * A]
    F.stairs |= carved_stairs(R, fm, SX[0], SX[-1], ROCK[3], ROCK[1], ROCK[2], ROCK[0], rows=3)
# la escalera del corte (el autor): por el risco de arriba, de la explanada a la union, donde sigue la del paso del crater; a sus lados, la
# terraza y su cara acaban en curva contra ella, como las del crater a los lados de su paso
CUT = sorted(c for c in cells_of("c") if K(c[0] - 1, c[1]) in "Rm" or K(c[0] + 1, c[1]) in "Rm")
cut_ = np.zeros_like(face); cut_[:(max(y for _, y in CUT) + 1) * A, min(x for x, _ in CUT) * A:(max(x for x, _ in CUT) + 1) * A] = True
F.stairs |= carved_stairs(R, cut_, min(x for x, _ in CUT), max(x for x, _ in CUT), ROCK[3], ROCK[1], ROCK[2], ROCK[0])
F.blocked |= (SOLID - cells_of("cS")) | (WATER - set(BRIDGE))
F.blocked -= STREAM                                                             # (el arroyo helado: se pisa y se resbala, como el lago)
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
NORTH = sorted(c for c in cells_of("cS") if c[1] == 0)
PTS = {"arrive": ARRIVE, "tunnel": [(x, y - 1) for x, y in ARRIVE], "north": NORTH, "grotto": [(GROTTO[0] + 1, GROTTO[1] - 1), (GROTTO[0] + 2, GROTTO[1] - 1)],
       "tents": [door for _, door in TENTS], "boss": (39, 8), "soldiers": [(28, 47), (40, 33), (56, 38), (46, 20), (52, 54)], "items": [(64, 24), (65, 55), (44, 9)], "lake_item": LAKE_ITEM,
       "ice_rock": ICE_ROCK, "islet_item": (ISLET[2], ISLET[1]),
       "vents": [[(x * A + 8) * 2, (y * A + 4) * 2, 10, 6] for x, y in VENTS] +            # (el vapor: el de las fumarolas y el de la poza,
                [[int(PCX + dx) * 2, int(PCY + dy) * 2, 22, 12] for dx, dy in ((-24, -6), (0, 4), (22, -4))]}   #  fumarolas.rb, en px del juego)
# el salto de la cascada (el autor; cascada_helada.rb, MGIceFall): quien baja resbalando por el arroyo salta del borde del risco al lago y sigue
# resbalando; sus casillas, las de MGIceFall::FALLS; y el puzle del lago, con esa entrada de mas, sigue sin ser facil
FALL_LAND = [(x, LTOP_ + 1) for x in range(FX0 // A, FX1 // A)]
assert (FX0 // A, FX1 // A - 1, max(y for x, y in STREAM if x == FX0 // A), LTOP_ + 1) == (21, 23, 9, 14), "cambia MGIceFall::FALLS"
assert not set(FALL_LAND) & (LAKE_ROCKS | {LAKE_ITEM}), "el salto de la cascada cae en una roca"
ENTRY.extend((c, (0, 1)) for c in FALL_LAND)
FALL_MOVES = solve(SHORE | LAKE_ROCKS | {LAKE_ITEM}, LAKE_ITEM)
assert FALL_MOVES and FALL_MOVES >= 6, f"con el salto de la cascada, el puzle del lago es demasiado facil: {FALL_MOVES}"
up = reach(ARRIVE[0], jump=False)
for kk in ("north", "boss", "soldiers", "items"):
    for c in (PTS[kk] if isinstance(PTS[kk], list) else [PTS[kk]]): assert tuple(c) in up, f"no se llega subiendo a {kk} {c}"
for c in PTS["grotto"]: assert (c[0], c[1] + 1) in up, f"no se llega a la gruta {c}"
assert any((ICE_ROCK[0] + dx, ICE_ROCK[1] + dy) in up for dx, dy in DIRS), "no se llega a la Roca Hielo"
assert any((LAKE_ITEM[0] + dx, LAKE_ITEM[1] + dy) in LAKE for dx, dy in DIRS)
assert all(c in WALK for c in cells(*ISLET)) and any((x + a, y + b) in WATER for x, y in cells(*ISLET) for a, b in DIRS), "al islote no se llega surfeando"
loose = WALK - reach(ARRIVE[0]) - F.ledges - cells(*ISLET)                       # (huecos entre pinos a los que no se llega: no se pisan)
assert len(loose) <= 30, f"casillas sueltas: {sorted(loose)[:30]}"
F.blocked |= loose; WALK -= loose
edge = sorted(c for c in WALK if (c[0] < MX or c[0] >= W - MX or c[1] >= H - MY) and K(*c) not in "cS")   # (arriba, el crater: sin margen)
assert not edge, f"lo que se pisa llega al margen: {edge[:12]}"
n = F.save("laderas", "Akun Island Slopes", WALK)
json.dump(PTS, open(OUT + "laderas_points.json", "w"))
def preview(k=0):                                                               # (con el agua en su fotograma k, la hierba nevada y las flores)
    g_ = F.G.copy(); wm = cmask(WATER); g_[wm] = water_frame({c: F.autos[c][0] for c in WATER}, W, H, k)[..., :3][wm]
    g_ = Image.fromarray(g_).convert("RGBA")
    for (x, y), t in F.grass.items(): g_.alpha_composite(Image.fromarray(t), (x * A, y * A))
    for layer in (F.obj, F.up, F.air, F.front): g_.alpha_composite(layer)
    return autos_top_frame(g_, F, k % 4, 1)
preview().resize((AW * 2, AH * 2), Image.NEAREST).save("work/capturas/laderas_mapa.png")
print(f"laderas: {n} baldosas; {len(WALK)} casillas transitables; {len(spots)} pinos; lago: objeto en {LAKE_ITEM}, {LAKE_MOVES} resbaladas ({FALL_MOVES} saltando la cascada)")
