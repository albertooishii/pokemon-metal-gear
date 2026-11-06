#!/usr/bin/env python3
"""Torre de comunicaciones A (MGS1, cap. 18; plano aprobado: work/planos/torreA_plano.py), con los bloques del sotano (sotano.Floor).
Como las torres de Pokemon: cada piso, un mapa del tamano de la planta baja, unidos por escaleras de lado que se pisan para cambiar de
piso (pasarela.stairs_front_up / stairs_front_down, de frente: la que sube, hasta lo alto de la pared; la que baja, un hueco en el
suelo que sigue por un paso bajo la pared; se entra por abajo), en zigzag
(la que sube de un piso y la que baja del de encima, en el mismo sitio; la otra, al otro lado):
  - La planta baja (torrea_base): se llega del Pasillo subterraneo (su puerta 6) por abajo a la derecha; un pasillo estrecho sube al de
    arriba, de lado a lado (la sala de la municion y, de camino, la caja de la Cuerda de escalada), y la puerta de nivel 6 de su muro baja a
    la base de la torre: el hueco del montacargas (roto: la cabina, al fondo) en medio, los bidones, la camara en la pared izquierda y,
    contra el muro, a la derecha, la escalera que sube.
  - Los pisos 1-5 (torrea_pisos: los cinco en un mapa, como la Torre Pokemon de Anil): suelo de rejilla, el hueco del montacargas (en el
    mismo sitio en todos los pisos), la escalera que baja y la que sube, en las esquinas de arriba, y un pequeno laberinto de obra; en el 3,
    en la pared de arriba, a la derecha, la puerta helada de la otra pasarela entre las torres (por fuera, a la izquierda: fachada_blocks.py); en el 5, en vez de la que sube, la escalerilla al tejado.
  - La caseta del tejado por dentro, donde acaba la escalerilla del piso 5, en el mismo mapa que los pisos.
  - El tejado, aparte: tools/blocks/tejado_blocks.py.
Salida en work/blocks/torrea_*. Uso: python3 tools/blocks/torreA_blocks.py"""
import sys, json
sys.path.insert(0, "tools/blocks"); sys.path.insert(0, "tools")
import numpy as np
from PIL import Image, ImageDraw
from sotano import Floor, OUT, A, hexc, cells, lerp, SLAB
from hangar_rooms import Room, GRATE
from nieve import drum
from pasarela import stairs_front_up, stairs_front_down, wall_ladder
import barandilla, obra

def rails_ring(F, X0, X1, Yt, Yb):
    """barandilla alrededor de un hueco (px: de X0 a X1, de la fila Yt a la Yb): la de atras, delante de quien pasa por detras (front:
    tapa); los laterales y la de delante, en el propio hueco; las esquinas empalman (como en el Hangar)"""
    FR = lambda x0, y0, x1, y1, c: ImageDraw.Draw(F.front).rectangle((x0, y0, x1 - 1, y1 - 1), fill=F.C(c))
    XL, XR = X0, X1 - 5
    barandilla.rail_h_px(FR, XL + 1, XR + 4, Yt, False, False)
    barandilla.rail_h_px(F.R, XL + 1, XR + 4, Yb, False, False)
    for X, side in ((XL, "r"), (XR, "l")):
        barandilla.rail_v_px(F.R, X, Yt, Yb - 11, Yb - 5, False, False)
        barandilla.rail_v_px(FR, X, Yt - 13, Yt, Yt, False, False); barandilla.corner_fix(FR, X, Yt, "top", side)
        barandilla.corner_fix(F.R, X, Yb, "bot", side)

