#!/usr/bin/env python3
"""Isla Akun, piso 5: el crater, la cima (posjuego, isla de Mewtwo; docs/isla_mewtwo.md; boceto aprobado work/planos/crater_plano.py ->
crater_mask.txt, 64x56 con los margenes: 48x44 de lo que se pisa). Por fuera, el volcan nevado (el frio de las laderas); dentro, el calor:
  - el borde, un anillo de risco de basalto (acantilado.cliff_walls, como en las laderas) con su canto nevado, cruzado abajo por el paso al
    que llega el camino de las laderas
  - el suelo del crater: ceniza y roca, con sus grietas
  - el manantial de aguas curativas en medio, redondeado como la terma del bosque (se mete Snake y cura poco a poco: MGHotSpring), y dos
    pozas tibias; su vapor (MGVents)
  - la roca de Mewtwo, al norte, pegada al borde, con su escalera tallada (acantilado.carved_stairs) y su cima de roca, mirando al manantial
  - las fumarolas (nieve.fumarole) con su mancha de azufre, la obsidiana (los cristales de la hoja de cueva de Anil, bw_cave.crystals) y
    rocas sueltas (la roca de montana del kit, en basalto)
  - la grieta al corazon del volcan (el pasadizo del legendario: cerrada por ahora), con el resplandor de la lava
Salida en work/blocks/: tileset, crater_blocks.json, crater_points.json y la vista previa (work/capturas/crater_mapa.png).
Uso: PYTHONPATH=tools/pilfix python3 tools/blocks/crater_blocks.py"""
import sys, json
sys.path.insert(0, "tools/blocks"); sys.path.insert(0, "tools")
import numpy as np
from PIL import Image
from scipy import ndimage
from sotano import Floor, A, OUT, cells
from nieve import SNOW, P, periodic, ramp, ground_shadow, hexc, kit_sprite, BASALT, fumarole, autos_top_frame
from acantilado import cliff_walls, carved_stairs
from orilla import water, water_frame, kit_water
from paintlib import dither_levels
import bw_cave

MASK = [list(l) for l in open("work/planos/crater_mask.txt").read().split("\n") if l]
PD = 5                                                                          # (5 casillas mas por cada lado que el boceto: las terrazas de fuera)
PDB = PD - 2                                                                    # (abajo, 2 menos: la cara de la terraza de abajo acaba en la union
#   con las laderas, sobre su terraza; el autor)
MASK = [["v"] * (len(MASK[0]) + 2 * PD - 1) for _ in range(PD)] + [["v"] * PD + r + ["v"] * (PD - 1) for r in MASK] + \
       [["v"] * (len(MASK[0]) + 2 * PD - 1) for _ in range(PDB)]                  # (una columna menos a la derecha: el ancho, impar,
#                                                                                 con una columna en medio, la de la escalera y Mewtwo: el autor)
H, W = len(MASK), len(MASK[0])
for y in range(H - PDB, H):                                                     # (el camino del paso sigue hasta abajo)
    for x in range(W):
        if MASK[H - PDB - 1][x] == "c": MASK[y][x] = "c"
MX, MY = 8, 6
# el borde, como los riscos de Pokemon (Anil, B/N: el autor): por la cuadricula, con las paredes rectas y las esquinas redondeadas (un
# rectangulo redondeado, en vez del ovalo del boceto, que salia en escalones), en capas de montana como terrazas (el autor: es un crater
# volcanico): la cresta y, por debajo, dos terrazas (t, u), cada una con su cara de roca; dentro, el suelo del crater; fuera, la ladera. La
# roca de Mewtwo: un saliente del borde hacia el manantial (sin hueco detras), con su cima, que se pisa, y su escalera (la del boceto). La
# grieta, en la cara del borde de arriba, a la derecha (en la del este, de lado, no se veria)
def rr(x, y, x0, y0, x1, y1, rad):                                              # (la casilla, dentro del rectangulo redondeado de bordes x0..x1)
    cx, cy = x + 0.5, y + 0.5
    qx, qy = min(max(cx, x0 + rad), x1 - rad), min(max(cy, y0 + rad), y1 - rad)
    return x0 <= cx <= x1 and y0 <= cy <= y1 and (cx - qx) ** 2 + (cy - qy) ** 2 <= rad * rad
CX = 31 + PD                                                                    # (la columna de en medio)
PASO_X = {CX - 1, CX, CX + 1}                                                   # (el camino del paso, de 3, centrado)
for y in range(H):
    for x in range(W):
        k = MASK[y][x]
        if x in PASO_X and y >= 47 + PD: MASK[y][x] = "c"; continue          # (el camino del paso, hasta el suelo del crater)
        if k == "c": k = "."                                                   # (lo del boceto que ya no es el paso)
        inner = rr(x, y, 9 + PD, 7 + PD, 54 + PD, 47 + PD, 6)                    # (2 filas menos abajo: caben las tres capas)
        crest, terrace = rr(x, y, 5 + PD, 3 + PD, 58 + PD, 51 + PD, 8), rr(x, y, 1 + PD, -1 + PD, 62 + PD, 55 + PD, 10)
        terrace2 = rr(x, y, -3 + PD, -5 + PD, 66 + PD, 59 + PD, 12)              # (la tercera capa, en el mismo espacio: el autor)
        if inner: MASK[y][x] = k if k in "afpwor" else "."
        else: MASK[y][x] = "R" if crest else "t" if terrace else "u" if terrace2 else "v"
        if rr(x, y, 27 + PD, 3 + PD, 36 + PD, 16 + PD, 1 if y >= 10 + PD else 2.5) and MASK[y][x] in ".R": MASK[y][x] = "M"   # (de 9: centrada;
        #   abajo, sin recortar sus esquinas: su cara, recta y de una altura: el autor)
