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
FLOORISH = set(".icsdao")                                                      # (lo que se ve como suelo; la grieta, no: es roca por encima)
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
POOL = Pool(SH, 0, 1410, **Pool.FROZEN)
# el suelo helado del puzle de la roca: la sala entera como un lago helado mas (su orilla y su hielo con la profundidad de la hoja); sus
# casillas de suelo (donde se para), parches de suelo de la cueva encima, y sus rocas, las de hielo del lago
PUZ = {(x, y) for y in range(H) for x in range(50, W) if K(x, y) in "io"}
x0p, y0p = min(x for x, _ in PUZ), min(y for _, y in PUZ)
x1p, y1p = max(x for x, _ in PUZ), max(y for _, y in PUZ)
PUZ_STOP = {(x, y) for y in range(y0p, y1p + 1) for x in range(x0p, x1p + 1) if K(x, y) == "."}
put(POOL.render([[K(x, y) == "i" and x < 50 or (x0p <= x <= x1p and y0p <= y <= y1p) for x in range(W)] for y in range(H)]))
_fl = np.asarray(FLOOR_T).copy(); _lum = _fl[..., :3].astype(int) @ [3, 6, 1] / 10   # (el suelo donde se para: el de la cueva escarchado,
_fl[..., :3] = np.array(Pool.FROST_ROCK)[np.clip(((_lum - _lum.min()) / max(1, np.ptp(_lum)) * 3 + 2).round().astype(int), 2, 5)]   #  en los
for x, y in PUZ_STOP: img.alpha_composite(Image.fromarray(_fl), (x * A, y * A))            #  tonos de la orilla del lago)
# =============================== LA ROCA (y por encima de las grietas) ===============================
ROCK = QuadSet(SH, 48, 352, inner_top=(48, 336), inner_bot=(48, 400))     # (la roca oscura de la hoja)
# la pared, solo con piezas de la hoja: dos anillos de la pared de la hoja, uno dentro de otro (cara, costados y canto de dos), con las
# esquinas de la hoja por fuera y por dentro; mas alla, la tapa. El plano cuida que entre salas haya al
# menos 5 casillas de roca (work/planos/cueva_plano.py, check_walls)
TOPG = {(x, y) for y in range(1, H) for x in range(W) if K(x, y) == "g" and isf(x, y - 1)}   # (la salida de arriba de las grietas: suelo, un
open_ = np.array([[K(x, y) not in "#g" or (x, y) in TOPG for x in range(W)] for y in range(H)])  #  hueco en el canto de la roca)
rock_m = (~open_).tolist()                                                    # (toda la roca)
ROCKL = ROCK.render(rock_m, rings=2)                                          # (dos anillos: cara de dos filas, costados de dos
                                                                              #  columnas y canto de dos bordes, con las esquinas anidadas)
_wx = [x for x in range(W) for y in range(H) if K(x, y) == "w"]; _wy = min(y for y in range(H) for x in range(W) if K(x, y) == "w")
_col = {x: ROCKL.crop((x * A, (_wy + 3) * A, (x + 1) * A, (_wy + 4) * A)) for x in (min(_wx) - 2, min(_wx) - 1, max(_wx) + 1, max(_wx) + 2)}
for x in range(min(_wx) - 2, min(max(_wx) + 3, W)):                          # (detras de la pared de acero de la salida: los costados suben
    for y in range(_wy):                                                      #  rectos hasta arriba del todo; entre ellos, una fila de rocas
        inner = x in (min(_wx) - 1, max(_wx) + 1)                             #  y la tapa encima; los de dentro, mas bajos, hacen esquina
        if inner and y == _wy - 1: t = ROCK.it[0] if x < min(_wx) else ROCK.it[1]   #  con esa fila y no siguen)
        elif inner: t = ROCK.b[1][1]
        else: t = _col[x] if x in _col else ROCK.b[2][1] if y == _wy - 1 else ROCK.b[1][1]
        ROCKL.paste(t, (x * A, y * A))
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
# =============================== GRIETAS: solo sus bocas, a cada lado (por dentro, la roca) ===============================
F.crawl = cells_of("g")
# sus bocas, con las de la hoja (la boca de cueva de frente, 3x3 casillas con el hueco en la del medio; y de lado, 2x3): oscuras, o con
# luz al fondo (la de salida). Por arriba, la grieta sale a un hueco de suelo en el canto de la roca (TOPG)
import os
LIGHT = {(int(a), int(b), c) for a, b, c in (t.split(",") for t in os.environ.get("CUEVA_LUZ", "").split(";") if t)}   # (bocas con luz: "x,y,lado;...")
def mouth_piece(kind, light):
    y = 2752 if light else 2304
    return {"s": _tile(SH, 32, y, 48, 48), "w": _tile(SH, 0, y, 32, 48), "e": _tile(SH, 80, y, 32, 48)}[kind]
