#!/usr/bin/env python3
"""El pasillo largo y la planta baja de la base subterranea de mantenimiento de REX (MGS1, cap. 22; boceto aprobado work/planos/base_plano.py;
capturas referencias/base_subterranea/). Dos mapas unidos sin carga (map_connections, como una ruta y su ciudad): el pasillo (125), de la
puerta 7 del Pasaje a la boca de la base, y la base (126). Con las piezas del Pasaje (subterraneo.py: el agua verde de Anil, su luz y los muros
de una pieza) y las del montacargas (la chapa en acero azulado, la pared de paneles con sus lamparitas, la barandilla del juego).
La base, de abajo arriba (el autor: el agua del foso se pisa y envenena a los Pokemon, MGToxicWater de charcos.rb; su camara, salvajes):
  - la boca del pasillo (su muro, con la luz roja encima, es la cara de arriba del pasillo) y el puente, que cruza por encima de la orilla y el
    foso (un puente de Essentials, puentes.rb: se pasa por debajo) hasta la pasarela de delante de la plataforma de REX;
  - la pasarela de delante, seguida de lado a lado hasta la de la derecha, que sube junto a la plataforma hasta la escalerilla al nivel
    medio; la de la izquierda, entera hasta arriba, con su escalera al agua a su lado (capturas 6 y 12); y la subida de la orilla, junto
    al puente, por cuyo debajo se pasa por la orilla y el agua;
  - la plataforma de REX con su cara de chevrones y el andamiaje oxidado a sus lados (REX, aparte).
Salida en work/blocks/: tilesets, base_pasillo_blocks.json, base_blocks.json, base_points.json y las vistas previas.
Uso: PYTHONPATH=tools/pilfix python3 tools/blocks/base_blocks.py"""
import sys, json
sys.path.insert(0, "tools/blocks"); sys.path.insert(0, "tools")
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from sotano import Floor, A, cells, OUT, lerp, hexc, SLAB, CAP, CAP_EDGE
from compuerta import exit_gap
from pasarela import flight_up, flight_down, wall_ladder, RUST
import horno as hn
import montacargas as mc
import barandilla
import plataforma_rex
from subterraneo import recolor, cap_union, green_light

FLOOR = hn.blue(hn.FLOOR)                                                       # la chapa con tornillos, en acero azulado (el montacargas, el Pasaje)
# REX (de frente y desde arriba, tools/rex_mapa.py; el autor: "ya puliremos los disenos"), grande, el mismo
# dibujo en los tres niveles, atravesandolos: de pie en su plataforma (planta baja; el casco se sale por arriba), el casco en el hueco del
# nivel medio (las patas bajan a lo oscuro) y lo alto bajo el paso del nivel de arriba; cuanto mas arriba el nivel, mas abajo en la pantalla
REX_IMG = np.asarray(Image.open(OUT + "rex_mapa.png").convert("RGBA"))
REX_MEDIO = np.asarray(Image.open(OUT + "rex_mapa_medio.png").convert("RGBA"))
REX_ARRIBA = np.asarray(Image.open(OUT + "rex_mapa_arriba.png").convert("RGBA"))
VOID = np.array((11, 14, 18))                                                   # (lo oscuro de debajo de las pasarelas)
def sym_axis(img):                                                              # (el eje de simetria del cuerpo de REX, en px de su dibujo: no es el
    g = img[..., :3].mean(2) * (img[..., 3] > 0); h, w = g.shape               #   centro del lienzo, que el radar y el canon lo descompensan; el
    band, xs = g[int(h * 0.1):int(h * 0.7)], np.arange(w)                      #   autor: "que este bien centrado")
    def err(c2):
        m = c2 - xs; ok = (m >= 0) & (m < w)
        return np.abs(band[:, ok] - band[:, m[ok]]).mean()
    return min(range(w - 40, w + 41), key=err) / 2
AXES = {id(i): sym_axis(i) for i in (REX_IMG, REX_MEDIO, REX_ARRIBA)}
def rex_into(dst, cx, y0, fade=None, clip=None, clip_x=None, img=None):
    """REX en dst (el suelo RGB de un mapa, o una capa RGBA), centrado en cx (px, su eje de simetria) y con su borde de arriba en y0 (px); recortado al mapa.
    fade (ya, yb): de ya a yb se pierde en lo oscuro (lo que baja a otro nivel); clip (ya, yb) y clip_x (xa, xb): ventana del mapa"""
    src_img = REX_IMG if img is None else img
    h, w = src_img.shape[:2]; x0 = cx - round(AXES.get(id(src_img), w / 2))   # (centrado por su eje de simetria)
    ya, yb = clip or (0, dst.shape[0])
    xa, xb = clip_x or (0, dst.shape[1])
    sy0, sx0 = max(0, ya - y0), max(0, xa - x0)
    ey, ex = min(h, yb - y0), min(w, xb - x0)
    if ey <= sy0 or ex <= sx0: return
    src = src_img[sy0:ey, sx0:ex].astype(float); al = src[..., 3:4] / 255.0
    if fade:
        f = np.clip((np.arange(y0 + sy0, y0 + ey) - fade[0]) / (fade[1] - fade[0]), 0, 1)[:, None, None]
        src[..., :3] = src[..., :3] * (1 - f) + VOID * f
    reg = dst[y0 + sy0:y0 + ey, x0 + sx0:x0 + ex]
    reg[..., :3] = (src[..., :3] * al + reg[..., :3] * (1 - al)).astype(np.uint8)
    if dst.shape[2] == 4: reg[..., 3] = np.maximum(reg[..., 3], src[..., 3]).astype(np.uint8)

def cmask(F, cs):
    m = np.zeros((F.AH, F.AW), bool)
    for x, y in cs: m[y * A:(y + 1) * A, x * A:(x + 1) * A] = True
    return m
def front_R(F):                                                                 # (lo que va en la capa delantera: tapa a quien esta detras)
    def RF(x0, y0, x1, y1, c):
        c = F.C(c)
        if x1 > x0 and y1 > y0: F.front.alpha_composite(Image.new("RGBA", (x1 - x0, y1 - y0), c), (x0, y0))
    return RF
def floor_lights(F, spots):                                                     # tiras de luz verde en el suelo (capturas 2, 6, 10), con su halo
    yy, xx = np.mgrid[0:F.AH, 0:F.AW]
    for X, Y, vertical in spots:
        w, h = (4, 12) if vertical else (12, 4)
        k = np.clip(1 - np.hypot((xx - (X + w / 2)) / 16, (yy - (Y + h / 2)) / 12), 0, 1) ** 2
        glow = np.zeros((F.AH, F.AW, 4), np.uint8); glow[..., :3] = (120, 230, 160); glow[..., 3] = (k * 60).astype(np.uint8)
        F.obj.alpha_composite(Image.fromarray(glow, "RGBA")); F.d = ImageDraw.Draw(F.obj)
        F.R(X - 1, Y - 1, X + w + 1, Y + h + 1, "#2a3238"); F.R(X, Y, X + w, Y + h, "#7fe0a8"); F.R(X + 1, Y + 1, X + w - 1, Y + h - 1, "#d6ffe6")

# =============================== EL PASILLO LARGO (125) ===============================
# MGS1 (captura pasillo_largo): estrecho y largo, de chapa entre paredes lisas. Arriba, el muro de la base con su boca abierta y la luz roja
# encima (captura 01: su cara; su tapa, en la base); abajo, la puerta 7 del Pasaje (su hueco)
PW, PH = 10, 30
P = Floor(PW, PH); R = P.R
P_FLOOR = cells(3, 0, 6, 28)
P.paint(P_FLOOR | {(4, 29), (5, 29)}, FLOOR)
for y in range(3, 29):                                                          # el canto de la chapa a los lados (el reborde del suelo del original)
    R(3 * A, y * A, 3 * A + 3, (y + 1) * A, "#3a454d"); R(7 * A - 3, y * A, 7 * A, (y + 1) * A, "#3a454d")
P.face(2, 7, 2, "steel", top=False, rows=3)                                    # el muro de la base: su cara, con la boca abierta (4 de ancho)
P.door_gaps([(x, 2) for x in range(3, 7)])
for x in range(4, 7): P.obj.paste((0, 0, 0, 0), (x * A - 3, 1 * A + 2, x * A + 1, 3 * A - 2))   # (un solo hueco, sin postes entre medias)
LX0, LX1 = 3 * A + 14, 7 * A - 14                                               # la luz roja encima de la boca (captura 01), con su resplandor
yy, xx = np.mgrid[0:P.AH, 0:P.AW]
k = np.clip(1 - np.hypot((xx - (LX0 + LX1) / 2) / 46, (yy - 9) / 22), 0, 1) ** 2
glow = np.zeros((P.AH, P.AW, 4), np.uint8); glow[..., :3] = (240, 70, 60); glow[..., 3] = (k * 90).astype(np.uint8)
P.obj.alpha_composite(Image.fromarray(glow, "RGBA")); P.d = ImageDraw.Draw(P.obj)
R(LX0 - 4, 4, LX1 + 4, 15, "#3a1c1c"); R(LX0 - 4, 4, LX1 + 4, 5, "#7a4a46"); R(LX0, 7, LX1, 12, "#e04a3e"); R(LX0 + 2, 8, LX1 - 2, 10, "#ffb0a0")
cap_union(P, cells(2, 3, 2, 29) | cells(7, 3, 7, 29) | {(3, 29), (6, 29)})
exit_gap(R, P.d, P.C, 4 * A, 6 * A, 29 * A)                                     # la puerta 7 del Pasaje, abajo
green_light(P, set())                                                            # (lejos del agua: solo el tono verde de toda la zona)
P_WALK = (P_FLOOR - P.blocked) | {(x, y) for x in range(3, 7) for y in range(0, 3)} | {(4, 29), (5, 29)}
n1 = P.save("base_pasillo", "Shadow Moses REX Corridor", P_WALK)
Image.open(OUT + "base_pasillo_preview.png").save("work/capturas/base_pasillo_mapa.png")

