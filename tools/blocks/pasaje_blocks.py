#!/usr/bin/env python3
"""Pasaje subterraneo (MGS1, cap. 22; plano aprobado work/planos/pasaje_plano.py, capturas referencias/pasaje_subterraneo/): de la puerta 7 del
almacen de Raven a la puerta 7 de la base subterranea de mantenimiento. Con las piezas del montacargas, la misma zona bajo tierra: la chapa con
tornillos en acero azulado (horno.blue), la pared de paneles con sus lamparitas, los racimos de tubos y la barandilla del juego; el agua, la de
las cuevas de B/N de Pokemon Anil (el agua de cueva con su borde y la cascada de cueva, autotiles animados) en el verde apagado de las aguas
residuales radiactivas, con el borde en el acero de la chapa. De abajo arriba:
  - la puerta 7 del almacen (abajo, su hueco, con la escarcha que se cuela del frigorifico) y el pasillo entre muros, con dos trampillas
    seguidas (las de la Armeria: trampillas.rb);
  - el rellano, con la barandilla sobre el rio, que viene de la derecha (de fuera del mapa) y se va por la izquierda;
  - el puentecito de rejilla y los escalones a la pasarela de arriba: a la izquierda, la puerta 7 de la base y, mas alla, los tubos que bajan
    al agua y la cascada que sale de un tunel del muro y cae al rio (el autor); a la derecha, la cornisa.
Salida en work/blocks/: tileset, pasaje_blocks.json, pasaje_points.json, los autotiles del agua y la vista previa (con el agua).
Uso: PYTHONPATH=tools/pilfix python3 tools/blocks/pasaje_blocks.py"""
import sys, json
sys.path.insert(0, "tools/blocks"); sys.path.insert(0, "tools")
import numpy as np
from PIL import Image, ImageDraw
from sotano import Floor, A, cells, OUT, lerp, hexc
from compuerta import exit_gap
from hangar_rooms import Room
from pasarela import flight_up
from trapdoor import frames as trap_frames
import horno as hn
import montacargas as mc
import barandilla

W, H = 34, 34
# =============================== PLANO (el aprobado) ===============================
WALKWAY = cells(6, 4, 21, 7)                                                    # la pasarela de arriba (su cara, filas 8-9)
LEDGE = cells(22, 4, 33, 5)                                                     # la cornisa (su cara, filas 6-7; debajo, el rio), hasta el borde
STEPS = cells(22, 6, 23, 7)                                                     # escalones de la cornisa al puente (el autor: el puente, a la
#                                                                                 derecha, seguido con la cornisa)
BRIDGE = cells(22, 8, 23, 13)
LANDING = cells(5, 14, 26, 17)
CORRIDOR = cells(5, 18, 8, 32)                                                  # (la entrada, a la izquierda: sube pegada al muro, captura 3)
EXIT = (6, 7)                                                                 # la puerta 7 del almacen (fila 33)
DOOR = (8, 3)                                                                   # la puerta 7 de la base (x izquierda, pie del muro): dos de ancho
FALL = (1, 3)                                                                   # la cascada (columnas): tunel en el muro (filas 1-2), cae (3-9)
PIPES = (4, 5)                                                                  # los tubos que bajan al agua, entre la cascada y la pasarela
RIVER = cells(0, 10, W - 1, 13) | cells(22, 8, W - 1, 9)                        # (bajo la cornisa, mas ancho; bajo el puente sigue)
CASCADE = cells(FALL[0], 2, FALL[1], 9)                                         # (nace dentro del tunel: fila 2)
TRAPS = [(6, 23, 2, 2), (6, 26, 2, 2)]                                        # x, y, ancho, alto: una tras otra en medio del pasillo
RATION = (6, 20)
AMMO = [(7, 6), (31, 4), (32, 4), (33, 5)]                                      # municion (MGS1): junto a la puerta y al fondo de la cornisa
WILD = [(8, 15), (24, 16), (11, 6), (19, 5)]                                    # (donde las camaras: salvajes que se ven por el mapa)

F = Floor(W, H); R, d, C = F.R, F.d, F.C
AW, AH = F.AW, F.AH
def cmask(cs):
    m = np.zeros((AH, AW), bool)
    for x, y in cs: m[y * A:(y + 1) * A, x * A:(x + 1) * A] = True
    return m

