#!/usr/bin/env python3
"""Lo comun a las dos torres de comunicaciones (MGS1: gemelas), con los bloques del sotano (sotano.Floor): el hueco del montacargas con su
barandilla, las escaleras de frente (la que sube y la que baja), los bidones, el muro de abajo, las sombras de las barandillas, los
pequenos laberintos de obra de los pisos, la escotilla de la caseta del tejado y su estructura de acero (vigas en A y columnas de celosia). Lo
usan torreA_blocks.py, torreB_blocks.py, fachada_blocks.py (el rapel) y campo_blocks.py (la estructura de la B, vista desde el campo nevado)"""
import sys
sys.path.insert(0, "tools/blocks"); sys.path.insert(0, "tools")
import numpy as np
from PIL import Image, ImageDraw
from sotano import A, hexc, cells, lerp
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

def shaft(F, X0, X1, Y0, Y1, seed, cabin=False, cabin_y=None):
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
    if cabin and cabin_y is None:                                               # el techo de la cabina, abajo del todo: chapa con su trampilla
        CY = Y1 - 12
        G[CY:Y1 - 2, X0 + 6:X1 - 6] = hexc("#2a3038"); G[CY, X0 + 6:X1 - 6] = hexc("#3c444e")
        G[CY + 3:CY + 7, X0 + 14:X0 + 26] = hexc("#1b2026"); G[CY + 3, X0 + 14:X0 + 26] = hexc("#353d46")
    elif cabin:                                                                 # (cabin_y: la cabina, parada mas abajo, a esa altura: su techo de
        CY = cabin_y                                                            #   chapa en penumbra, con su canto, la trampilla y el yugo de
        for k, yy in enumerate(range(CY, Y1 - 2)):                              #   los cables; se pierde en lo oscuro)
            G[yy, X0 + 6:X1 - 6] = lerp("#3a424c", "#14181d", k / max(1, Y1 - 3 - CY))
        G[CY, X0 + 6:X1 - 6] = hexc("#56606c"); G[CY:Y1 - 2, X0 + 6] = hexc("#2a3038"); G[CY:Y1 - 2, X1 - 7] = hexc("#1b2026")
        hx = (X0 + X1) // 2 - 8
        G[CY + 4:CY + 9, hx:hx + 10] = hexc("#1b2026"); G[CY + 4, hx:hx + 10] = hexc("#46505c")
        G[CY - 3:CY, X0 + (X1 - X0) // 3 - 2:X0 + 2 * (X1 - X0) // 3 + 4] = hexc("#2c333c")   # el yugo (donde se enganchan los cables)
        G[CY - 3, X0 + (X1 - X0) // 3 - 2:X0 + 2 * (X1 - X0) // 3 + 4] = hexc("#5a6470")
    G[Y0:Y0 + 2, X0:X1] = hexc("#5a6470"); G[Y0 + 2, X0:X1] = hexc("#2a3038")   # el canto de enfrente (el corte de la rejilla, con luz)
    G[Y0:Y1, X0:X0 + 2] = hexc("#1e242b"); G[Y0:Y1, X1 - 2:X1] = hexc("#242a32")   # los lados, a media sombra
    for cx in (X0 + (X1 - X0) // 3, X0 + 2 * (X1 - X0) // 3):                  # los cables (por delante de la viga)
        cy_end = (cabin_y - 3) if cabin_y else Y1 - (12 if cabin else 0)
        G[Y0 + 3:cy_end, cx] = hexc("#3e4752"); G[Y0 + 3:cy_end, cx + 1] = hexc("#1f252c")
        r = np.random.default_rng(seed + cx)
        for yy in range(Y0 + 4, min(Y1 - 12, cy_end), 4):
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

def exit_bottom(F, xs, y=17, mat=True):
    """la salida al exterior como en Pokemon, por el muro de abajo (xs: sus columnas, dos; y: la fila del muro): el hueco, que se pierde en
    lo oscuro, y su felpudo, mitad dentro y mitad en el hueco (como el de las salas del Hangar). Se sale pulsando abajo desde el felpudo
    (mat=False: a otra sala de dentro, sin felpudo)"""
    R = F.R; X0, X1 = xs[0] * A, (xs[-1] + 1) * A
    F.obj.paste((0, 0, 0, 0), (X0, y * A, X1, (y + 1) * A))
    for k in range(A): R(X0, y * A + k, X1, y * A + k + 1, lerp("#2a3236", "#0b0e12", k / (A - 1)))
    if mat: Room.mat(F, X0 + 1, (y - 1) * A + 8, X1 - 1, y * A + 8)

def cast_on(F, floor):                                                           # las sombras de las barandillas, en el suelo que se pisa
    ground = np.zeros((F.AH, F.AW), bool)
    for x, y in floor: ground[y * A:(y + 1) * A, x * A:(x + 1) * A] = True
    barandilla.cast(lambda: F.obj, ground)

STEEL_FOOT = ("#58616d", "#3a414d", "#454d5b", "#76808e", "#272c35")           # (el pie de acero de los pilares de celosia)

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

def stair_floor(F, ox, oy, pit, pieces, dn, up, seed, special=None):
    """un piso de la escalera (21x18, con su esquina en ox, oy), como la Torre Pokemon de Anil: suelo de rejilla, el muro del fondo, los
    laterales y el de abajo; el hueco del montacargas (pit: x0, x1, y0, y1 en el piso; None, sin el) con su barandilla; el laberinto de obra (pieces,
    ver maze); lo propio del piso (special(F, pts): devuelve las casillas de suelo que anade) y las escaleras contra el fondo: la que baja
    (columna dn) y la que sube (columna up; sin ella, None). Devuelve las casillas que se pisan y sus puntos (origin, down/up: las
    casillas de cada escalera; from_down/from_up: donde se llega delante de cada una)"""
    FLOOR = cells(ox + 1, oy + 3, ox + 19, oy + 16)
    F.paint(FLOOR, GRATE); F.face(ox + 1, ox + 19, oy + 2, "steel", top=False)
    F.caps([(ox, ox, oy, oy + 16), (ox + 20, ox + 20, oy, oy + 16)]); bottom_wall(F, ox, ox + 20, oy + 17)   # (los laterales acaban en el de abajo)
    F.blocked |= cells(ox + 1, oy, ox + 19, oy + 2)
    hole = set()
    if pit:                                                                     # el hueco del montacargas
        px0, px1, py0, py1 = pit; sx0, sy0 = (px0 + ox) * A, (py0 + oy) * A; hole = cells(px0 + ox, py0 + oy, px1 + ox, py1 + oy)
        shaft(F, sx0, sx0 + (px1 - px0 + 1) * A, sy0, sy0 + (py1 - py0 + 1) * A, seed)
        rails_ring(F, sx0, sx0 + (px1 - px0 + 1) * A, sy0, sy0 + (py1 - py0 + 1) * A); F.blocked |= hole
    maze(F, pieces, ox, oy)
    pts = {"origin": [ox, oy]}
    FLOOR |= (special and special(F, pts)) or set()
    cast_on(F, FLOOR - hole)
    stairs = []
    if dn is not None:
        down = put_down(F, ox + dn, oy + 3); pts["down"] = down; stairs += down
        pts["from_down"] = [ox + dn + 1, oy + 6]                                # (al subir: delante de la que baja, mirando abajo)
    if up is not None:
        upc = put_up(F, ox + up, oy + 3); pts["up"] = upc; stairs += upc
        pts["from_up"] = [ox + up + 1, oy + 6]                                  # (al bajar: delante de la que sube)
    return {c for c in FLOOR | set(stairs) if c not in F.blocked}, pts

def ladder(F, x, oy):                                                           # la escalerilla, contra la pared del fondo (columna x), hasta la escotilla
    lx0, lx1 = x * A - 2, (x + 1) * A + 2                                       #   de arriba (la del Hangar de tanques: pasarela.wall_ladder; la boca,
    wall_ladder(F.obj, lx0, lx1, oy * A + 12, (oy + 3) * A, fade_h=16, mouth_h=12)   #   la escotilla del techo)

def hut_inside(F, HX, HY, card=True):
    """la caseta del tejado por dentro (MGS1: la escalerilla del ultimo piso acaba aqui; se sale por la puerta de su frente): un sitio estrecho
    (5x9, con los muros, esquina en HX, HY), con la escotilla al fondo. card: la puerta es de nivel 6 (su placa y su lector). Devuelve la
    escotilla, la puerta (x, pie) y las casillas que se pisan"""
    HUT_FLOOR = cells(HX + 1, HY + 3, HX + 3, HY + 7); HATCH, HUT_DOOR = (HX + 2, HY + 3), (HX + 2, HY + 8)
    F.paint(HUT_FLOOR, GRATE)
    F.walls([(HX + 1, HX + 3, HY + 2, "steel", True), (HX, HX + 4, HY + 8, "steel", True)], cells(HX + 1, HY + 6, HX + 3, HY + 7))
    F.caps([(HX, HX, HY, HY + 5), (HX + 4, HX + 4, HY, HY + 5)])
    gx, gy = HUT_DOOR
    F.paint({(gx, gy)}, GRATE)                                                  # (el hueco: el suelo sigue)
    gap = F.door_gaps([HUT_DOOR])
    if card: Room.plaque(F, gx * A + 4, (gy - 2) * A + 2, 6); F.reader((gx + 1) * A + 2, (gy + 1) * A - 27)
    hatch(F, *HATCH)
    return HATCH, HUT_DOOR, (HUT_FLOOR | set(gap)) - F.blocked

def check_floors(WALK, PTS):
    """que se llega de la entrada de cada piso a su salida (la que sube o la escalerilla), a la que baja, a la puerta helada y a cada casilla
    de goals; y que las llegadas se pisan. Las escaleras no son camino: al pisarlas se cambia de piso"""
    STAIR_CELLS = {tuple(c) for pts in PTS.values() for key in ("up", "down") for c in pts.get(key, [])}
    def reach(a, goal):
        seen, todo = {a}, [a]
        while todo:
            c = todo.pop()
            for d in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nb = (c[0] + d[0], c[1] + d[1])
                if nb in WALK and nb not in seen and (nb not in STAIR_CELLS or nb in goal): seen.add(nb); todo.append(nb) if nb not in STAIR_CELLS else None
        return any(g in seen for g in goal)
    for k, pts in PTS.items():
        a = tuple(pts.get("from_down") or pts["from_up"])
        goals = [[tuple(c) for c in pts[key]] for key in ("up", "ladder", "down") if key in pts] + [[tuple(c)] for c in pts.get("goals", [])]
        if "ice_door" in pts: goals.append([(pts["ice_door"][0], pts["ice_door"][1] + 1)])
        ok = all(reach(a, g) for g in goals) and all(tuple(pts[key]) in WALK for key in ("from_down", "from_up") if key in pts)
        print(f"  piso {k}: {'se llega' if ok else 'NO SE LLEGA'}")

# =============================== LA ESTRUCTURA DE ACERO (la fachada del rapel; la de la B, desde el campo nevado) ===============================
def beam_h(F, y, x0, x1):                                                       # viga de acero: la cara de arriba con luz y nieve, el frente en sombra
    R = F.R
    R(x0, y, x1, y + 2, "#e9eff6"); R(x0, y + 2, x1, y + 3, "#c4cdd6"); R(x0, y + 3, x1, y + 6, "#98a3ae"); R(x0, y + 6, x1, y + 8, "#5d6772"); R(x0, y + 8, x1, y + 9, "#3a424c")
    for xx in range(x0 + 24, x1, 48): R(xx, y + 3, xx + 2, y + 5, "#6a7480")

def strut(F, x0, y0, x1, y1, wall=True):                                        # viga en diagonal: un perfil de acero, con su canto de luz (wall: su
    d = F.d                                                                     #   sombra en el muro de detras)
    if wall: d.line((x0 + 2, y0 + 3, x1 + 2, y1 + 3), fill=F.C((16, 20, 30, 90)), width=9)
    d.line((x0, y0, x1, y1), fill=F.C("#59636e"), width=8); d.line((x0, y0 - 2, x1, y1 - 2), fill=F.C("#a9b4bf"), width=3); d.line((x0, y0 - 3, x1, y1 - 3), fill=F.C("#dfe6ee"))

def frame_a(F, by, h, x0, x1, wall=True):                                       # un tramo con vigas en A (bajo la viga de by, de h px de alto)
    R = F.R; top, foot = by + 9, by + h - 1; cx = (x0 + x1) // 2
    strut(F, cx - 6, top + 2, x0 + 22, foot, wall); strut(F, cx + 6, top + 2, x1 - 22, foot, wall)
    R(cx - 16, top, cx + 16, top + 8, "#6a7480"); R(cx - 16, top, cx + 16, top + 2, "#a9b4bf"); R(cx - 16, top + 7, cx + 16, top + 8, "#3a424c")   # la cartela

def icicles(F, by, x0, x1):                                                     # carambanos bajo una viga
    q = np.random.default_rng(32)
    for xx in range(x0 + 6, x1 - 4, 11):
        L = int(q.integers(2, 7))
        if q.random() < 0.6: F.R(xx, by + 9, xx + 1, by + 9 + L, "#c4dcec"); F.R(xx, by + 9 + L, xx + 1, by + 10 + L, "#9ec3dc")

def columns(F, x0, x1, top, foot):                                              # las dos columnas de celosia de una torre: a los lados de su fachada
    for pcx in (x0 - 8, x1 + 8):                                                #   (de x0 a x1), de top a foot (px), con nieve en su tapa
        Yt, tp, _ = F.lattice_pillar(pcx, foot, w=26, h=foot - top, foot=("#5d6676", "#3a414d", "#46505c", "#76808e", "#2f3540"))
        F.R(pcx - 13, Yt, pcx + 13, tp, "#e3eaf3"); F.R(pcx - 13, Yt, pcx + 13, Yt + 1, "#f4f8fc"); F.R(pcx - 13, tp - 1, pcx + 13, tp, "#a9b5c4")