MASK = ["".join(l) for l in MASK]
K = lambda x, y: MASK[y][x] if 0 <= x < W and 0 <= y < H else "v"
cells_of = lambda keys: {(x, y) for y in range(H) for x in range(W) if K(x, y) in keys}
F = Floor(W, H); R, C = F.R, F.C
# unido sin carga a las laderas por debajo (tools/crater.rb), su paso sobre el camino de ellas: sus texturas, en la fase de las de ellas
SEAM_DX = 2                                                                     # (las laderas, 2 columnas a la derecha: su escalera, en la x 37-39,
F.phase = (SEAM_DX * A, -H * A)                                                 #   bajo el paso, 35-37)
AW, AH = F.AW, F.AH
yy, xx = np.mgrid[0:AH, 0:AW]
def cmask(cs):
    m = np.zeros((AH, AW), bool)
    for x, y in cs: m[y * A:(y + 1) * A, x * A:(x + 1) * A] = True
    return m

# =============================== EL SUELO: ceniza dentro, nieve fuera ===============================
# los materiales, con bordes suaves e irregulares (el autor: nada de rayas rectas por la cuadricula entre dos texturas): la ceniza sigue la
# misma curva que las paredes (lo bajo de cliff_walls) dentro del crater; fuera y en lo alto, la nieve; el camino del paso, nieve pisada
ASH = ramp("#5c5450", "#675f5a", "#736a64", "#7e746d")[dither_levels(0.2 + periodic(P, 31, ((12, 1.0), (4, 0.3))) * 0.6, 4, 0.35)].copy()
HIGH = cells_of("RMme")                                                        # (lo alto: la cresta y la roca de Mewtwo; por debajo, la terraza; por
TERRACE, TERRACE2 = cells_of("t"), cells_of("u")                               #   fuera, la ladera del volcan, nevada, con algun pino)
noise = lambda seed, sig: np.tile(periodic(64, seed, ((sig, 1.0),)), (AH // 64 + 1, AW // 64 + 1))[:AH, :AW]
nz = noise(47, 3)
def valley_of(high, keys):                                                      # (lo bajo de un paso de las paredes: lo que no es high, en curva)
    low = cmask({(x, y) for y in range(H) for x in range(W) if (x, y) not in high})
    return (ndimage.gaussian_filter(low.astype(float), 7.0) + (nz - 0.5) * 0.08 > 0.5) | cmask(cells_of(keys))
valley_u = valley_of(HIGH | TERRACE | TERRACE2, ".cwapforv")                    # (la terraza de abajo y la ladera)
valley_t = valley_of(HIGH | TERRACE, ".cwapforvu")                              # (la de en medio)
valley = valley_of(HIGH, ".cwapforvtu")                                         # (la cresta: las terrazas y el crater, abajo)
# el paso por las capas (el autor: cada una con su esquina redondeada, como la de arriba): en cada pasada, el paso por las capas de encima no
# cuenta (es de ellas), asi que sus paredes de los lados empiezan arriba de su capa, con su canto redondeado; y cada pasada solo pinta lo suyo
CX0 = min(x for x, _ in cells_of("c"))
band_of = lambda y: K(CX0 - 1, y)                                               # (la capa por la que va el paso en esa fila)
C_UP = {"u": {c for c in cells_of("c") if band_of(c[1]) in "RMt"}, "t": {c for c in cells_of("c") if band_of(c[1]) in "RM"}}
valley_t_full = valley_t.copy()                                                # (con el paso entero: sus paredes de los lados, seguidas)
valley_u &= ~cmask(C_UP["u"]); valley_t &= ~cmask(C_UP["t"])
ZONE_T = cmask(TERRACE | {c for c in cells_of("c") if band_of(c[1]) == "t"})
ZONE_R = cmask(HIGH | {c for c in cells_of("c") if band_of(c[1]) in "RM"})
FLOOR_ = cells_of(".wapfor")                                                    # (la ceniza llega al pie de la roca de Mewtwo y de la
ALTAR_ = {c for c in cells_of("M") if c[1] >= 7 + PD}                           #   pared del norte, sin manchas de nieve)
WALL_IN = ALTAR_ | {c for c in cells_of("R") if c[1] <= 7 + PD and any((c[0] + dx, c[1] + 1) in FLOOR_ for dx in (-1, 0, 1))}
inside = (ndimage.gaussian_filter(cmask(FLOOR_ | WALL_IN).astype(float), 7.0) + (noise(48, 4) - 0.5) * 0.6 > 0.5) & valley
mx_, my_ = (min(x for x, _ in cells_of("c")) + max(x for x, _ in cells_of("c")) + 1) / 2 * A, (min(y for _, y in cells_of("c")) + 1.5) * A
tongue = ((xx - mx_) / (3.4 * A)) ** 2 + ((yy - my_) / (2.6 * A)) ** 2 + (noise(51, 3) - 0.5) * 0.9 < 1   # (la nieve pisada que entra por el paso)
inside &= ~tongue
F.G[:] = F.tiled(SNOW); F.G[inside] = F.tiled(ASH)[inside]
path = (ndimage.gaussian_filter(cmask(cells_of("c")).astype(float), 4.0) + (noise(49, 3) - 0.5) * 0.4 > 0.55) & ~inside
k = ndimage.gaussian_filter(path.astype(float), 1.5)[..., None] * 0.3          # (pisada, como el camino de las laderas)
k *= np.clip((H * A - yy) / (4 * A), 0, 1)[..., None]                          # (y se pierde al llegar abajo: sigue la nieve de las laderas)
F.G[:] = (F.G * (1 - k) + np.array(hexc("#aeb8c8")) * k).astype(np.uint8)
r = np.random.default_rng(141)
for _ in range(26):                                                            # (las grietas de la ceniza: finas y quebradas)
    x0, y0 = r.integers(10 * A, (W - 10) * A), r.integers(8 * A, (H - 8) * A)
    if not ndimage.binary_erosion(inside, iterations=8)[y0, x0] or not cmask(cells_of("."))[y0, x0]: continue
    pts = [(x0, y0)]
    for _ in range(int(r.integers(3, 6))): pts.append((pts[-1][0] + int(r.integers(-9, 10)), pts[-1][1] + int(r.integers(-3, 4))))
    F.d.line(pts, fill=C("#4b4440"))
G0 = F.G.copy()
# =============================== EL BORDE Y LA ROCA DE MEWTWO ===============================
# el canto de detras de las terrazas, sin los arcos sueltos de sus esquinas (cliff_walls, clip_lip); no junto al paso, cuyas esquinas ya van
# a mano (mas abajo)
CLIP = ~cmask({(x + dx, y + dy) for x, y in cells_of("c") for dx in range(-3, 4) for dy in range(-3, 4)})
PADV = 3 * A + 8                                                                # (la de abajo, con lo bajo de debajo del borde, fuera del mapa: su
Gu = np.concatenate([G0, G0[-PADV:]], 0)                                        #   cara, hasta el borde; lo de fuera se tira)
low_u = np.concatenate([cmask({(x, y) for y in range(H) for x in range(W) if (x, y) not in HIGH | TERRACE | TERRACE2}), np.ones((PADV, AW), bool)])
vu = (ndimage.gaussian_filter(low_u.astype(float), 7.0) + (np.concatenate([nz, nz[:PADV]]) - 0.5) * 0.08 > 0.5) | \
     np.concatenate([cmask(cells_of(".cwapforv")), np.ones((PADV, AW), bool)])  # (lo bajo de fuera, en curva como lo de dentro: la esquina de la
vu_full = vu.copy(); vu[:AH] &= ~cmask(C_UP["u"])                                #   cara con el paso, redondeada)
PASO_COLS = sorted({x for x, _ in cells_of("c")})                               # (y bajo la union, las paredes del paso siguen rectas hasta
pill_ = np.zeros((AH + PADV, AW), bool)                                         #   el borde, sin abrirse en curva: las del corte de la
for x_ in (PASO_COLS[0] - 2, PASO_COLS[0] - 1, PASO_COLS[-1] + 1, PASO_COLS[-1] + 2): pill_[AH:, x_ * A:(x_ + 1) * A] = True   # escalera de
vu_full = ((ndimage.gaussian_filter((low_u & ~pill_).astype(float), 7.0) + (np.concatenate([nz, nz[:PADV]]) - 0.5) * 0.08 > 0.5) |   # las laderas
           np.concatenate([cmask(cells_of(".cwapforv")), np.ones((PADV, AW), bool)])) & ~pill_   # las siguen, de una pieza: el autor)
CLIP_PAD = np.concatenate([CLIP, np.ones((PADV, AW), bool)])
face_u, side_u = cliff_walls(Gu, vu, BASALT, seed=143, clip_lip=CLIP_PAD)    # (de la mas baja a la
Gu = Gu[:AH]; face_u, side_u = face_u[:AH], side_u[:AH]                         #   mas alta: las terrazas y la cresta)
Gt = G0.copy(); face_t, side_t = cliff_walls(Gt, valley_t, BASALT, seed=142, clip_lip=CLIP)
Gc = G0.copy(); face, side = cliff_walls(Gc, valley, BASALT, seed=141, clip_lip=CLIP)
G = G0.copy()                                                                   # (cada pasada, solo en su capa y debajo: no en las de encima)
for Gp_, keep in ((Gu, ~(ZONE_T | ZONE_R)), (Gt, ~ZONE_R), (Gc, np.ones((AH, AW), bool))):
    m = keep & (Gp_ != G0).any(2); G[m] = Gp_[m]
face_u &= ~(ZONE_T | ZONE_R); side_u = np.where(ZONE_T | ZONE_R, 0, side_u); face_t &= ~ZONE_R; side_t = np.where(ZONE_R, 0, side_t)
# las paredes de los lados del paso, seguidas de arriba abajo con su borde (como estaban: el autor): las de las tres pasadas con el paso entero
Gk = np.concatenate([G0, G0[-PADV:]], 0); fk_u, sk_u = cliff_walls(Gk, vu_full, BASALT, seed=143, clip_lip=CLIP_PAD); Gk = Gk[:AH].copy()
fk_t, sk_t = cliff_walls(Gk, valley_t_full, BASALT, seed=142, clip_lip=CLIP); fk, sk = cliff_walls(Gk, valley, BASALT, seed=141, clip_lip=CLIP)
near_c = ndimage.binary_dilation(cmask(cells_of("c")), structure=np.ones((1, 2 * A + 1), bool))
RIMS_ = [np.array(hexc(c_)[:3]) for c_ in ("#eef3f9", "#c3cddb")]            # (el color del canto de cliff_walls)
is_rim = lambda g: (g == RIMS_[0]).all(2) | (g == RIMS_[1]).all(2)
strip = near_c & ((sk_u[:AH] > 0) | (sk_t > 0) | (sk > 0)) & ~is_rim(Gk); G[strip] = Gk[strip]   # (sin el canto de la cresta, que en la
#   boca del paso queda pintado encima de ellas)
face, side = face | face_t | face_u, np.maximum(np.maximum(side, side_t), side_u)
side = np.where(strip, np.maximum(np.maximum(sk_u[:AH], sk_t), sk), side)
wall_ = face | side.astype(bool)                                                 # (en el suelo del paso, nada de cantos sueltos: lo que no esta
lum_ = lambda g: g.astype(float) @ [0.3, 0.59, 0.11]                            # (el pie de la cara de encima de cada cornisa y su sombra, rectos hasta
foot_ = near_c & ~wall_ & (lum_(Gk) < lum_(G0) - 4) & ~is_rim(Gk); G[foot_] = Gk[foot_]   #  la pared del paso, como estaban: al redondear la
#   esquina de cada capa, el pie de la de encima se cortaba antes de llegar)
dw_ = ndimage.distance_transform_edt(~wall_); cm_ = cmask(cells_of("c")) & ~wall_   #   pegado a sus paredes; lo pegado, como estaba)
G[cm_ & (dw_ > 2)] = G0[cm_ & (dw_ > 2)]; G[cm_ & (dw_ <= 2)] = Gk[cm_ & (dw_ <= 2)]
rim_ = is_rim(G)                                                                # (y el canto de la cresta que se curva sobre la nieve pisada de la
#                                                                                 boca: con nieve a los dos lados, quedaba suelto, como un halo)
XC = (CX0 * 2 + 3) * A // 2                                                      # (entre las paredes de los lados del paso, en cada fila: su suelo)
lr_ = None
for y_ in range(AH - 1, -1, -1):                                                # (de abajo arriba: encima de donde empiezan, los de su fila de abajo,
    l_, r_ = np.nonzero(strip[y_, :XC])[0], np.nonzero(strip[y_, XC:])[0]        #  unas filas: la punta del canto sobre el paso)
    if len(l_) and len(r_): lr_, top_ = (l_.max() + 1, XC + r_.min()), y_
    elif lr_ is None or top_ - y_ > A // 2: continue
    m_ = np.zeros(AW, bool); m_[lr_[0]:lr_[1]] = True; m_ &= rim_[y_]
    G[y_, m_] = G0[y_, m_]
# las dos esquinas de la boca del paso (el autor): el canto de arriba de la cresta acaba donde empieza la curva de nieve de su cornisa, cerrado
# con ella, sin seguir recto por encima de la pared del lado; lo que tapaba, como lo de debajo (la roca de la pared o la nieve del paso)
CY0 = min(y for x, y in cells_of("c") if band_of(y) in "RM") * A
rim_ = is_rim(G)
YL = max(range(CY0 - 3, CY0 + 4), key=lambda y_: rim_[y_, XC - 3 * A:XC + 3 * A].sum())   # (la fila del canto de arriba)
for lo_, hi_, pick in ((XC - 3 * A, XC, max), (XC, XC + 3 * A, min)):
    xs_ = [x_ for x_ in range(lo_, hi_) if rim_[YL + 2, x_]]                   # (donde empieza la curva, en la fila de debajo del canto)
    if not xs_: continue
    xc_ = pick(xs_); rng_ = range(xc_ + 1, hi_) if pick is max else range(lo_, xc_)
    for x_ in rng_:                                                             # (la fila de debajo del canto, hacia arriba, sin moverla: la
        src_ = G[YL + 2, x_].astype(float)                                       #  pared, con su borde de arriba en un tono mas oscuro de ella)
        rock_ = not (src_ @ [0.3, 0.59, 0.11] > 150)
        if rim_[YL + 1, x_]: G[YL + 1, x_] = src_.astype(np.uint8)
        if rim_[YL, x_]: G[YL, x_] = (src_ * (0.8 if rock_ else 1.0)).astype(np.uint8)
    # y la esquina, redondeada (el autor): un cuarto de circulo de radio RC del canto de arriba al borde de la cornisa (donde mas sale, en
    # sus filas de debajo), con el canto en sus dos tonos como el resto; por fuera, la roca de la pared; por dentro, la nieve de la cornisa
    RC, W_, w_ = 5, np.array(hexc("#eef3f9")), np.array(hexc("#c3cddb"))
    side_ = [x_ for y_ in range(YL + 2, YL + 11) for x_ in range(lo_, hi_) if rim_[y_, x_]]
    if not side_: continue
    xs2 = max(side_) if pick is max else min(side_)                             # (el borde de la cornisa)
    sgn = 1 if pick is max else -1
    cx_, cy_ = xs2 - sgn * RC + 0.5, YL + RC + 0.5                              # (el centro del circulo, en px)
    snow_ = G[YL + RC, int(cx_) - sgn * 8].copy()                                # (la nieve de la cornisa, de mas adentro)
    for y_ in range(YL, YL + RC + 1):
        for x_ in range(int(cx_), xs2 + sgn, sgn):
            d_ = np.hypot(x_ + 0.5 - cx_, y_ + 0.5 - cy_)
            if d_ > RC:                                                           # (fuera: la roca de la pared, la de su lado)
                if G[y_, x_].astype(float) @ [0.3, 0.59, 0.11] > 150: G[y_, x_] = G[y_, x_ + sgn * 3]
            elif d_ > RC - 1: G[y_, x_] = W_
            elif d_ > RC - 2 and y_ <= YL + 2: G[y_, x_] = w_                     # (su tono de dentro, solo al doblar: el borde no lo lleva)
            else: G[y_, x_] = G[y_, x_ - sgn * 6] if y_ > YL + 1 else snow_
    # y lo alto de la pared, por el lado del paso, tambien en curva (no en escalon: arriba era mas estrecha y se ensanchaba de golpe)
    RT = 4
    rock_at = lambda y_, x_: G[y_, x_].astype(float) @ [0.3, 0.59, 0.11] < 150
    win = range(xs2 + sgn, XC, sgn)                                             # (de la cornisa hacia el paso)
    edge_ = lambda y_: [x_ for x_ in win if rock_at(y_, x_)]
    e0 = edge_(YL + RT)
    if not e0: continue
    e0 = max(e0) if sgn > 0 else min(e0)                                        # (su borde donde ya es ancha)
    for y_ in range(YL, YL + RT):
        tgt = int(round(e0 - sgn * RT + sgn * np.sqrt(max(0, RT * RT - (YL + RT - y_ - 0.5) ** 2))))   # (el borde, en cuarto de circulo,
        #                                                                         por el centro de cada pixel: baja 2, 1, 0...)
        for x_ in win:
            beyond = (x_ - tgt) * sgn > 0
            if beyond and rock_at(y_, x_): G[y_, x_] = G0[y_, x_]                # (lo que sobra: el suelo del paso)
            elif not beyond and not rock_at(y_, x_) and (x_ - xs2) * sgn > 2: G[y_, x_] = G[y_, x_ - sgn * 3]   # (lo que falta: su roca)
# el margen sin roca de las tiras de los lados de la roca de Mewtwo: el suelo de al lado, la ceniza, con el pie de la pared de encima y
# su sombra (no la nieve de debajo de la roca, que quedaba como una raya clara a su pie)
bare_ = (side > 0) & (G == G0).all(2) & cmask(ALTAR_)
G[bare_] = F.tiled(ASH)[bare_]
ft_ = bare_ & np.roll(face, 1, 0); G[ft_] = hexc("#4b5872")
for k_ in range(1, 5):
    sh_ = bare_ & np.roll(face, k_, 0) & ~ft_; G[sh_] = (G[sh_] * (0.84 + 0.035 * k_)).astype(np.uint8)
# la orilla de la meseta de la izquierda de las laderas (unidas debajo, 2 columnas a la derecha): su pared del lado sigue por la ladera de
# fuera hasta la terraza de abajo (el autor: chocaba con un pino), con el pinar, mas bajo, a su izquierda; la misma tira, con su canto
MESETA_X = 8 - SEAM_DX                                                          # (la columna donde empieza la meseta)
fv_ = np.zeros((AH, AW), bool); fv_[:, :MESETA_X * A] = True
Gm_ = G.copy(); cliff_walls(Gm_, fv_, BASALT, seed=74)
om_ = (Gm_ != G).any(2) & cmask({(x, y) for x in (MESETA_X, MESETA_X + 1) for y in range(H - 8, H) if K(x, y) == "v"})
G[om_] = Gm_[om_]
F.G[:] = G
# la escalera del paso (el autor): de lo alto del paso hasta la union, donde sigue la del corte de las laderas, todo seguido; sus peldanos,
# a la par de los de ella (empiezan 2 px por encima de su borde, cada 6: aqui, 2 px por encima de lo alto del paso, que cae en la misma fase)
st_ = np.zeros((AH, AW), bool); st_[min(y for _, y in cells_of("c")) * A:, PASO_COLS[0] * A:(PASO_COLS[-1] + 1) * A] = True
assert (min(y for _, y in cells_of("c")) * A - 2 - (AH - 2)) % 6 == 0, "los peldanos no casan con los de las laderas"
F.stairs |= carved_stairs(R, st_, PASO_COLS[0], PASO_COLS[-1], BASALT[3], BASALT[1], BASALT[2], BASALT[0])
if "--debug" in sys.argv:                                                       # (depuracion: lo pintado sobre el suelo del paso, en rojo)
    d_ = (G != G0).any(2) & ~wall_ & ndimage.binary_dilation(cmask(cells_of("c")), iterations=24)
    dbg = G.copy(); dbg[d_] = (255, 0, 0); Image.fromarray(dbg).save("/tmp/claude-1000/-home-albertooishii-Documentos-Pok-mon-Metal-Gear/7eb1f1ad-8f72-4ab1-89d6-4793dc603449/scratchpad/dbg.png")
# la cima de la roca de Mewtwo: roca lisa de basalto (el calor del crater), con la nieve que entra por detras, desde la cresta, con un borde
# irregular y su canto claro (como nieve posada sobre la roca)
is_wall = lambda x, y: face[y * A:(y + 1) * A, x * A:(x + 1) * A].mean() > 0.2 or side[y * A:(y + 1) * A, x * A:(x + 1) * A].astype(bool).mean() > 0.3
ROCKTOP = {(x, y) for x, y in cells_of("Mm") if not is_wall(x, y)}              # (lo alto de la roca que no es pared; se pisa, menos lo del
CIMA = {(x, y) for x, y in ROCKTOP if y >= MY + 1}                               #   margen)
SUBE = 1                                                                         # (filas que sube el borde de la nieve, con el mismo dibujo)
vy = np.clip((yy - (6.5 - SUBE + PD) * A) / (3.5 * A), 0, 1)                        # (hacia atras, la nieve)
walls = face.astype(bool) | side.astype(bool)
cm = (vy + (np.roll(noise(50, 7), -SUBE * A, axis=0) - 0.5) * 0.5 > 0.35) & cmask(cells_of("Mm")) & ~walls   # (hasta sus paredes: sin esquinas de nieve)
cm = ndimage.binary_closing(ndimage.binary_opening(cm, np.ones((5, 5), bool)), np.ones((5, 5), bool)) & cmask(cells_of("Mm")) & ~walls
lab_, n__ = ndimage.label(~cm & cmask(cells_of("Mm")) & ~walls)                  # (sin motas sueltas de nieve dentro de la roca)
for k_ in range(1, n__ + 1):
    if (lab_ == k_).sum() < 120: cm |= lab_ == k_
lab_, n__ = ndimage.label(cm)                                                    # (ni motas sueltas de roca en la nieve)
for k_ in range(1, n__ + 1):
    if (lab_ == k_).sum() < 120: cm &= lab_ != k_
top = ramp("#544e4c", "#5e5754", "#685f5b", "#746c66")[dither_levels(0.25 + periodic(P, 33, ((6, 1.0), (2, 0.3))) * 0.5, 4, 0.35)]
F.G[cm] = F.tiled(top)[cm]
rim_ = cm & ~ndimage.binary_erosion(cm, iterations=1) & ndimage.binary_dilation(cmask(ROCKTOP) & ~cm & ~walls, iterations=1)
F.G[rim_] = hexc("#dfe6ef")
rc_ = np.random.default_rng(10)                                                  # (sus grietas, finas y quebradas, como las del suelo)
for _ in range(60):
    x0, y0 = int(rc_.integers(0, AW)), int(rc_.integers(0, AH))
    if not ndimage.binary_erosion(cm, iterations=6)[y0, x0]: continue
    pts = [(x0, y0)]
    for _ in range(int(rc_.integers(2, 5))): pts.append((pts[-1][0] + int(rc_.integers(-8, 9)), pts[-1][1] + int(rc_.integers(-3, 4))))
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        for t in np.linspace(0, 1, 12):
            px_, py_ = int(round(ax + (bx - ax) * t)), int(round(ay + (by - ay) * t))
            if cm[py_, px_]: F.G[py_, px_] = hexc("#3d3837")
STAIRS = (CX - 1, CX + 1)                                                       # (de 3, centrada bajo Mewtwo: el autor)
F.stairs |= carved_stairs(R, face & (yy < (17 + PD) * A), *STAIRS, "#7a716b", "#3d3837", "#544e4c", "#262327")   # (solo la cara de la roca)

# =============================== EL MANANTIAL Y LAS POZAS TIBIAS ===============================
# el agua de B/N en los azules de MGS, la de la terma del bosque: se mete Snake (Puddle, sin bloquear) y cura poco a poco donde humea
HOT = kit_water("Sea without shore", "Manantial MGS", ("#3f7f8c", "#5f9ea8", "#7fb8bf", "#9fcfd3", "#c3e3e5"))   # (agua clara, poco honda)
SPRING = (CX + 0.5, 30.0 + PD, 10.5 * A, 6.6 * A)                             # (centrado, bajo la roca; 4 mas abajo: sitio para la unidad)                                     # (centro en casillas; radios en px)
POOLS = [(12.2 + PD, 23.4 + PD, 34, 24), (44.2 + PD, 40.4 + PD, 38, 24)]
wet_px = np.zeros((AH, AW), bool)
for cx, cy, rx, ry in [SPRING] + POOLS:                                       # (redondeadas pero irregulares, como la terma)
    th = np.arctan2((yy - cy * A) / ry, (xx - cx * A) / rx)
    wet_px |= ((xx - cx * A) / rx) ** 2 + ((yy - cy * A) / ry) ** 2 < (1 + 0.07 * np.sin(3 * th + 1.3) + 0.04 * np.sin(5 * th + 0.4)) ** 2
WATER = water(F, wet_px, F.G.copy(), HOT, wet=lambda t: t * [0.7, 0.68, 0.66], foam=("#d8e4e4", "#b4cccc"), deep=False)   # (poco hondo)
F.autos.update({c: (HOT, (0, 0, 16)) for c in WATER})                          # (se pisa: charco, con el agua por el pecho)

# =============================== EL AZUFRE Y LAS FUMAROLAS ===============================
sul = ndimage.gaussian_filter(cmask(cells_of("af")).astype(float), 6.0) + (nz - 0.5) * 0.3
k = np.clip((sul - 0.35) / 0.3, 0, 1) * 0.55
spk = r.random((AH, AW))
F.G[:] = (F.G * (1 - k[..., None]) + np.array(hexc("#a89a5c")) * k[..., None]).astype(np.uint8)
F.G[(k > 0.3) & (spk > 0.93)] = hexc("#c8bb78"); F.G[(k > 0.3) & (spk < 0.04)] = hexc("#6e6440")
VENTS = sorted(cells_of("f")) + [(41 + PD, 38 + PD), (22 + PD, 12 + PD)]                            # (y dos sueltas, sin azufre)
for x, y in VENTS: fumarole(F, x, y)

# =============================== LA GRIETA ===============================
# en la cara del borde del noreste, donde estaba la raja al corazon del volcan: la cara lisa, y ahi la grieta a la guarida de Zapdos (un
# evento: tools/grietas.rb), con los pies en el suelo de delante
GX = 45 + PD                                                                         # (su columna)
fy = np.nonzero(face[:H // 2 * A, GX * A + 8])[0]; FB = int(fy.max())                # (el pie de la cara de dentro, la de arriba)
GRIETA = (GX, FB // A + 1)

# =============================== OBSIDIANA Y ROCAS ===============================
OBS = np.array([(12, 9, 18), (24, 18, 34), (40, 34, 58), (72, 66, 102), (150, 146, 186)], float)   # (la de los tuneles de lava)
CRYSTAL = bw_cave.crystals(OBS)
lab, n_ = ndimage.label(np.array([[(x, y) in cells_of("o") for x in range(W)] for y in range(H)]))
for k_ in range(1, n_ + 1):
    g_ = sorted((x, y) for y in range(H) for x in range(W) if lab[y, x] == k_)
    xs, ys = [c[0] for c in g_], [c[1] for c in g_]; w_, h_ = max(xs) - min(xs) + 1, max(ys) - min(ys) + 1
    parts = [("grande", min(xs), max(ys))] if (w_, h_) == (2, 2) else [("pequeno", x, y) for x, y in g_]
    for kind, x, y in parts:
        im = CRYSTAL[kind]; wc = im.width // A
        ground_shadow(F, [(x * A - 2, (y + 1) * A - 4, (x + wc) * A + 2, (y + 1) * A + 3)])
        F.obj.alpha_composite(im, (x * A, (y + 1) * A - im.height)); F.blocked |= {(x + i, y) for i in range(wc)}
        for j in range(1, (im.height + A - 1) // A):
            for i in range(wc): F.pri[(x + i, y - j)] = max(F.pri.get((x + i, y - j), 0), j)
BIG = kit_sprite((128, 6300, 192, 6368), BASALT)
ROCKS = sorted(cells_of("r"), key=lambda c: c[1])
ground_shadow(F, [(x * A - 6, (y + 1) * A - 6, (x + 1) * A + 6, (y + 1) * A + 3) for x, y in ROCKS])
for x, y in ROCKS:
    F.obj.alpha_composite(BIG, (x * A + (A - BIG.width) // 2, (y + 1) * A - BIG.height + 2)); F.blocked.add((x, y)); F.high.add((x, y - 1))

# =============================== POR FUERA: LA TERRAZA Y LA LADERA ===============================
# un volcan dormido (el autor): por fuera, algun pino nevado suelto en la terraza y en la ladera, y rocas nevadas en lo alto de la cresta y de la
# terraza; lejos de sus paredes, del paso y unos de otros
from pino import pine
import random
qp = random.Random(141)
near_c = {(x + a, y + b) for x, y in cells_of("c") for a in (-2, -1, 0, 1, 2) for b in (-1, 0)}
near_c |= {(x + a, y) for x, _ in cells_of("c") for a in (-2, -1, 0, 1, 2) for y in range(H, H + 4)}   # (y los de fuera del mapa, debajo)
walls_ = (face | side.astype(bool))
clear = lambda x, y, w, up: not walls_[max(0, (y - up) * A):(y + 2) * A, max(0, x * A - 6):min(AW, (x + w) * A + 6)].any()
OUTSIDE = cells_of("tuv")
spots = []
for y in range(0, H + 2, 2):
    for x in range(-1, W, 2):
        x_ = x + qp.randint(0, 1)
        if all((c in OUTSIDE or c[1] >= H or not 0 <= c[0] < W) and c not in near_c for c in ((x_, y), (x_ + 1, y))) and clear(x_, min(y, H - 1), 2, 3) \
           and all(abs(x_ - a) + abs(y - b) > 4 for a, b in spots) and qp.random() < (0.22 if (x_, y) in TERRACE | TERRACE2 else 0.4):
            spots.append((x_, y))
# y encima del pinar de las laderas (unidas sin carga debajo, 2 columnas a la derecha): el pinar sigue por aqui, sin cortarse en la union
# (el autor); el borde de su meseta sale de debajo de los pinos
for y_ in (H - 5, H - 3, H - 1):
    for x_ in range((y_ // 2) % 2, 7, 2):
        if clear(x_, y_, 2, 3) and all(abs(x_ - a) + abs(y_ - b) > 2 for a, b in spots): spots.append((x_, y_))
spots += [(3, H)]                                                               # (y uno con el pie bajo la union, junto al borde de la meseta:
#   aqui, su copa; sin tapar la orilla de la meseta, que sube hasta la terraza)
for x, y in sorted(spots, key=lambda c: c[1]): pine(F, x, y)
SNOWROCK = kit_sprite((128, 6300, 192, 6368))                                  # (la roca de montana del kit, en la de MGS, con su nieve)
TOPROCKS = [c for c in sorted(cells_of("Rtu")) if clear(c[0], c[1], 1, 2) and c not in near_c and all(abs(c[0] - px) + abs(c[1] - py) > 3 for px, py in spots)]
qp.shuffle(TOPROCKS); TOPROCKS, kept = TOPROCKS, []
for c in TOPROCKS:
    if len(kept) < 14 and all(abs(c[0] - a) + abs(c[1] - b) > 5 for a, b in kept): kept.append(c)
TOPROCKS = sorted(kept, key=lambda c: c[1])
ground_shadow(F, [(x * A - 6, (y + 1) * A - 6, (x + 1) * A + 6, (y + 1) * A + 3) for x, y in TOPROCKS])
for x, y in TOPROCKS: F.obj.alpha_composite(SNOWROCK, (x * A + (A - SNOWROCK.width) // 2, (y + 1) * A - SNOWROCK.height + 2))

# piedras pequenas de basalto por el suelo y rocas caidas al pie de las paredes (la roca de montana pequena del kit)
SMALL = kit_sprite((128, 6368, 160, 6400), BASALT)
PEBBLES = [(x + PD, y + PD) for x, y in ((17, 27), (26, 19), (38, 19), (47, 28), (35, 44), (19, 46), (51, 46), (12, 41), (52, 19), (24, 9), (45, 10), (11, 11), (53, 37))]
ground_shadow(F, [(x * A - 2, (y + 1) * A - 4, (x + 1) * A + 2, (y + 1) * A + 3) for x, y in PEBBLES])
for x, y in PEBBLES:
    F.obj.alpha_composite(SMALL, (x * A + (A - SMALL.width) // 2, (y + 1) * A - SMALL.height + 1)); F.blocked.add((x, y))

# =============================== LO QUE SE PISA ===============================
SOLID = HIGH - CIMA - F.stairs
for x in range(W):
    for y in range(H):
        if face[y * A:(y + 1) * A, x * A:(x + 1) * A].mean() > 0.35 or side[y * A:(y + 1) * A, x * A:(x + 1) * A].astype(bool).mean() > 0.5: SOLID.add((x, y))
F.blocked |= (SOLID - cells_of("c") - F.stairs) | cells_of("vtu")             # (por fuera, las terrazas y la ladera: decorado)
WALK = {(x, y) for x in range(W) for y in range(H)} - F.blocked
PASO = sorted(c for c in cells_of("c") if c[1] == H - 1)
ARRIVE = [(x, H - 7) for x, _ in PASO]
seen, todo = set(), [ARRIVE[0]]
while todo:
    c = todo.pop()
    if c in seen or c not in WALK: continue
    seen.add(c); todo += [(c[0] + dx, c[1] + dy) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))]
MEWTWO = (CX, 8 + PD)                                                            # (al fondo de su roca, sobre la nieve: el autor)
PTS = {"arrive": ARRIVE, "south": PASO, "mewtwo": MEWTWO, "grieta": [GRIETA], "items": [(14 + PD, 21 + PD), (46 + PD, 42 + PD), (40 + PD, 11 + PD)],
       "dittos": [(27 + PD, 24 + PD), (33 + PD, 22 + PD), (37 + PD, 24 + PD)],                                                              # (el corro, junto al manantial)
       "cima_entry": [min(x for x, _ in CIMA), max(x for x, _ in CIMA), min(y for _, y in F.stairs) - 1],    # (lo alto de la escalera)
       "vents": [[(x * A + 8) * 2, (y * A + 4) * 2, 10, 6] for x, y in VENTS] +                                # (el vapor: fumarolas.rb, en px
                [[cx * A * 2, cy * A * 2, rx * 2, ry * 2] for cx, cy, rx, ry in [SPRING] + POOLS]}            #  del juego; cura donde humea)
for k_, v in PTS.items():
    if k_ in ("vents", "south", "cima_entry"): continue
    for c in (v if isinstance(v, list) else [v]): assert tuple(c) in seen, f"no se llega a {k_} {c}"
loose = WALK - seen
assert len(loose) <= 12, f"casillas sueltas: {sorted(loose)[:20]}"
F.blocked |= loose; WALK -= loose
edge_ = sorted(c for c in WALK if (c[0] < MX or c[0] >= W - MX or c[1] < MY) and K(*c) != "c")   # (abajo, las laderas: sin margen)
assert not edge_, f"lo que se pisa llega al margen: {edge_[:12]}"
n = F.save("crater", "Akun Island Crater", WALK)
FB = face[AH - 1]                                                               # (donde la cara de la terraza de abajo llega a la union: alli, en lo
PTS["seam_face"] = [[int(a) + SEAM_DX * A, int(b) + SEAM_DX * A] for a, b in    #   alto del risco de las laderas, su pie: laderas_blocks.py; px de
                    zip(np.nonzero(np.diff(np.r_[0, FB.astype(int)]) == 1)[0], np.nonzero(np.diff(np.r_[FB.astype(int), 0]) == -1)[0] + 1)]   # arte)
json.dump(PTS, open(OUT + "crater_points.json", "w"))
def preview(k=0):                                                               # (con el agua en su fotograma k)
    g = F.G.copy(); wm = cmask(WATER); g[wm] = water_frame({c: F.autos[c][0] for c in WATER}, W, H, k)[..., :3][wm]
    g = Image.fromarray(g).convert("RGBA")
    for layer in (F.obj, F.up, F.air, F.front): g.alpha_composite(layer)
    return g
preview().resize((AW * 2, AH * 2), Image.NEAREST).save("work/capturas/crater_mapa.png")
print(f"crater: {n} baldosas; {len(WALK)} casillas transitables")