# =============================== AGUA (Pokemon Anil, piezas de B/N, recoloreada) ===============================
# el agua de cueva (con su borde de roca) y la cascada de cueva, en sus formatos de autotile de RMXP: lo que es agua, por su luz, a una rampa
# de verdes apagados (de lo hondo a la espuma); la roca del borde, al acero azulado de la chapa (como el foso del horno, tools/foso_metal.py)
ANIL = "referencias/anil/Pokemon Anil v4.14/Graphics/Autotiles/"
GREEN = [hexc(c) for c in ("#152c26", "#20443a", "#2d5a49", "#43765b", "#679879", "#a0c69d", "#d8ecd0")]
def ramp(t):
    t = np.clip(t, 0, 1) * (len(GREEN) - 1); i = np.floor(t).astype(int).clip(0, len(GREEN) - 2); f = (t - i)[..., None]
    g = np.array(GREEN, float); return (g[i] * (1 - f) + g[i + 1] * f).round()
def recolor(src, dst, rim=True):
    a = np.array(Image.open(ANIL + src + ".png").convert("RGBA")); rgb = a[..., :3].astype(float)
    L = rgb @ np.array([0.3, 0.59, 0.11]); vis = a[..., 3] > 0
    water = vis & (rgb[..., 2] > rgb[..., 0] + 25) if rim else vis
    lo, hi = np.percentile(L[water], 1), np.percentile(L[water], 99.5)
    out = a.copy(); out[..., :3][water] = ramp((L[water] - lo) / max(1, hi - lo))
    if rim:                                                                     # (el borde, en el acero de la chapa: horno.blue, algo mas oscuro)
        edge = vis & ~water
        out[..., :3][edge] = np.clip(np.stack([L[edge] * k + c for k, c in ((0.70, 6), (0.78, 10), (0.88, 16))], -1), 0, 255)
    Image.fromarray(out).save(OUT + dst + ".png"); return dst
CUR = recolor("Agua cueva", "Pasaje agua")
FALLW = recolor("catarataCueva", "Pasaje cascada", rim=False)
WATER = (15, 0, 0)                                                              # (no se pisa)
F.autos = {c: (CUR, WATER) for c in RIVER}
F.autos.update({c: (FALLW, WATER) for c in CASCADE})
for k, yy in enumerate(range(3 * A, 10 * A)):                                   # (detras de la cascada, por sus lados, la pared que baja al agua;
    F.G[yy, FALL[0] * A:(FALL[1] + 1) * A] = lerp("#3e4a52", "#1c2328", k / (7 * A - 1))   #   arriba, lo oscuro del tunel)
for k, yy in enumerate(range(1 * A - 2, 3 * A)): F.G[yy, FALL[0] * A:(FALL[1] + 1) * A] = lerp("#040607", "#0c1214", k / (2 * A + 1))

# =============================== SUELO Y MUROS ===============================
FLOOR = hn.blue(hn.FLOOR)                                                       # la chapa con tornillos, en acero azulado (el montacargas)
F.paint(WALKWAY | LEDGE | LANDING | CORRIDOR | {(x, 33) for x in EXIT}, FLOOR)
F.face(0, W - 1, 3, "steel", top=False, rows=4)                                 # la pared del fondo, de paneles (filas 0-3)
def low_wall(x0, x1, y0, y1):                                                   # la pared que sigue bajando hasta el agua donde no hay pasarela
    X0, X1, Y0, Y1 = x0 * A, (x1 + 1) * A, y0 * A, (y1 + 1) * A                #   (junto a la cascada): el mismo acero, mas oscuro hacia abajo
    for k, yy in enumerate(range(Y0, Y1)): R(X0, yy, X1, yy + 1, lerp("#3e4a52", "#1c2328", k / (Y1 - Y0 - 1)))
    for yy in range(Y0 + 12, Y1, 24): R(X0, yy, X1, yy + 1, "#262e34"); R(X0, yy + 1, X1, yy + 2, "#56646d")
    F.blocked |= cells(x0, y0, x1, y1)
