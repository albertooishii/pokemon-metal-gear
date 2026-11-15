#!/usr/bin/env python3
"""El alto horno (MGS1, tras la puerta 6 del campo nevado; mapa 115), del plano aprobado (work/planos/horno_plano.py: "montamos todo asi y
vamos refinando con el mapa construido"), con las piezas de tools/blocks/horno.py. Dos alturas: el suelo (1F), con el foso de metal fundido
(autotile animado, tools/foso_metal.py) y, encima, las pasarelas (2F, puentes de Essentials: puentes.rb):
  - se entra por la puerta 6 de abajo (el pasillo de escaleras, otro mapa) a lo alto de la plataforma grande de rejilla, con cajas de acero
    encima; recto, la pasarela flotante; a la izquierda, sobre el foso; por la pared izquierda, arriba; a la derecha, la cornisa de la grua
    (su viga, por el oscuro de encima de la pared); arriba a la derecha, la pasarela ancha, con su escalera de lado metida dentro, que baja
    a la zona del montacargas (en su hueco de la pared de acero azulado); de la cornisa baja otra escalera a una isla pequena del foso
  - la pared con su puerta siempre abierta y el vapor en L invertida: el bidon tumbado y la caja de acero de la esquina, las boquillas de las
    paredes, el tubo con su valvula y la del suelo (los chorros, eventos: tools/horno.rb)
  - gateando, el laberinto de debajo de la plataforma (como los de la morfoesfera de Metroid Prime), de la zona del vapor a la isla de los
    objetos: se ve por la rejilla
Salida en work/blocks/: tileset, horno_blocks.json, horno_points.json y vistas previas (work/capturas/horno_mapa.png).
Uso: python3 tools/blocks/horno_blocks.py"""
import sys, json
sys.path.insert(0, "tools/blocks"); sys.path.insert(0, "tools")
import numpy as np
from PIL import Image, ImageDraw
from sotano import Floor, A, cells, OUT
from pasarela import grating, flight_up, deck_face
from hangar_rooms import Room
import horno as hn, foso_metal as fm, barandilla, torre
from grua_horno import rail_beam, FH as CRANE_H

W, H = 34, 34
# =============================== PLANO (el aprobado) ===============================
CORNISA = cells(2, 5, 15, 5)                                                    # la cornisa de la grua (2F, sin barandilla); su cara, filas 6-8
ISLA_UP = cells(2, 9, 5, 11)                                                    # la isla pequena de arriba a la izquierda, con un objeto
ST_ISLA = cells(2, 6, 3, 8)                                                     # su escalera, de la cornisa (metida en su cara)
WEST = cells(0, 5, 1, 19)                                                       # la pasarela de la pared izquierda (2F)
BAND = cells(2, 18, 20, 19)                                                     # la pasarela flotante (2F)...
NS = cells(19, 20, 20, 22)                                                      #   ...y su tramo que sube de la plataforma
TOPR = cells(16, 5, 25, 8)                                                      # la pasarela de arriba a la derecha (2F, 4 filas; cara 9-11)
SIDE = cells(20, 7, 25, 8)                                                      # su escalera de lado, metida en sus filas de abajo y su cara
MONTA = cells(26, 5, 32, 13)                                                    # la zona del montacargas (1F), con su hueco en la pared
LIFT = (28, 32)                                                                 #   (columnas; la plataforma, filas 3-4)
DOOR2 = (29, 30)                                                                # la pared de la zona (filas 14-15) y su puerta, siempre abierta
STEAM_V = cells(28, 16, 32, 25)                                                 # el vapor en L invertida: el brazo de arriba abajo...
STEAM_H = cells(21, 26, 32, H - 2)                                              #   ...y el de abajo, hacia la izquierda, hasta el laberinto
ISLA = cells(9, 23, 12, H - 2)                                                  # la isla de los objetos
PX0, PY0 = 13, 23                                                               # la plataforma (2F, x 13-20, filas 23-32), con el laberinto debajo
PLAT = cells(PX0, PY0, PX0 + 7, PY0 + 9)
MAZE = ["########",
        "#...#..#",
        "..#.#.##",
        "###...##",
        "#...#..#",
        "#.####.#",
        "#....#.#",
        "####.#..",
        "#......#",
        "########"]
