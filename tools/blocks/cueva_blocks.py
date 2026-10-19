#!/usr/bin/env python3
"""La Cueva (MGS1, cap. 13), con las piezas de cueva del kit Essentials-BW (Graphics/Tilesets/Caves.png: la roca gris verdosa, su
tierra, el hielo, la escalera de piedra, rocas y estalagmitas), en los colores apagados de Shadow Moses; aprendido de las cuevas de
Pokemon (Añil): paredes gruesas de roca con su cara, suelo con manchas, alturas, decoracion y nada de cambios bruscos de textura.
Plano aprobado: work/planos/cueva_plano.py (cueva_mask.txt).
  - roca: franja de 2-3 casillas alrededor del suelo, con su tapa, canto y costados, y su cara de dos filas hacia el suelo; mas alla, negro
  - plataforma alta (a): borde de roca baja con su cara; se sube por la escalera de piedra y se baja saltando por el sur
  - el lago helado con su orilla escarchada, el cemento de la entrada y la salida con la tierra que se le mete por los bordes, charcos,
    grietas para gatear (techo bajo de roca, en sombra) y las linternas colgadas de las paredes (MGS1: la poca luz de la cueva)
Salida en work/blocks/: tileset, cueva_blocks.json, cueva_points.json y vista previa. Uso: python3 tools/blocks/cueva_blocks.py"""
import sys, json
sys.path.insert(0, "tools/blocks")
import numpy as np
from PIL import Image
from scipy import ndimage
from sotano import Floor, A, OUT, SLAB, periodic
from paintlib import rng