low_wall(0, 0, 4, 9); low_wall(PIPES[0], PIPES[1], 4, 9)
F.face(6, 21, 9, "steel", top=False, rows=2)                                    # las caras de la pasarela (filas 8-9) y de la cornisa (6-7)
F.face(22, W - 1, 7, "steel", top=False, rows=2)
# los muros del rellano y del pasillo, de una pieza (fuera, lo oscuro): la tapa en sombra con su canto solo por fuera, asi las esquinas casan;
# abajo, el muro con el hueco de la puerta del almacen, a ras de los demas
CAPS = (cells(4, 14, 4, 33) | cells(9, 18, 9, 33) | cells(4, 33, 9, 33) | cells(9, 18, 27, 18) | cells(27, 14, 27, 18)) - {(x, 33) for x in EXIT}
def cap_union(cs):
    for x, y in cs:
        X0, Y0 = x * A, y * A; n = lambda dx, dy: (x + dx, y + dy) in cs
        R(X0, Y0, X0 + A, Y0 + A, "#2c343a")
        if not n(-1, 0): R(X0, Y0, X0 + 3, Y0 + A, "#262d33"); R(X0, Y0, X0 + 2, Y0 + A, "#3c464d"); R(X0 + 2, Y0, X0 + 3, Y0 + A, "#5a666e")
        if not n(1, 0): R(X0 + A - 3, Y0, X0 + A, Y0 + A, "#262d33"); R(X0 + A - 2, Y0, X0 + A, Y0 + A, "#3c464d")
        if not n(0, -1): R(X0, Y0, X0 + A, Y0 + 3, "#262d33"); R(X0, Y0, X0 + A, Y0 + 2, "#3c464d"); R(X0, Y0 + 2, X0 + A, Y0 + 3, "#5a666e")
        if not n(0, 1): R(X0, Y0 + A - 3, X0 + A, Y0 + A, "#262d33"); R(X0, Y0 + A - 2, X0 + A, Y0 + A, "#3c464d")
        for dx, dy in ((-1, -1), (1, -1), (-1, 1), (1, 1)):                       # (esquinas de dentro: el canto, tambien en el rincon)
            if n(dx, 0) and n(0, dy) and not n(dx, dy):
                cx, cy = X0 + (0 if dx < 0 else A - 2), Y0 + (0 if dy < 0 else A - 2); R(cx, cy, cx + 2, cy + 2, "#3c464d")
    F.blocked |= cs; F.cap_cells |= cs
cap_union(CAPS)

# lamparitas en la pared del fondo, con su luz (las del montacargas), y dos rejillas de ventilacion
mc.wall_lamps(F, [13 * A + 4, 19 * A + 4, 25 * A + 4, 31 * A + 4], 18)
VENT = hn.VENT.copy(); VENT[..., :3] = hn.blue(VENT[..., :3])                   # (la de la nave del horno, en acero azulado)
for vx in (16 * A + 6, 28 * A + 6): F.obj.alpha_composite(Image.fromarray(VENT), (vx, 30))
F.d = d = ImageDraw.Draw(F.obj)

# el tunel de la cascada, en el muro (filas 1-2): la boca con su marco de acero remachado y, dentro, lo hondo y el agua que corre hacia fuera
TX0, TX1, TY0, TY1 = FALL[0] * A, (FALL[1] + 1) * A, 1 * A - 2, 3 * A
F.obj.paste((0, 0, 0, 0), (TX0, TY0, TX1, 4 * A))                               # (fuera la pared: aqui el tunel y, debajo, la cresta del agua)
R(TX0, TY0, TX1, TY0 + 8, "#030405"); R(TX0, TY0 + 8, TX1, 2 * A + 6, (3, 4, 5, 150))   # (la sombra del dintel sobre el agua que asoma)
R(TX0, TY0 + 6, TX0 + 3, TY1, (20, 26, 30, 200)); R(TX1 - 3, TY0 + 6, TX1, TY1, (20, 26, 30, 200))   # sus paredes, en perspectiva
for xx, yy0, yy1 in ((TX0 - 4, TY0 - 4, TY1), (TX1, TY0 - 4, TY1)):             # el marco: montantes de acero y el dintel, con luz arriba y remaches
    R(xx, yy0, xx + 4, yy1, "#56646d"); R(xx, yy0, xx + 1, yy1, "#93a3ad"); R(xx + 3, yy0, xx + 4, yy1, "#262e34")