# =============================== LA BASE: PLANTA BAJA (126) ===============================
W, H = 42, 24
F = Floor(W, H); R, C = F.R, F.C
PLAT = (11, 32)                                                                 # la plataforma de REX (columnas): tapa, filas 3-9; cara, 10-12
LEGS = [(9, 10), (33, 34)]                                                      # las patas del andamiaje
LEFT_W = cells(5, 3, 8, 12)                                                     # pasarela de la izquierda, entera hasta arriba (el autor)
LANDING = cells(3, 3, 4, 4)                                                     # a su izquierda, arriba, el rellano de su escalera al agua
STAIRS_AGUA = cells(3, 5, 4, 7)                                                 #   y la escalera, que baja pegada a ella (captura 12)
FRONT_W = cells(5, 13, 38, 15)                                                  # pasarela de delante, seguida de lado a lado
RIGHT_W = cells(35, 3, 38, 15)                                                  # pasarela de la derecha
BRIDGE = cells(20, 16, 23, 21)                                                  # el puente: cruza la cara, la orilla y el foso (se pasa por debajo)
MOUTH = cells(20, 22, 23, 23)                                                   # la boca del pasillo (en su muro)
STAIRS_DER = cells(24, 16, 25, 17)                                              # la subida de la derecha, pegada al puente (el autor)
ORILLA = cells(3, 18, 38, 18) | cells(3, 8, 4, 17)                             # (y la de la izquierda, del pie de su escalera
#                                                                                 hasta la de abajo: el autor)
WATER = cells(0, 19, W - 1, 21) | cells(0, 3, 2, 18) | cells(39, 3, W - 1, 18)
LADDER = 36                                                                     # la escalerilla al nivel medio, en el muro del fondo (su columna)
def lad_x(x): return x * A - 2, (x + 1) * A + 2                                 # (las escalerillas: de una casilla, centradas con Snake, como la del Hangar)
OTACON = (36, 4)                                                                # (donde llama Otacon: al pie de la escalerilla)

