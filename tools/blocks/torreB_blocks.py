#!/usr/bin/env python3
"""Torre de comunicaciones B (MGS1, cap. 19-20; plano aprobado: work/planos/torreB_plano.py), gemela de la A (tools/blocks/torre.py):
  - En medio de cada planta, el hueco del ascensor (MGS1: el ascensor central), con su barandilla y, por fuera, una jaula alta de malla de
    acero como la de un montacargas; desde fuera, en negro, como si la jaula tuviera techo (en la planta de la pasarela, la mascara de
    sala: salas.rb; desde la cabina se ve), menos en el piso 1, el de abajo del todo: ahi se ve la pared del pozo, los cables y, desde
    la escena de Otacon (Liquid baja el ascensor), al fondo, el techo de la cabina (parada abajo).
  - La planta de la pasarela (torreb_pasarela): se llega de la pasarela de abajo (fachada_blocks.py) a la sala pequena del Stinger, abajo a
    la derecha, como la puerta por fuera (MGS1: el maletin y sus misiles; se sale de ella por su puerta lateral de B/N, de nivel 6). En la jaula, la puerta del
    ascensor (MGS1: averiado hasta el Hind; la cabina, en el hueco: ascensor.rb); a los lados, contra el fondo, la escalera que baja
    (izquierda) y la que sube (derecha), tapada por unas cajas hasta que Otacon se queda a arreglar el ascensor (MGS1: "El camino a la
    parte alta esta bloqueado"; las cajas son un evento: Graphics/Characters/tb_cajas.png, con --install).
  - Los pisos, como los de la A (planta baja y pisos 1 a 5; la pasarela, en el 3 en las dos): torreb_pisos, el 1, el 2, el 4 y el 5 en un
    mapa, en una cuadricula de 2x2, sin laberintos (ya no hay soldados de los que esconderse: salvajes, game/PBS/encounters.txt). En el 1,
    la escalera que baja, destrozada (a la planta baja se llega en ascensor); en el 5, donde ya no llega el ascensor (sin hueco), la carpa
    medica del Helipuerto dentro de la jaula, con una abertura en la reja delante de su entrada y el descanso dentro (mapa 107,
    interiors.py), y la escalerilla a la caseta de la azotea, que esta en el hueco de la derecha.
Salida en work/blocks/torreb_*. Uso: python3 tools/blocks/torreB_blocks.py [--install] [--ascii]"""
import sys, json
sys.path.insert(0, "tools/blocks"); sys.path.insert(0, "tools")
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage
from sotano import Floor, OUT, A, hexc, cells, lerp, lift_lamps, SLAB
from hangar_rooms import Room, GRATE
from carpa import med_tent
from pasarela import TS
from torre import rails_ring, shaft, put_up, put_down, put_drums, bottom_wall, exit_bottom, cast_on, stair_floor, ladder, hut_inside, check_floors

def ascii_floor(F, walk, x0, y0, x1, y1, marks=None):                           # (--ascii: lo que se pisa, para revisar los laberintos)
    marks = marks or {}
    for y in range(y0, y1 + 1):
        print("    " + "".join(marks.get((x, y)) or ("." if (x, y) in walk else "s" if (x, y) in F.stairs else "#") for x in range(x0, x1 + 1)))

CAGE_H = 40                                                                     # lo alto de la jaula (px de arte: algo mas que Snake)
CABIN_Y = 26                                                                    # (en el 1, el de la escalera rota, a que altura del hueco se ve el techo
                                                                                #   de la cabina, parada abajo, cuando Liquid baja el ascensor)
