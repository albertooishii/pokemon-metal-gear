#!/usr/bin/env python3
"""La Cueva (MGS1, cap. 13), con el Public Cave Tileset de ThatsSoWitty compuesto por cuartos (tools/blocks/autotile_quad.py): la roca
gris con todas sus esquinas rematadas, su suelo gris verdoso con manchas de tierra, el lago helado (el estanque de la hoja con hielo y
la orilla de roca escarchada) y rocas sueltas; en los colores apagados de Shadow Moses. Plano: work/planos/cueva_plano.py (cueva_mask.txt).
  - plataforma alta (a): un saliente de la misma roca con el suelo encima; se sube por la escalera y se baja saltando por su cara sur
  - grietas para gatear (g): roca por encima, con la boca oscura del hueco a cada lado
  - el cemento de la entrada y la salida, con la tierra que se le mete por los bordes; las linternas colgadas (MGS1: la poca luz)
Salida en work/blocks/: tileset, cueva_blocks.json, cueva_points.json y vista previa. Uso: python3 tools/blocks/cueva_blocks.py"""
import sys, json
sys.path.insert(0, "tools/blocks")
import numpy as np
from PIL import Image
from scipy import ndimage
from sotano import Floor, A, OUT, SLAB, periodic
from paintlib import rng
from autotile_quad import QuadSet, Pool, _tile

MASK = [l for l in open("work/planos/cueva_mask.txt").read().split("\n") if l]
H, W = len(MASK), len(MASK[0])
K = lambda x, y: MASK[y][x] if 0 <= x < W and 0 <= y < H else "#"
FLOORISH = set(".icsda")                                                      # (lo que se ve como suelo; la grieta, no: es roca por encima)
isf = lambda x, y: K(x, y) in FLOORISH
r = rng(37)
SH = Image.open("referencias/cuevas_thatssowitty/public_cave_tileset_by_thatssowitty.png").convert("RGB")
_KIT = Image.open("referencias/essentials_bw/repo/Graphics/Tilesets/Caves.png").convert("RGBA")
DESAT = 0.28                                                                  # (los colores apagados de MGS, como en el ejemplo aprobado)

F = Floor(W, H)
AW, AH = F.AW, F.AH
cells_of = lambda keys: {(x, y) for y in range(H) for x in range(W) if K(x, y) in keys}
lay = lambda keys: [[K(x, y) in keys for x in range(W)] for y in range(H)]
def pmask(cs):
    m = np.zeros((AH, AW), bool)
    for x, y in cs: m[y * A:(y + 1) * A, x * A:(x + 1) * A] = True
    return m
