#!/usr/bin/env python3
"""El alto horno (MGS1, tras la puerta 6 del campo nevado; mapa 115), del plano aprobado (work/planos/horno_plano.py: "montamos todo asi y
vamos refinando con el mapa construido"), con las piezas de tools/blocks/horno.py. Dos alturas: el suelo (1F), con el foso de metal fundido
(autotile animado, tools/foso_metal.py) y, encima, las pasarelas (2F, puentes de Essentials: puentes.rb):
  - se entra por la puerta 6 de abajo (el pasillo de escaleras, otro mapa) a lo alto de la plataforma grande de rejilla, con cajas de acero
    encima; recto, la pasarela flotante; a la izquierda, sobre el foso; por la pared izquierda, arriba; a la derecha, la cornisa de la grua
    (su viga, por el oscuro de encima de la pared); arriba a la derecha, la pasarela ancha y, en su punta, un rellano del que
    baja una escalera como la del Hangar (el autor) a la zona del montacargas (en su hueco de la pared de acero azulado); de la cornisa baja otra escalera a una isla pequena del foso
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

W, H = 42, 34                                                                   # (6 mas a la derecha que el plano: la zona del montacargas mas ancha y
                                                                                #   el brazo de abajo del vapor mas largo; el autor)
# =============================== PLANO (el aprobado) ===============================
CORNISA = cells(2, 5, 15, 5)                                                    # la cornisa de la grua (2F, sin barandilla); su cara, filas 6-8
ISLA_UP = cells(0, 9, 5, 11)                                                    # la isla pequena de arriba a la izquierda, con un objeto (hasta la pared,
UNDER_W = cells(0, 9, 1, 11)                                                    #   por debajo de la pasarela de la pared izquierda: el autor)
ST_ISLA = cells(2, 6, 3, 8)                                                     # su escalera, de la cornisa (metida en su cara)
WEST = cells(0, 5, 1, 19)                                                       # la pasarela de la pared izquierda (2F)
BAND = cells(2, 18, 19, 19)                                                     # la pasarela flotante (2F)...
NS = cells(18, 20, 19, 21)                                                      #   ...y su tramo que sube de la plataforma
TOPR = cells(16, 5, 25, 8)                                                      # la pasarela de arriba a la derecha (2F, 4 filas; cara 9-11)
LANDING = cells(26, 5, 27, 6)                                                   # su rellano, en su punta (2F), y la escalera que baja de el, como la
STAIR = cells(26, 7, 27, 10)                                                    #   del Hangar, de dos casillas (el autor), pegada a su cara, al suelo azulado
MONTA = cells(26, 5, 40, 11)                                                    # la zona del montacargas (1F)
LIFT = (34, 38)                                                                 #   su puerta: la compuerta de persiana (la de la zona de cabezas nucleares;
                                                                                #   centrada con la puerta del vapor: el autor)
                                                                                #   y la puerta de carga, compuerta.py), de 5, centrada, con sus dos luces
DOOR2 = 36                                                                      # la pared de la zona (la de la nave, filas 12-15) y su puerta: la normal del
                                                                                #   juego (la corredera de las armerias, sin tarjeta; la hoja, un evento)
STEAM_V = cells(33, 16, 40, 25)                                                 # el vapor en L invertida: el brazo de arriba abajo...
STEAM_H = cells(21, 26, 40, H - 2)                                              #   ...y el de abajo, hacia la izquierda, hasta el laberinto
ISLA = cells(7, 23, 12, H - 2)                                                  # la isla de los objetos (dos mas ancha, para sus cajas: el autor)
ISLA_BOXES = (8, 24)                                                            #   y en ella, arriba, las cajas del original: la caja metalica grande (el autor)
PX0, PY0 = 13, 22                                                               # la plataforma (2F, x 13-20, filas 22-32: una mas arriba, a la altura de la
                                                                                #   pared del vapor de su derecha: el autor), con el laberinto debajo

MAZE = ["########",
        "########",
        "#...#..#",
        "###.#.##",                                                             # (su salida a la isla, en la fila de abajo de las dos que siguen,
        "###...##",                                                             #   para que su boca tenga tabique encima: el autor)
        "....#..#",
        "#.####.#",
        "#....#.#",
        "####.#..",
        "#......#",
        "########"]
PLAT = cells(PX0, PY0, PX0 + 7, PY0 + len(MAZE) - 1)
PATHS = {(PX0 + i, PY0 + j) for j, row in enumerate(MAZE) for i, ch in enumerate(row) if ch == "."}
DOOR6 = (18, 19)                                                                # la puerta 6 (fila H-1), en la esquina de la plataforma
MOUTHS = [(21, 30, True), (12, 27, False)]                                     # las bocas del laberinto, en los tabiques de sus lados (salidas laterales
                                                                                #   de B/N a ras de suelo, side_crawl; el autor): la entrada, desde el
                                                                                #   vapor, y la salida, a la isla de los objetos
CRATES = [(14, 24), (18, 27), (14, 30)]                                         # las cajas de acero de encima (2x2; la de la derecha, fuera de la barandilla: el
                                                                                #   autor; se rodea por la izquierda)
ARCH_CRATE = (27, 26)                                                           # en el brazo de abajo, a la derecha del arco de tubos (dejando una casilla), la caja
                                                                                #   metalica grande (la de la grua y el Muelle), de 3, pegada a la pared (el autor)
BOX_R = (39, 23)                                                                # (y en la de enfrente, otra pila igual, encima de su boquilla: el autor)
DRUMS = [(33, 15), (33, 17), (39, 30)]                                           # (el ultimo, sobre el Revivir de la esquina de abajo: el autor)
BOX = (33, 19)                                                    # tras la puerta, en la esquina: el bidon tumbado y la caja de acero
NOZZLES = [(41, 17, "l"), (41, 19, "l"), (32, 21, "r"), (41, 25, "l"),          # boquillas del vapor, solo en las paredes (MGS1; el autor), y hacia donde
           (37, 33, "u"), (32, 25, "d"), (26, 33, "u"), (22, 25, "d"), (30, 33, "u")]          #   echan: en el brazo de abajo, de la pared del arco (por sus tuberias pasa
                                                                                #   el vapor caliente) y de la de abajo, alternando
LAVA = ((cells(0, 9, 15, H - 1) | cells(16, 12, 32, H - 1)) - ISLA_UP - ISLA - PLAT - STEAM_H - cells(21, 22, 32, 25)
        - cells(26, 5, 41, 11) - cells(32, 12, 41, 15) - cells(32, 12, 32, 21) - cells(7, H - 1, 41, H - 1))   # (bajo la isla, el borde del mapa)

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
F.paint(MONTA | cells(DOOR2, 12, DOOR2, 15), hn.blue(hn.FLOOR))    # la chapa, en acero azulado (el autor); por el hueco de la puerta, su suelo
PIT = "Molten metal hidden"                                                     # el foso: un autotile vacio, solo su paso (no se pisa); el metal
Image.new("RGBA", (96, 128), (0, 0, 0, 0)).save(OUT + PIT + ".png")              #   lo pinta debajo calor_horno.rb, en su capa, que ondula (el autor)
F.autos = {c: (PIT, (15, 0, 0)) for c in LAVA}
# el laberinto (1F), debajo de la plataforma: sus pasillos, la chapa en penumbra; sus muros, maquinaria oscura con el canto de arriba con luz
for x, y in PLAT:
    X, Y = x * A, y * A
    if (x, y) in PATHS: F.G[Y:Y + A, X:X + A] = (hn.FLOOR.astype(float) * 0.8).astype(np.uint8)
    else:
        F.G[Y:Y + A, X:X + A] = (22, 19, 17); F.G[Y + 3:Y + A - 3, X + 3:X + A - 3] = (30, 26, 23)
        if (x, y - 1) not in PLAT or (x, y - 1) in PATHS: F.G[Y:Y + 2, X:X + A] = (70, 60, 52)
F.crawl |= PATHS; F.under |= PATHS | UNDER_W

# =============================== MUROS ===============================
hn.wall(F, 0, 27, 4); hn.vents(F, 0, 15, 4, panels=(1, 3)); hn.vents(F, 16, 25, 4, panels=(1,)); hn.pipes(F, 16, 27, 4)   # (hasta el rellano)
F.face(28, 41, 4, "steel", top=False, rows=4)                                   # la pared del montacargas, de acero azulado, y su puerta, centrada:
from compuerta import gate_swaps, draw_slide_gate                               #   la puerta corredera del original, cerrada (sus fotogramas abriendose,
from sotano import lift_lamps                                                   #   para el evento: gate<k>_<x>_<y>), con sus dos luces encima y, en el
GATE_SW = gate_swaps(F, LIFT[0] * A, (LIFT[1] + 1) * A, 5 * A, cells(LIFT[0] - 1, 2, LIFT[1] + 1, 4), draw=draw_slide_gate)   #   suelo de delante, las
lift_lamps(R, LIFT[0] * A, (LIFT[1] + 1) * A, 5 * A - 51)                      #   marcas en L (referencias/montacargas_puerta_mgs1_a/b.webp)
GX0, GX1, GY = LIFT[0] * A, (LIFT[1] + 1) * A, 5 * A
for (x, y, sx, sy) in ((GX0 + 2, GY + 3, 1, 1), (GX1 - 3, GY + 3, -1, 1), (GX0 + 2, GY + 2 * A - 3, 1, -1), (GX1 - 3, GY + 2 * A - 3, -1, -1)):
    R(min(x, x + sx * 9), min(y, y + sy * 2), max(x, x + sx * 9) + 1, max(y, y + sy * 2) + 1, "#aebac2")
    R(min(x, x + sx * 2), min(y, y + sy * 9), max(x, x + sx * 2) + 1, max(y, y + sy * 9) + 1, "#aebac2")
hn.ledge(F, 2, 15, 5)                                                           # la cornisa sobre el foso, con su cara y la luz del metal
o = np.array(F.obj); o[6 * A:9 * A, 2 * A:4 * A] = 0; F.obj.paste(Image.fromarray(o), (0, 0))   # su escalera a la isla, metida en la cara
flight_up(hn.oxido(R), 2 * A, 4 * A, 6 * A, 9 * A); F.blocked -= ST_ISLA; F.stairs |= ST_ISLA
deck_face(hn.oxido(R), 16 * A, 9 * A, 26 * A, 12 * A); F.blocked |= cells(16, 9, 25, 11)   # la cara de la pasarela de arriba a la derecha
hn.molten_glow(F, 16 * A, 26 * A, 9 * A, 12 * A)
hn.wall(F, 32, 40, 15)                                                          # la pared de la zona del vapor (la de la nave, 4 filas), con su
hn.vents(F, 32, 40, 15, panels=(0,))                                            #   puerta siempre abierta (2 filas) y el dintel encima, que tapa
hn.pipes(F, 33, DOOR2 - 1, 15); hn.pipes(F, DOOR2 + 1, 40, 15)                # (sus tuberias, como las de la nave, a los lados de la puerta: el autor)
F.door_gaps([(DOOR2, 15)])                                                      #   (su marco; el dintel, de dos filas en esta pared de cuatro,
F.blocked.discard((DOOR2, 12)); F.pri[(DOOR2, 12)] = 3                          #   tapa a quien pasa)
hn.wall(F, 21, 32, 25); hn.pipes(F, 21, 32, 25); hn.arch(F, 22, 25)         # la pared de encima del brazo de abajo (la de la nave), con sus tuberias
                                                                                #   (el autor) y, por delante, el arco de tubos
F.caps([(41, 41, 1, 11)])                                                       # (la pared de la derecha, en la zona del montacargas, de acero, como su sala;
F.cap_R = hn.oxido(R)                                                           #   los tabiques del vapor y del laberinto, en oxido, como la cara de sus
F.caps([(32, 32, 12, 21), (41, 41, 12, H - 2), (21, 21, 22, H - 2), (12, 12, 22, H - 2)])   #   bocas: el autor)                                  # el tabique de la izquierda del brazo de arriba abajo (hasta la pared de
                                                                                #   abajo, sobre ella, y desde lo alto de la de la puerta) y la de la derecha, hasta
                                                                                #   arriba, menos la ultima casilla, en negro (el autor); y los de los
for mx, my, ml in MOUTHS:                                                       #   lados del laberinto, pegados a la plataforma, con sus bocas (la cara
    F.side_crawl(mx, my, ml, face=lambda x_, yb, r: hn.wall(F, x_, x_, yb, r))   #   de encima, la de la pared de la nave: la A del autor)
BEHIND = cells(32, 12, 40, 14)                                                  # por detras de la pared de la puerta y de lo alto del tabique se pasa,
F.behind |= BEHIND; F.blocked -= BEHIND                                         #   tapado: solo se bloquea su pie, en perspectiva (como en los demas
                                                                                #   mapas: el autor; despues de los tabiques, que lo bloqueaban)
for x in range(7, W):                                                           # abajo: el borde del mapa; la puerta 6, en la esquina de la plataforma
    if x not in DOOR6: R(x * A, (H - 1) * A, (x + 1) * A, H * A, "#0b0e12")
torre.exit_bottom(F, DOOR6, H - 1)                                              # (su felpudo, mitad y mitad: la de arriba, en el 2F, abajo)
rail_beam(R, 2 * A, 16 * A, 6 * A - CRANE_H + 6)                                # la viga carril de la grua, por el oscuro de encima de la pared

# =============================== EL VAPOR ===============================
from nieve import drum                                                           # bidones de pie (los del Muelle), anchos, de 2 casillas: dos pegados
for x, y in DRUMS:                                                              #   al tabique, uno detras de otro, y despues las cajas de acero; otro, en el
                                                                                #   brazo de abajo, sobre el Revivir
    drum(F.d, C, x * A + 2, (x + 2) * A - 3, y * A - 8, (y + 2) * A - 2); F.blocked |= cells(x, y, x + 1, y + 1); F.high |= cells(x, y - 1, x + 1, y - 1)
    F.shadow(x * A + 2, (y + 2) * A, (x + 2) * A - 3)
Room.steel_boxes(F, BOX[0], BOX[1], 2, cols=1); Room.steel_boxes(F, *BOX_R, 2, cols=1)
from caja import metal_crate
def big_crate(x, y):                                                            # la caja metalica grande (la de la grua y el Muelle), de 3: su pie, en la
    X0, X1, Y1 = x * A + 1, (x + 3) * A - 1, (y + 1) * A - 1                    #   fila y; su tapa sube por la de encima (por detras, si se pasa, tapa)
    metal_crate(R, lambda x0, y0, x1, y1, c: F.d.rectangle((x0, y0, x1 - 1, y1 - 1), outline=C(c)), X0, Y1 - 32, X1, Y1)
    F.shadow(X0, Y1 + 1, X1); F.blocked |= cells(x, y, x + 2, y); F.high |= cells(x, y - 1, x + 2, y - 1)
big_crate(*ARCH_CRATE); big_crate(*ISLA_BOXES)
def nozzle(x, y, to):                                                           # boquilla del vapor en una pared: tubo con su brida y la boca
    if to in ("l", "r"):                                                        #   (de lado: en las de los lados; hacia abajo, al pie de la pared
        cy = y * A + 6; X0 = x * A - 7 if to == "l" else (x + 1) * A            #   de arriba; hacia arriba, en la de abajo)
        R(X0, cy, X0 + 7, cy + 5, "#6e5a4e"); R(X0, cy, X0 + 7, cy + 1, "#a08672"); R(X0, cy + 4, X0 + 7, cy + 5, "#3a302a")
        bx = X0 if to == "l" else X0 + 5; R(bx, cy - 2, bx + 2, cy + 7, "#86705f"); R(bx, cy - 2, bx + 2, cy - 1, "#b29a86")
    else:
        cx = x * A + 5; Y0 = (y + 1) * A - 3 if to == "d" else y * A - 5
        R(cx, Y0, cx + 6, Y0 + 8, "#6e5a4e"); R(cx, Y0, cx + 1, Y0 + 8, "#a08672"); R(cx + 5, Y0, cx + 6, Y0 + 8, "#3a302a")
        by = Y0 + 6 if to == "d" else Y0; R(cx - 2, by, cx + 8, by + 2, "#86705f"); R(cx - 2, by, cx + 8, by + 1, "#b29a86")
for n in NOZZLES: nozzle(*n)

# =============================== 2F ===============================
UPPER_G = WEST | BAND | NS | TOPR | LANDING
SOLID = cells(0, 5, 1, 8) | TOPR | LANDING
def clear(x0, y0, x1, y1): ImageDraw.Draw(F.up).rectangle((x0, y0, x1 - 1, y1 - 1), fill=(0, 0, 0, 0))
grating(hn.oxido(U), clear, UPPER_G, SOLID)                                     # las pasarelas: por la rejilla de los puentes se ve el metal
ta = np.array(F.up)                                                             # la plataforma: chapa perforada de ranuras (la rejilla de gatear, la A)
T0, T1, L0, L1 = PY0 * A, (PY0 + len(MAZE)) * A, PX0 * A, (PX0 + 8) * A
ta[T0:T1, L0:L1] = hn._slots(L1 - L0, T1 - T0, (14, 12, 12, 30))
ta[T0:T0 + 2, L0:L1] = hn.SLOT[4] + (255,); ta[T0 + 2, L0:L1] = hn.SLOT[3] + (255,)
ta[T0:T1, L0:L0 + 2] = hn.SLOT[3] + (255,); ta[T0:T1, L1 - 2:L1] = hn.SLOT[1] + (255,)
F.up = Image.fromarray(ta)
before = np.array(F.up)
for cx_, cy_ in CRATES: Room.steel_boxes(UpF(), cx_, cy_, 2, cols=1)
after = np.array(F.up); lid = np.zeros_like(after)                          # (su tapa, la fila de encima de su casilla, tambien delante
for cx_, cy_ in CRATES:                                                         #   (sotano.Floor front, prioridad 1): tapa a quien esta detras;
    sl = np.s_[(cy_ - 1) * A:cy_ * A, cx_ * A:(cx_ + 2) * A]                    #   la plataforma es un puente y en ella Snake va por encima)
    m = (after[sl] != before[sl]).any(-1); lid[sl][m] = after[sl][m]
F.front.alpha_composite(Image.fromarray(lid))
Room.mat(UpF(), DOOR6[0] * A + 1, (H - 2) * A + 8, (DOOR6[1] + 1) * A - 1, (H - 1) * A + 8)   # (la mitad de arriba, sobre la plataforma; la de abajo, en el hueco: exit_bottom)
flight_up(hn.oxido(R), 26 * A, 28 * A - 2, 7 * A, 11 * A); F.stairs |= STAIR      # la escalera (como la del Hangar: peldanos y su barandilla
                                                                                #   por el lado del suelo; por el otro, la pasarela y su cara)
# barandillas (la de todo el juego, en oxido): por donde se cae al foso o a otro piso
RB, RF, RO = hn.oxido(U, True), hn.oxido(lambda *a: U(*a, img=F.front), True), hn.oxido(R, True)
barandilla.fence([(RF, 16 * A, 26 * A - 1, 9 * A),                                           # la pasarela de arriba a la derecha: el borde de
                  (RB, 2 * A - 5, 20 * A - 1, 18 * A), (RF, 0, 18 * A + 1, 20 * A),                #   delante; la flotante,
                  (RB, PX0 * A + 1, 18 * A + 1, PY0 * A), (RB, 20 * A - 5, 21 * A - 1, PY0 * A)],   #   detras y delante; la plataforma, detras
                 [(RB, 26 * A - 5, 7 * A, 9 * A, False),                                         # (laterales: el de la de arriba, junto a la escalera;
                  (RB, 2 * A - 5, 6 * A, 18 * A, False),                                         #   el de la pared izquierda, sobre la isla y el foso;
                  (RB, 18 * A - 3, 20 * A, PY0 * A, False), (RB, 20 * A - 5, 18 * A, PY0 * A, False),   #   los del tramo de la flotante;
                  (RB, PX0 * A + 1, PY0 * A, (H - 1) * A, False), (RB, 21 * A - 5, PY0 * A, (H - 1) * A, False)])   #   y los de la plataforma)
up_mask = np.zeros((F.AH, F.AW), bool)
for x, y in UPPER_G | PLAT: up_mask[y * A:(y + 1) * A, x * A:(x + 1) * A] = True
barandilla.cast(lambda: F.up, up_mask, blend=True)
barandilla.fence([], [(RB, 28 * A - 5, 5 * A, 11 * A, True)])                  # la del rellano y la escalera, por el lado del suelo, desde la
floor_mask = np.zeros((F.AH, F.AW), bool)                                       #   pared hasta el pie (en el 2F: lo de la escalera sale en la
for x, y in MONTA - LANDING - STAIR: floor_mask[y * A:(y + 1) * A, x * A:(x + 1) * A] = True   #   capa de objetos: spill), con su sombra
barandilla.cast(lambda: F.obj, floor_mask)                                      #   en el suelo azulado
F.upper |= UPPER_G | PLAT; F.decks |= PLAT | UNDER_W | cells(0, 8, 1, 8)       # (la plataforma: un puente, como los del Hangar; y la pasarela de
                                                                                #   la pared izquierda sobre la isla, que tapa a quien pasa por debajo)
shade = np.zeros((F.AH, F.AW), float)
for (x, y) in F.upper:
    if (x, y + 1) not in F.upper:
        for k in range(A): shade[(y + 1) * A + k, x * A:(x + 1) * A] = np.maximum(shade[(y + 1) * A + k, x * A:(x + 1) * A], 0.55 - 0.025 * k)
    if (x + 1, y) not in F.upper: shade[y * A:(y + 1) * A, (x + 1) * A:(x + 1) * A + 8] = np.maximum(shade[y * A:(y + 1) * A, (x + 1) * A:(x + 1) * A + 8], 0.45)
for (x, y) in F.upper | F.blocked - LAVA: shade[y * A:(y + 1) * A, x * A:(x + 1) * A] = 0     # (no en lo alto ni en paredes y caras)
def add_shade(x0, y0, x1, y1, a): shade[y0:y1, x0:x1] = np.maximum(shade[y0:y1, x0:x1], a)
for (x, y) in UNDER_W: add_shade(x * A, y * A, (x + 1) * A, (y + 1) * A, 0.4)     # la isla, bajo la pasarela de la pared izquierda (por la rejilla)
for k in range(10): add_shade(16 * A, 12 * A + k, 26 * A, 12 * A + k + 1, 0.5 - 0.04 * k)   # al pie de la cara de la pasarela de arriba a la
add_shade(33 * A, 16 * A, 33 * A + 6, 22 * A, 0.4)                              #   derecha, en el metal; y a la derecha del tabique del vapor
add_shade(22 * A, 26 * A, 22 * A + 6, (H - 1) * A, 0.4)                          #   y del de la boca del laberinto
o = np.array(F.obj); g = F.G.astype(float)
for (x, y) in {(x, y) for y in range(H) for x in range(W)}:
    sl = shade[y * A:(y + 1) * A, x * A:(x + 1) * A]
    if not sl.any(): continue
    if (x, y) in LAVA:                                                          # (sobre el metal: una capa encima)
        t = o[y * A:(y + 1) * A, x * A:(x + 1) * A]; m = (sl > 0) & (t[..., 3] == 0)
        t[m] = np.dstack([np.full(sl.shape, 8), np.full(sl.shape, 12), np.full(sl.shape, 22), (sl * 255)]).astype(np.uint8)[m]
    else: g[y * A:(y + 1) * A, x * A:(x + 1) * A] *= (1 - sl)[..., None]
F.obj.paste(Image.fromarray(o), (0, 0)); F.G[:] = g.clip(0, 255).astype(np.uint8)
LEVEL2 = F.upper | CORNISA
for (x, y) in F.upper:                                                          # sus bordes que no se cruzan (barandilla, borde)
    if (x, y) in F.up_bits: continue
    F.up_bits[(x, y)] = sum(bit for (dx, dy), bit in (((0, 1), 1), ((-1, 0), 2), ((1, 0), 4), ((0, -1), 8)) if (x + dx, y + dy) not in LEVEL2)
F.up_bits.update({(x, H - 2): F.up_bits[(x, H - 2)] & ~1 for x in DOOR6})     # (la salida, por la puerta 6)
for x in (26, 27): F.up_bits[(x, 6)] &= ~1                                      # (del rellano a la escalera)

# =============================== GUARDAR ===============================
walk = ((MONTA - LANDING) | BEHIND | cells(DOOR2, 12, DOOR2, 15) | STEAM_V | STEAM_H | ISLA | ISLA_UP | CORNISA | ST_ISLA
        | PATHS) - F.blocked | PATHS | ST_ISLA | STAIR | {(mx, my) for mx, my, _ in MOUTHS}
spill = Image.new("RGBA", F.up.size, (0, 0, 0, 0))                            # lo del 2F que sube por encima de sus casillas (los postes de
for (x, y) in {(x, y) for y in range(H) for x in range(W)} - F.upper:         #   las barandillas de atras, sobre el foso), en la capa de
    b = (x * A, y * A, (x + 1) * A, (y + 1) * A); spill.paste(F.up.crop(b), b[:2])   #   objetos: si no, no sale (sotano.Floor solo
F.obj.alpha_composite(spill)                                                    #   exporta el 2F en sus casillas)
n = F.save("horno", "Shadow Moses Blast Furnace", walk, swaps=GATE_SW)
json.dump({"upper": sorted((F.upper - PLAT - UNDER_W) | CORNISA), "decks": sorted(PLAT | UNDER_W),   # (la cornisa, a la altura del 2F; la plataforma y
                                                                                #   la pasarela sobre la isla, de los dos pisos: puentes.rb)
            "arrive": [[x, H - 2] for x in DOOR6], "top": [[2, 6], [3, 6], [26, 7], [27, 7]], "bottom": [[2, 8], [3, 8], [26, 10], [27, 10]],
           "door6": [list(DOOR6), H - 1], "lift": [list(LIFT), 4], "gate_cells": sorted(cells(LIFT[0] - 1, 2, LIFT[1] + 1, 4)), "door2": [DOOR2, 15], "crane": [3, 14, 5],
           "nozzles": NOZZLES, "maze_in": [PX0 + 7, PY0 + 8], "maze_out": [PX0, PY0 + 5],
           "isla_up": [4, 10], "lava": sorted(LAVA)},
          open(OUT + "horno_points.json", "w"))
# vista previa (con el metal fundido, que en el mapa es un autotile animado)
im = Image.fromarray(F.G).convert("RGBA"); im.alpha_composite(Image.fromarray(fm.compose(LAVA, fm.FRAMES[0], W, H)))
for L in (F.obj, F.up, F.front, F.air): im.alpha_composite(L)
im.resize((im.width * 2, im.height * 2), Image.NEAREST).save("work/capturas/horno_mapa.png")
print(f"horno: {n} tiles; work/capturas/horno_mapa.png")

# =============================== EL PASILLO DE ESCALERAS (mapa 116) ===============================
# entre las dos puertas 6 (MGS1: referencias/horno_pasillo_entrada_mgs1.webp): abajo, la salida al campo nevado (felpudo); la escalera
# larga (horno.corridor, la A del autor) sube hasta la puerta 6 del horno, en la pared de arriba, con su lector y su placa
P = Floor(5, 12)
P.face(1, 3, 2, "steel", top=False, rows=3); P.caps([(0, 0, 0, 2), (4, 4, 0, 2)])
P.door_gaps([(2, 2)]); Room.plaque(P, 2 * A + 4, 3, 6); P.reader(3 * A + 2, 3 * A - 34)
hn.corridor(P, (1, 3), 3, 11, stairs=6, down=True)                             # (baja hacia la puerta 6 del horno: el autor)
nP = P.save("horno_pasillo", "Shadow Moses Furnace Stairs", cells(1, 3, 3, 10))
json.dump({"door6": [2, 2], "exit": [[x, 11] for x in (1, 2, 3)], "arrive_down": [2, 10], "arrive_top": [2, 3]}, open(OUT + "horno_pasillo_points.json", "w"))
print(f"pasillo de escaleras: {nP} tiles")