PATHS = {(PX0 + i, PY0 + j) for j, row in enumerate(MAZE) for i, ch in enumerate(row) if ch == "."}
DOOR6 = (19, 20)                                                                # la puerta 6 (fila H-1), en la esquina de la plataforma
CRATES = [(14, 24), (16, 27), (14, 30)]                                         # las cajas de acero de encima (2x2), sin cortar el paso recto
DRUM, BOX = (28, 16), (28, 19)                                                  # tras la puerta, en la esquina: el bidon tumbado y la caja de acero
NOZZLES = [(33, 17, "l"), (33, 19, "l"), (27, 22, "r")]                         # boquillas del vapor en las paredes (y hacia donde echan)
VALVE = (29, 28)                                                                # el tubo con su valvula (2x2), en medio del brazo de abajo
FLOOR_VENT = (24, 32)                                                           # la boquilla del suelo
LAVA = ((cells(0, 9, 15, H - 1) | cells(16, 12, 26, H - 1)) - ISLA_UP - ISLA - PLAT - STEAM_H - cells(21, 24, 26, 25)
        - cells(26, 5, 33, 15) - cells(27, 16, 27, 25) - cells(9, H - 1, 33, H - 1))

F = Floor(W, H); R = F.R; C = Floor.C
def U(x0, y0, x1, y1, c, img=None):                                             # pintar en la capa del 2F (o en otra)
    img = img or F.up; c = C(c); x0, x1 = max(0, x0), min(F.AW, x1)
    if x1 <= x0 or y1 <= y0: return
    if c[3] == 255: ImageDraw.Draw(img).rectangle((x0, y0, x1 - 1, y1 - 1), fill=c)
    else: img.alpha_composite(Image.new("RGBA", (x1 - x0, y1 - y0), c), (x0, y0))
class UpF:                                                                      # (lo de hangar_rooms.Room, pintado en el 2F)
    high = set()
    def R(s, *a): U(*a)
    def O(s, x0, y0, x1, y1, c): ImageDraw.Draw(F.up).rectangle((x0, y0, x1 - 1, y1 - 1), outline=C(c))
    def shadow(s, X0, Y, X1, h=6): U(X0, Y, X1, Y + h - 2, (8, 12, 22, 100)); U(X0, Y + h - 2, X1, Y + h, (8, 12, 22, 45))
    def block(s, x, y, w, h): F.up_bits.update({(x + i, y + j): 15 for i in range(w) for j in range(h)})

# =============================== SUELOS ===============================
F.paint(STEAM_V | STEAM_H | ISLA | ISLA_UP, hn.FLOOR)
def blue(t):                                                                    # la chapa, en el acero azulado de la zona del montacargas
    L = hn.lum(t.astype(float)); return np.dstack([np.clip(L * k + a, 0, 255) for k, a in ((0.78, 4), (0.86, 8), (0.96, 14))]).astype(np.uint8)
F.paint(MONTA, blue(hn.FLOOR))
F.autos = {c: ("Molten metal", (15, 0, 0)) for c in LAVA}
# el laberinto (1F), debajo de la plataforma: sus pasillos, la chapa en penumbra; sus muros, maquinaria oscura con el canto de arriba con luz
for x, y in PLAT:
    X, Y = x * A, y * A
    if (x, y) in PATHS: F.G[Y:Y + A, X:X + A] = (hn.FLOOR.astype(float) * 0.8).astype(np.uint8)
    else:
        F.G[Y:Y + A, X:X + A] = (22, 19, 17); F.G[Y + 3:Y + A - 3, X + 3:X + A - 3] = (30, 26, 23)
        if (x, y - 1) not in PLAT or (x, y - 1) in PATHS: F.G[Y:Y + 2, X:X + A] = (70, 60, 52)
F.crawl |= PATHS; F.under |= PATHS