for x, y in sorted(F.crawl):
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
# los puzles (como en Pokemon): en el lago helado, rocas de hielo y un objeto en medio, al que solo se llega resbalando desde la orilla
# de la izquierda por la fila de la roca de la derecha y luego hacia arriba; entre la antesala y la columna, el de la roca de Fuerza
# (una sala de suelo helado con piedras sueltas, o: work/planos/cueva_plano.py, PUZLE). La roca empieza a la derecha del hielo (BOULDER): en la
# escena de la entrada, el Arcanine de Meryl la empuja y resbala hasta el otro lado (BOULDER_END), tapando el hueco por el que se sube
ICE_ROCKS = [(13, 27), (12, 28), (14, 28), (13, 32), (14, 30)]; ICE_ITEM = (13, 28)
BARRIER = sorted(cells_of("o")); BOULDER, BOULDER_END = (57, 37), (62, 37)
ITEMS = {"ice": ICE_ITEM, "column1": (59, 64), "column2": (63, 64), "platform": (32, 17)}
busy = set(LOW) | {STAIRS, (sx_, sy_ + 1)} | set(LAMPS) | set(BARRIER) | {BOULDER} | set(ITEMS.values()) | \
       {(x, y) for x in range(52, 66) for y in range(29, 46)}
def wall_side(c): return any(K(c[0] + dx, c[1] + dy) == "#" for dx, dy in ((1, 0), (-1, 0), (0, -1)))
DEC = {}
for c in sorted(fl):
    if K(*c) != "." or c in busy or any(K(c[0] + dx, c[1] + dy) in "gsdcwai" for dx in range(-1, 2) for dy in range(-1, 2)) \
       or any(K(c[0] + dx, c[1] + dy) == "g" for dx in range(-3, 4) for dy in range(-3, 4)): continue   # (delante de las bocas, nada)
    if r.random() > (0.10 if wall_side(c) else 0.012): continue
    if any((c[0] + dx, c[1] + dy) in DEC for dx in range(-2, 3) for dy in range(-2, 3)): continue
    trial = ({d for d in fl if d not in DEC and d != c and K(*d) != "d"} | F.crawl)
    if len(reach(trial, sorted(trial)[0])) != len(trial): continue          # (que no cierre ningun paso)
    DEC[c] = r.choice(DECOR["hielo" if icy(c) else "roca"])
for (x, y), (px, py) in DEC.items():
    p = _tile(SH, px, py)
    img.alpha_composite(p.transpose(Image.FLIP_LEFT_RIGHT) if r.random() < 0.5 else p, (x * A, y * A))
    F.blocked.add((x, y))
for k, (x, y) in enumerate(ICE_ROCKS):                                         # (las rocas del lago, de hielo; las de la barrera, de roca)
    img.alpha_composite(_tile(SH, *DECOR["hielo"][k % len(DECOR["hielo"])]), (x * A, y * A)); F.blocked.add((x, y))