fl = cells_of(FLOORISH)
def nz(seed, scale): return np.tile(periodic(128, seed, ((scale, 1.0), (scale / 3, 0.35))), (AH // 128 + 1, AW // 128 + 1))[:AH, :AW]
img = Image.new("RGBA", (AW, AH))
def put(layer): img.alpha_composite(layer)
# =============================== SUELO: el gris verdoso de la hoja, con manchas de tierra ===============================
FLOOR_T = _tile(SH, 0, 1104)
for y in range(H):
    for x in range(W): img.alpha_composite(FLOOR_T, (x * A, y * A))
# el cemento (entrada y salida), con la tierra que se le mete por los bordes: mezcla por distancia al borde, con ruido
G = np.asarray(img.convert("RGB")).astype(float)
cm = pmask(cells_of("csd"))
din = ndimage.distance_transform_edt(cm) - ndimage.distance_transform_edt(~cm)   # (px dentro del cemento; negativo fuera)
cmix = (din + (ndimage.gaussian_filter(nz(61, 6), 2) - 0.5) * 60 + (np.indices((AH, AW)).sum(0) % 2) * 2 > 6) | pmask(cells_of("sd"))
cmix = ndimage.binary_opening(cmix, np.ones((2, 2)))                             # (borde irregular, de casi dos casillas, sin escalones)
SL = F.tiled(SLAB).astype(float)
G[cmix] = SL[cmix]
img = Image.fromarray(np.dstack([G.clip(0, 255).astype(np.uint8), np.full((AH, AW), 255, np.uint8)]))
# =============================== EL LAGO HELADO ===============================
put(Pool(SH, 0, 1410, **Pool.FROZEN).render(lay("i")))
# =============================== LA ROCA (y por encima de las grietas) ===============================
ROCK = QuadSet(SH, 48, 352, inner_top=(48, 336), inner_bot=(48, 400))     # (la roca oscura de la hoja)
# como en las cuevas de Pokemon (Añil): la pared es una franja de rocas alrededor del suelo, de 2 casillas de grueso por todos lados (la
# cara de dos filas hacia el suelo de abajo, la misma girada hacia el de arriba, y dos columnas a los lados); mas alla, oscuridad. El
# plano ya cuida que entre salas haya 4 casillas de roca o 6 o mas (work/planos/cueva_plano.py, check_walls)
open_ = np.array([[K(x, y) not in "#g" for x in range(W)] for y in range(H)])
def shift(m, dy, dx):                                                         # (m desplazada: shift(m, 1, 0)[y] = m[y + 1]; fuera, False)
    out = np.zeros_like(m); ys, xs = slice(max(0, -dy), H - max(0, dy)), slice(max(0, -dx), W - max(0, dx))
    out[ys, xs] = m[max(0, dy):H - max(0, -dy) if dy < 0 else H, max(0, dx):W - max(0, -dx) if dx < 0 else W][:out[ys, xs].shape[0], :out[ys, xs].shape[1]]
    return out
INF = 99
dd = np.full((H, W), INF); du = np.full((H, W), INF)                          # (filas hasta el suelo de abajo / de arriba, a 2 columnas)
for k in range(1, 3):
    for dx in range(-2, 3):
        dd = np.where(shift(open_, k, dx) & (dd == INF), k, dd); du = np.where(shift(open_, -k, dx) & (du == INF), k, du)
band = ~open_ & ((dd <= 2) | (du <= 2))
band |= ndimage.binary_dilation(np.array(lay("g")), np.ones((3, 3))) & ~open_   # (las grietas, siempre entre roca)
void = ndimage.binary_dilation(ndimage.binary_erosion(~open_ & ~band, np.ones((2, 2)), border_value=1), np.ones((2, 2))) & ~open_ & ~band   # (sin tiras de oscuridad de una casilla: son roca)
band = ~open_ & ~void
VOID = (12, 14, 15, 255)                                                      # (casi negro: nada negro puro)
for y in range(H):
    for x in range(W):
        if void[y, x]: img.paste(VOID, (x * A, y * A, (x + 1) * A, (y + 1) * A))
rock_m = band.tolist()
DOWN = ROCK.render(rock_m, height=2)                                          # (la cara de dos filas hacia el suelo de abajo)
UP = ROCK.render(rock_m[::-1], height=2).transpose(Image.FLIP_TOP_BOTTOM)     # (y hacia el de arriba, la misma cara girada: rocas tambien ahi)
ROCKL = DOWN.copy()
for y in range(H):
    for x in range(W):
        if band[y, x] and du[y, x] < dd[y, x]: ROCKL.paste(UP.crop((x * A, y * A, (x + 1) * A, (y + 1) * A)), (x * A, y * A))
SIDE = {True: ROCK.b[2][1].rotate(-90), False: ROCK.b[2][1].rotate(90)}        # (la cara de rocas girada: mira a la sala de la izquierda / derecha)
# toda la franja de rocas, sin tapa lisa en ningun sitio: la cara (y la girada) donde hay suelo justo debajo (o encima); a los lados, dos
# columnas de rocas de costado mirando a su sala (la cara girada), tambien en una pared de 4 entre dos salas; en las esquinas, la cara
# del lado de la sala que queda en diagonal
def near(x, y, dx, dy):                                                       # (suelo a 1 o 2 casillas en esa direccion)
    return any(0 <= y + dy * k < H and 0 <= x + dx * k < W and open_[y + dy * k, x + dx * k] for k in (1, 2))
FACE = ROCK.b[2][1]
for y in range(H):
    for x in range(W):
        if not band[y, x] or near(x, y, 0, 1) or near(x, y, 0, -1): continue
        left, right = near(x, y, -1, 0), near(x, y, 1, 0)
        if left != right: t = SIDE[left]
        else:
            below = any(0 <= y + j < H and 0 <= x + i < W and open_[y + j, x + i] for j in (1, 2) for i in (-2, -1, 1, 2))
            t = FACE if below else FACE.transpose(Image.FLIP_TOP_BOTTOM)
        ROCKL.paste(t, (x * A, y * A))
_topc = {tuple(c) for c in np.asarray(ROCK.b[1][1]).reshape(-1, 4)[:, :3]}       # (lo que aun quede con tapa lisa, en las esquinas de las caras:
RL = np.asarray(ROCKL)                                                          #   la cara de rocas, entera)
for y in range(H):
    for x in range(W):
        c = RL[y * A:(y + 1) * A, x * A:(x + 1) * A].reshape(-1, 4)
        if band[y, x] and sum(tuple(p[:3]) in _topc for p in c if p[3]) > A * A * 0.2:
            ROCKL.paste(FACE if near(x, y, 0, 1) or not near(x, y, 0, -1) else FACE.transpose(Image.FLIP_TOP_BOTTOM), (x * A, y * A))
put(ROCKL)
for y in range(H):                                                            # (las sueltas de una casilla: rocas enteras de la hoja)
    for x in range(W):
        if rock_m[y][x] and not any(K(x + dx, y + dy) in "#g" for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
            img.alpha_composite(_tile(SH, 32, 688), (x * A, y * A))
# =============================== LA PLATAFORMA ALTA ===============================
# un saliente de la misma roca (su borde redondeado y su cara al sur) con el suelo encima: la tapa de roca pasa a suelo
plat = cells_of("a")
LOW = sorted((x, y) for x, y in plat if K(x, y + 1) in ".")                   # su cara sur: se baja saltando
STAIRS = LOW[len(LOW) // 2]; LOW.remove(STAIRS)                               # (y en medio, la escalera para subir)
P = np.asarray(ROCK.render(lay("a#g"))).copy(); P[~pmask(plat)] = 0          # (contra la pared no lleva borde: solo hacia el suelo de abajo)
TOPC = {tuple(c) for c in np.asarray(ROCK.b[1][1]).reshape(-1, 4)[:, :3]}       # (los colores de la tapa de la roca: pasan a suelo)
FT = np.tile(np.asarray(FLOOR_T), (H, W, 1)).astype(float) * 1.10              # (el suelo de arriba, algo mas iluminado)
istop = np.array([[tuple(c) in TOPC for c in row] for row in P[..., :3]])
topm = (P[..., 3] > 0) & istop & ~pmask(set(LOW) | {STAIRS})
P[topm, :3] = FT[topm, :3].clip(0, 255)
put(Image.fromarray(P))
F.ledges |= set(LOW)
for x, y in sorted(plat):                                                     # (sus bordes no se cruzan, salvo bajando por el sur o por la escalera)
    for dx, dy, bit, nbit in ((-1, 0, 2, 4), (1, 0, 4, 2), (0, -1, 8, 1)):
        nx, ny = x + dx, y + dy
        if K(nx, ny) in ".":
            F.edge_bits[(x, y)] = F.edge_bits.get((x, y), 0) | bit; F.edge_bits[(nx, ny)] = F.edge_bits.get((nx, ny), 0) | nbit
sx_, sy_ = STAIRS
stair = _KIT.crop((96, 4768, 128, 4800)).resize((A, A), Image.NEAREST)        # la escalera de piedra del kit
img.alpha_composite(stair, (sx_ * A, sy_ * A)); F.stairs.add(STAIRS)
# =============================== GRIETAS: la boca oscura del hueco a cada lado ===============================
F.crawl = cells_of("g")
# el hueco: una ranura oscura a lo largo de la grieta, que corta la roca de suelo a suelo, con su borde en un tono oscuro de la roca
slit = np.zeros((AH, AW), bool)
for x, y in F.crawl:
    vert = isf(x, y - 1) or isf(x, y + 1) or (x, y - 1) in F.crawl or (x, y + 1) in F.crawl
    if vert: slit[y * A:(y + 1) * A, x * A + 3:x * A + 13] = True
    else: slit[y * A + 3:y * A + 13, x * A:(x + 1) * A] = True
slit = ndimage.binary_opening(slit, np.ones((3, 3))) & (np.asarray(ROCKL)[..., 3] > 0)   # (solo en la roca)
S = np.asarray(img).copy()
yy, xx = np.indices((AH, AW))
inner = ndimage.binary_erosion(slit, iterations=2)
S[slit & ~inner, :3] = (58, 64, 66); S[inner, :3] = (26, 30, 31)
S[inner & ((yy + xx) % 7 == 0), :3] = (36, 41, 42)                             # (algo de textura dentro, que no sea un agujero liso)
img = Image.fromarray(S)
# sus bocas, con las de la hoja (la boca de cueva de frente, 3x3 casillas con el hueco en la del medio; y de lado, 2x3): oscuras, o con
# luz al fondo (la de salida). Por arriba, en lo alto de la roca, el hueco con luz de la hoja (fila 960)
import os
LIGHT = {(int(a), int(b), c) for a, b, c in (t.split(",") for t in os.environ.get("CUEVA_LUZ", "").split(";") if t)}   # (bocas con luz: "x,y,lado;...")
def mouth_piece(kind, light):
    y = 2752 if light else 2304
    return {"s": _tile(SH, 32, y, 48, 48), "w": _tile(SH, 0, y, 32, 48), "e": _tile(SH, 80, y, 32, 48)}[kind]
NORTH = np.asarray(_tile(SH, 0, 960, 48, 16)).copy()                          # (solo el hueco con su luz y su borde: la roca de alrededor, fuera,
_top = {tuple(c) for c in np.asarray(ROCK.b[1][1]).reshape(-1, 4)[:, :3]}        #   que se vean las rocas de la pared)
NORTH[[[tuple(c) in _top for c in row] for row in NORTH[..., :3]]] = 0
NORTH = Image.fromarray(NORTH)
for x, y in sorted(F.crawl):
    if isf(x, y - 1): img.alpha_composite(NORTH, ((x - 1) * A, y * A))           # (por arriba: el hueco con luz de la fila 960)
    if isf(x, y + 1): img.alpha_composite(mouth_piece("s", (x, y, "s") in LIGHT), ((x - 1) * A, (y - 2) * A))   # (por abajo, de frente)
    if isf(x - 1, y): img.alpha_composite(mouth_piece("w", (x, y, "w") in LIGHT), (x * A, (y - 1) * A))             # (de lado)
    if isf(x + 1, y): img.alpha_composite(mouth_piece("e", (x, y, "e") in LIGHT), ((x - 1) * A, (y - 1) * A))
# =============================== LINTERNAS (MGS1: la poca luz de la cueva) ===============================
LAMPS = []
for x, y in sorted(fl, key=lambda c: (c[1], c[0])):                          # colgadas de las caras de pared, espaciadas
    if K(x, y) == "." and K(x, y - 1) == "#" and not any(K(x + dx, y - 1) == "g" for dx in range(-2, 3)) and isf(x - 1, y) and isf(x + 1, y) and all(abs(x - a) + abs(y - b) > 12 for a, b in LAMPS):
        if r.random() < 0.3: LAMPS.append((x, y))
# =============================== DECORACION: rocas sueltas de la hoja (y de hielo junto al lago) ===============================
DECOR = {"roca": [(0, 688), (16, 688), (32, 688)], "hielo": [(0, 768), (16, 768), (32, 768)]}
def reach(walk, start):
    seen, todo = set(), [start]
    while todo:
        c = todo.pop()
        if c in seen or c not in walk: continue
        seen.add(c); todo += [(c[0] + dx, c[1] + dy) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))]
    return seen
def icy(c): return any(K(c[0] + dx, c[1] + dy) == "i" for dx in range(-3, 4) for dy in range(-3, 4))
busy = set(LOW) | {STAIRS, (sx_, sy_ + 1)} | set(LAMPS)
def wall_side(c): return any(K(c[0] + dx, c[1] + dy) == "#" for dx, dy in ((1, 0), (-1, 0), (0, -1)))
DEC = {}
for c in sorted(fl):
    if K(*c) != "." or c in busy or any(K(c[0] + dx, c[1] + dy) in "gsdcwai" for dx in range(-1, 2) for dy in range(-1, 2)): continue
    if r.random() > (0.10 if wall_side(c) else 0.012): continue
    if any((c[0] + dx, c[1] + dy) in DEC for dx in range(-2, 3) for dy in range(-2, 3)): continue
    trial = ({d for d in fl if d not in DEC and d != c and K(*d) != "d"} | F.crawl)
    if len(reach(trial, sorted(trial)[0])) != len(trial): continue          # (que no cierre ningun paso)
    DEC[c] = r.choice(DECOR["hielo" if icy(c) else "roca"])
for (x, y), (px, py) in DEC.items():
    p = _tile(SH, px, py)
    img.alpha_composite(p.transpose(Image.FLIP_LEFT_RIGHT) if r.random() < 0.5 else p, (x * A, y * A))
    F.blocked.add((x, y))
# =============================== AL SUELO DEL MAPA (apagado) ===============================
a_ = np.asarray(img.convert("RGB")).astype(float); g_ = a_.mean(2, keepdims=True)
F.G = (a_ * (1 - DESAT) + g_ * DESAT).clip(0, 255).astype(np.uint8)
for x, y in LAMPS:                                                            # (las linternas, ya en sus colores)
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
json.dump({"south": EXIT_S, "north": [[x, WY] for x in DOOR], "lamps": LAMPS, "stairs": list(STAIRS), "ice": sorted(cells_of("i"))},
          open(OUT + "cueva_points.json", "w"))
print(f"cueva: {n} tiles; {len(WALK)} casillas transitables; {len(LAMPS)} linternas; {len(DEC)} adornos")