R(TX0 - 4, TY0 - 6, TX1 + 4, TY0, "#56646d"); R(TX0 - 4, TY0 - 6, TX1 + 4, TY0 - 5, "#a6b4bd"); R(TX0 - 4, TY0 - 1, TX1 + 4, TY0, "#262e34")
for xx in range(TX0 + 2, TX1, 8): R(xx, TY0 - 4, xx + 2, TY0 - 2, "#a6b4bd")

# los tubos que bajan al agua (captura 6): un racimo de dos, de grosores distintos, que salen del muro con su codo, con abrazaderas, y se meten
# en el rio
PX = PIPES[0] * A + 2
mc._cluster(F, PX, (14, 9), 1 * A + 10, 10 * A + 10, (3 * A + 4, 6 * A + 4, 8 * A + 12))
PY = 1 * A - 4                                                                  # arriba, entran en el muro por su placa de anclaje: acero con
R(PX - 4, PY, PX + 28, PY + 12, "#3d484f"); R(PX - 4, PY, PX + 28, PY + 1, "#93a3ad")   #   la luz arriba, sus tornillos y su sombra
R(PX - 4, PY + 11, PX + 28, PY + 12, "#232a30"); R(PX - 4, PY + 12, PX + 28, PY + 14, (8, 12, 22, 90))
for xx in (PX - 2, PX + 12, PX + 25): R(xx, PY + 3, xx + 2, PY + 5, "#a6b4bd"); R(xx, PY + 8, xx + 2, PY + 10, "#a6b4bd")
for xx in range(PX - 3, PX + 27, 3): R(xx, 10 * A + 9 + (xx % 2), xx + 2, 10 * A + 10 + (xx % 2), "#93ba8f")   # el agua revuelta donde entran