for k, (x, y) in enumerate(BARRIER):                                          # (las del puzle de la roca, de hielo, como las del lago)
    img.alpha_composite(_tile(SH, *DECOR["hielo"][k % len(DECOR["hielo"])]), (x * A, y * A)); F.blocked.add((x, y))
F.ice = cells_of("i")
# =============================== AL SUELO DEL MAPA (apagado) ===============================
a_ = np.asarray(img.convert("RGB")).astype(float); g_ = a_.mean(2, keepdims=True)
F.G = (a_ * (1 - DESAT) + g_ * DESAT).clip(0, 255).astype(np.uint8)
# las grietas tapan a Snake mientras gatea por dentro (como un tunel: entra por una boca y sale por la otra): su roca va a la capa de
# objetos, con prioridad 2 (como la parte de arriba de la boca, tambien al moverse entre casillas), con las columnas de sus lados
# (en la fila de la boca, prioridad 1: no tapan a quien esta delante); en las horizontales, tambien la roca de encima (su cabeza)
for x, y in sorted(F.crawl):
    vert = (x, y - 1) in F.crawl or (x, y + 1) in F.crawl
    pri, bottom = (2 if vert else 1), vert and isf(x, y + 1)                  # (toda la grieta con la misma capa: tambien su boca)
    cells = [(x + d, y, 1 if bottom and d else pri) for d in ((-1, 0, 1) if vert else (0,))] + ([] if vert else [(x, y - 1, 2)])   # (el sprite gateando mide
    #                                                                                                            dos de ancho: tambien los lados)
    if (x, y) in TOPG: continue                                                # (la salida es suelo: nada por encima de Snake)
    for cx, cy, pri in cells:
        g = F.G[cy * A:(cy + 1) * A, cx * A:(cx + 1) * A].astype(int)
        hole = ((g @ [3, 6, 1] / 10 < 60) & (cx == x) & bottom) | ((g[..., 0] > 150) & (g[..., 2] < g[..., 0] - 25))   # (el hueco de la boca y su base en sombra, solo en su casilla, y su luz:
        if bottom and cx == x:                                                  # (ni lo que asoma bajo la boca; a los lados, la roca
            hole |= np.asarray(mouth_piece("s", False))[2 * A:, A:2 * A, 3] == 0   #  de la pared si tapa: lo que saca al moverse)
        alpha = np.where(hole, 0, 255).astype(np.uint8)                                          #  no tapan, ahi se le ve entrar y salir)
        if (bottom and cx == x) or (not vert and cy == y and (isf(x - 1, y) or isf(x + 1, y))): alpha[:] = 0   # (la casilla de la boca, nada por encima: no tapa
        #                                                                          a quien esta delante; los lados, en la capa de abajo)
        if (vert and not bottom and cx == x and isf(x, y + 2)) or (not vert and cy == y and not (isf(x - 1, y) or isf(x + 1, y)) and (isf(x - 2, y) or isf(x + 2, y))):   # (lo oscuro de dentro de la boca, a medias: se le ve
            alpha[g @ [3, 6, 1] / 10 < 24] = 150                                #  entrar en la oscuridad)
        F.obj.paste(Image.fromarray(np.dstack([g.astype(np.uint8), alpha])), (cx * A, cy * A))
        F.pri[(cx, cy)] = pri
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
json.dump({"south": EXIT_S, "north": [[x, WY] for x in DOOR], "lamps": LAMPS, "stairs": list(STAIRS), "ice": sorted(cells_of("i")), "boulder": list(BOULDER), "boulder_end": list(BOULDER_END),
           "items": {k: list(v) for k, v in ITEMS.items()}},
          open(OUT + "cueva_points.json", "w"))
print(f"cueva: {n} tiles; {len(WALK)} casillas transitables; {len(LAMPS)} linternas; {len(DEC)} adornos")