# =============================== MUROS ===============================
hn.wall(F, 0, 25, 4); hn.vents(F, 0, 15, 4, panels=(1, 3)); hn.vents(F, 16, 25, 4, panels=(1,)); hn.pipes(F, 16, 25, 4)
F.face(26, 33, 4, "steel", top=False, rows=4)                                   # la pared del montacargas, de acero azulado, con su hueco
X0, X1 = LIFT[0] * A, (LIFT[1] + 1) * A
F.obj.paste((0, 0, 0, 0), (X0, A, X1, 5 * A + 6))
for k, yy in enumerate(range(A, 3 * A)): R(X0, yy, X1, yy + 1, tuple(int(14 + 12 * k / (2 * A)) for _ in range(3)))   # el pozo, oscuro
for gx in (X0 + 3, X1 - 6): R(gx, A, gx + 3, 3 * A + 2, "#56626c"); R(gx, A, gx + 1, 3 * A + 2, "#8a98a2")              # sus guias
R(X0 + 1, 3 * A, X1 - 1, 5 * A, "#5d6872")                                      # la plataforma de carga, de rejilla, con su canto de franjas
for yy in range(3 * A + 3, 5 * A - 5, 3): R(X0 + 3, yy, X1 - 3, yy + 1, "#4a545d")
R(X0 + 1, 3 * A, X1 - 1, 3 * A + 2, "#8a98a2")
for k, xx in enumerate(range(X0 + 1, X1 - 1, 6)): R(xx, 5 * A - 4, min(xx + 6, X1 - 1), 5 * A, "#9a8440" if k % 2 == 0 else "#2c2e30")
R(X0, A, X0 + 1, 5 * A, "#2a3137"); R(X1 - 1, A, X1, 5 * A, "#2a3137")
F.blocked -= cells(LIFT[0], 3, LIFT[1], 4)
hn.ledge(F, 2, 15, 5)                                                           # la cornisa sobre el foso, con su cara y la luz del metal
o = np.array(F.obj); o[6 * A:9 * A, 2 * A:4 * A] = 0; F.obj.paste(Image.fromarray(o), (0, 0))   # su escalera a la isla, metida en la cara
flight_up(hn.oxido(R), 2 * A, 4 * A, 6 * A, 9 * A); F.blocked -= ST_ISLA; F.stairs |= ST_ISLA
deck_face(hn.oxido(R), 16 * A, 9 * A, 26 * A, 12 * A); F.blocked |= cells(16, 9, 25, 11)   # la cara de la pasarela de arriba a la derecha
hn.molten_glow(F, 16 * A, 26 * A, 9 * A, 12 * A)
hn.wall(F, 26, 32, 15, rows=2)                                                  # la pared de la zona del vapor, con su puerta siempre abierta
o = np.array(F.obj); o[14 * A:16 * A + 6, DOOR2[0] * A:(DOOR2[1] + 1) * A] = 0; F.obj.paste(Image.fromarray(o), (0, 0))
for xx in (DOOR2[0] * A - 3, (DOOR2[1] + 1) * A): R(xx, 14 * A, xx + 3, 16 * A, "#3a302a"); R(xx, 14 * A, xx + 1, 16 * A, "#86705f")
F.blocked -= cells(DOOR2[0], 14, DOOR2[1], 15)
hn.wall(F, 21, 26, 25, rows=2)                                                  # el muro bajo de encima del brazo de abajo (del foso)
F.caps([(27, 27, 16, 25), (33, 33, 5, H - 2)])                                  # la pared de la izquierda del brazo de arriba abajo y la de la derecha
for x in range(9, W):                                                           # abajo: el borde del mapa; la puerta 6, en la esquina de la plataforma
    if x not in DOOR6: R(x * A, (H - 1) * A, (x + 1) * A, H * A, "#0b0e12")
torre.exit_bottom(F, DOOR6, H - 1, mat=False)                                  # (el felpudo, en el 2F: abajo)
rail_beam(R, 2 * A, 16 * A, 6 * A - CRANE_H + 6)                                # la viga carril de la grua, por el oscuro de encima de la pared