# el puentecito: rejilla (la de las pasarelas del horno, en acero azulado) sobre dos vigas, y su sombra en el agua; los escalones
BX0, BX1 = 22 * A, 24 * A
grate = F.tiled(hn.blue(hn.GRATE))
for x, y in BRIDGE: F.obj.alpha_composite(Image.fromarray(np.dstack([grate[y * A:(y + 1) * A, x * A:(x + 1) * A], np.full((A, A), 255, np.uint8)])), (x * A, y * A))
F.d = d = ImageDraw.Draw(F.obj)
for xx in (BX0, BX1 - 3): R(xx, 8 * A, xx + 3, 14 * A, "#4b5a64"); R(xx, 8 * A, xx + 1, 14 * A, "#93a3ad")
R(BX0 - 3, 8 * A + 2, BX0, 14 * A, (8, 12, 22, 90)); R(BX1, 8 * A + 2, BX1 + 4, 14 * A, (8, 12, 22, 70))   # su sombra en el agua
F.obj.paste((0, 0, 0, 0), (BX0, 6 * A, BX1, 8 * A))                             # (la cara de la cornisa, fuera: los escalones)
flight_up(R, BX0, BX1, 6 * A, 8 * A); F.stairs |= STEPS; F.blocked -= STEPS
for yy, xs in ((5 * A + 10, (BX0, BX1)), (14 * A + 2, (BX0, BX1))):             # franjas de aviso pintadas al pie y en lo alto del puente
    for xx in range(xs[0], xs[1]):
        for k in range(4): d.point((xx, yy + k), fill=C("#c9a94a" if ((xx + yy + k) // 3) % 2 == 0 else "#2a2e2c"))

# la puerta 7 de la base: su hueco (dos de ancho, la hoja es un evento), la placa y el lector
dx = DOOR[0]
F.door_gaps([(dx, DOOR[1]), (dx + 1, DOOR[1])])
F.obj.paste((0, 0, 0, 0), ((dx + 1) * A - 3, (DOOR[1] - 1) * A + 2, (dx + 1) * A + 1, (DOOR[1] + 1) * A - 2))   # (un solo marco)
Room.plaque(F, (dx + 2) * A + 3, (DOOR[1] - 2) * A + 5, 7); F.reader((dx + 2) * A + 2, (DOOR[1] + 1) * A - 27)

# la puerta 7 del almacen (abajo): su hueco, como la salida de la sala del montacargas; con la escarcha del frigorifico, que se cuela y se va
# perdiendo pasillo arriba
exit_gap(R, d, C, EXIT[0] * A, (EXIT[1] + 1) * A, 33 * A)
for y in range(26, 34):                                                         # (el suelo, cada vez mas frio hacia la puerta, y escarcha a
    for x in range(5, 9):                                                       #   motas junto a ella, que se van espaciando)
        blk = F.G[y * A:(y + 1) * A, x * A:(x + 1) * A]; mc.chill(blk, 0.26 * (y - 25) / 8)
_g0 = F.G.copy(); mc.rime(F, CORRIDOR)                                           #   la de los pies de las paredes (la del piso 3 del montacargas),
_w = np.clip((np.arange(AH) - 28 * A) / (5 * A), 0, 1)[:, None, None]           #   solo junto a la puerta
F.G[:] = (_g0 * (1 - _w) + F.G * _w).astype(np.uint8)

# racimos de tubos a lo largo de los muros del pasillo (captura 1: la conduccion de la pared), de grosores distintos
mc._cluster(F, 4 * A + 3, (5, 3), 14 * A + 4, 33 * A, (16 * A, 21 * A, 27 * A))
mc._cluster(F, 9 * A + 4, (4, 6), 18 * A + 4, 33 * A, (19 * A + 8, 24 * A, 30 * A))

# =============================== BARANDILLAS ===============================
# de frente: la de la pasarela y la de la cornisa (delante: tapan a quien va por ellas, prioridad 1) y la del rellano, sobre el rio; los
# laterales del puente, de la pasarela al rellano, juntos con ellas en sus esquinas
def RF(x0, y0, x1, y1, c):
    c = C(c)
    if x1 <= x0 or y1 <= y0: return
    F.front.alpha_composite(Image.new("RGBA", (x1 - x0, y1 - y0), c), (x0, y0))
YW, YL, YC = 8 * A, 14 * A + 4, 6 * A                                           # bases: borde de la pasarela, del rellano y de la cornisa
barandilla.fence([(RF, 6 * A, BX0, YW), (R, 5 * A, BX0, YL), (R, BX1, 27 * A, YL), (RF, BX1, W * A, YC)],
                 [(R, BX0 - 4, YW, YL, False), (R, BX1, YC, YL, False), (R, 6 * A, 4 * A, YW, True)])   # (y la del lado izquierdo de la
#                                                                                 pasarela, junto a la puerta de la base: abajo, los tubos y el agua)
barandilla.fence([], [(RF, BX0 - 4, YC, YW, False)])                              # (entre la pasarela y los escalones)
barandilla.cast(lambda: F.obj, cmask(LANDING | CORRIDOR | WALKWAY | LEDGE | BRIDGE))

# =============================== LA LUZ VERDE DEL AGUA ===============================
# MGS1: todo el pasaje con una luz verdosa. Como el metal fundido del horno (horno.molten_glow), el agua radiactiva tine de verde lo que tiene
# cerca (paredes, caras, suelo, barandillas, tubos), mas cuanto mas cerca, en escalones (pixel art, nada borroso); y todo lleva un poco de
# ese tono. El agua, no: es la fuente
from scipy import ndimage
GLOW, AMBIENT = np.array((84, 178, 116), float), np.array((52, 92, 70), float)
_dist = ndimage.distance_transform_edt(~cmask(RIVER | CASCADE))
GLOW_F = (np.round(0.28 * np.exp(-_dist / 36) * 12) / 12)[..., None]
AMB_F = 0.06
def green(a, X=0, Y=0):                                                         # (a: RGB o RGBA, en su sitio del mapa a partir de X, Y)
    h_, w_ = a.shape[:2]; f = GLOW_F[Y:Y + h_, X:X + w_]
    lit = (np.abs(a[..., :3].astype(int) - np.array(hexc("#0b0e12"))).sum(-1) > 6)[..., None]   # (lo negro de fuera, no: alli no hay nada)
    t = np.clip(a[..., :3] * (1 - f - AMB_F) + GLOW * f + AMBIENT * AMB_F, 0, 255).astype(np.uint8)
    a[..., :3] = np.where(lit, t, a[..., :3])
    return a
green(F.G)
for name in ("obj", "front", "up", "air"):
    setattr(F, name, Image.fromarray(green(np.array(getattr(F, name))), "RGBA"))
F.d = d = ImageDraw.Draw(F.obj)

# =============================== TRAMPILLAS (baldosas sueltas: las ponen sus eventos, trampillas.rb) ===============================
extra_tiles = {}
for i, (tx, ty, tw, th) in enumerate(TRAPS):
    for st, im_ in enumerate(trap_frames(tw, th)[1:], 1):                       # (cerrada no hace falta: es el suelo, camuflada)
        a_ = np.asarray(im_)
        for k in range(tw * th):                                                # (con la misma luz que el suelo de su sitio)
            extra_tiles[f"trap{i}_{st}_{k}"] = green(a_[(k // tw) * A:(k // tw + 1) * A, (k % tw) * A:(k % tw + 1) * A].copy(), (tx + k % tw) * A, (ty + k // tw) * A)

# =============================== COMPROBAR Y GUARDAR ===============================
DOOR_CELLS = {(dx + i, DOOR[1] - k) for i in (0, 1) for k in range(3)}
WALK = ((WALKWAY | LEDGE | STEPS | BRIDGE | LANDING | CORRIDOR) - F.blocked) | DOOR_CELLS | {(x, 33) for x in EXIT}
F.edge_bits.update({(x, 7): 1 for x in range(6, 22)})   # (de la pasarela no se baja al agua; la barandilla)
F.edge_bits.update({(x, 5): 1 for x in range(22, W) if (x, 6) not in STEPS})
F.edge_bits.update({(x, 14): 8 for x in range(5, 27) if (x, 13) not in BRIDGE})
F.edge_bits.update({(21, y): 4 for y in (6, 7)})                                # (ni por el lado derecho de la pasarela, bajo la cornisa)
seen, todo = set(), [(EXIT[0], 32)]
while todo:
    c = todo.pop()
    if c in seen or c not in WALK: continue
    seen.add(c); todo += [(c[0] + dx_, c[1] + dy_) for dx_, dy_ in ((1, 0), (-1, 0), (0, 1), (0, -1))]
assert seen == WALK, f"casillas sueltas: {sorted(WALK - seen)}"
for c in [RATION, *AMMO, *WILD]: assert c in seen, f"no se llega a {c}"
n = F.save("pasaje", "Shadow Moses Sewer Passage", WALK, extra_tiles=extra_tiles)
j = json.load(open(OUT + "pasaje_blocks.json")); j["autotile_join"] = {CUR: [FALLW]}   # (el rio, sin borde bajo la cascada: blocks_map.rb)
json.dump(j, open(OUT + "pasaje_blocks.json", "w"))
json.dump({"exit": [[x, 33] for x in EXIT], "arrive": [EXIT[0], 32], "door": list(DOOR), "base_arrive": [DOOR[0], DOOR[1] + 1],
           "traps": TRAPS, "ration": list(RATION), "ammo": [list(c) for c in AMMO], "wild": [list(c) for c in WILD],
           "zone": [5, 4, 33, 17]}, open(OUT + "pasaje_points.json", "w"))

# la vista previa, con el agua (su primer fotograma, compuesta como el autotile de RMXP: las cuartas partes de cada casilla segun sus vecinos)
from foso_metal import QUART
def compose(name, cs, join=()):
    fr = np.array(Image.open(OUT + name + ".png").convert("RGBA"))[::2, ::2][:, :48]
    def same(c): return not (0 <= c[0] < W and 0 <= c[1] < H) or c in cs or c in join
    for (x, y) in cs:
        for (qx, qy), src in QUART.items():
            ddx, ddy = (1 if qx else -1), (1 if qy else -1)
            hv, vv, dd = same((x + ddx, y)), same((x, y + ddy)), same((x + ddx, y + ddy))
            sx, sy = src["c" if hv and vv and dd else "i" if hv and vv else "v" if vv else "h" if hv else "o"]
            q = fr[sy:sy + 8, sx:sx + 8]; Y0, X0 = y * A + qy * 8, x * A + qx * 8
            al = q[..., 3:4] / 255.0; F.G[Y0:Y0 + 8, X0:X0 + 8] = (q[..., :3] * al + F.G[Y0:Y0 + 8, X0:X0 + 8] * (1 - al)).astype(np.uint8)
compose(CUR, RIVER, CASCADE); compose(FALLW, CASCADE)
prev = Image.fromarray(F.G).convert("RGBA")
for layer in (F.obj, F.up, F.air, F.front): prev.alpha_composite(layer)
prev.resize((AW * 2, AH * 2), Image.NEAREST).save("work/capturas/pasaje_mapa.png")
print(f"pasaje subterraneo: {n} baldosas; {len(WALK)} casillas transitables")