MASK = [l for l in open("work/planos/cueva_mask.txt").read().split("\n") if l]
H, W = len(MASK), len(MASK[0])
K = lambda x, y: MASK[y][x] if 0 <= x < W and 0 <= y < H else "#"
FLOORISH = set(".higcsda")
isf = lambda x, y: K(x, y) in FLOORISH
r = rng(37)
_TS = Image.open("referencias/essentials_bw/repo/Graphics/Tilesets/Caves.png").convert("RGBA")
TINT = np.array([0.92, 0.95, 0.92])                                           # (un poco mas apagado: los colores de MGS)
def piece(x, y, w=32, h=32, k=1.0):                                            # pieza de la hoja (px de la hoja, 32 por casilla) a px de arte
    c = _TS.crop((x, y, x + w, y + h)).resize((w // 2, h // 2), Image.NEAREST); a = np.asarray(c).astype(float)
    a[..., :3] *= TINT * k; return Image.fromarray(a.clip(0, 255).astype(np.uint8))
def rock(col, row, k=0.62): return piece(col * 32, 4640 + row * 32, k=k)      # el bloque de roca: row 0 canto, 1 tapa y costados, 2 cara
def face(row, k=1.0): return piece(160, 4704 + row * 32, k=k)                 # la pared: 0 su fila de arriba, 1 la de abajo (junto al suelo)
def tex(x, y, w, h, grey=0.0):
    t = np.asarray(piece(x, y, w, h).convert("RGB")).astype(float)
    return (t * (1 - grey) + t.mean(2, keepdims=True) * grey).astype(np.uint8)
FLOOR_T = tex(192, 4768, 64, 64, 0.35)                                        # tierra de la cueva con piedrecitas (menos amarilla)
ICE_T = (tex(0, 3744, 64, 32).astype(float) * 0.35 + np.array([190, 202, 206]) * 0.65).astype(np.uint8)   # hielo, palido

F = Floor(W, H)
AW, AH = F.AW, F.AH
cells_of = lambda keys: {(x, y) for y in range(H) for x in range(W) if K(x, y) in keys}
def pmask(cs):
    m = np.zeros((AH, AW), bool)
    for x, y in cs: m[y * A:(y + 1) * A, x * A:(x + 1) * A] = True
    return m
fl = cells_of(FLOORISH)
def nz(seed, scale): return np.tile(periodic(128, seed, ((scale, 1.0), (scale / 3, 0.35))), (AH // 128 + 1, AW // 128 + 1))[:AH, :AW]
# =============================== SUELOS, con transiciones suaves ===============================
Gf = F.tiled(FLOOR_T).astype(float)
gm = pmask(cells_of(".gha"))
N1 = nz(53, 24)
Gf[gm & (N1 > 0.70)] *= 1.10; Gf[gm & (N1 < 0.28)] *= 0.88                    # manchas de tierra clara y oscura (formas irregulares)
Gf[pmask(cells_of("a"))] *= 1.12                                              # (lo alto de la plataforma, mas iluminado)
# el cemento (entrada y salida), con la tierra que se le mete por los bordes: mezcla por distancia al borde, con ruido
cm = pmask(cells_of("csd")); dcm = ndimage.distance_transform_edt(cm | pmask(cells_of("dw")))
SL = F.tiled(SLAB).astype(float)
edge = np.clip((dcm - 2 + (nz(61, 8) - 0.5) * 10) / 6, 0, 1)                   # (0 tierra, 1 cemento: unos px de transicion irregular)
dither = (np.indices((AH, AW)).sum(0) % 2) * 0.12
cmix = cm & (edge + dither > 0.5)
Gf[cmix] = SL[cmix]
# el hielo: el lago con su orilla escarchada (escarcha a puntos que se aclara hacia el hielo)
im_ = pmask(cells_of("i")); dice = ndimage.distance_transform_edt(~im_); din = ndimage.distance_transform_edt(im_)
IC = F.tiled(ICE_T).astype(float)
N2 = nz(71, 6)
icem = im_ & (din + (N2 - 0.5) * 6 > 2)                                       # (el borde del lago, irregular)
frost = ((~icem) & (dice < 7) & (N2 * 7 > dice + 1) & gm) | (im_ & ~icem)     # (escarcha en la orilla, a ambos lados)
Gf[icem] = IC[icem]
Gf[frost] = Gf[frost] * 0.45 + np.array([205, 214, 218]) * 0.55
F.G = Gf.clip(0, 255).astype(np.uint8)
# charcos (agua oscura con su brillo, bordes suaves)
PUDDLES = [(12, 4), (22, 13), (31, 29), (17, 28), (29, 21)]
yy, xx = np.ogrid[:AH, :AW]; N4 = nz(83, 5)
for px, py in PUDDLES:
    if K(px, py) != ".": continue
    cx, cy = px * A + 8, py * A + 8
    blob = ((xx - cx) / 13.0) ** 2 + ((yy - cy) / 7.0) ** 2 + (N4 - 0.5) * 0.9 < 1
    G2 = F.G.astype(float); G2[blob] = G2[blob] * 0.45 + np.array([52, 70, 78]) * 0.55
    hl = blob & (((xx - cx + 4) / 5.0) ** 2 + ((yy - cy + 2) / 1.5) ** 2 < 1)
    G2[hl] = G2[hl] * 0.5 + np.array([150, 175, 182]) * 0.5
    F.G = G2.clip(0, 255).astype(np.uint8)
# =============================== LA ROCA (a nivel de pixel: esquinas redondeadas, sin piezas cortadas) ===============================
# la forma: el suelo (por casillas) con sus esquinas redondeadas; la roca es lo demas. Su cara de piedras (dos casillas de alto) baja
# hasta el suelo siguiendo el contorno; encima, la tapa en sombra con su canto de luz; lejos de la cueva, negro
FLOORPX = pmask(fl)
rad = 6; disk = np.hypot(*np.ogrid[-rad:rad + 1, -rad:rad + 1]) <= rad
FLOORPX = ndimage.binary_closing(ndimage.binary_opening(FLOORPX, disk), disk)
sd = ndimage.distance_transform_edt(FLOORPX) - ndimage.distance_transform_edt(~FLOORPX)   # (el borde, un poco irregular: roca natural)
FLOORPX = (sd + (nz(113, 7) - 0.5) * 5 > 0) | pmask({c for c in fl if K(*c) in "csd"})
FLOORPX &= ~pmask(cells_of("w"))
FACEBASE = FLOORPX & ~pmask(cells_of("d"))                                    # (la cara de piedras baja solo hasta el suelo de la cueva, no hasta la puerta)
ROCKPX = ~FLOORPX
FACE_UP = np.asarray(piece(160, 4704, 32, 32).convert("RGB")).astype(float)     # la tira de pared del kit (su columna limpia): fila de arriba
FACE_LO = np.asarray(piece(160, 4736, 32, 32).convert("RGB")).astype(float)     #   y la de abajo (junto al suelo)
TOP = np.asarray(piece(32, 4672, 32, 32).convert("RGB")).astype(float) * 0.50   # la tapa (el centro liso del bloque), en sombra
# distancia (en px, hacia abajo) de cada pixel de roca al suelo que tiene debajo, por columnas
down = np.full((AH, AW), 999, int)
for yy_ in range(AH - 2, -1, -1):
    down[yy_] = np.where(FACEBASE[yy_ + 1], 1, np.minimum(down[yy_ + 1] + 1, 999))
face_px = ROCKPX & (down <= 2 * A)
# lejos de la cueva: negro (la roca a mas de 2-3 casillas del suelo y unida al borde del mapa)
dist = ndimage.distance_transform_edt(ROCKPX)
far = ROCKPX & (dist > 2.6 * A + (nz(97, 20) - 0.5) * 14)
lab, _ = ndimage.label(far)
edge_labels = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
outside = np.isin(lab, list(edge_labels)) & ~pmask(cells_of("w"))
Gf = F.G.astype(float)
YY, XX = np.indices((AH, AW))
top_px = ROCKPX & ~face_px & ~outside
Gf[top_px] = TOP[YY[top_px] % TOP.shape[0], XX[top_px] % TOP.shape[1]]
mott = (0.86 + 0.28 * nz(127, 30))[..., None]                                  # (vetas grandes, para que no sea una losa lisa)
Gf[top_px] *= mott[top_px]
spk = top_px & (nz(131, 3) > 0.83) & ((YY + XX) % 3 == 0)                       # (piedrecillas y grietas oscuras sueltas)
Gf[spk] *= 0.72
v = (2 * A - down)                                                              # (fila de la cara: 0 arriba ... 31 junto al suelo)
up_ = face_px & (v < A); lo_ = face_px & (v >= A)
Gf[up_] = FACE_UP[v[up_] % A, XX[up_] % FACE_UP.shape[1]]
Gf[lo_] = FACE_LO[v[lo_] - A, XX[lo_] % FACE_LO.shape[1]]
# el canto: una linea de luz donde la tapa acaba (sobre la cara o sobre el suelo de arriba) y su contorno oscuro; nada negro puro
near_open = face_px | FLOORPX
rim2 = top_px & ndimage.binary_dilation(near_open, iterations=3)
rim1 = top_px & ndimage.binary_dilation(near_open, iterations=1)
Gf[rim2] = Gf[rim2] * 0.35 + np.array([128, 140, 131]) * 0.65                # (el canto: luz en lo alto de la roca)
Gf[rim1] = Gf[rim1] * 0.3 + np.array([168, 180, 170]) * 0.7
edgef = FLOORPX & ndimage.binary_dilation(top_px, iterations=1)               # (y su contorno contra el suelo, oscuro)
Gf[edgef] = Gf[edgef] * 0.35 + np.array([36, 44, 40]) * 0.65
facetop = face_px & (v <= 1); Gf[facetop] = Gf[facetop] * 0.5 + np.array([40, 48, 44]) * 0.5
Gf[outside] = (10, 13, 12)
outline = top_px & ndimage.binary_dilation(outside, iterations=1); Gf[outline] = (34, 40, 37)
# la sombra de la pared en el suelo, justo debajo (gris azulado, borde suave)
below = FLOORPX & ~pmask(cells_of("csd"))
for k_, a_ in ((1, 0.62), (2, 0.72), (3, 0.82), (4, 0.92)):
    sh = below & np.roll(face_px, k_, axis=0); Gf[sh] = Gf[sh] * a_ + np.array([20, 28, 34]) * (1 - a_)
F.G = Gf.clip(0, 255).astype(np.uint8)
# =============================== LA PLATAFORMA ALTA ===============================
plat = cells_of("a")
LOW = sorted((x, y) for x, y in plat if K(x, y + 1) in ".h")                  # su borde sur: roca baja con su cara (se baja saltando)
STAIRS = LOW[len(LOW) // 2]; LOW.remove(STAIRS)                               # (y en medio de el, la escalera de piedra para subir)
# a pixel, como la roca: lo alto redondeado; su cara baja de piedras en el borde sur (la mitad de abajo de esas casillas), su canto de
# luz alrededor, el contorno oscuro y su sombra en el suelo de abajo
PL = ndimage.binary_closing(ndimage.binary_opening(pmask(plat), disk), disk)
lowpx = pmask(set(LOW) | {STAIRS}) & (YY % A >= 7)
pface = PL & lowpx & ~pmask({STAIRS})
ptop = PL & ~pface
Gf = F.G.astype(float)
vv = (YY % A) - 7
Gf[pface] = FACE_LO[(vv[pface] * 2 + 16) % A, XX[pface] % FACE_LO.shape[1]] * 0.95
prim = ptop & ndimage.binary_dilation(~PL | pface, iterations=1)
Gf[prim] = Gf[prim] * 0.35 + np.array([176, 186, 172]) * 0.65
pout = ~PL & FLOORPX & ndimage.binary_dilation(PL, iterations=1)
Gf[pout] = Gf[pout] * 0.4 + np.array([40, 48, 44]) * 0.6
for k_, a_ in ((1, 0.7), (2, 0.8), (3, 0.9)):
    sh = ~PL & FLOORPX & np.roll(pface, k_, axis=0); Gf[sh] = Gf[sh] * a_ + np.array([20, 28, 34]) * (1 - a_)
F.G = Gf.clip(0, 255).astype(np.uint8)
F.ledges |= set(LOW)
for x, y in sorted(plat):                                                     # (sus bordes no se cruzan, salvo bajando por el sur o por la escalera)
    for dx, dy, bit, nbit in ((-1, 0, 2, 4), (1, 0, 4, 2), (0, -1, 8, 1)):
        nx, ny = x + dx, y + dy
        if K(nx, ny) in ".h":
            F.edge_bits[(x, y)] = F.edge_bits.get((x, y), 0) | bit; F.edge_bits[(nx, ny)] = F.edge_bits.get((nx, ny), 0) | nbit
sx_, sy_ = STAIRS
F.obj.alpha_composite(piece(96, 4768, 32, 32), (sx_ * A, sy_ * A)); F.stairs.add(STAIRS)
# =============================== GRIETAS ===============================
F.crawl = cells_of("g")
sh_ = ndimage.gaussian_filter(pmask(F.crawl).astype(float), 4) * 0.8                # (la sombra del techo de roca baja, difuminada)
Gf = F.G.astype(float); Gf *= (1 - 0.45 * sh_)[..., None]; F.G = Gf.clip(0, 255).astype(np.uint8)
# =============================== LINTERNAS (MGS1: la poca luz de la cueva) ===============================
LAMPS = []
for x, y in sorted(fl, key=lambda c: (c[1], c[0])):                          # colgadas de las caras de pared, espaciadas
    if K(x, y) in "." and not isf(x, y - 1) and isf(x - 1, y) and isf(x + 1, y) and all(abs(x - a) + abs(y - b) > 7 for a, b in LAMPS):
        if r.random() < 0.35: LAMPS.append((x, y))
for x, y in LAMPS:
    X, Y = x * A + 5, y * A - 12
    F.R(X - 6, Y - 4, X + 12, Y + 20, (255, 210, 120, 26)); F.R(X - 3, Y - 1, X + 9, Y + 15, (255, 210, 120, 34))
    F.R(X + 2, Y - 3, X + 4, Y, "#3a3a34")                                     # gancho
    F.R(X, Y, X + 6, Y + 2, "#55524a"); F.R(X, Y + 7, X + 6, Y + 9, "#3e3c36")  # tapa y base
    F.R(X + 1, Y + 2, X + 5, Y + 7, "#f2cf7a"); F.R(X + 2, Y + 3, X + 4, Y + 6, "#fff2c4")   # el cristal con la llama
    F.R(X - 4, (y + 1) * A - 6, X + 10, (y + 1) * A - 2, (255, 214, 140, 30))  # su luz en el suelo
# =============================== DECORACION (del kit) ===============================
DECOR = {"roca": (160, 4832, 32, 32), "piedras": (160, 4864, 32, 32), "estalagmita": (192, 4854, 32, 34),
         "roca_hielo": (160, 3840, 32, 32), "cristal": (192, 3872, 32, 32), "cristal2": (224, 3872, 32, 32), "hielito": (192, 3904, 32, 32)}
def reach(walk, start):
    seen, todo = set(), [start]
    while todo:
        c = todo.pop()
        if c in seen or c not in walk: continue
        seen.add(c); todo += [(c[0] + dx, c[1] + dy) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))]
    return seen
def icy(c): return any(K(c[0] + dx, c[1] + dy) == "i" for dx in range(-3, 4) for dy in range(-3, 4))
busy = set(LOW) | {STAIRS, (sx_, sy_ + 1)} | set(LAMPS) | set(PUDDLES)
def wall_side(c): return any(not isf(c[0] + dx, c[1] + dy) for dx, dy in ((1, 0), (-1, 0), (0, -1)))
DEC = {}
for c in sorted(fl):
    if K(*c) != "." or c in busy or any(K(c[0] + dx, c[1] + dy) in "gsdcwa" for dx in range(-1, 2) for dy in range(-1, 2)): continue
    if r.random() > (0.24 if wall_side(c) else 0.03): continue
    if any((c[0] + dx, c[1] + dy) in DEC for dx in range(-1, 2) for dy in range(-1, 2)) and r.random() < 0.6: continue
    trial = {d for d in fl if d not in DEC and d != c}
    if len(reach(trial, sorted(trial)[0])) != len(trial): continue          # (que no cierre ningun paso)
    DEC[c] = r.choice(["roca_hielo", "cristal", "cristal2", "hielito"] if icy(c) else ["roca", "roca", "piedras", "estalagmita"])
for (x, y), k in DEC.items():
    px, py, w_, h_ = DECOR[k]; img = piece(px, py, w_, h_)
    if r.random() < 0.5: img = img.transpose(Image.FLIP_LEFT_RIGHT)
    F.shadow(x * A + 2, (y + 1) * A - 2, (x + 1) * A - 2, 3)
    F.obj.alpha_composite(img, (x * A + (A - img.width) // 2, (y + 1) * A - img.height))
    F.blocked.add((x, y))
    if img.height > A: F.high.add((x, y - 1))
# =============================== LA SALIDA AL NORTE: pared de acero con la puerta 5 ===============================
from hangar_rooms import Room
WX = sorted({x for x in range(W) for y in range(H) if K(x, y) == "w"}); WY = max(y for y in range(H) for x in range(W) if K(x, y) in "wd")
F.face(WX[0], WX[-1], WY, "steel")
DOOR = sorted({x for x in range(W) if K(x, WY) == "d"})
F.door_gaps([(x, WY) for x in DOOR])
F.obj.paste((0, 0, 0, 0), ((DOOR[0] + 1) * A - 3, (WY - 1) * A + 2, (DOOR[0] + 1) * A + 1, (WY + 1) * A - 2))   # (un solo marco de dos de ancho)
Room.plaque(F, DOOR[0] * A + A - 4, (WY - 2) * A + 3, 5); F.reader((DOOR[-1] + 1) * A + 2, (WY + 1) * A - 27)
# el hueco de la puerta 5, oscuro (da a otro mapa: el pasillo subterraneo)
for x in DOOR: F.R(x * A, (WY - 1) * A + 2, (x + 1) * A, (WY + 1) * A, (14, 17, 20, 255))
# la entrada: el pasillo de cemento acaba en unas escaleras pequenas que bajan (MGS1: hacia la puerta del pasillo de la Sala del Comandante)
STEPS = sorted(c for c in fl if K(*c) == "s" and c[1] >= H - 2)
for x, y in STEPS:
    k = y - (H - 2)                                                           # (dos escalones de bajada, mas oscuros cuanto mas abajo)
    for j in range(4):
        Y0 = y * A + j * 4
        F.R(x * A, Y0, (x + 1) * A, Y0 + 3, tuple(int(c * (0.78 - 0.16 * k - 0.04 * j)) for c in (128, 136, 136)) + (255,))
        F.R(x * A, Y0 + 3, (x + 1) * A, Y0 + 4, tuple(int(c * (0.5 - 0.12 * k)) for c in (60, 66, 66)) + (255,))
# =============================== GUARDAR ===============================
WALK = ({c for c in fl if K(*c) != "d"} | {(x, WY) for x in DOOR}) - F.blocked
EXIT_S = sorted(c for c in fl if K(*c) == "s" and c[1] == H - 1)             # (al pasillo de la Sala del Comandante)
seen = reach(WALK, EXIT_S[0])
assert seen == WALK, f"casillas sueltas: {sorted(WALK - seen)[:10]}"
n = F.save("cueva", "Shadow Moses Cave", WALK)
json.dump({"south": EXIT_S, "north": [[x, WY] for x in DOOR], "lamps": LAMPS, "stairs": list(STAIRS), "ice": sorted(cells_of("i")),
           "puddles": [p for p in PUDDLES if K(*p) == "."]}, open(OUT + "cueva_points.json", "w"))
print(f"cueva: {n} tiles; {len(WALK)} casillas transitables; {len(LAMPS)} linternas; {len(DEC)} adornos")
# comprobacion: lo que se pisa se ve como suelo, y el suelo que se ve se pisa (salvo adornos, puerta y escalera)
bad_walk = [c for c in WALK if FLOORPX[c[1] * A:(c[1] + 1) * A, c[0] * A:(c[0] + 1) * A].mean() < 0.7 and K(*c) != "d"]
bad_vis = [(x, y) for y in range(H) for x in range(W) if (x, y) not in WALK and (x, y) not in DEC and K(x, y) not in "dw"
           and FLOORPX[y * A:(y + 1) * A, x * A:(x + 1) * A].mean() > 0.5]
print("pisable que no parece suelo:", bad_walk); print("suelo que no se pisa:", bad_vis)