# =============================== EL VAPOR ===============================
def lying_drum(x, y):                                                           # bidon grande tumbado (2x2; quimico, gris verdoso), el eje de lado a lado
    X0, X1, Y0, Y1 = x * A + 2, (x + 2) * A - 2, y * A - 6, (y + 2) * A - 3
    BODY = [C(c) for c in ("#7d9486", "#6b8275", "#5d7266", "#506357", "#43554a", "#38483f")]
    for k, yy in enumerate(range(Y0, Y1)):
        R(X0 + 4, yy, X1 - 4, yy + 1, BODY[min(len(BODY) - 1, k * len(BODY) // (Y1 - Y0))])
    for xx in (X0 + 4 + (X1 - X0 - 8) // 3, X0 + 4 + 2 * (X1 - X0 - 8) // 3): R(xx, Y0, xx + 2, Y1, "#3e4f45"); R(xx, Y0, xx + 1, Y1, "#8aa092")   # aros
    d = F.d; d.ellipse((X0, Y0, X0 + 9, Y1 - 1), fill=C("#9cb2a4"), outline=C("#26302b")); d.ellipse((X0 + 2, Y0 + 5, X0 + 6, Y1 - 6), fill=C("#7f9588"))   # tapa (luz)
    d.ellipse((X1 - 9, Y0, X1 - 1, Y1 - 1), fill=C("#38483f"), outline=C("#26302b"))   # el otro lado, en sombra
    R(X0 + 4, Y0, X1 - 4, Y0 + 1, "#26302b"); R(X0 + 4, Y1 - 1, X1 - 4, Y1, "#26302b")
    F.shadow(X0 + 2, Y1, X1 - 2); F.blocked |= cells(x, y, x + 1, y + 1); F.high |= cells(x, y - 1, x + 1, y - 1)
lying_drum(*DRUM)
Room.steel_boxes(F, BOX[0], BOX[1], 2, cols=1)
def nozzle(x, y, to):                                                           # boquilla del vapor en una pared: tubo con su brida y la boca
    cy = y * A + 6
    if to == "l": X0 = x * A - 7
    else: X0 = (x + 1) * A
    R(X0, cy, X0 + 7, cy + 5, "#6e5a4e"); R(X0, cy, X0 + 7, cy + 1, "#a08672"); R(X0, cy + 4, X0 + 7, cy + 5, "#3a302a")
    bx = X0 if to == "l" else X0 + 5; R(bx, cy - 2, bx + 2, cy + 7, "#86705f"); R(bx, cy - 2, bx + 2, cy - 1, "#b29a86")
for n in NOZZLES: nozzle(*n)
vx, vy = VALVE                                                                  # el tubo con su valvula: baja del techo, con bocas arriba y abajo
X0, X1, Y0, Y1 = vx * A + 6, (vx + 2) * A - 6, vy * A - 6, (vy + 2) * A - 2
for k, c in enumerate(hn.PIPE): R(X0 + k * (X1 - X0) // len(hn.PIPE), Y0, X0 + (k + 1) * (X1 - X0) // len(hn.PIPE), Y1, c)
for yy in (Y0 + 4, Y1 - 6): R(X0 - 3, yy, X1 + 3, yy + 3, "#6a584c"); R(X0 - 3, yy, X1 + 3, yy + 1, "#b29a86")
cx, cy = (X0 + X1) // 2, (Y0 + Y1) // 2
F.d.ellipse((cx - 7, cy - 4, cx + 7, cy + 4), outline=C("#8a3a2a"), width=2); R(cx - 1, cy - 4, cx + 1, cy + 4, "#8a3a2a"); R(cx - 7, cy - 1, cx + 7, cy + 1, "#8a3a2a")
F.shadow(X0 - 2, Y1, X1 + 2); F.blocked |= cells(vx, vy, vx + 1, vy + 1); F.high |= cells(vx, vy - 1, vx + 1, vy - 1)
fx, fy = FLOOR_VENT                                                             # la boquilla del suelo: rejilla redonda
F.d.ellipse((fx * A + 3, fy * A + 4, fx * A + 13, fy * A + 11), fill=C("#2e2926"), outline=C("#7c7268"))
for xx in range(fx * A + 5, fx * A + 12, 2): R(xx, fy * A + 5, xx + 1, fy * A + 10, "#4a433e")

# =============================== 2F ===============================
UPPER_G = WEST | BAND | NS | (TOPR - SIDE)
SOLID = cells(0, 5, 1, 8) | TOPR
def clear(x0, y0, x1, y1): ImageDraw.Draw(F.up).rectangle((x0, y0, x1 - 1, y1 - 1), fill=(0, 0, 0, 0))
grating(hn.oxido(U), clear, UPPER_G, SOLID)                                     # las pasarelas: por la rejilla de los puentes se ve el metal
ta = np.array(F.up)                                                             # la plataforma: chapa perforada de ranuras (la rejilla de gatear, la A)
T0, T1, L0, L1 = PY0 * A, (PY0 + 10) * A, PX0 * A, (PX0 + 8) * A
ta[T0:T1, L0:L1] = hn._slots(L1 - L0, T1 - T0, (14, 12, 12, 60))
ta[T0:T0 + 2, L0:L1] = hn.SLOT[4] + (255,); ta[T0 + 2, L0:L1] = hn.SLOT[3] + (255,)
ta[T0:T1, L0:L0 + 2] = hn.SLOT[3] + (255,); ta[T0:T1, L1 - 2:L1] = hn.SLOT[1] + (255,)
F.up = Image.fromarray(ta)
for cx_, cy_ in CRATES: Room.steel_boxes(UpF(), cx_, cy_, 2, cols=1)
Room.mat(UpF(), DOOR6[0] * A + 1, (H - 2) * A + 8, (DOOR6[1] + 1) * A - 1, (H - 1) * A + 8)
# la escalera de lado, metida en la pasarela: baja hacia la derecha 3 alturas en 12 peldanos (de la fila 7 a la zona del montacargas),
# comiendose su parte de abajo y su cara; arriba, el corte de la pasarela, en sombra; a su lado de delante, la zanca y el pasamanos
o = np.array(F.obj); o[7 * A:12 * A, 20 * A:26 * A] = 0; F.obj.paste(Image.fromarray(o), (0, 0))
STEP = [C(c) for c in ("#b29a86", "#9a8270", "#86705f", "#6e5a4e", "#4a3c35", "#352b26")]
for i in range(12):
    x, top = 20 * A + 8 * i, 7 * A + 4 * i; lit = 1 - i / 11 * 0.35
    sh = lambda c: tuple(int(v * lit) for v in c[:3])
    R(x, 7 * A, x + 8, top, "#2a221e")                                          # el corte (la pared del hueco), en sombra
    R(x, top, x + 8, top + 2 * A, sh(STEP[2])); R(x, top, x + 8, top + 2, sh(STEP[0])); R(x, top + 2, x + 1, top + 2 * A, sh(STEP[4]))
    for yy in range(top + 6, top + 2 * A - 2, 6): R(x + 2, yy, x + 7, yy + 1, sh(STEP[3]))
    R(x, top + 2 * A, x + 8, 12 * A, sh(STEP[5]))                               # la zanca de delante, en sombra, hasta abajo
    R(x, top + 2 * A, x + 8, top + 2 * A + 2, sh(STEP[3]))
    R(x, top + 2 * A - 13, x + 1, top + 2 * A, "#86705f")                       # sus postes
d = ImageDraw.Draw(F.obj); d.line((20 * A, 9 * A - 13, 26 * A, 9 * A - 13 + 48), fill=C("#c0a088"), width=2)   # el pasamanos, en diagonal
F.blocked |= SIDE | cells(20, 9, 25, 11)
# barandillas (la de todo el juego, en oxido): por donde se cae al foso o a otro piso
RB, RF, RO = hn.oxido(U, True), hn.oxido(lambda *a: U(*a, img=F.front), True), hn.oxido(R, True)
barandilla.rail_h_px(RB, 20 * A, 26 * A, 7 * A, True, False)                    # el borde del hueco de la escalera de lado
barandilla.rail_h_px(RF, 16 * A, 20 * A, 9 * A, False, True)                    # el borde de delante de la pasarela, hasta la escalera
barandilla.rail_v_px(RB, 26 * A - 5, 5 * A - 13, 7 * A, 7 * A, False, False)    # su lado derecho, sobre la zona del montacargas
barandilla.rail_v_px(RB, 2 * A - 5, 6 * A, 18 * A, 18 * A, False, False)        # la de la pared izquierda, sobre la escalera y el foso
barandilla.rail_h_px(RB, 2 * A, 21 * A, 18 * A, False, False)                   # la flotante: detras, sobre el foso
barandilla.rail_h_px(RF, 2 * A, 19 * A, 20 * A, False, False)                   #   delante, hasta su tramo de la plataforma
barandilla.rail_v_px(RB, 19 * A - 3, 20 * A, 23 * A, 23 * A, False, False)     #   y los lados de ese tramo, hasta la plataforma
barandilla.rail_v_px(RB, 21 * A - 5, 18 * A, H * A - A, H * A - A, False, False)   # el lado derecho, de la flotante a abajo (sobre el vapor)
barandilla.rail_h_px(RB, PX0 * A, 19 * A - 3, PY0 * A, True, False)             # la plataforma: detras, sobre el foso
barandilla.rail_v_px(RB, PX0 * A + 1, PY0 * A, (H - 1) * A, (H - 1) * A, False, False)   # y su lado izquierdo, sobre la isla
up_mask = np.zeros((F.AH, F.AW), bool)
for x, y in UPPER_G | PLAT: up_mask[y * A:(y + 1) * A, x * A:(x + 1) * A] = True
barandilla.cast(lambda: F.up, up_mask, blend=True)
F.upper |= UPPER_G | PLAT
LEVEL2 = F.upper | CORNISA
for (x, y) in F.upper:                                                          # sus bordes que no se cruzan (barandilla, borde)
    if (x, y) in F.up_bits: continue
    F.up_bits[(x, y)] = sum(bit for (dx, dy), bit in (((0, 1), 1), ((-1, 0), 2), ((1, 0), 4), ((0, -1), 8)) if (x + dx, y + dy) not in LEVEL2)
F.up_bits.update({(x, H - 2): F.up_bits[(x, H - 2)] & ~1 for x in DOOR6})     # (la salida, por la puerta 6)

# =============================== GUARDAR ===============================
walk = (MONTA | cells(LIFT[0], 3, LIFT[1], 4) | cells(DOOR2[0], 14, DOOR2[1], 15) | STEAM_V | STEAM_H | ISLA | ISLA_UP | CORNISA | ST_ISLA
        | PATHS) - F.blocked | PATHS | ST_ISLA
n = F.save("horno", "Shadow Moses Blast Furnace", walk)
json.dump({"upper": sorted(F.upper), "arrive": [[x, H - 2] for x in DOOR6], "top": [[x, 6] for x in (2, 3)], "bottom": [[x, 8] for x in (2, 3)],
           "door6": [list(DOOR6), H - 1], "lift": [LIFT[0], 3, LIFT[1], 4], "door2": [list(DOOR2), 15], "crane": [2, 15, 5],
           "nozzles": NOZZLES, "valve": list(VALVE), "floor_vent": list(FLOOR_VENT), "maze_in": [PX0 + 7, PY0 + 7], "maze_out": [PX0, PY0 + 2],
           "side_stairs": [20, 8, 26, 11], "isla_up": [4, 10], "lava": sorted(LAVA)},
          open(OUT + "horno_points.json", "w"))
# vista previa (con el metal fundido, que en el mapa es un autotile animado)
im = Image.fromarray(F.G).convert("RGBA"); im.alpha_composite(Image.fromarray(fm.compose(LAVA, fm.FRAMES[0], W, H)))
for L in (F.obj, F.up, F.front, F.air): im.alpha_composite(L)
im.resize((im.width * 2, im.height * 2), Image.NEAREST).save("work/capturas/horno_mapa.png")
print(f"horno: {n} tiles; work/capturas/horno_mapa.png")