BLACK = (11, 14, 18)                                                            # (el negro de las mascaras de sala: salas.rb, VOID)
def cage(F, cx0, cx1, cy0, cy1, roof=False, inside=None, gap=None):
    """la jaula del hueco del ascensor (MGS1), como la de un montacargas: malla de acero en un marco de tubo, de CAGE_H px de alto, alrededor
    del rectangulo de casillas (cx0, cx1, cy0, cy1) que rodea el hueco. En 3/4, como las vallas de B/N: el panel de atras (se ve por encima
    de su fila), los laterales de canto (sus postes) y el de delante, por encima del hueco (se ve el hueco a traves); su sombra, delante.
    Se bloquea entera; por detras se pasa, tapado por ella (F.high). Desde fuera no se ve lo de dentro, como si tuviera techo: en negro,
    entre sus tubos de arriba y sus postes. roof: pintado en el mapa (los pisos 2 y 4: no se entra); en la planta de la pasarela lo pone
    la mascara de sala (MGRoomMask, salas.rb: desde la cabina se ve); en el piso 1, el de abajo del todo, se ve el hueco. Devuelve el
    rectangulo del techo (px). inside: lo que va dentro (dibujado entre la reja de atras y la de delante: la carpa del piso 5, donde ya no
    llega el ascensor); gap: (x0, x1) px de una abertura en la de delante, con un poste a cada lado (para entrar)"""
    R = F.R; X0, X1 = cx0 * A + 3, (cx1 + 1) * A - 3; Yb, Yf = cy0 * A + 6, (cy1 + 1) * A - 2
    def panel(yb, wire, tint, bar_lite, bar_mid, bar_dark, gap=None):           # un panel de frente: la malla de alambre en rombo (lo de detras, algo
        top = yb - CAGE_H                                                       #   en sombra a traves de ella) y los tubos de arriba, en medio y abajo
        before = np.array(F.obj)                                                #   (gap: sin nada en esas columnas)
        mx0, mx1, my0, my1 = X0 + 3, X1 - 3, top + 3, yb - 2
        F.obj.alpha_composite(Image.new("RGBA", (mx1 - mx0, my1 - my0), tint), (mx0, my0))
        a = np.array(F.obj)
        yy, xx = np.mgrid[my0:my1, mx0:mx1]
        on = ((xx + yy) % 6 == 0) | ((xx - yy) % 6 == 0)
        a[my0:my1, mx0:mx1][on] = wire + (255,)
        F.obj.paste(Image.fromarray(a))
        R(X0, top, X1, top + 1, bar_lite); R(X0, top + 1, X1, top + 3, bar_mid)                                      # (arriba, con luz)
        R(X0, top + CAGE_H // 2, X1, top + CAGE_H // 2 + 2, bar_mid); R(X0, top + CAGE_H // 2 + 2, X1, top + CAGE_H // 2 + 3, bar_dark)
        R(X0, yb - 2, X1, yb, bar_dark)                                                                             # (abajo, el pie)
        n = max(1, round((X1 - X0) / 40))                                                                           # (montantes, repartidos)
        for k in range(1, n):
            xx_ = X0 + round(k * (X1 - X0) / n) - 1
            if not (gap and gap[0] - 3 <= xx_ < gap[1] + 1): R(xx_, top + 3, xx_ + 2, yb - 2, bar_mid); R(xx_, top + 3, xx_ + 1, yb - 2, bar_lite)
        if gap:                                                                 # la abertura: lo de antes en sus columnas, y un poste a cada lado
            a = np.array(F.obj); a[top:yb, gap[0]:gap[1]] = before[top:yb, gap[0]:gap[1]]; F.obj.paste(Image.fromarray(a))
            for gx, lite in ((gap[0] - 3, True), (gap[1], False)):
                R(gx, top, gx + 3, yb, bar_mid); R(gx + (0 if lite else 2), top, gx + (1 if lite else 3), yb, bar_lite if lite else bar_dark)
    panel(Yb, hexc("#5d6777"), (8, 12, 22, 115), "#8f9aaa", "#5d6777", "#3a414d")   # el de atras (mas oscuro: mira hacia abajo, en sombra)
    for xx, lite in ((X0, True), (X1 - 3, False)):                             # los laterales, de canto: sus postes, de arriba atras a abajo delante
        R(xx, Yb - CAGE_H, xx + 3, Yf, "#5d6777"); R(xx + (0 if lite else 2), Yb - CAGE_H, xx + (1 if lite else 3), Yf, "#8f9aaa" if lite else "#3a414d")
    top = (X0 + 3, Yb - CAGE_H + 3, X1 - 3, Yf - CAGE_H)                       # el techo: del tubo de arriba de atras al de delante, entre los postes
    if roof:                                                                    # (en negro; tambien lo de la barandilla de dentro)
        F.obj.paste(BLACK + (255,), top); ImageDraw.Draw(F.front).rectangle((top[0], top[1], top[2] - 1, top[3] - 1), fill=(0, 0, 0, 0))
    if inside: inside()
    panel(Yf, hexc("#7c8797"), (8, 12, 22, 75), "#b4bfcd", "#76808e", "#454d5b", gap)   # el de delante (encima del hueco)
    F.shadow(X0, Yf, X1, 6)
    F.blocked |= cells(cx0, cy0, cx1, cy1)
    F.high |= {(x, y) for x in range(cx0, cx1 + 1) for y in range(cy0 - 3, cy0)}   # (lo de atras sube hasta tres filas por encima)
    return top

def cabin_cells(F, cx0, cy0, cy1):
    """el suelo de la cabina del ascensor (la pinta el plugin con Snake dentro: ascensor.rb), 4x4: llega hasta la pared de abajo, que es
    de malla (por los lados de la puerta se baja hasta su pie, detras de ella); por ahi no se sale ni se entra desde fuera"""
    for x in (cx0 + 1, cx0 + 4):
        F.edge_bits[(x, cy1)] = F.edge_bits.get((x, cy1), 0) | 1; F.edge_bits[(x, cy1 + 1)] = F.edge_bits.get((x, cy1 + 1), 0) | 8
    return cells(cx0 + 1, cy0 + 1, cx0 + 4, cy1)

# =============================== LA PLANTA DE LA PASARELA (EL PISO 3) ===============================
# 22x18 (par: la puerta del ascensor, de dos, centrada). En medio, el hueco con su jaula (6x5: la cabina del ascensor, x0 = 8, y0 = 7,
# ascensor.rb) y, en su frente, la puerta del ascensor con su panel a la derecha. La sala del Stinger, abajo a la derecha (se llega a
# ella de la pasarela, por su muro de abajo, como por fuera la puerta, en la esquina de abajo a la derecha): su muro del fondo (pie en la
# fila 11), el de la izquierda (columna 17) con la salida lateral de nivel 6 (filas 13-14) y dentro el maletin y una Poke Ball; entre ella
# y la jaula, el pasillo (columnas 15 y 16)
W, H = 22, 18
FLOOR = cells(1, 3, 20, 16)
CAB = (8, 8)                                                                    # la cabina (x0, y0: ascensor.rb, CABINS): el hueco, de 6x4, y su frente
LIFT = (CAB[0] + 2, CAB[0] + 3)                                                 # la puerta del ascensor (columnas; pie en la fila de delante de la jaula)
ROOM = cells(18, 12, 20, 16)                                                    # la sala del Stinger
ROOM_WALL, ROOM_DOOR = 11, (17, 13)                                             # (pie de su muro del fondo; su salida lateral: la pared y su fila)
CASE, BALL = (19, 12), (18, 12)                                                 # el maletin del Stinger (sus dos casillas: x y x + 1; el evento, en la de
                                                                                #   la derecha) y, a su lado, la Poke Ball (los misiles de MGS1)
ENTRY = (18, 19)                                                                # la llegada de la pasarela (columnas; fila 16: se sale pulsando abajo)
DOWN_X, UP_X = 1, 18                                                            # las escaleras (columnas de su izquierda)
DRUMS = [(2, 12)]                                                               # bidones (2x3, fila de arriba)

F = Floor(W, H); R = F.R
F.paint(FLOOR, GRATE); F.face(1, 20, 2, "steel", top=False)
F.caps([(0, 0, 0, H - 2), (W - 1, W - 1, 0, H - 2)]); bottom_wall(F, 0, W - 1)   # (los laterales acaban en el muro de abajo)
exit_bottom(F, ENTRY, 17)
F.blocked |= cells(1, 0, 20, 2)
# el hueco del ascensor, con su barandilla y su jaula; en su frente, la puerta (las hojas son el evento door_lift) y el panel a su derecha
cx0, cy0 = CAB; cx1, cy1 = cx0 + 5, cy0 + 4                                    # (la cabina: el hueco, filas cy0..cy1 - 1, y el frente de la jaula)
PX0, PX1, PY0, PY1 = cx0 * A, (cx1 + 1) * A, cy0 * A, cy1 * A
shaft(F, PX0, PX1, PY0, PY1, 7); rails_ring(F, PX0, PX1, PY0, PY1)   # (el hueco, sin la cabina: desde fuera lo tapa la mascara de sala)
ROOF = cage(F, cx0 - 1, cx1 + 1, cy0 - 1, cy1)                                  # (su techo, la mascara de sala: salas.rb, en casillas)
print("  techo de la jaula (casillas, para salas.rb):", [ROOF[0] / A, ROOF[1] / A, ROOF[2] / A - 1, ROOF[3] / A - 1])
F.lift(LIFT, cy1, 0)
# la sala del Stinger
F.face(ROOM_DOOR[0] + 1, W - 2, ROOM_WALL, "steel", top=True)
F.caps([(ROOM_DOOR[0], ROOM_DOOR[0], ROOM_WALL - 2, 16)])
F.side_exit(*ROOM_DOOR, GRATE, left=True, to=GRATE); Room.plaque(F, ROOM_DOOR[0] * A + 4, (ROOM_DOOR[1] - 2) * A + 2, 6)   # (la hoja, el evento; su placa de
                                                                                #   nivel 6; sin felpudo: es una puerta de dentro)
F.block(*CASE, 2, 1)
put_drums(F, DRUMS)                                                             # en la planta, un bidon
HALL = FLOOR - cells(ROOM_DOOR[0], ROOM_WALL - 2, W - 2, 16)
cast_on(F, FLOOR - cells(cx0 - 1, cy0 - 1, cx1 + 1, cy1))
DOWN = put_down(F, DOWN_X, 3); UP = put_up(F, UP_X, 3)
CABIN = cabin_cells(F, cx0, cy0, cy1)                                           # (la cabina: la pinta el plugin con Snake dentro;
for st in (F.behind, F.cap_cells, F.lintels, F.lintel_sides, F.high): st -= cells(cx0, cy0, cx1, cy1)   #   todo su rectangulo, sin prioridad)
WALK = {c for c in HALL | ROOM | set(DOWN) | set(UP) | {ROOM_DOOR, (ROOM_DOOR[0], ROOM_DOOR[1] + 1)} if c not in F.blocked} | CABIN
WALK -= {CASE, (CASE[0] + 1, CASE[1])}
G0 = F.G.copy()                                                                 # el hueco con la cabina parada abajo (como en el piso 1), en baldosas
shaft(F, PX0, PX1, PY0, PY1, 7, cabin=True, cabin_y=PY0 + CABIN_Y)              #   aparte: cuando Otacon se asoma por la jaula (MGTiles, escena de Otacon)
G1 = F.G.copy(); F.G[:] = G0
tile = lambda a, x, y: a[y * A:(y + 1) * A, x * A:(x + 1) * A]
peek = [(x, y) for x in range(cx0, cx1 + 1) for y in range(cy0, cy1) if (tile(G0, x, y) != tile(G1, x, y)).any()]
n = F.save("torreb_pasarela", "Shadow Moses Torre B Pasarela", WALK, gswaps={f"cabina_{x}_{y}": (x, y, tile(G1, x, y).copy()) for x, y in peek})
ex = json.load(open(OUT + "torreb_pasarela_blocks.json"))["extra"]
def charset(name, rows):                                                       # un grafico de evento con una imagen por fila (abajo, izquierda, derecha,
    w, h = rows[0].width * 2, rows[0].height * 2                                #   arriba: se cambia girando el evento), igual en sus cuatro poses, a x2
    sheet = Image.new("RGBA", (4 * w, 4 * h), (0, 0, 0, 0))
    for r, im in enumerate(rows):
        for c in range(4): sheet.paste(im.resize((w, h), Image.NEAREST), (c * w, r * h))
    sheet.save(f"game/Graphics/Characters/{name}.png"); print(f"  instalada game/Graphics/Characters/{name}.png")
if "--install" in sys.argv:
    C = Floor(3, 4); Room.steel_boxes(C, 0, 1, 3, cols=3)                       # las cajas que tapan la que sube (las de acero, en tres columnas, en el suelo
    charset("tb_cajas", [C.obj.crop((0, 0, 3 * A, 4 * A))] * 4)                 #   de delante de ella, con su sombra en la fila de debajo): un evento en la de
                                                                                #   en medio, bajado una casilla (offset(0,32)) por la sombra; las otras,
                                                                                #   door_block. Las corre Otacon, para intentar subir (MGS1)
    def lamps(state):                                                           # las luces del ascensor (2x3 casillas, con la puerta abajo: F.lift), para el
        im = Image.new("RGBA", (2 * A, 3 * A), (0, 0, 0, 0)); d = ImageDraw.Draw(im)   #   evento que las pone amarillas (ocupado: la cabina esta abajo, MGS1)
        if state: lift_lamps(lambda x0, y0, x1, y1, c: d.rectangle((x0, y0, x1 - 1, y1 - 1), fill=hexc(c) + (255,)), 0, 2 * A, 3 * A - 28, state)
        return im                                                               #   o rojas un momento (no responde); sin dibujo, las del mapa
    charset("lift_luces", [lamps("busy"), lamps("error"), lamps("on"), lamps(None)])
PTS = {"entry": [[x, 16] for x in ENTRY], "down": DOWN, "from_down": [DOWN_X + 1, 6], "up": UP, "from_up": [UP_X + 2, 6], "lift": list(LIFT),
       "lift_y": cy1, "cabin": list(CAB), "button": [LIFT[1] + 1, cy1], "case": list(CASE), "ball": list(BALL), "otacon": [LIFT[1] + 1, cy1 + 1],
       "room_door": [ROOM_DOOR[0], ROOM_DOOR[1] + 1], "lamps": [LIFT[0], cy1], "cabin_view": [[x, y, ex[f"cabina_{x}_{y}"], None, None] for x, y in peek]}
json.dump(PTS, open(OUT + "torreb_pasarela_points.json", "w"))
print(f"torreb_pasarela: {n} tiles, {len(WALK)} casillas transitables")
check_floors(WALK - CABIN, {"pasarela": {"from_down": PTS["from_down"], "from_up": PTS["from_up"], "up": UP, "down": DOWN,
                                         "goals": [[CASE[0] + 1, CASE[1] + 1], list(BALL), [ENTRY[0], 16], [LIFT[0], cy1 + 1], [LIFT[1] + 1, cy1 + 1]]}})
if "--ascii" in sys.argv: ascii_floor(F, WALK, 0, 0, W - 1, H - 1)

# =============================== LOS PISOS ===============================
# el 1, el 2, el 4 y el 5 en un mapa (21x18 cada uno, en una cuadricula de 2x2, separados por lo oscuro), con el hueco del ascensor en
# medio de cada uno (con su jaula) y las escaleras, contra el fondo, en zigzag desde la planta de la pasarela, el 3 (la que baja de ella,
# a la izquierda: en el 2, la que sube, a la izquierda...). En el 1, la que baja esta destrozada (MGS1: "Mierda..."); en el 5, la
# escalerilla a la caseta y la carpa medica del descanso. Sin laberintos: solo unas cajas o unos bidones por piso
FW, FH, GAP = 21, 18, 2
PIT = (7, 13, 8, 11)                                                            # el hueco (x0, x1, y0, y1 en el piso), en medio
CAGE = (6, 14, 7, 12)                                                           # su jaula (una casilla alrededor)
ORIGIN = {1: (0, 0), 2: (1, 0), 4: (0, 1), 5: (1, 1)}                          # piso -> (columna, fila) en la cuadricula
STAIRS = {1: ("l", "r"), 2: ("r", "l"), 4: ("r", "l"), 5: ("l", None)}          # piso -> (la que baja, la que sube)
SX = {"l": 1, "r": 17}
LADDER = 5                                                                      # la escalerilla del 5 (junto a la escalera que baja)
TENT = (8, 6, 5, 4)                                                             # la carpa del 5 (x, y, ancho, alto), dentro de la jaula, contra la reja de
TENT_DOOR = (TENT[0] + 2, TENT[1] + TENT[3] - 1)                                #   atras (ahi ya no llega el ascensor: sin hueco); su entrada, en medio, y
                                                                                #   delante, suelo hasta la reja de delante, con su abertura
DECOR = {1: [("steel", 4, 3, 2), ("drum", 17, 13)], 2: [("ammo", 14, 3, 2), ("drum", 2, 13)], 4: [("steel", 15, 3, 2), ("ammo", 4, 3, 2)],   # (fuera de lo alto
         5: [("drum", 2, 13)]}                                                                                                          #   de la jaula)

def broken_down(F, x, y, seed=11):
    """la escalera que baja, destrozada (MGS1: "la escalera esta destrozada, y no hay forma de llegar mas abajo"): el hueco de la de siempre
    (pasarela.stairs_front_down: los peldanos bajan hacia el fondo, bajo el muro), pero solo quedan los primeros, junto al borde del suelo;
    el ultimo, partido, y detras, el vacio. Las zancas siguen un poco y se doblan hacia lo oscuro; delante, unos cascotes. Se bloquea entero (se mira desde delante)"""
    put_down(F, x, y); F.stairs -= cells(x, y, x + 2, y + 2); F.blocked |= cells(x, y, x + 2, y + 2)
    r = np.random.default_rng(seed); obj = np.array(F.obj)
    X0, X1, Yf = x * A, (x + 3) * A, (y + 3) * A
    L = Yf - 6 * A + 12                                                         # (lo alto del hueco: el dintel del paso bajo el muro)
    cut = Yf - 19                                                               # quedan los peldanos de delante; de ahi hacia el fondo, el vacio
    jag = np.round((ndimage.gaussian_filter1d(r.random(X1 - X0 - 8), 1.4) - 0.5) * 8).astype(int)
    for i, xx in enumerate(range(X0 + 4, X1 - 4)):
        e = cut + jag[i]
        obj[L:e, xx] = (0, 0, 0, 255)
        obj[e, xx] = TS[4] + (255,); obj[e + 1, xx] = TS[2] + (255,)            # el canto partido (con luz) y su grueso
    for yy in range(L, cut + 6):                                                # las paredes del hueco se pierden igual en lo oscuro
        f = max(0.0, (yy - L) / (cut + 6 - L)) ** 2
        for xx in list(range(X0, X0 + 4)) + list(range(X1 - 4, X1)):
            obj[yy, xx, :3] = (obj[yy, xx, :3] * f).astype(np.uint8)
    Fo = Image.fromarray(obj); d = ImageDraw.Draw(Fo)
    def bent(pts, lite, dark, w=3): d.line(pts, fill=dark + (255,), width=w); d.line(pts, fill=lite + (255,))
    sh = lambda c, f: tuple(int(v * f) for v in c)
    bent([(X0 + 6, cut + 3), (X0 + 6, cut - 7), (X0 + 10, cut - 13), (X0 + 15, cut - 15)], TS[3], TS[1])   # las zancas, dobladas hacia
    bent([(X1 - 7, cut + 3), (X1 - 7, cut - 5), (X1 - 11, cut - 9)], sh(TS[3], 0.8), TS[0])                #   el fondo
    F.obj.paste(Fo)
    for cx_, cy_, w_ in ((X0 + 5, Yf + 4, 3), (X0 + 15, Yf + 9, 2), (X0 + 27, Yf + 5, 3), (X0 + 38, Yf + 11, 2), (X1 + 3, Yf + 6, 2)):   # cascotes
        F.R(cx_, cy_, cx_ + w_, cy_ + 2, "#7c8892"); F.R(cx_, cy_ + 2, cx_ + w_, cy_ + 3, "#2a303a")

W2, H2 = 2 * (FW + GAP) + 7, 2 * FH + GAP
F = Floor(W2, H2); R = F.R
WALK, PTS = set(), {}
def special(k, ox, oy):
    def f(F, pts):
        tx, ty, tw, th = TENT; dx, dy = ox + TENT_DOOR[0], oy + TENT_DOOR[1]
        def tent():                                                             # la carpa medica (la del Helipuerto, sin nieve ni vientos: aqui dentro)
            X0, Y, X1 = (ox + tx) * A + 2, (oy + ty + th) * A - 2, (ox + tx + tw) * A + 1   # (su sombra, en el suelo: en esa fila la reja de
            for y0_, y1_, a in ((Y, Y + 5, 100), (Y + 5, Y + 7, 45)):                       #   delante tapa a Snake, y la sombra no debe)
                F.G[y0_:y1_, X0:X1] = (F.G[y0_:y1_, X0:X1] * (1 - (a / 255)) + (np.array((8, 12, 22)) * (a / 255))).astype(np.uint8)
            med_tent(F.R, lambda x0, y0, x1, y1, c, w=1: F.d.line((x0, y0, x1, y1), fill=F.C(c), width=w),
                     (ox + tx, oy + ty, tw, th), (dx, dy), snow=False, ropes=False)
        cage(F, CAGE[0] + ox, CAGE[1] + ox, CAGE[2] + oy, CAGE[3] + oy, roof=k in (2, 4),   # la jaula: en negro (como con techo) en el 2 y el 4;
             inside=tent if k == 5 else None, gap=(dx * A, (dx + 1) * A) if k == 5 else None)   #   en el 1 se ve el hueco; en el 5, la carpa dentro
        if k == 5:
            ladder(F, ox + LADDER, oy); pts["ladder"] = [[ox + LADDER, oy + 3]]  # la escalerilla
            inner = (cells(CAGE[0] + ox + 1, CAGE[2] + oy + 1, CAGE[1] + ox - 1, CAGE[3] + oy - 1) - cells(ox + tx, oy + ty, ox + tx + tw - 1, oy + ty + th - 1)
                     ) | {(dx, CAGE[3] + oy)}                                   # (por la abertura se entra en la jaula: delante de la carpa y a sus lados;
            F.blocked -= inner; pts["tent"] = [dx, dy]                           #   la reja de delante, de casi tres filas de alto, tapa a quien
            F.high |= {(x, CAGE[3] + oy - k) for x in range(CAGE[0] + ox + 1, CAGE[1] + ox) for k in (1, 2)}   #   esta detras, en las dos)
            return inner
    return f
for k, (dn, up) in STAIRS.items():
    ox, oy = ORIGIN[k][0] * (FW + GAP), ORIGIN[k][1] * (FH + GAP)
    walk, PTS[k] = stair_floor(F, ox, oy, None if k == 5 else PIT, DECOR[k], None if k == 1 else SX[dn], up and SX[up], k + 10, special(k, ox, oy))
    if k == 1:                                                                  # la que baja, destrozada (se mira desde delante, mirando arriba)
        broken_down(F, ox + SX[dn], oy + 3); PTS[k]["broken"] = [[ox + SX[dn] + i, oy + 6] for i in range(3)]
        walk -= cells(ox + SX[dn], oy + 3, ox + SX[dn] + 2, oy + 5)
    WALK |= walk
HX, HY = 2 * (FW + GAP), FH + GAP + 4                                           # la caseta de la azotea por dentro, en la columna de la derecha
HATCH, HUT_DOOR, hut_walk = hut_inside(F, HX, HY, card=False)                   #   (la de la B no pide tarjeta)
WALK |= hut_walk
# la cabina, parada abajo en el hueco del piso 1, solo desde que Liquid baja el ascensor (en la escena de Otacon, que lo dejo en la planta de
# la pasarela: arriba no hay puertas): sus baldosas aparte, que pone MGTiles con el interruptor (tools/torreB.rb, save_tile_swaps)
ox, oy = ORIGIN[1][0] * (FW + GAP), ORIGIN[1][1] * (FH + GAP)
sx0, sy0 = (PIT[0] + ox) * A, (PIT[2] + oy) * A
G0 = F.G.copy()
shaft(F, sx0, sx0 + (PIT[1] - PIT[0] + 1) * A, sy0, sy0 + (PIT[3] - PIT[2] + 1) * A, 1 + 10, cabin=True, cabin_y=sy0 + CABIN_Y)
G1 = F.G.copy(); F.G[:] = G0
tile = lambda a, x, y: a[y * A:(y + 1) * A, x * A:(x + 1) * A]
lifted = [(x, y) for x in range(PIT[0] + ox, PIT[1] + ox + 1) for y in range(PIT[2] + oy, PIT[3] + oy + 1) if (tile(G0, x, y) != tile(G1, x, y)).any()]
n = F.save("torreb_pisos", "Shadow Moses Torre B Pisos", WALK, gswaps={f"cabina_{x}_{y}": (x, y, tile(G1, x, y).copy()) for x, y in lifted})
ex = json.load(open(OUT + "torreb_pisos_blocks.json"))["extra"]
json.dump({str(k): v for k, v in PTS.items()} | {"hut": {"hatch": list(HATCH), "door": list(HUT_DOOR)},
          "cabin_down": [[x, y, ex[f"cabina_{x}_{y}"], None, None] for x, y in lifted]}, open(OUT + "torreb_pisos_points.json", "w"))
print(f"torreb_pisos: {n} tiles, {len(WALK)} casillas transitables")
for k, pts in PTS.items():
    if "broken" in pts: pts["goals"] = pts.pop("broken")
    if "tent" in pts: pts.setdefault("goals", []); pts["goals"] += [[pts["tent"][0], pts["tent"][1] + 1]]
check_floors(WALK, PTS)
if "--ascii" in sys.argv:
    for k in STAIRS:
        ox, oy = ORIGIN[k][0] * (FW + GAP), ORIGIN[k][1] * (FH + GAP)
        print(f"  piso {k}:"); ascii_floor(F, WALK, ox, oy, ox + FW - 1, oy + FH - 1)

# =============================== LA PLANTA BAJA ===============================
# (MGS1, cap. 20: aqui llega el ascensor tras la emboscada de los soldados con camuflaje; de aqui se sale al campo nevado.) 22x18, como la
# planta de la pasarela, con la jaula del ascensor en el mismo sitio (en negro, como si tuviera techo: con Snake dentro, la cabina la pinta
# el plugin, ascensor.rb); contra el fondo, a la izquierda, la escalera que sube, destrozada mas arriba (la del 1: a la planta baja solo se
# llega en ascensor), con sus cascotes; a la derecha, cajas de municion y de acero y unos bidones (MGS1: "Snake recoge algo de municion y
# raciones"), y abajo, centrada con la puerta del ascensor, la salida al pasillo que lleva al campo nevado (sin felpudo: es de dentro)
EXIT = (10, 11)                                                                 # la salida (columnas; fila 16: se sale pulsando abajo)
UP_B = 1                                                                        # la escalera que sube (columnas de su izquierda)
DRUMS_B = [(17, 12)]
BALLS_B = [(19, 15, ":HYPERPOTION"), (2, 15, ":REVIVE")]

def broken_up(F, x, y, seed=12):
    """la escalera que sube, destrozada (la del 1 baja hasta aqui: MGS1, "la escalera esta destrozada"): solo quedan los primeros peldanos;
    de ahi para arriba, el vacio, con el borde partido; las zancas, dobladas hacia lo oscuro, y cascotes al pie. Se bloquea entera"""
    put_up(F, x, y); F.stairs -= cells(x, y, x + 2, y + 2); F.blocked |= cells(x, y, x + 2, y + 2)
    r = np.random.default_rng(seed); obj = np.array(F.obj)
    X0, X1, Yf = x * A, (x + 3) * A, (y + 3) * A
    top, cut = Yf - 6 * A, Yf - 2 * A + 4                                      # (lo alto de la pared y donde se parte: quedan los de abajo)
    jag = np.round((ndimage.gaussian_filter1d(r.random(X1 - X0 - 8), 1.4) - 0.5) * 8).astype(int)
    for i, xx in enumerate(range(X0 + 4, X1 - 4)):
        e = cut + jag[i]
        obj[top:e, xx] = (0, 0, 0, 255)
        obj[e, xx] = TS[4] + (255,); obj[e + 1, xx] = TS[2] + (255,)            # el canto partido (con luz) y su grueso
    for yy in range(top, cut + 4):                                              # las zancas, cortadas: se pierden en lo oscuro
        f = max(0.0, (yy - top) / (cut + 4 - top)) ** 2
        for xx in list(range(X0, X0 + 4)) + list(range(X1 - 4, X1)):
            obj[yy, xx, :3] = (obj[yy, xx, :3] * f).astype(np.uint8)
    Fo = Image.fromarray(obj); d = ImageDraw.Draw(Fo)
    def bent(pts, lite, dark, w=3): d.line(pts, fill=dark + (255,), width=w); d.line(pts, fill=lite + (255,))
    sh = lambda c, f: tuple(int(v * f) for v in c)
    bent([(X0 + 6, cut + 2), (X0 + 6, cut - 8), (X0 + 11, cut - 13)], TS[3], TS[1])   # (dobladas hacia arriba, a lo oscuro)
    bent([(X1 - 7, cut + 2), (X1 - 7, cut - 6), (X1 - 12, cut - 9)], sh(TS[3], 0.8), TS[0])
    F.obj.paste(Fo)
    for cx_, cy_, w_ in ((X0 + 4, Yf + 3, 4), (X0 + 14, Yf + 8, 3), (X0 + 25, Yf + 4, 4), (X0 + 36, Yf + 10, 2), (X1 + 2, Yf + 5, 3),
                         (X0 + 20, Yf - 6, 3), (X0 + 32, Yf - 9, 2)):          # cascotes, al pie y en los peldanos que quedan
        F.R(cx_, cy_, cx_ + w_, cy_ + 2, "#7c8892"); F.R(cx_, cy_ + 2, cx_ + w_, cy_ + 3, "#2a303a")

F = Floor(W, H); R = F.R
F.paint(FLOOR, SLAB)                                                            # (baldosa: la planta baja, como la de la A)
F.face(1, 20, 2, "steel", top=False)
F.caps([(0, 0, 0, H - 2), (W - 1, W - 1, 0, H - 2)]); bottom_wall(F, 0, W - 1)
exit_bottom(F, EXIT, 17, mat=False)                                             # la salida al pasillo del campo nevado (de dentro: sin felpudo)
cx0, cy0 = CAB; cx1, cy1 = cx0 + 5, cy0 + 4
PX0, PX1, PY0, PY1 = cx0 * A, (cx1 + 1) * A, cy0 * A, cy1 * A
shaft(F, PX0, PX1, PY0, PY1, 21, cabin=True, cabin_y=PY0 + 6)                  # (el fondo del hueco, con la cabina: tras la malla de delante)
cage(F, cx0 - 1, cx1 + 1, cy0 - 1, cy1, roof=True)                              # (en negro por arriba, como en el 2 y el 4)
F.lift(LIFT, cy1, 2)                                                            # (en el panel, encendido el de abajo: la planta baja; la pasarela, el de arriba)
put_drums(F, DRUMS_B)
Room.ammo_boxes(F, 14, 3, 2); Room.steel_boxes(F, 17, 3, 2)
cast_on(F, FLOOR - cells(cx0 - 1, cy0 - 1, cx1 + 1, cy1))
broken_up(F, UP_B, 3)
CABIN_B = cabin_cells(F, cx0, cy0, cy1)
for st in (F.behind, F.cap_cells, F.lintels, F.lintel_sides, F.high): st -= cells(cx0, cy0, cx1, cy1)
WALK = {c for c in FLOOR if c not in F.blocked} | CABIN_B | {(x, 16) for x in EXIT}
n = F.save("torreb_base", "Shadow Moses Torre B Base", WALK)
PTS_B = {"exit": [[x, 16] for x in EXIT], "lift": list(LIFT), "lift_y": cy1, "cabin": list(CAB), "button": [LIFT[1] + 1, cy1], "lamps": [LIFT[0], cy1],
         "up": [[UP_B + i, 5] for i in range(3)], "balls": [[x, y, it] for x, y, it in BALLS_B]}
json.dump(PTS_B, open(OUT + "torreb_base_points.json", "w"))
print(f"torreb_base: {n} tiles, {len(WALK)} casillas transitables")
check_floors(WALK - CABIN_B, {"planta baja": {"from_down": [LIFT[0], cy1 + 1],
                                              "goals": [[x, 16] for x in EXIT] + [[x, y] for x, y, _ in BALLS_B] + [[UP_B + 1, 6], [LIFT[1] + 1, cy1 + 1]]}})
if "--ascii" in sys.argv: print("  planta baja:"); ascii_floor(F, WALK, 0, 0, W - 1, H - 1)

# =============================== EL PASILLO ===============================
# (MGS1: de la planta baja de la Torre B al campo nevado.) En U, como en MGS1: se llega de la planta baja por el hueco de arriba del ramal de
# la derecha; abajo, el pasillo largo, con un ramal sin salida a la derecha (las cajas de carton) y, a la izquierda, el ramal que sube
# hasta la puerta doble del campo nevado (cerrada por ahora), con las cajas de acero en su esquina. Entre los ramales, lo oscuro. Sin luz,
# como la planta baja (la oscuridad de la Cueva: map_metadata), con salvajes
WP, HPS = 31, 22
ARM_L, ARM_R, LOW = (1, 4), (18, 21), (18, 20)                                 # columnas de los ramales y filas del pasillo de abajo
ENTRY_P, SNOW = (19, 20), (2, 3)                                                # el hueco de la planta baja y la puerta del campo nevado (columnas)
FLOOR_P = cells(ARM_L[0], 3, ARM_L[1], LOW[1]) | cells(ARM_R[0], 3, ARM_R[1], LOW[1]) | cells(1, LOW[0], 29, LOW[1])
BALLS_P = [(4, 3, ":ETHER"), (29, 20, ":HYPERPOTION"), (21, 3, ":GREATBALL")]
F = Floor(WP, HPS); R = F.R
F.paint(FLOOR_P | cells(ENTRY_P[0], 0, ENTRY_P[1], 2) | cells(SNOW[0], 0, SNOW[1], 2), SLAB)
F.face(ARM_L[0], ARM_L[1], 2, "steel", top=False); F.face(ARM_R[0], ARM_R[1], 2, "steel", top=False)   # el fondo de los ramales
F.face(ARM_L[1] + 1, ARM_R[0] - 1, LOW[0] - 1, "steel", top=True)                # el de abajo, entre los ramales y a la derecha
F.face(ARM_R[1] + 1, 29, LOW[0] - 1, "steel", top=True)
F.caps([(0, 0, 0, LOW[1]), (ARM_L[1] + 1, ARM_L[1] + 1, 0, LOW[0] - 4), (ARM_R[0] - 1, ARM_R[0] - 1, 0, LOW[0] - 4),
        (ARM_R[1] + 1, ARM_R[1] + 1, 0, LOW[0] - 4), (30, 30, LOW[0] - 3, LOW[1])])
bottom_wall(F, 0, WP - 1, LOW[1] + 1)
gaps = F.door_gaps([(ENTRY_P[0], 2), (ENTRY_P[1], 2), (SNOW[0], 2), (SNOW[1], 2)])   # el hueco de la planta baja y la puerta doble
for x in (ENTRY_P[1], SNOW[1]):                                                 # (de dos: sin el poste del medio, la sombra del dintel seguida)
    DX = x * A; F.obj.paste((0, 0, 0, 0), (DX - 3, A + 2, DX + 3, 3 * A - 2)); R(DX - 3, A + 2, DX + 3, A + 5, (8, 12, 22, 110))
X0g, X1g = ENTRY_P[0] * A, (ENTRY_P[1] + 1) * A                                 # lo de detras del hueco de la planta baja, que se pierde en lo oscuro
for k in range(2 * A - 2): R(X0g, A + 2 + k, X1g, A + 3 + k, lerp("#0b0e12", "#2a3236", k / (2 * A - 3)) + (255,))
PX, PY = (SNOW[1] + 1) * A + 4, 3 * A - 27                                      # la puerta doble: su panel a la derecha (MGS1) y su luz encima
R(PX, PY + 8, PX + 7, PY + 20, "#26323e"); R(PX + 1, PY + 10, PX + 6, PY + 13, "#e35548"); R(PX + 1, PY + 15, PX + 6, PY + 16, "#4f5b63")
R(SNOW[0] * A + 4, 9, (SNOW[1] + 1) * A - 4, 12, "#bfe8e4"); R(SNOW[0] * A + 4, 12, (SNOW[1] + 1) * A - 4, 13, "#5e8f8c")
Room.cardboard(F, 27, LOW[0], 3)                                                # el ramal sin salida: cajas de carton (MGS1), contra el fondo
Room.steel_boxes(F, ARM_L[0], LOW[0] + 1, 2)                                    # la esquina de abajo a la izquierda: cajas de acero (MGS1)
WALK_P = {c for c in FLOOR_P if c not in F.blocked} | {(x, 2) for x in ENTRY_P}
n = F.save("torreb_pasillo", "Shadow Moses Torre B Pasillo", WALK_P)
PTS_P = {"entry": [[x, 2] for x in ENTRY_P], "snow": [[x, 2] for x in SNOW], "balls": [[x, y, it] for x, y, it in BALLS_P]}
json.dump(PTS_P, open(OUT + "torreb_pasillo_points.json", "w"))
print(f"torreb_pasillo: {n} tiles, {len(WALK_P)} casillas transitables")
check_floors(WALK_P, {"pasillo": {"from_down": [ENTRY_P[0], 3], "goals": [[x, 3] for x in SNOW] + [[x, y] for x, y, _ in BALLS_P]}})
if "--ascii" in sys.argv: print("  pasillo:"); ascii_floor(F, WALK_P, 0, 0, WP - 1, HPS - 1)