def shaft(F, X0, X1, Y0, Y1, seed, cabin=False):
    """el hueco del montacargas en el suelo (px): dentro, la pared de enfrente (la de arriba, en sombra, como en un pozo), de chapas con
    sus juntas, que se pierde en lo oscuro; mas abajo, una viga del piso de debajo; los dos cables bajando. cabin: en la planta baja,
    al fondo, el techo de la cabina caida (MGS1: el montacargas de la torre A, roto)"""
    G = F.G; depth = Y1 - Y0
    for k, yy in enumerate(range(Y0, Y1)): G[yy, X0:X1] = lerp("#3a424c", "#0d1014", min(1, k / (depth * 0.62)))
    for xx in range(X0 + 8, X1 - 4, 16):                                        # juntas de la pared de enfrente (se pierden abajo)
        for k, yy in enumerate(range(Y0 + 2, Y0 + depth // 2)):
            G[yy, xx] = lerp("#262c34", "#0d1014", k / (depth // 2)); G[yy, xx + 1] = lerp("#4a535f", "#0d1014", k / (depth // 2))
    BY = Y0 + int(depth * 0.55)                                                 # la viga del piso de abajo, en penumbra
    G[BY:BY + 3, X0:X1] = hexc("#22282f"); G[BY, X0:X1] = hexc("#30373f")
    if cabin:                                                                   # el techo de la cabina, abajo del todo: chapa con su trampilla
        CY = Y1 - 12
        G[CY:Y1 - 2, X0 + 6:X1 - 6] = hexc("#2a3038"); G[CY, X0 + 6:X1 - 6] = hexc("#3c444e")
        G[CY + 3:CY + 7, X0 + 14:X0 + 26] = hexc("#1b2026"); G[CY + 3, X0 + 14:X0 + 26] = hexc("#353d46")
    G[Y0:Y0 + 2, X0:X1] = hexc("#5a6470"); G[Y0 + 2, X0:X1] = hexc("#2a3038")   # el canto de enfrente (el corte de la rejilla, con luz)
    G[Y0:Y1, X0:X0 + 2] = hexc("#1e242b"); G[Y0:Y1, X1 - 2:X1] = hexc("#242a32")   # los lados, a media sombra
    for cx in (X0 + (X1 - X0) // 3, X0 + 2 * (X1 - X0) // 3):                  # los cables (por delante de la viga)
        G[Y0 + 3:Y1 - (12 if cabin else 0), cx] = hexc("#3e4752"); G[Y0 + 3:Y1 - (12 if cabin else 0), cx + 1] = hexc("#1f252c")
        r = np.random.default_rng(seed + cx)
        for yy in range(Y0 + 4, Y1 - 12, 4):
            if r.random() < 0.5: G[yy, cx] = hexc("#56616d")                    # (el trenzado, con algun brillo)

def put_up(F, x, y=3):
    """la escalera que sube, de frente: 3x3 casillas (columnas x..x+2, filas y..y+2) contra la pared del fondo, hasta lo alto de ella; con
    su sombra al pie. Devuelve la fila que se pisa para subir (la de abajo, por la que se entra: sin salir por los lados); el resto,
    bloqueado"""
    stairs_front_up(F.obj, x * A, (y + 3) * A); return _front_cells(F, x, y)

def put_down(F, x, y=3):
    """la que baja, de frente: un hueco de 3x3 en el suelo que sigue por un paso bajo la pared (stairs_front_down); se entra por abajo"""
    stairs_front_down(F.obj, x * A, (y + 3) * A); return _front_cells(F, x, y)

def _front_cells(F, x, y):
    F.blocked |= cells(x, y, x + 2, y + 1); entry = [(x + i, y + 2) for i in range(3)]
    F.stairs |= set(entry); F.blocked -= set(entry)
    return entry

def put_drums(F, drums):                                                        # bidones quimicos del Muelle (2x3 cada uno), con su sombra
    sh = Image.new("RGBA", (F.AW, F.AH), (0, 0, 0, 0))
    for dx, dy in drums: ImageDraw.Draw(sh).ellipse((dx * A + 3, (dy + 3) * A - 7, (dx + 2) * A + 1, (dy + 3) * A + 2), fill=(8, 12, 22, 100))
    F.obj.alpha_composite(sh)
    for dx, dy in drums:
        drum(F.d, F.C, dx * A + 2, (dx + 2) * A - 3, dy * A + 4, (dy + 3) * A - 2)
        F.blocked |= cells(dx, dy + 1, dx + 1, dy + 2); F.high |= cells(dx, dy, dx + 1, dy)

def bottom_wall(F, x0=0, x1=None, y=17):                                        # el muro de abajo, fino (como el del ala de tortura)
    x1 = F.W - 1 if x1 is None else x1; R = F.R; X0, X1 = x0 * A, (x1 + 1) * A
    R(X0, y * A, X1, y * A + 7, "#3e4950"); R(X0, y * A, X1, y * A + 2, "#5a6770"); R(X0, y * A + 6, X1, y * A + 7, "#262d33")
    F.blocked |= cells(x0, y, x1, y)

def cast_on(F, floor):                                                           # las sombras de las barandillas, en el suelo que se pisa
    ground = np.zeros((F.AH, F.AW), bool)
    for x, y in floor: ground[y * A:(y + 1) * A, x * A:(x + 1) * A] = True
    barandilla.cast(lambda: F.obj, ground)

# =============================== LA PLANTA BAJA ===============================
# se llega del Pasillo por abajo a la derecha y se sube por su pasillo al de arriba, el de la sala de la municion, que llega por encima del
# muro de la puerta 6 hasta un poco pasada ella ; a su izquierda, la estructura de la torre, maciza. La puerta, en la
# columna 6, baja a la base de la torre: el hueco del montacargas en medio, los bidones y, contra el muro, a la izquierda, la escalera que
# sube (se mete en la estructura). La camara, en el muro, a la izquierda de la puerta, vigila su salida: da la alarma (torreA_events.rb)
W, H = 21, 18
DOOR6 = (6, 8)                                                                  # la puerta de nivel 6 (pie): su muro, de lado a lado (cara: filas 6-8)
WALL_Y = DOOR6[1]
TOP_X0 = DOOR6[0] - 2                                                           # (el pasillo de arriba sigue un poco pasada la puerta)
TOP = cells(TOP_X0, 3, 19, 5)                                                   # arriba: el pasillo de la sala de la municion
BLOCK = (0, TOP_X0 - 1, 0, WALL_Y - 3)                                          # a su izquierda, la estructura de la torre, maciza (x0, x1, y0, y1)
CORR = cells(18, 6, 19, 16)                                                     # el pasillo de la llegada (sube por la derecha)
HALL = cells(1, WALL_Y + 1, 16, 16)                                             # la base de la torre
ENTRY = (18, 19)                                                                # la llegada del Pasillo (fila 16; se sale pulsando abajo)
UP = (1, WALL_Y + 1)                                                            # la escalera que sube (columnas 1-3), contra el muro
PIT = (7, 10, 11, 13)                                                           # el hueco del montacargas (x0, x1, y0, y1), centrado en la base
DRUMS = [(12, 13), (14, 13)]                                                    # los bidones (x, fila de arriba)
ROPE, CAM = (5, 3), (DOOR6[0] - 1, WALL_Y)                                      # la caja de la cuerda (contra el fondo del pasillo de arriba,
                                                                                #   de camino a la puerta) y la camara (en el muro, a la izquierda de
                                                                                #   la puerta, mirando hacia ella)
BACK = cells(TOP_X0, WALL_Y - 2, 17, WALL_Y - 1) - cells(DOOR6[0], 0, DOOR6[0], H)   # tras el muro: se va pegado a el por dentro, tapado

F = Floor(W, H); R = F.R
F.paint(TOP | CORR | HALL | BACK | cells(DOOR6[0], WALL_Y - 2, DOOR6[0], WALL_Y), SLAB)   # (todo baldosa: tambien bajo el muro, lo que se ve
F.face(TOP_X0, 19, 2, "steel", top=False)                                    #   por la puerta)          el muro del fondo
F.face(1, 17, WALL_Y, "steel", top=True)                                        # el de la puerta 6 (lo ve la base; con la esquina del pasillo)
F.caps([BLOCK, (0, 0, BLOCK[3] + 1, H - 1), (20, 20, 0, H - 1), (17, 17, WALL_Y + 1, 16)])
GAPS = F.door_gaps([DOOR6])
F.behind |= BACK; F.blocked -= BACK
Room.plaque(F, DOOR6[0] * A + 4, (DOOR6[1] - 2) * A + 2, 6)
bottom_wall(F)
F.obj.paste((0, 0, 0, 0), (ENTRY[0] * A, 17 * A, (ENTRY[1] + 1) * A, 18 * A))      # la salida al Pasillo: el hueco y su felpudo
Room.mat(F, ENTRY[0] * A + 2, 16 * A + 3, (ENTRY[1] + 1) * A - 2, 17 * A - 1)
for k in range(A):                                                              # (fuera, se pierde en lo oscuro)
    R(ENTRY[0] * A, 17 * A + k, (ENTRY[1] + 1) * A, 17 * A + k + 1, lerp("#2a3236", "#0b0e12", k / (A - 1)))
# el hueco del montacargas (roto), con su barandilla
px0, px1, py0, py1 = PIT
shaft(F, px0 * A, (px1 + 1) * A, py0 * A, (py1 + 1) * A, 3, cabin=True)
rails_ring(F, px0 * A, (px1 + 1) * A, py0 * A, (py1 + 1) * A)
F.blocked |= cells(px0, py0, px1, py1)
put_drums(F, DRUMS)                                                             # los bidones
# la sala de la municion (a la derecha del pasillo de arriba): cajas de municion y de acero contra el fondo; y la caja de la cuerda, su sombra
Room.ammo_boxes(F, 14, 3, 2); Room.steel_boxes(F, 18, 3, 2)
F.shadow((ROPE[0] + 1) * A - 15, (ROPE[1] + 1) * A - 1, (ROPE[0] + 1) * A + 15, 6)
cast_on(F, (TOP | CORR | HALL) - cells(px0, py0, px1, py1))                      # (no en el hueco)
UP_CELLS = put_up(F, *UP)                                                       # la escalera que sube (despues de las sombras: no le caen)
WALK = {c for c in TOP | CORR | HALL | GAPS | BACK | set(UP_CELLS) if c not in F.blocked}
n = F.save("torrea_base", "Shadow Moses Torre A Base", WALK)
json.dump({"entry": [[x, 16] for x in ENTRY], "door6": list(DOOR6), "up": UP_CELLS, "from_up": [UP[0] + 1, UP[1] + 3], "rope": list(ROPE),
           "camera": list(CAM), "pit": list(PIT)}, open(OUT + "torrea_base_points.json", "w"))
print(f"torrea_base: {n} tiles, {len(WALK)} casillas transitables")

# =============================== LOS PISOS 1-5 ===============================
# todos en un mapa (como la Torre Pokemon de Anil), separados por lo oscuro: cada uno, del tamano de la planta baja (21x18), en una
# cuadricula de 3x2. Las escaleras, pegadas a las esquinas de arriba (izquierda: columnas 1-3; derecha: 17-19), en zigzag: la que baja de
# un piso, donde la que sube del de abajo; la que sube, en la otra esquina. Cada piso, un pequeno laberinto con el material de obra de B/N
# (obra.py), los pilares de celosia, cajas y bidones; el hueco del montacargas, donde el de la planta baja
FW, FH, GAP = 21, 18, 2
PIT_UP = (5, 8, 7, 9)                                                           # su hueco del montacargas (el de la planta baja estaba ahi; los
px0, px1, py0, py1 = PIT_UP                                                     #   laberintos, hechos alrededor)
ORIGIN = {1: (0, 0), 2: (1, 0), 3: (2, 0), 4: (0, 1), 5: (1, 1)}               # piso -> (columna, fila) en la cuadricula
STAIRS = {1: ("l", "r"), 2: ("r", "l"), 3: ("l", "r"), 4: ("r", "l"), 5: ("l", None)}   # piso -> (la que baja, la que sube)
SX = {"l": 1, "r": 17}
ICE_DOOR = (14, 2)                                                              # la puerta helada (piso 3, pared de arriba: x, pie), centrada en su panel: a la
                                                                                #   derecha (por fuera, con la camara al reves, cae a la izquierda)
LADDER = 18                                                                     # la escalerilla del tejado (piso 5, en la esquina de la derecha)
STEEL_FOOT = ("#58616d", "#3a414d", "#454d5b", "#76808e", "#272c35")           # (el pie de acero de los pilares de celosia)
# los laberintos: (pieza, x, y[, ancho]) en coordenadas del piso. "post" viga en pie, "postsx" dos con la cruzada (2), "girders" vigas
# tumbadas (ancho, dos apiladas), "girder" una sola, "girderx" tumbada con la cruzada (5), "fence" valla de reja, "pillar" pilar de
# celosia, "barrier" valla de peligro (2), "hpost" poste de peligro, "cone", "drum" bidon (2x3, desde su fila de arriba), "ammo"/"steel"
# cajas contra el fondo (fila 3)
MAZES = {                                                                       # (una pared seguida de arriba abajo, de cajas de acero, dos vigas
    1: [("ammo", 9, 3, 2), ("steel", 12, 3, 2), ("post", 12, 8), ("post", 13, 8), ("barrier", 12, 9),          #   largas tumbadas y la
        ("girders", 9, 10, 3), ("girder", 12, 10, 2), ("fence", 14, 10, 2), ("girders", 18, 10, 2),                                     #   valla de peligro, y
        ("pillar", 15, 7), ("cone", 15, 4), ("post", 1, 13),                                                      #   otra de lado a lado
        ("girderx", 2, 15), ("drum", 9, 12), ("postsx", 13, 15), ("barrier", 5, 12), ("cone", 18, 13), ("hpost", 7, 12)],   # con un paso
    2: [("ammo", 6, 3, 2), ("steel", 9, 3, 2), ("post", 9, 8), ("post", 10, 8), ("barrier", 9, 9), ("girder", 9, 10, 2),   #   de dos, a
        ("girders", 11, 11, 2), ("fence", 15, 11, 2), ("girders", 17, 11, 3),                                    #   la vista)
        ("postsx", 13, 8), ("cone", 17, 8), ("pillar", 3, 8),
        ("drum", 3, 13), ("post", 11, 15), ("barrier", 6, 14), ("cone", 18, 15), ("hpost", 8, 13), ("girderx", 13, 15)],
    3: [("ammo", 7, 3, 2), ("steel", 11, 3, 2), ("post", 11, 8), ("post", 12, 8), ("barrier", 11, 9), ("girder", 11, 10, 2),
        ("girders", 1, 11, 2), ("fence", 5, 11, 2), ("girders", 7, 11, 3), ("cone", 10, 11),
        ("pillar", 18, 8), ("cone", 13, 4), ("postsx", 15, 10),
        ("girderx", 4, 15), ("post", 13, 15), ("hpost", 10, 14), ("cone", 2, 14), ("drum", 16, 13)],
    4: [("ammo", 13, 3, 2), ("steel", 10, 3, 2), ("post", 10, 8), ("post", 11, 8), ("barrier", 10, 9), ("girder", 10, 10, 2),
        ("girders", 12, 11, 2), ("fence", 16, 11, 2), ("girders", 18, 11, 2),
        ("postsx", 15, 9), ("cone", 13, 5), ("cone", 2, 8), ("hpost", 4, 10),
        ("girderx", 3, 15), ("drum", 10, 13), ("post", 1, 15), ("cone", 14, 15), ("pillar", 17, 15)],
    5: [("ammo", 9, 3, 2), ("steel", 13, 3, 2), ("post", 13, 8), ("post", 14, 8), ("barrier", 13, 9), ("girder", 13, 10, 2),
        ("girders", 1, 11, 3), ("cone", 4, 11), ("fence", 7, 11, 2), ("girders", 9, 11, 2), ("barrier", 11, 11),
        ("pillar", 9, 6), ("postsx", 17, 10), ("cone", 16, 5),
        ("drum", 3, 13), ("barrier", 7, 14), ("post", 11, 15), ("cone", 15, 15), ("girderx", 14, 14)],
}
def maze(F, pieces, ox, oy):
    foot = lambda p: p[2] + {"steel": 1, "drum": 2}.get(p[0], 0)                 # (de atras adelante: lo de delante tapa a lo de detras;
                                                                                #   lo tumbado a lo largo acaba en su y)
    for p in sorted(pieces, key=foot):
        kind, x, y = p[0], p[1] + ox, p[2] + oy; w = p[3] if len(p) > 3 else None
        before = np.asarray(F.obj).copy()
        if kind == "post": obra.beam_post(F, x, y)
        elif kind == "postsx": obra.posts_crossed(F, x, y)
        elif kind == "girders": obra.girders(F, x, y, w, 2)
        elif kind == "girder": obra.girders(F, x, y, w, 1)
        elif kind == "girderx": obra.girder_crossed(F, x, y)
        elif kind == "fence": obra.fence(F, x, y, w)
        elif kind == "barrier": obra.barrier(F, x, y)
        elif kind == "hpost": obra.hazard_post(F, x, y)
        elif kind == "cone": obra.cone(F, x, y)
        elif kind == "drum": put_drums(F, [(x, y)])
        elif kind == "ammo": Room.ammo_boxes(F, x, y, w)
        elif kind == "steel": Room.steel_boxes(F, x, y, w)
        elif kind == "pillar":
            F.lattice_pillar(x * A + 8, (y + 1) * A - 1, foot=STEEL_FOOT); F.block(x, y, 1, 1); F.high |= {(x, y - 1), (x, y - 2)}
        after = np.asarray(F.obj); hit = (before != after).any(-1) & (before[..., 3] == 255)   # (que no pise el dibujo de otra pieza:
        hit[:(oy + 3) * A] = False                                                              #   solo el muro del fondo)
        if hit.sum() > 4: print(f"    solapa: {p} ({int(hit.sum())} px)")

W, H = 3 * FW + 2 * GAP, 2 * FH + GAP
F = Floor(W, H); R = F.R
WALK, PTS = set(), {}
ups = {}
for k, (dn, upside) in STAIRS.items():
    ox, oy = ORIGIN[k][0] * (FW + GAP), ORIGIN[k][1] * (FH + GAP)
    FLOOR = cells(ox + 1, oy + 3, ox + 19, oy + 16)
    F.paint(FLOOR, GRATE); F.face(ox + 1, ox + 19, oy + 2, "steel", top=False)
    F.caps([(ox, ox, oy, oy + 17), (ox + 20, ox + 20, oy, oy + 17)]); bottom_wall(F, ox, ox + 20, oy + 17)
    F.blocked |= cells(ox + 1, oy, ox + 19, oy + 2)
    sx0, sy0 = (px0 + ox) * A, (py0 + oy) * A                                   # el hueco del montacargas
    shaft(F, sx0, sx0 + (px1 - px0 + 1) * A, sy0, sy0 + (py1 - py0 + 1) * A, k)
    rails_ring(F, sx0, sx0 + (px1 - px0 + 1) * A, sy0, sy0 + (py1 - py0 + 1) * A); F.blocked |= cells(px0 + ox, py0 + oy, px1 + ox, py1 + oy)
    maze(F, MAZES[k], ox, oy)
    pts = {"origin": [ox, oy]}
    if k == 3:                                                                  # la puerta helada (su hoja, helada, es el evento)
        ix, iy = ox + ICE_DOOR[0], oy + ICE_DOOR[1]; F.G[(iy - 1) * A:(iy + 1) * A, ix * A:(ix + 1) * A] = hexc("#1b2026")
        F.door_gaps([(ix, iy)]); pts["ice_door"] = [ix, iy]; FLOOR |= {(ix, iy)}       # (se pasa por ella cuando el C4 le quita el hielo, desde fuera)
        Room.plaque(F, ix * A + 4, (iy - 2) * A + 2, 6); F.reader((ix + 1) * A + 2, (iy + 1) * A - 27)   # (de nivel 6: su placa y su lector)
    if k == 5:                                                                  # la escalerilla, contra la pared, hasta la escotilla de arriba
        lx0, lx1 = (ox + LADDER) * A - 2, (ox + LADDER + 1) * A + 2              # (la del Hangar de tanques: pasarela.wall_ladder; la boca,
        wall_ladder(F.obj, lx0, lx1, oy * A + 12, (oy + 3) * A, fade_h=16, mouth_h=12)   #   la escotilla del techo)
        pts["ladder"] = [[ox + LADDER, oy + 3]]
    cast_on(F, FLOOR - cells(px0 + ox, py0 + oy, px1 + ox, py1 + oy))
    down = put_down(F, ox + SX[dn], oy + 3); pts["down"] = down
    pts["from_down"] = [ox + SX[dn] + 1, oy + 6]                                # (al subir: delante de la que baja, mirando abajo)
    if upside:
        up = put_up(F, ox + SX[upside], oy + 3); pts["up"] = up
        pts["from_up"] = [ox + SX[upside] + 1, oy + 6]                          # (al bajar: delante de la que sube)
    WALK |= {c for c in FLOOR | set(down) | (set(up) if upside else set()) if c not in F.blocked}
    PTS[k] = pts
# la caseta del tejado por dentro (MGS1: la escalerilla del piso 5 acaba aqui; se sale por su puerta de nivel 6, en el frente): un sitio estrecho, en el hueco
# que queda libre en la cuadricula de los pisos, en negro desde ellos (MGRoomMask). Por fuera: tejado_blocks.py
HX, HY = 2 * (FW + GAP) + 8, FH + GAP + 4                                       # su esquina (5x9, con los muros)
HUT_FLOOR = cells(HX + 1, HY + 3, HX + 3, HY + 7); HATCH, HUT_DOOR = (HX + 2, HY + 3), (HX + 2, HY + 8)
F.paint(HUT_FLOOR, GRATE)
F.walls([(HX + 1, HX + 3, HY + 2, "steel", True), (HX, HX + 4, HY + 8, "steel", True)], cells(HX + 1, HY + 6, HX + 3, HY + 7))
F.caps([(HX, HX, HY, HY + 5), (HX + 4, HX + 4, HY, HY + 5)])
gx, gy = HUT_DOOR
F.paint({(gx, gy)}, GRATE)                                                      # (el hueco: el suelo sigue)
HUT_GAP = F.door_gaps([HUT_DOOR]); Room.plaque(F, gx * A + 4, (gy - 2) * A + 2, 6); F.reader((gx + 1) * A + 2, (gy + 1) * A - 27)
def hatch(F, hx, hy):
    """la escotilla, del ancho de la escalerilla del piso 5: su boca en el suelo con el marco de acero; dentro, los peldanos bajan pegados a la pared de enfrente
    hasta perderse en lo negro; los largueros asoman por encima, con su sombra en el suelo"""
    R = F.R; HX0, HX1 = hx * A - 2, (hx + 1) * A + 2; HY0, HY1 = hy * A + 2, (hy + 1) * A - 1
    R(HX0 - 2, HY0 - 2, HX1 + 2, HY1 + 1, "#3a414d"); R(HX0 - 2, HY0 - 2, HX1 + 2, HY0 - 1, "#a9b4c3"); R(HX0 - 2, HY1, HX1 + 2, HY1 + 1, "#5d6676")   # el marco
    for k, yy in enumerate(range(HY0, HY1)): R(HX0, yy, HX1, yy + 1, lerp("#262c34", "#0b0e12", k / (HY1 - HY0 - 1)))   # el hueco, hasta lo negro
    for k, yy in enumerate(range(HY0 + 2, HY1 - 2, 3)): R(HX0 + 3, yy, HX1 - 3, yy + 1, lerp("#9aa6b0", "#14181d", k / 3))   # los peldanos, bajando
    ov = Image.new("RGBA", (F.AW, F.AH), (0, 0, 0, 0)); ImageDraw.Draw(ov).rectangle((HX0 + 2, HY0 - 8, HX1 + 3, HY0 + 1), fill=(8, 12, 22, 90)); F.obj.alpha_composite(ov)   # (la sombra de los largueros)
    for xx in (HX0, HX1 - 3):                                                    # los largueros: asoman por encima de la boca y bajan hasta abajo, oscureciendose
        for yy in range(HY0 - 9, HY1):
            f = max(0, (yy - HY0) / (HY1 - HY0 - 1))
            for i, c in enumerate(("#a3afb8", "#7c8892", "#3a444a")): R(xx + i, yy, xx + i + 1, yy + 1, lerp(c, "#0b0e12", f))
        R(xx, HY0 - 10, xx + 3, HY0 - 9, "#56626a")
hatch(F, *HATCH)
WALK |= (HUT_FLOOR | set(HUT_GAP)) - F.blocked
n = F.save("torrea_pisos", "Shadow Moses Torre A Pisos", WALK)
json.dump(PTS, open(OUT + "torrea_pisos_points.json", "w"))
json.dump({"hatch": list(HATCH), "door": list(HUT_DOOR)}, open(OUT + "torrea_caseta_points.json", "w"))
print(f"torrea_pisos: {n} tiles, {len(WALK)} casillas transitables")
# (que se llega de la entrada de cada piso a su salida: la que sube o la escalerilla, y a la puerta helada)
STAIR_CELLS = {tuple(c) for pts in PTS.values() for key in ("up", "down") for c in pts.get(key, [])}
def reach(a, goal):                                                             # (las escaleras no son camino: al pisarlas se cambia de piso)
    seen, todo = {a}, [a]
    while todo:
        c = todo.pop()
        for d in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nb = (c[0] + d[0], c[1] + d[1])
            if nb in WALK and nb not in seen and (nb not in STAIR_CELLS or nb in goal): seen.add(nb); todo.append(nb) if nb not in STAIR_CELLS else None
    return any(g in seen for g in goal)
for k, pts in PTS.items():
    a = tuple(pts["from_down"]); goals = [tuple(c) for c in pts["up"]] if "up" in pts else [tuple(c) for c in pts["ladder"]]
    ok = reach(a, goals) and reach(a, [tuple(c) for c in pts["down"]]) and ("ice_door" not in pts or reach(a, [(pts["ice_door"][0], pts["ice_door"][1] + 1)]))
    ok = ok and tuple(pts["from_down"]) in WALK and ("from_up" not in pts or tuple(pts["from_up"]) in WALK)   # (y que las llegadas se pisan)
    print(f"  piso {k}: {'se llega' if ok else 'NO SE LLEGA'}")
