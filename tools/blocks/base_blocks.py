#!/usr/bin/env python3
"""El pasillo largo y la planta baja de la base subterranea de mantenimiento de REX (MGS1, cap. 22; boceto aprobado work/planos/base_plano.py;
capturas referencias/base_subterranea/). Dos mapas unidos sin carga (map_connections, como una ruta y su ciudad): el pasillo (125), de la
puerta 7 del Pasaje a la boca de la base, y la base (126). Con las piezas del Pasaje (subterraneo.py: el agua verde de Anil, su luz y los muros
de una pieza) y las del montacargas (la chapa en acero azulado, la pared de paneles con sus lamparitas, la barandilla del juego).
La base, de abajo arriba (el autor: el agua del foso se pisa sin hacer dano, como en MGS1; su camara, salvajes):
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
from PIL import Image, ImageDraw
from sotano import Floor, A, cells, OUT, lerp, hexc
from compuerta import exit_gap
from pasarela import flight_up, flight_down, wall_ladder, RUST
import horno as hn
import montacargas as mc
import barandilla
from subterraneo import recolor, cap_union, green_light

FLOOR = hn.blue(hn.FLOOR)                                                       # la chapa con tornillos, en acero azulado (el montacargas, el Pasaje)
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
LADDER = (36, 37)                                                               # la escalerilla al nivel medio, en el muro del fondo
OTACON = (36, 4)                                                                # (donde llama Otacon: al pie de la escalerilla)

# el agua del foso: la del Pasaje, que aqui se pisa (charco: chapotea, como el agua del Muelle)
FOSO = recolor("Agua cueva", "Base foso")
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
d.ellipse((15 * A, 3 * A + 8, 29 * A, 10 * A - 6), outline=C("#b9c6c9"), width=2)  # el circulo pintado donde va REX (el del recuerdo)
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
wall_ladder(F.obj, LADDER[0] * A + 4, (LADDER[1] + 1) * A - 4, 0, 3 * A - 2, fade_h=12, mouth_h=0); F.d = ImageDraw.Draw(F.obj)
for xx in range(LADDER[0] * A + 2, (LADDER[1] + 1) * A - 2):
    for k_ in range(3): F.d.point((xx, 3 * A - 3 + k_), fill=C("#c9a94a" if ((xx + k_) // 3) % 2 == 0 else "#2a2e2c"))
floor_lights(F, [(6 * A + 2, 8 * A, True), (6 * A + 2, 11 * A, True), (16 * A, 14 * A + 10, False), (31 * A, 14 * A + 10, False),
                 (37 * A + 2, 7 * A, True), (37 * A + 2, 11 * A, True)])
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
json.dump({"corridor": {"exit": [[4, 29], [5, 29]], "arrive": [4, 28]},
           "base": {"upper": sorted(BRIDGE), "top": sorted({(x, 22) for x in range(20, 24)} | {(x, 15) for x in range(20, 24)}),
                    "bottom": sorted({(x, 23) for x in range(20, 24)} | {(x, 14) for x in range(20, 24)} | {(x, 17) for x, _ in STAIRS_DER} | {(x, 7) for x, _ in STAIRS_AGUA}),
                    "ladder": [[x, 3] for x in LADDER], "otacon": list(OTACON), "chaff": list(CHAFF), "ration": list(RATION),
                    "ammo": [list(c) for c in AMMO], "wild": [list(c) for c in WILD], "pal": [1, 12]},
           "connection": {"corridor_x": 0, "base_x": 17}}, open(OUT + "base_points.json", "w"))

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
    for layer in (Fm.obj, Fm.up, Fm.air, Fm.front): im.alpha_composite(layer)
    return im
base, cor = flat(F), flat(P)
both = Image.new("RGBA", (W * A, (H + PH) * A), (11, 14, 18, 255)); both.alpha_composite(base, (0, 0)); both.alpha_composite(cor, (17 * A, H * A))
both.resize((both.width * 2, both.height * 2), Image.NEAREST).save("work/capturas/base_mapa.png")
print(f"pasillo largo: {n1} baldosas; base: {n2} baldosas, {len(WALK)} casillas transitables")