# el agua del foso: la del Pasaje, que aqui se pisa (charco: chapotea, como el agua del Muelle; y envenena, MGToxicWater)
FOSO = recolor("Agua cueva", "Base foso", fill="Sea without shore")   # (el agua de B/N, quieta)
F.autos = {c: (FOSO, (0, 0, 16)) for c in WATER}
# suelos
F.paint(LEFT_W | LANDING | FRONT_W | RIGHT_W | ORILLA | MOUTH, FLOOR)
PLAT_C = cells(PLAT[0], 3, PLAT[1], 9)
F.paint(PLAT_C, np.clip(FLOOR.astype(int) * 1.08 + 6, 0, 255).astype(np.uint8))   # (la plataforma, algo mas clara: mas cerca de la luz)
# el muro del fondo, de paneles, con sus lamparitas
F.face(0, W - 1, 2, "steel", top=False, rows=3)
mc.wall_lamps(F, [2 * A + 4, 14 * A + 4, 21 * A + 4, 29 * A + 4, 40 * A + 4], 12)
# la plataforma: sus marcas (el sitio de REX, la franja de aviso del borde) y su cara de paneles con la franja de chevrones (capturas 2, 4, 10)
X0, X1 = PLAT[0] * A, (PLAT[1] + 1) * A
d = F.d
_g = Image.fromarray(F.G); ImageDraw.Draw(_g).ellipse((13 * A, 3 * A + 8, 31 * A, 10 * A - 6), outline=hexc("#b9c6c9"), width=2)   # el circulo
F.G = np.array(_g)                                                              #   pintado donde va REX (el del recuerdo), en el suelo: no tapa a nadie
for xx in range(X0, X1):
    for k_ in range(4): d.point((xx, 10 * A - 5 + k_), fill=C("#c9a94a" if ((xx + k_) // 4) % 2 == 0 else "#2a2e2c"))
F.face(PLAT[0], PLAT[1], 12, "steel", top=False, rows=3)
CH0 = 10 * A + 3                                                                # la franja de chevrones, arriba de la cara: hacia el centro desde cada lado
R(X0, CH0, X1, CH0 + 9, "#2f3739")
mid = (X0 + X1) // 2
for xx in range(X0 + 2, X1 - 8, 9):
    left = xx < mid
    for k_ in range(7):
        y_ = CH0 + 1 + k_; dx_ = abs(3 - k_)
        cx = xx + (dx_ if left else 3 - dx_)
        R(cx, y_, cx + 4, y_ + 1, "#c9b45a")
for vx in (13 * A + 2, 30 * A + 2):                                             # sus rejillas de ventilacion verticales (capturas 2, 10)
    R(vx, 10 * A + 16, vx + 10, 13 * A - 4, "#20272c")
    for yy_ in range(10 * A + 18, 13 * A - 6, 3): R(vx + 1, yy_, vx + 9, yy_ + 1, "#56646d")
# el andamiaje oxidado: sus patas a los lados de la plataforma, de lo alto a su pie (celosia, como las vigas de obra de B/N)
RU = [tuple(int(v) for v in c) for c in RUST]
for lx0, lx1 in LEGS:
    LX0_, LX1_, YB = lx0 * A, (lx1 + 1) * A, 13 * A
    R(LX0_, 0, LX1_, YB, (24, 20, 18))
    for bx in (LX0_, LX1_ - 6): R(bx, 0, bx + 6, YB, RU[1]); R(bx, 0, bx + 1, YB, RU[2]); R(bx + 5, 0, bx + 6, YB, (40, 32, 26))
    for y0_ in range(0, YB - A, A):
        d.line((LX0_ + 6, y0_, LX1_ - 7, y0_ + A), fill=C(RU[1]), width=2); d.line((LX1_ - 7, y0_, LX0_ + 6, y0_ + A), fill=C(RU[0]), width=2)
        R(LX0_ + 6, y0_, LX1_ - 6, y0_ + 2, RU[2])
    R(LX0_ - 2, YB - 6, LX1_ + 2, YB, "#3a414a"); R(LX0_ - 2, YB - 6, LX1_ + 2, YB - 5, "#6f7b84")   # su zapata
    F.shadow(LX0_ - 2, YB, LX1_ + 2)
    F.blocked |= cells(lx0, 3, lx1, 12)
    F.high |= cells(lx0, 0, lx1, 2)
# la cara de las pasarelas sobre la orilla (filas 16-17), con sus escaleras, y la orilla seca con su franja de aviso
F.face(5, 38, 17, "steel", top=False, rows=2)
F.obj.paste((0, 0, 0, 0), (24 * A, 16 * A, 26 * A, 18 * A))                     # la subida de la derecha, junto al puente
flight_up(R, 24 * A, 26 * A, 16 * A, 18 * A)
flight_up(R, 3 * A, 5 * A, 5 * A, 8 * A)                                        # la escalera de la izquierda: del rellano de arriba baja al agua
F.stairs |= STAIRS_AGUA | STAIRS_DER; F.blocked -= STAIRS_AGUA | STAIRS_DER
F.obj.paste((0, 0, 0, 0), (20 * A, 16 * A, 24 * A, 18 * A))                     # (bajo el puente, la cara se ve igual: la pinta el suelo)
for x in range(20, 24):
    F.G[16 * A:18 * A, x * A:(x + 1) * A] = np.array(lerp("#3e4a52", "#1c2328", 0.5))
for xx in range(3 * A, 39 * A):                                                 # la franja de aviso del borde de la orilla (captura 9)
    for k_ in range(3): F.G[19 * A - 3 + k_, xx] = hexc("#c9a94a" if ((xx + k_) // 4) % 2 == 0 else "#2a2e2c")
for yy in range(8 * A, 19 * A):                                                 #   (y la del borde de la de la izquierda, sobre el foso)
    for k_ in range(3): F.G[yy, 3 * A + k_] = hexc("#c9a94a" if ((yy + k_) // 4) % 2 == 0 else "#2a2e2c")
# los muros de una pieza: el de la boca (abajo; su cara, en el pasillo) y los cortes a los lados de la pasarela
CAPS = (cells(0, 22, 19, 23) | cells(24, 22, W - 1, 23))
cap_union(F, CAPS)
# el puente (un puente de Essentials: 2F, se pasa por debajo): rejilla sobre sus vigas, con sus barandillas, en la capa del 2F
def U(x0, y0, x1, y1, c, img=None):
    img = img or F.up; c = C(c)
    if c[3] == 255: ImageDraw.Draw(img).rectangle((x0, y0, x1 - 1, y1 - 1), fill=c)
    else: img.alpha_composite(Image.new("RGBA", (x1 - x0, y1 - y0), c), (x0, y0))
grate = F.tiled(hn.blue(hn.GRATE))
BX0, BX1, BY0, BY1 = 20 * A, 24 * A, 16 * A, 22 * A
F.up.paste(Image.fromarray(np.dstack([grate[BY0:BY1, BX0:BX1], np.full((BY1 - BY0, BX1 - BX0), 255, np.uint8)])), (BX0, BY0))
for xx in (BX0, BX1 - 4): U(xx, BY0, xx + 4, BY1, "#4b5a64"); U(xx, BY0, xx + 1, BY1, "#93a3ad")   # las vigas de los lados
U(BX0, BY1 - 3, BX1, BY1, "#2a3238")
barandilla.rail_v_px(U, BX0, BY0, BY1 - 2, BY1 - 2, False, False); barandilla.rail_v_px(U, BX1 - 4, BY0, BY1 - 2, BY1 - 2, False, False)
F.upper |= BRIDGE; F.decks |= BRIDGE
F.up_bits.update({(x, y): (2 if x == 20 else 0) | (4 if x == 23 else 0) for x, y in BRIDGE})
F.under |= BRIDGE & (ORILLA | WATER)
# barandillas: la de delante de las pasarelas (tapa a quien va por ellas) y los laterales sobre el foso de los lados
RF = front_R(F)
YW = 16 * A
runs = [(5 * A, 20 * A), (26 * A, 39 * A)]                                     # (de delante; los lados, sobre el foso: la pasarela izquierda junto a
barandilla.fence([(RF, a, b, YW) for a, b in runs], [(R, 5 * A, 5 * A, YW, False), (R, 39 * A - 4, 3 * A, YW, True),   #   su escalera, la derecha,
                 (R, 26 * A, YW, 18 * A, False)])                                                                    #   y el otro lado de la subida)
barandilla.fence([], [(R, 3 * A, 3 * A, 8 * A, True)])                          # (el rellano y la escalera, sobre el agua)
barandilla.cast(lambda: F.obj, cmask(F, LEFT_W | LANDING | FRONT_W | RIGHT_W | ORILLA))
# la escalerilla al nivel medio (capturas 10, 11), en el muro del fondo, con su franja de aviso abajo, y las luces del suelo
wall_ladder(F.obj, *lad_x(LADDER), 0, 3 * A - 2, fade_h=12, mouth_h=0); F.d = ImageDraw.Draw(F.obj)
for xx in range(lad_x(LADDER)[0], lad_x(LADDER)[1]):
    for k_ in range(3): F.d.point((xx, 3 * A - 3 + k_), fill=C("#c9a94a" if ((xx + k_) // 3) % 2 == 0 else "#2a2e2c"))
floor_lights(F, [(6 * A + 2, 8 * A, True), (6 * A + 2, 11 * A, True), (16 * A, 14 * A + 10, False), (31 * A, 14 * A + 10, False),
                 (37 * A + 2, 7 * A, True), (37 * A + 2, 11 * A, True)])
# REX, de pie en el circulo (el casco se sale por arriba): se bloquean sus pies; lo de encima tapa a quien pasa por detras (Floor.rise)
REX_FEET = cells(16, 7, 27, 9)
for fx0, fx1 in ((236, 280), (438, 482)): F.shadow(fx0, 10 * A - 8, fx1, h=4)   # (la sombra de sus pies en el suelo)
_o = np.array(F.obj); _b = _o.copy(); rex_into(_o, 22 * A, 10 * A - 4 - REX_IMG.shape[0]); F.obj = Image.fromarray(_o); F.d = ImageDraw.Draw(F.obj)
F.blocked |= REX_FEET
for x in range(W):
    for y in range(7):
        if (_o[y * A:(y + 1) * A, x * A:(x + 1) * A] != _b[y * A:(y + 1) * A, x * A:(x + 1) * A]).any(): F.pri[(x, y)] = max(F.pri.get((x, y), 0), min(5, 7 - y))
green = green_light(F, WATER, plain=CAPS)

# =============================== COMPROBAR Y GUARDAR ===============================
WALK = ((LEFT_W | LANDING | FRONT_W | RIGHT_W | ORILLA | WATER | MOUTH | STAIRS_AGUA | STAIRS_DER) - F.blocked) | (BRIDGE & (ORILLA | WATER))
F.edge_bits.update({(x, 15): 1 for x in list(range(5, 20)) + list(range(26, 39))})   # (de las pasarelas no se baja: barandilla)
F.edge_bits.update({(5, y): 2 for y in range(5, 16)}); F.edge_bits.update({(38, y): 4 for y in range(3, 16)})
F.edge_bits.update({(3, y): 2 for y in (3, 4)})
seen, todo = set(), [(21, 23)]
def step(c, n_):                                                                 # (por el puente se va de la boca a la pasarela, por encima)
    if c in BRIDGE and n_ in BRIDGE | {(n_[0], 15), (n_[0], 22)}: return True
    return n_ in WALK
while todo:
    c = todo.pop()
    if c in seen: continue
    seen.add(c)
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        n_ = (c[0] + dx, c[1] + dy)
        if n_ in WALK or (n_ in BRIDGE and (c in MOUTH or c[1] == 15 or c in BRIDGE)): todo.append(n_)
assert WALK <= seen, f"casillas sueltas: {sorted(WALK - seen)}"
CHAFF, RATION, AMMO = (7, 11), (7, 8), [(32, 18), (33, 18)]
WILD = [(1, 6), (1, 13), (10, 20), (40, 10)]                                    # (donde la camara de la captura 6, y por el foso: salvajes)
for c in [CHAFF, RATION, *AMMO, *WILD, OTACON]: assert c in seen, f"no se llega a {c}"
n2 = F.save("base", "Shadow Moses REX Base", WALK)

# =============================== EL NIVEL MEDIO (127) ===============================
# MGS1 (el verde del detalle del andamiaje de VGCartography; capturas 13-16): un anillo de pasarelas alrededor del torso de REX, abierto en
# el centro por arriba y por abajo, sobre el vacio; se llega por la escalerilla de la planta baja, al final del brazo de la derecha, y se
# sube al nivel de arriba por las dos escalerillas de arriba. REX, aparte (su sitio, en lo oscuro)
def rail_outline(Fm, walk, gaps, inner):
    """la barandilla de todo el borde de las pasarelas walk (sobre el vacio), con barandilla.fence: de frente, la del borde de abajo (en la capa
    delantera: tapa a quien va por ella) y la de arriba (detras); los laterales; las esquinas, de fuera y de dentro, juntas. gaps: bordes sin
    barandilla ((x, y, lado) con lado n/s/w/e: las escalerillas); inner(x, y): si da a REX (con franjas de aviso)"""
    RFm = front_R(Fm)
    def edge(x, y, sd):
        n_ = {"n": (x, y - 1), "s": (x, y + 1), "w": (x - 1, y), "e": (x + 1, y)}[sd]
        return n_ not in walk and (x, y, sd) not in gaps
    runs_h, runs_v = [], []
    for sd in ("n", "s"):
        for y in range(Fm.H):
            xs = [x for x in range(Fm.W) if (x, y) in walk and edge(x, y, sd)]
            for x in xs:
                if x - 1 in xs: continue
                x1 = x
                while x1 + 1 in xs: x1 += 1
                runs_h.append((sd, x, x1, y))
    for sd in ("w", "e"):
        for x in range(Fm.W):
            ys = [y for y in range(Fm.H) if (x, y) in walk and edge(x, y, sd)]
            for y in ys:
                if y - 1 in ys: continue
                y1 = y
                while y1 + 1 in ys: y1 += 1
                runs_v.append((sd, x, y, y1))
    lat = []
    for sd, x, y0, y1 in runs_v:
        X = x * A if sd == "w" else (x + 1) * A - 4
        top = y0 * A + 4 if (x, y0 - 1) not in walk else y0 * A               # (arriba: el borde de la pasarela o, en un rincon, la de encima)
        bot = (y1 + 1) * A if (x, y1 + 1) not in walk else (y1 + 1) * A + 4
        lat.append((X, top, bot, sd, x, y0, y1))
    h_runs = []
    for sd, x0, x1, y in runs_h:
        Yb = y * A + 4 if sd == "n" else (y + 1) * A
        a, b = x0 * A, (x1 + 1) * A
        for X, top, bot, *_ in lat:                                             # (en un rincon, el tramo entra hasta el lateral)
            if Yb in (top, bot) and X == a - 4: a = X
            if Yb in (top, bot) and X == b: b = X + 4
        h_runs.append(((RFm if sd == "s" else Fm.R), a, b, Yb, sd, x0, x1, y))
    barandilla.fence([(r_, a, b, Yb) for r_, a, b, Yb, *_ in h_runs], [(Fm.R, X, top, bot, False) for X, top, bot, *_ in lat])
    # las franjas de aviso de la barandilla que da a REX (capturas 15, 16): en su pasamanos y su barra media
    for layer_name, runs in (("front", [r for r in h_runs if r[0] is RFm]), ("obj", [r for r in h_runs if r[0] is not RFm])):
        img = getattr(Fm, layer_name); a_ = np.array(img)
        for _, a, b, Yb, sd, x0, x1, y in runs:
            if not inner(x0, y + (1 if sd == "s" else -1)): continue
            for yy in list(range(Yb - 13, Yb - 11)) + list(range(Yb - 6, Yb - 5)):
                for xx in range(a, b):
                    if a_[yy, xx, 3]: a_[yy, xx, :3] = hexc("#c9b45a") if (xx // 5) % 2 == 0 else hexc("#2f3335")
        setattr(Fm, layer_name, Image.fromarray(a_)); Fm.d = ImageDraw.Draw(Fm.obj)
    a_ = np.array(Fm.obj)
    for X, top, bot, sd, x, y0, y1 in lat:
        if not inner(x + (1 if sd == "e" else -1), y0): continue
        for yy in range(top - 13, bot - 11):
            for xx in range(X + 1, X + 4):
                if a_[yy, xx, 3]: a_[yy, xx, :3] = hexc("#c9b45a") if (yy // 5) % 2 == 0 else hexc("#2f3335")
    Fm.obj = Image.fromarray(a_); Fm.d = ImageDraw.Draw(Fm.obj)

MW, MH = 42, 20
M = Floor(MW, MH); R = M.R
REX_AREA = cells(13, 6, 30, 15)                                                 # (el torso de REX, en lo oscuro: aparte)
M_LEFT, M_TOPL, M_TOPR, M_RIGHT = cells(11, 4, 12, 17), cells(13, 4, 17, 5), cells(26, 4, 30, 5), cells(31, 4, 32, 17)
M_BOTL, M_BOTR, M_ARM = cells(13, 16, 18, 17), cells(25, 16, 30, 17), cells(33, 9, 38, 10)
M_WALK = M_LEFT | M_TOPL | M_TOPR | M_RIGHT | M_BOTL | M_BOTR | M_ARM
M_UP = [14, 28]                                                                 # las escalerillas que suben al nivel de arriba (columnas: las del
#                                                                                 tramo de arriba del nivel de arriba)
M_DOWN = 37                                                                     # la que baja a la planta baja, al final del brazo (donde se llega)
# detras, lo alto de la nave en lo oscuro: el muro del fondo, lejos (paneles apagados)
for k_, yy_ in enumerate(range(0, 2 * A)): R(0, yy_, MW * A, yy_ + 1, lerp("#262e33", "#121719", k_ / (2 * A - 1)))
for xx in range(0, MW * A, 48): R(xx, 0, xx + 3, 2 * A, "#1c2327"); R(xx, 0, xx + 1, 2 * A, "#2f383e")
# las patas del andamiaje, que siguen subiendo (por detras del brazo de la derecha)
for lx0, lx1 in LEGS:
    LX0_, LX1_ = lx0 * A, (lx1 + 1) * A
    R(LX0_, 0, LX1_, MH * A, (24, 20, 18))
    for bx in (LX0_, LX1_ - 6): R(bx, 0, bx + 6, MH * A, RU[1]); R(bx, 0, bx + 1, MH * A, RU[2]); R(bx + 5, 0, bx + 6, MH * A, (40, 32, 26))
    for y0_ in range(0, MH * A, A):
        M.d.line((LX0_ + 6, y0_, LX1_ - 7, y0_ + A), fill=M.C(RU[1]), width=2); M.d.line((LX1_ - 7, y0_, LX0_ + 6, y0_ + A), fill=M.C(RU[0]), width=2)
        R(LX0_ + 6, y0_, LX1_ - 6, y0_ + 2, RU[2])
    M.blocked |= cells(lx0, 0, lx1, MH - 1)
# las pasarelas: la chapa con su borde amarillo (capturas 14, 15) y, por debajo, su canto y sus soportes que se pierden en lo oscuro
REX_M = -65                                                                     # (cabeza y muslos en el hueco, subiendo hacia el piso 3; las patas,
rex_into(M.G, 22 * A, REX_M, fade=(14 * A, 19 * A), clip_x=(176, 528), img=REX_MEDIO)   #   detras de las pasarelas de abajo hacia lo oscuro)
_a = np.array(M.air)
rex_into(_a, 22 * A, REX_M, clip=(0, 4 * A), clip_x=(176, 528), img=REX_MEDIO)          # (sobre el muro del fondo: sin cortar el radar redondo)
rex_into(_a, 22 * A, REX_M, clip=(4 * A, 6 * A + 7), clip_x=(208, 496), img=REX_MEDIO)  # (por encima del hueco tapa las pasarelas de detras)
M.air = Image.fromarray(_a)
M.paint(M_WALK, FLOOR)
M.obj.paste((0, 0, 0, 0), (33 * A, 9 * A, 35 * A, 11 * A))                      # (el brazo, por delante de la pata)
M.blocked -= M_WALK
for x, y in M_WALK:
    X0_, Y0_ = x * A, y * A
    if (x, y - 1) not in M_WALK: M.G[Y0_ + 2:Y0_ + 4, X0_:X0_ + A] = hexc("#b9a24c")
    if (x, y + 1) not in M_WALK: M.G[Y0_ + A - 4:Y0_ + A - 2, X0_:X0_ + A] = hexc("#b9a24c")
    if (x - 1, y) not in M_WALK: M.G[Y0_:Y0_ + A, X0_ + 2:X0_ + 4] = hexc("#b9a24c")
    if (x + 1, y) not in M_WALK: M.G[Y0_:Y0_ + A, X0_ + A - 4:X0_ + A - 2] = hexc("#b9a24c")
for x, y in M_WALK:                                                             # el canto de la pasarela (mira hacia abajo: en sombra)
    if (x, y + 1) in M_WALK: continue
    Y = (y + 1) * A
    for k_, yy_ in enumerate(range(Y, Y + 7)): R(x * A, yy_, (x + 1) * A, yy_ + 1, lerp("#4b5a64", "#262e34", k_ / 6))
    if x % 3 == 0 and (x, y + 1) not in REX_AREA:                               # sus soportes, cada 3 casillas (detras de REX, no encima)
        for k_, yy_ in enumerate(range(Y + 7, Y + 2 * A + 8)):
            a_ = int(255 * max(0, 1 - k_ / (2 * A)))
            R(x * A + 6, yy_, x * A + 10, yy_ + 1, (75, 88, 96, a_)); R(x * A + 6, yy_, x * A + 7, yy_ + 1, (120, 134, 142, a_))
# las escalerillas: las dos que suben al nivel de arriba (hacia lo oscuro) y la que baja a la planta baja (se pierde abajo)
for lx in M_UP:
    wall_ladder(M.obj, *lad_x(lx), 0, 4 * A + 3, fade_h=2 * A, mouth_h=0); M.d = ImageDraw.Draw(M.obj)
LX0_, LX1_ = lad_x(M_DOWN)
for xx in (LX0_, LX1_ - 3): R(xx, 11 * A + 6, xx + 3, 14 * A, "#7c8892"); R(xx, 11 * A + 6, xx + 1, 14 * A, "#a3afb8")
for yy in range(11 * A + 12, 14 * A, 7): R(LX0_ + 3, yy, LX1_ - 3, yy + 2, "#9aa6b0")
for k_, yy_ in enumerate(range(12 * A, 14 * A)): R(LX0_ - 2, yy_, LX1_ + 2, yy_ + 1, (11, 14, 18, int(255 * k_ / (2 * A - 1))))
gaps = {(x, 4, "n") for x in M_UP} | {(M_DOWN, 10, "s")}
rail_outline(M, M_WALK, gaps, lambda x, y: (x, y) in REX_AREA)
barandilla.cast(lambda: M.obj, cmask(M, M_WALK))
floor_lights(M, [(11 * A + 10, 9 * A, True), (32 * A + 2, 13 * A, True), (28 * A, 16 * A + 10, False)])
green_light(M, set())
M_AMMO, M_ARRIVE, M_OTACON = (12, 7), (37, 10), (29, 4)
def flood(start):
    seen_, todo_ = set(), [start]
    while todo_:
        c = todo_.pop()
        if c in seen_ or c not in M_WALK: continue
        seen_.add(c); todo_ += [(c[0] + dx_, c[1] + dy_) for dx_, dy_ in ((1, 0), (-1, 0), (0, 1), (0, -1))]
    return seen_
RIGHT_HALF, LEFT_HALF = flood(M_ARRIVE), flood(M_AMMO)                          # (como en MGS1: dos mitades; a la de la izquierda se llega por
assert RIGHT_HALF | LEFT_HALF == M_WALK and M_OTACON in RIGHT_HALF, f"casillas sueltas: {sorted(M_WALK - RIGHT_HALF - LEFT_HALF)}"   #   su escalerilla, desde arriba)
n3 = M.save("base_medio", "Shadow Moses REX Scaffold", M_WALK)
MEDIO = {"arrive": list(M_ARRIVE), "down": [[M_DOWN, 11]], "up": [[x, 3] for x in M_UP],
         "otacon": list(M_OTACON), "ammo": list(M_AMMO)}


# =============================== LA SALA DE CONTROL (en el nivel de arriba) ===============================
C_PAL = [(19, 19), (21, 19), (23, 19)]                                          # las tres terminales PAL (1 ambiente, 2 frio, 3 calor: izq. a der.;
#                                                                                 con un hueco entre cada una: el autor)
PAL_SCREENS = [("#8a7a34", "#c2ab4c", "#e2d07c"), ("#33597a", "#4f86b0", "#8fbfe0"), ("#7a3a30", "#b05a48", "#e0907c")]   # sus pantallas: amarilla
#                                                                                 (ambiente), azul (frio) y roja (calor), los colores de la llave (MGS1), apagados
C_PAL_USE = [(x, 21) for x, _ in C_PAL]                                         # (desde donde se usan: delante de la mesa)
C_RATION, C_CAM = (28, 27), (28, 19)                                            # (la camara de dentro, en la cristalera de arriba, sobre las consolas)
def control_room(Fm):
    """la cabina de cristal de la sala de control (U_CTRL), en 3/4 y sin techo: suelo de chapa lisa con la rejilla de la puerta, la cristalera de
    arriba (detras, REX) con la pantalla grande, los cristales de los lados y de abajo, las consolas con sus sillas, la mesa de las terminales
    PAL con sus tres portatiles y los armarios de la derecha; devuelve las casillas que se pisan"""
    global C_WALK
    from hangar_rooms import Room
    from fr_muebles import office_chair, anil_laptop
    R = Fm.R
    cfloor = np.clip(SLAB.astype(int) * 0.9 + np.array([0, 6, 8]), 0, 255).astype(np.uint8)   # (chapa lisa, verdosa)
    Fm.paint(C_FLOOR | set(C_DOOR), cfloor)
    Fm.paint(cells(14, 22, 15, 23), hn.blue(hn.GRATE))                          # la rejilla de la entrada
    # la cristalera de arriba (detras, lo oscuro y REX), con la pantalla grande en medio, y la de abajo
    Fm.face(13, 30, 18, "glass", top=True, rows=2)
    SX0, SX1, SY0, SY1 = 19 * A + 4, 25 * A - 4, 17 * A + 7, 18 * A + 12        # la pantalla grande: verde, con sus graficas
    R(SX0, SY0, SX1, SY1, (60, 140, 120, 170)); R(SX0, SY0, SX1, SY0 + 1, (150, 230, 210, 220))
    for k_, h_ in enumerate((5, 9, 7, 12, 8, 14, 10, 6, 11)): R(SX0 + 6 + k_ * 9, SY1 - 3 - h_, SX0 + 11 + k_ * 9, SY1 - 3, (140, 230, 200, 200))
    for k_ in range(3): R(SX1 - 34, SY0 + 5 + k_ * 5, SX1 - 6, SY0 + 6 + k_ * 5, (180, 240, 225, 200))
    # los cristales de los lados, de una casilla de grosor, vistos desde arriba (la tapa del muro: el cristal con sus dos cantos de acero y un
    # montante cada dos filas): empiezan arriba, sobre la cristalera (en 3/4, la tapa del muro lateral llega hasta la del de arriba), y acaban
    # en la tapa del de abajo. En el izquierdo, la puerta: la salida lateral de B/N (Floor.side_exit, como la puerta 6 del B1: la tapa se corta y
    # encima del hueco queda el frente del dintel; su corredera, door_side_l, la pone su evento)
    glass, rail, rail_d = Floor.GLASS_V
    def side_glass(x, T_, B_):
        X0_, X1_ = x * A, (x + 1) * A
        R(X0_, T_, X1_, B_, glass[:3] + (150,))
        R(X0_, T_, X0_ + 3, B_, rail); R(X1_ - 3, T_, X1_, B_, rail_d)
        for yy in range(T_ + 2 * A, B_ - 4, 2 * A): R(X0_, yy, X1_, yy + 3, "#59636d"); R(X0_, yy, X1_, yy + 1, "#8794a0")
        for k_ in range(3): R(X0_ + 5 + k_ * 2, T_ + 10 + k_ * 3, X0_ + 7 + k_ * 2, T_ + 12 + k_ * 3, "#c6dde6")   # (un reflejo)
        R(X0_, T_, X1_, T_ + 1, "#cfe2ea")                                       # (su canto de arriba, con luz)
        Fm.block(x, 17, 1, 13)
    for x in (13, 30): side_glass(x, 17 * A, 29 * A)
    R(14 * A, 19 * A, 14 * A + 3, 28 * A, (8, 12, 22, 60))                      # (su sombra en el suelo, junto al de la izquierda)
    Fm.side_exit(C_DOOR[0][0], C_DOOR[0][1], cfloor, left=True, rows=2, to=cfloor, kind="glass")   # (encima del hueco, el frente del muro de
    #                                                                             cristal, que baja de su tapa al suelo)
    # el cristal de abajo: el cristal arriba (por dentro) y la tapa oscura abajo (por fuera), al reves que el de arriba
    R(14 * A, 28 * A, 30 * A, 29 * A - 6, glass[:3] + (150,)); R(14 * A, 28 * A, 30 * A, 28 * A + 1, "#9cc0ce")
    for xx in range(15 * A, 30 * A, 2 * A):
        for k_ in range(3): R(xx + k_ * 3, 29 * A - 9 - k_ * 2, xx + k_ * 3 + 2, 29 * A - 8 - k_ * 2, "#c6dde6")   # (reflejos)
    Fm.block(13, 28, 18, 1)
    # la tapa oscura del muro, por fuera de los cuatro cristales (arriba, la de la cristalera; a los lados y abajo, la suya): un rectangulo
    # continuo alrededor de toda la sala, con su canto de fuera; se pinta al final, entera, para que nada la corte en las esquinas. Solo se
    # corta en el hueco de la puerta
    X0_, X1_, Y0_, Y1_ = 13 * A, 31 * A, 17 * A, 29 * A
    R(X0_, Y0_, X1_, Y0_ + 5, CAP); R(X0_, Y0_, X1_, Y0_ + 1, CAP_EDGE)                                  # arriba
    R(X0_, Y1_ - 6, X1_, Y1_, CAP); R(X0_, Y1_ - 1, X1_, Y1_, CAP_EDGE)                                  # abajo
    R(X1_ - 6, Y0_, X1_, Y1_, CAP); R(X1_ - 1, Y0_, X1_, Y1_, CAP_EDGE)                                  # derecha
    for T_, B_ in ((Y0_, (C_DOOR[0][1] - 2) * A), (24 * A, Y1_)): R(X0_, T_, X0_ + 6, B_, CAP); R(X0_, T_, X0_ + 1, B_, CAP_EDGE)   # izquierda
    #                                                                             (la de arriba acaba donde empieza el frente de la puerta)
    # arriba: la consola de la esquina, las de los lados y, en medio, la mesa de las terminales PAL con sus portatiles
    Room.console(Fm, 14, 19, 2, "down"); Room.console(Fm, 16, 19, 2, "down"); Room.console(Fm, 25, 19, 4, "down", per=2)
    X0, X1, Y0, Y1 = 18 * A + 2, 25 * A - 2, 19 * A - 2, 21 * A - 3            # la mesa PAL (7 casillas: los portatiles, centrados): tablero claro y su frente
    R(X0, Y0, X1, Y0 + 18, "#a9b8b6"); R(X0, Y0, X1, Y0 + 1, "#cfdbd9"); R(X0, Y0 + 18, X1, Y0 + 19, "#7f8f8d")
    for k_, yy in enumerate(range(Y0 + 19, Y1)): R(X0 + 2, yy, X1 - 2, yy + 1, lerp("#5e6e6c", "#2f3a39", k_ / max(1, Y1 - Y0 - 20)))
    Fm.O(X0, Y0, X1, Y1, "#222c2b"); Fm.shadow(X0 + 2, Y1, X1 - 2)
    lap = anil_laptop()
    for (x, y), (dk, md, lt) in zip(C_PAL, PAL_SCREENS):                       # cada portatil, con su pantalla del color de la llave que lee
        lp = lap.copy(); q = lp.load()
        for yy in range(4, 9):
            for xx in range(2, 14): q[xx, yy] = hexc(lt if yy == 4 else dk if yy == 8 else md)
        for xx in range(4, 12, 3): q[xx, 6] = hexc(lt)                          # (unas marcas de lectura)
        Fm.obj.alpha_composite(lp, (x * A + (A - lp.width) // 2, Y0 - 6))
    Fm.block(18, 19, 7, 2); Fm.high |= {(x, 18) for x in range(18, 25)}
    for x in (17, 26, 28): office_chair(Fm, x, 21)
    # abajo: dos mesas de consolas vistas por detras, con sus sillas mirandolas (las sillas antes: la mesa les tapa la parte de abajo)
    for x in (17, 19, 24, 26): office_chair(Fm, x, 24, facing=2)
    Room.console(Fm, 16, 25, 5, "up"); Room.console(Fm, 23, 25, 5, "up")
    # los armarios de equipos de la derecha, contra el cristal: tapa, frente con rejillas y luces
    for y0 in range(19, 27, 2):
        AX0, AX1, AY0, AY1 = 29 * A + 1, 30 * A, y0 * A - 8, (y0 + 2) * A - 2
        R(AX0, AY0, AX1, AY0 + 6, "#7c8a8e"); R(AX0, AY0, AX1, AY0 + 1, "#a3b0b4")
        for k_, yy in enumerate(range(AY0 + 6, AY1)): R(AX0, yy, AX1, yy + 1, lerp("#4c585c", "#2f383b", k_ / (AY1 - AY0 - 7)))
        for yy in range(AY0 + 10, AY1 - 4, 4): R(AX0 + 3, yy, AX1 - 3, yy + 1, "#262e31")
        R(AX0 + 3, AY0 + 8, AX0 + 5, AY0 + 9, "#e0c050" if y0 % 4 else "#6fd0a0")
        Fm.O(AX0, AY0, AX1, AY1, "#222b2e")
    Fm.block(29, 19, 1, 8); Fm.high |= {(29, 18)}
    C_WALK = (C_FLOOR - Fm.blocked) | set(C_DOOR)
    Fm.blocked -= set(C_DOOR)
    return cfloor

# =============================== EL NIVEL DE ARRIBA (128) ===============================
# MGS1 (el azul del detalle del andamiaje de VGCartography; el guion: "a la altura de la cabeza de REX, una escalera le permite pasar por
# encima del gigantesco tanque"): el anillo de fuera, pegado a la nave, con sus brazos; las dos bajadas a las escalerillas del nivel medio y,
# entre ellas, el paso por encima de REX (ahi, la tercera llamada de Otacon); abajo, las pasarelas y la sala de control (MGS1, cap. 23; capturas
# del autor en referencias/sala_control/; plano work/planos/sala_control_plano.py): una cabina de cristal a la vista, en 3/4, con la cristalera
# de arriba hacia REX, sus consolas, las tres terminales PAL en medio, los armarios de la derecha, y su puerta en el muro izquierdo, a la que
# baja una escalera desde la pasarela de abajo a la izquierda. REX, aparte (debajo, en lo oscuro)
UW, UH = 42, 30
U2 = Floor(UW, UH); R = U2.R
U_REX = cells(14, 5, 29, 15)                                                    # (lo que da a REX: barandilla con franjas)
U_WALK = (cells(3, 3, 5, 19) | cells(3, 3, 17, 4) | cells(16, 5, 17, 7) | cells(26, 3, 38, 4) | cells(26, 5, 27, 7) | cells(36, 5, 38, 19)
          | cells(18, 6, 25, 7)                                                 # el paso por encima de REX, entre las dos bajadas (filas 6-7: lo de
          #                                                                       arriba de su cabeza, como se ve; el autor)
          | cells(6, 9, 8, 10) | cells(6, 13, 7, 14) | cells(33, 11, 35, 12)    # los brazos del anillo (el de la derecha, hasta su pata)
          | cells(3, 18, 12, 19) | cells(11, 16, 12, 17) | cells(11, 15, 30, 16) | cells(21, 11, 22, 14) | cells(31, 15, 38, 19))   # (sobre la sala de
#                                                                                 control, la pasarela, de dos filas: en una sola, entre la barandilla y el
#                                                                                 canto de la sala apenas cabia media; el autor)
U_STAIRS, U_LANDING = cells(11, 20, 12, 21), cells(11, 22, 12, 25)            # la escalera que baja a la puerta de la sala de control, y su rellano
U_LISTEN = (12, 25)                                                             #   (bajo la puerta, de espaldas al cristal: escucha a Liquid y Ocelot)
U_WALK |= U_STAIRS | U_LANDING
U_DOWN = [14, 28]                                                               # las escalerillas al nivel medio: bajan del tramo de arriba, junto a
#                                                                                 la esquina de cada bajada (el autor)
U_CTRL = cells(13, 17, 30, 28)                                                  # la sala de control (sus muros de cristal incluidos)
C_FLOOR = cells(14, 19, 29, 27)                                                 #   su suelo
C_DOOR = [(13, 22), (13, 23)]                                                   #   y su puerta, en el muro izquierdo
U_GLASS = cells(13, 17, 30, 18)                                                 # detras de la cristalera de arriba: se baja desde la pasarela hasta su pie,
U_WALK |= U_GLASS                                                               #   visto a traves del cristal (como las paredes de cristal del B1: el autor);
#                                                                                 por las esquinas, tapado por la tapa de los cristales de los lados, enlaza con
#                                                                                 la pasarela de cada lado
for k_, yy_ in enumerate(range(0, 2 * A)): R(0, yy_, UW * A, yy_ + 1, lerp("#262e33", "#121719", k_ / (2 * A - 1)))
for xx in range(0, UW * A, 48): R(xx, 0, xx + 3, 2 * A, "#1c2327"); R(xx, 0, xx + 1, 2 * A, "#2f383e")
for lx0, lx1 in LEGS:                                                           # las patas del andamiaje, que llegan arriba del todo
    LX0_, LX1_ = lx0 * A, (lx1 + 1) * A
    R(LX0_, 0, LX1_, UH * A, (24, 20, 18))
    for bx in (LX0_, LX1_ - 6): R(bx, 0, bx + 6, UH * A, RU[1]); R(bx, 0, bx + 1, UH * A, RU[2]); R(bx + 5, 0, bx + 6, UH * A, (40, 32, 26))
    for y0_ in range(0, UH * A, A):
        U2.d.line((LX0_ + 6, y0_, LX1_ - 7, y0_ + A), fill=U2.C(RU[1]), width=2); U2.d.line((LX1_ - 7, y0_, LX0_ + 6, y0_ + A), fill=U2.C(RU[0]), width=2)
        R(LX0_ + 6, y0_, LX1_ - 6, y0_ + 2, RU[2])
    for x in (lx0, lx1):
        for y in range(UH):
            if (x, y) in U_WALK: U2.obj.paste((0, 0, 0, 0), (x * A, y * A, (x + 1) * A, (y + 1) * A))   # (las pasarelas, por delante)
# las pasarelas, como las del nivel medio: chapa con su borde amarillo, su canto y sus soportes; sobre REX se pisa directo su cabeza (sin rejilla)
U_HEAD = cells(18, 6, 25, 7)
U_METAL = U_WALK - U_HEAD
REX_U = 2
_g_pre, _a_pre = U2.G.copy(), np.array(U2.air)                                # (sin REX: lo que queda cuando sube, MGRex.rise_base)
rex_into(U2.G, 22 * A, REX_U, fade=(14 * A, 17 * A - 2), clip_x=(176, 528), img=REX_ARRIBA)   # (mas zoom: cabeza horizontal justo en y=7..8)
_ua = np.array(U2.air)
rex_into(_ua, 22 * A, REX_U, clip=(0, 2 * A + 2), clip_x=(176, 528), img=REX_ARRIBA)          # (sobre el muro 0..32 sin tapar la barandilla)
U2.air = Image.fromarray(_ua)
_g_rex, _a_rex = U2.G.copy(), np.array(U2.air)
U2.paint(U_METAL, FLOOR)
U_EDGE = U_METAL | U_HEAD                                                     # (el borde amarillo, solo donde se acaba lo que se pisa: hacia la
for x, y in U_METAL:                                                             #   cabeza de REX, que se pisa, no, para que se vea el paso)
    X0_, Y0_ = x * A, y * A
    if (x, y - 1) not in U_EDGE: U2.G[Y0_ + 2:Y0_ + 4, X0_:X0_ + A] = hexc("#b9a24c")
    if (x, y + 1) not in U_EDGE: U2.G[Y0_ + A - 4:Y0_ + A - 2, X0_:X0_ + A] = hexc("#b9a24c")
    if (x - 1, y) not in U_EDGE: U2.G[Y0_:Y0_ + A, X0_ + 2:X0_ + 4] = hexc("#b9a24c")
    if (x + 1, y) not in U_EDGE: U2.G[Y0_:Y0_ + A, X0_ + A - 4:X0_ + A - 2] = hexc("#b9a24c")
for x, y in U_METAL:
    if (x, y + 1) in U_METAL or (x, y + 1) in U_CTRL or (x, y) in U_STAIRS: continue
    Y = (y + 1) * A
    for k_, yy_ in enumerate(range(Y, Y + 7)): R(x * A, yy_, (x + 1) * A, yy_ + 1, lerp("#4b5a64", "#262e34", k_ / 6))
    if x % 3 == 0:
        for k_, yy_ in enumerate(range(Y + 7, Y + 2 * A + 8)):
            a_ = int(255 * max(0, 1 - k_ / (2 * A)))
            R(x * A + 6, yy_, x * A + 10, yy_ + 1, (75, 88, 96, a_)); R(x * A + 6, yy_, x * A + 7, yy_ + 1, (120, 134, 142, a_))
# las escalerillas de las bajadas: desde su pie, abajo, al nivel medio (se pierden en lo oscuro)
for lx in U_DOWN:
    LX0_, LX1_ = lad_x(lx)
    for xx_ in (LX0_, LX1_ - 3): R(xx_, 5 * A + 6, xx_ + 3, 8 * A, "#7c8892"); R(xx_, 5 * A + 6, xx_ + 1, 8 * A, "#a3afb8")
    for yy_ in range(5 * A + 12, 8 * A, 7): R(LX0_ + 3, yy_, LX1_ - 3, yy_ + 2, "#9aa6b0")
    for k_, yy_ in enumerate(range(6 * A, 8 * A)): R(LX0_ - 2, yy_, LX1_ + 2, yy_ + 1, (11, 14, 18, int(255 * k_ / (2 * A - 1))))
u_gaps = ({(x, 4, "s") for x in U_DOWN} | {(x, 18, "s") for x in range(13, 31)}   # (la cristalera de la sala y sus cristales de los lados: hacen de
          | {(12, y, "e") for _, y in C_DOOR} | {(12, y, "e") for y in (16, 17, 24, 25)}               #   barandilla; la puerta, desde el rellano, y el cristal de debajo;
          | {(17, 6, "e"), (17, 7, "e"), (26, 6, "w"), (26, 7, "w")})                                  #   y los bordes abiertos hacia la cabeza de REX)
rail_outline(U2, U_METAL, u_gaps, lambda x, y: (x, y) in U_REX)
barandilla.cast(lambda: U2.obj, cmask(U2, U_METAL))
flight_up(U2.R, 11 * A, 13 * A, 20 * A, 22 * A); U2.stairs |= U_STAIRS             # (la escalera: baja de la pasarela al rellano)
floor_lights(U2, [(4 * A + 2, 8 * A, True), (37 * A + 2, 8 * A, True), (8 * A, 18 * A + 10, False), (34 * A, 18 * A + 10, False)])
control_room(U2)
U2.behind |= {(x, 17) for x, _ in U_GLASS}; U2.pri.update({(x, 18): 1 for x, _ in U_GLASS})   # (tras el cristal: la cristalera le tapa; en su
#                                                                                 pie, prioridad 1, como glass_base de sotano.py)
ugreen = green_light(U2, set())
U_CROSS, U_RATION, U_AMMO, U_CHAFF = (21, 6), (7, 9), (6, 14), (35, 11)
U_ARRIVE = {"r": (28, 4), "l": (14, 4)}
U_ALL = U_WALK | C_WALK
def uflood(start, walk=U_ALL):
    seen_, todo_ = set(), [start]
    while todo_:
        c = todo_.pop()
        if c in seen_ or c not in walk: continue
        seen_.add(c); todo_ += [(c[0] + dx_, c[1] + dy_) for dx_, dy_ in ((1, 0), (-1, 0), (0, 1), (0, -1))]
    return seen_
U_SEEN = uflood(U_ARRIVE["r"])
assert U_SEEN == U_ALL, f"casillas sueltas: {sorted(U_ALL - U_SEEN)}"
for c in (U_CROSS, U_RATION, U_AMMO, U_CHAFF, U_ARRIVE["l"], U_LISTEN, C_RATION, *C_PAL_USE): assert c in U_SEEN, f"no se llega a {c}"

# ---------- REX se pone en marcha (MGRex.rise_base, rex.rb) ----------
# sube con su plataforma (la del hangar, plataforma_rex.py, a la escala de este REX) hasta quedar a ras de la punta de la pasarela de en medio,
# que no se rompe, y al pasar arranca los brazos de las dos L por el borde de la plataforma: el corte dentado, chamuscado, con las barandillas
# cortadas y dobladas y los perfiles asomando. Lo que queda (sin REX y con las L rotas) va en baldosas aparte (MGTiles, con SW_REX_ARRIVED)
RISE_PLAT = (11, -2, 33, 11)                                                    # (casillas x0, y0, x1, y1 sin incluir: 22x13, como la del hangar x1.43)
RISE_K = 2 * A * 380 / 265 / (2 * A)                                            # (la escala: este REX mide 380 px; el del hangar, 265)
L_ARMS = [cells(11, 3, 17, 4) | cells(16, 5, 17, 7), cells(26, 3, 32, 4) | cells(26, 5, 27, 7)]
GR, OR_, AR, FR = U2.G.copy(), np.array(U2.obj), np.array(U2.air), np.array(U2.front)
_void = ugreen(_g_pre.copy())
_m = (_g_rex != _g_pre).any(-1) & (GR == ugreen(_g_rex.copy())).all(-1)       # REX, donde se ve: fuera, queda lo de debajo
GR[_m] = _void[_m]
_ma = (_a_rex != _a_pre).any(-1); AR[_ma] = _a_pre[_ma]
_r = np.random.default_rng(31)
Ob = Image.fromarray(OR_); _dd = ImageDraw.Draw(Ob)
def _bent(pts, lite="#a9b4c3", dark="#3a414d"): _dd.line(pts, fill=U2.C(dark), width=3); _dd.line(pts, fill=U2.C(lite))
Y_TOP, Y_BAND, Y_BOT = 3 * A - 14, 5 * A + 8, 10 * A + 8                                          # (de la barandilla de arriba de la L a los soportes de debajo de los brazos)
for side, (xa, xb) in enumerate(((RISE_PLAT[0] * A, 18 * A + 4), (26 * A - 4, RISE_PLAT[2] * A))):
    from scipy import ndimage as _nd
    jag = np.abs(np.round((_nd.gaussian_filter1d(_r.random(Y_BOT - Y_TOP), 1.6) - 0.5) * 22)).astype(int)
    for i, yy in enumerate(range(Y_TOP, Y_BOT)):
        j_ = jag[i] if yy < Y_BAND else 0                                       # (dentado solo en la L; debajo, la torre del andamiaje, entera)
        cut = xa - j_ if side == 0 else xb + j_                                 # (el corte, hacia fuera: el muñon no se mete en la plataforma)
        x0_, x1_ = (cut, xb) if side == 0 else (xa, cut)
        GR[yy, x0_:x1_] = _void[yy, x0_:x1_]; OR_[yy, x0_:x1_] = 0; FR[yy, x0_:x1_] = 0
        if (np.abs(GR[yy, cut - 1 if side == 0 else cut].astype(int) - _void[yy, cut - 1 if side == 0 else cut]).sum() > 6):   # (hay pasarela: chamuscada hacia el corte)
            for d_ in range(9):
                xx_ = cut - 1 - d_ if side == 0 else cut + d_
                GR[yy, xx_] = (GR[yy, xx_] * (0.42 + 0.58 * d_ / 9)).astype(np.uint8)
            GR[yy, cut - 1 if side == 0 else cut] = hexc("#7c8892")
    Ob = Image.fromarray(OR_); _dd = ImageDraw.Draw(Ob)
    e_ = RISE_PLAT[0] * A - jag[0] if side == 0 else RISE_PLAT[2] * A + jag[0]; s_ = 1 if side == 0 else -1
    for yy, dy in ((3 * A - 8, -6), (5 * A - 6, 5)):                             # las barandillas cortadas, dobladas hacia fuera del hueco
        _bent([(e_ - 6 * s_, yy), (e_ - 1 * s_, yy + dy // 2), (e_ + 3 * s_, yy + dy)])
    for yy, L in ((3 * A + 5, 6), (4 * A + 9, 8)):                              # los perfiles de la pasarela, asomando
        _bent([(e_ - 2 * s_, yy), (e_ + L * s_, yy + 2)], "#5c6470", "#2c323c")
    OR_ = np.array(Ob)
OR_[11 * A - 14:11 * A + 3, 21 * A + 3:23 * A - 3] = 0                          # la punta de la pasarela de en medio, sin barandilla: ahi llega la plataforma
def _tile(a, x, y): return a[y * A:(y + 1) * A, x * A:(x + 1) * A]
_G0, _O0, _A0 = U2.G, np.asarray(U2.obj), np.asarray(Image.alpha_composite(U2.front, U2.air))
AR = np.array(Image.alpha_composite(Image.fromarray(FR), Image.fromarray(AR)))  # (la capa 1: la barandilla delantera con lo del aire encima)
RISE_CHANGED = [(x, y) for y in range(UH) for x in range(UW) if any((_tile(a, x, y) != _tile(b, x, y)).any() for a, b in ((_G0, GR), (_O0, OR_), (_A0, AR)))]
RISE_GONE = set().union(*L_ARMS) | U_HEAD                                       # (ya no se pisan)
assert not (RISE_GONE & cells(21, 11, 22, 14)), "la pasarela de en medio no se rompe"
_gex = {f"sube_{x}_{y}_g": _tile(GR, x, y).copy() for x, y in RISE_CHANGED if (x, y) in RISE_GONE}
_gsw = {f"sube_{x}_{y}_g": (x, y, _tile(GR, x, y).copy()) for x, y in RISE_CHANGED if (x, y) not in RISE_GONE}
_osw = {f"sube_{x}_{y}_o": (x, y, Image.fromarray(_tile(OR_, x, y).copy())) for x, y in RISE_CHANGED if _tile(OR_, x, y)[..., 3].any()}
_fsw = {f"sube_{x}_{y}_a": (x, y, _tile(AR, x, y).copy()) for x, y in RISE_CHANGED if _tile(AR, x, y)[..., 3].any() and (_tile(AR, x, y) != _tile(_A0, x, y)).any()}
# la plataforma, sola (con su ranura): una imagen que sube con REX
_PW, _PH = (RISE_PLAT[2] - RISE_PLAT[0]) * A, (RISE_PLAT[3] - RISE_PLAT[1]) * A
_pg, _pm = plataforma_rex.draw(np.zeros((_PH + 2, _PW + 2, 3), np.uint8), (1, 1, _PW + 1, _PH + 1), round(2 * A * RISE_K), (5 * A + 1, 3 * A + 1, 17 * A + 1, 10 * A + 1))
RISE_PLAT_IMG = Image.fromarray(np.dstack([_pg, np.array(_pm.filter(ImageFilter.MaxFilter(3)))]))
_feet = REX_U + int(np.nonzero(REX_ARRIBA[..., 3].any(1))[0].max()) + 1         # (los pies de REX, en px de arte; en la placa de en medio, como en el hangar)
RISE_SHIFT = _feet - (RISE_PLAT[1] + 10) * A
n4 = U2.save("base_arriba", "Shadow Moses REX Catwalks", U_ALL, extra_tiles=_gex, gswaps=_gsw, swaps=_osw, fswaps=_fsw)
_ex = json.load(open(OUT + "base_arriba_blocks.json"))["extra"]
RISE_SWAPS = [[x, y, _ex.get(f"sube_{x}_{y}_g"), _ex.get(f"sube_{x}_{y}_a", -1 if _tile(_A0, x, y)[..., 3].any() and not _tile(AR, x, y)[..., 3].any() else None), _ex.get(f"sube_{x}_{y}_o", -1 if _tile(_O0, x, y)[..., 3].any() else None)]
              for x, y in RISE_CHANGED]
RISE_PLAT_IMG.resize((RISE_PLAT_IMG.width * 2, RISE_PLAT_IMG.height * 2), Image.NEAREST).save("game/Graphics/Pictures/rex_plataforma_base.png")
# lo que queda delante de REX mientras sube (todo lo del nivel de arriba menos el vacio del hueco y el muro del fondo): entero, y con las L rotas
def _render(g, o, l1):
    im = Image.fromarray(g).convert("RGBA"); im.alpha_composite(Image.fromarray(o)); im.alpha_composite(Image.fromarray(l1)); return np.array(im)
_GI = U2.G.copy(); _GI[_m] = _void[_m]
_AI = np.array(U2.air); _AI[_ma] = _a_pre[_ma]; _AI = np.array(Image.alpha_composite(U2.front, Image.fromarray(_AI)))
for name_, im_ in (("rex_delante", _render(_GI, np.array(U2.obj), _AI)), ("rex_delante_rota", _render(GR, OR_, AR))):
    keep = (np.abs(im_[..., :3].astype(int) - np.array(hexc("#0b0e12"))).sum(-1) > 10); keep[:2 * A] = False
    im_[..., 3] = np.where(keep, im_[..., 3], 0)
    Image.fromarray(im_).resize((UW * 2 * A, UH * 2 * A), Image.NEAREST).save(f"game/Graphics/Pictures/{name_}.png")
_pv = Image.fromarray(GR).convert("RGBA"); _pv.alpha_composite(Image.fromarray(OR_)); _pv.alpha_composite(Image.fromarray(AR))
_pv.resize((UW * 2 * A, UH * 2 * A), Image.NEAREST).save(OUT + "base_arriba_sube_preview.png")
_sube = np.zeros((U2.H * A, U2.W * A, 4), np.uint8); rex_into(_sube, 22 * A, REX_U, img=REX_ARRIBA)   # REX entero, sin la sombra de lo hondo,
Image.fromarray(_sube).resize((U2.W * 2 * A, U2.H * 2 * A), Image.NEAREST).save("game/Graphics/Pictures/rex_arriba.png")                                 #   del tamano del mapa: su subida (MGRex.rise_base)
ARRIBA = {"arrive": {k: list(v) for k, v in U_ARRIVE.items()}, "down": {"l": [[U_DOWN[0], 5]], "r": [[U_DOWN[1], 5]]},
          "cross": list(U_CROSS), "ration": list(U_RATION), "ammo": list(U_AMMO), "chaff": list(U_CHAFF),
          "ctrl": {"door": [list(c) for c in C_DOOR], "landing": [12, 22], "listen": list(U_LISTEN), "pal": [list(c) for c in C_PAL], "pal_use": [list(c) for c in C_PAL_USE],
                   "ration": list(C_RATION), "cam_in": list(C_CAM), "cam_out": [9, 17]},
          "rise": {"swaps": RISE_SWAPS, "arms": sorted(set().union(*L_ARMS)), "plat": [RISE_PLAT[0] * 2 * A - 2, RISE_PLAT[1] * 2 * A - 2], "shift": RISE_SHIFT * 2}}   # (la de fuera, en la pata del andamiaje de la izquierda (LEGS), mirando a su pasarela)

json.dump({"corridor": {"exit": [[4, 29], [5, 29]], "arrive": [4, 28]},
           "base": {"upper": sorted(BRIDGE), "top": sorted({(x, 22) for x in range(20, 24)} | {(x, 15) for x in range(20, 24)}),
                    "bottom": sorted({(x, 23) for x in range(20, 24)} | {(x, 14) for x in range(20, 24)} | {(x, 17) for x, _ in STAIRS_DER} | {(x, 7) for x, _ in STAIRS_AGUA}),
                    "ladder": [[LADDER, 3]], "otacon": list(OTACON), "chaff": list(CHAFF), "ration": list(RATION),
                    "ammo": [list(c) for c in AMMO], "wild": [list(c) for c in WILD], "pal": [1, 12]},
           "connection": {"corridor_x": 0, "base_x": 17}, "medio": MEDIO, "arriba": ARRIBA}, open(OUT + "base_points.json", "w"))

# las vistas previas, con el agua (compuesta como el autotile de RMXP) y, la de los dos juntos, como se veran en el juego
from foso_metal import QUART
def compose(Fm, name, cs):
    fr = np.array(Image.open(OUT + name + ".png").convert("RGBA"))[::2, ::2][:, :48]
    def same(c): return not (0 <= c[0] < Fm.W and 0 <= c[1] < Fm.H) or c in cs
    for (x, y) in cs:
        for (qx, qy), src in QUART.items():
            ddx, ddy = (1 if qx else -1), (1 if qy else -1)
            hv, vv, dd = same((x + ddx, y)), same((x, y + ddy)), same((x + ddx, y + ddy))
            sx, sy = src["c" if hv and vv and dd else "i" if hv and vv else "v" if vv else "h" if hv else "o"]
            q = fr[sy:sy + 8, sx:sx + 8]; Y0, X0_ = y * A + qy * 8, x * A + qx * 8
            al = q[..., 3:4] / 255.0; Fm.G[Y0:Y0 + 8, X0_:X0_ + 8] = (q[..., :3] * al + Fm.G[Y0:Y0 + 8, X0_:X0_ + 8] * (1 - al)).astype(np.uint8)
compose(F, FOSO, WATER)
def flat(Fm):
    im = Image.fromarray(Fm.G).convert("RGBA")
    for layer in (Fm.obj, Fm.up, Fm.front, Fm.air): im.alpha_composite(layer)
    return im
base, cor = flat(F), flat(P)
both = Image.new("RGBA", (W * A, (H + PH) * A), (11, 14, 18, 255)); both.alpha_composite(base, (0, 0)); both.alpha_composite(cor, (17 * A, H * A))
both.resize((both.width * 2, both.height * 2), Image.NEAREST).save("work/capturas/base_mapa.png")
mid = flat(M); mid.resize((mid.width * 2, mid.height * 2), Image.NEAREST).save("work/capturas/base_medio_mapa.png")
top = flat(U2); top.resize((top.width * 2, top.height * 2), Image.NEAREST).save("work/capturas/base_arriba_mapa.png")
print(f"pasillo largo: {n1} baldosas; base: {n2} baldosas, {len(WALK)} casillas transitables; nivel medio: {n3} baldosas; nivel de arriba: {n4} baldosas")
