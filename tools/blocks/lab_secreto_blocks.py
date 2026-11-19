#!/usr/bin/env python3
"""Laboratorio secreto (zona nuestra, no esta en MGS1): tras la puerta de nivel 7 de la Cueva. Plano work/capturas/lab_secreto_plano.png
(work/planos/lab_secreto_plano.py). Con los bloques de los sotanos (sotano.py) y los muebles del B2; tanques, tubos, escaner y vitrinas, nuestros:
  - Abajo, el pasillo de entrada (escarcha de la Cueva en la entrada) con la esclusa de descontaminacion.
  - La sala de investigacion: tanques de cultivo rotos contra el fondo y uno entero (el del Ditto), terminales; la puerta blindada de arriba,
    con su escaner genetico.
  - La sala de contencion: el tanque grande y, unido por tubos, el otro, roto; la consola del codigo y otra terminal.
  - Arriba del todo, la sala de las megapiedras: dos vitrinas.
Salida en work/blocks/: tileset, lab_secreto_blocks.json, lab_secreto_points.json y vista previa. Uso: python3 tools/blocks/lab_secreto_blocks.py"""
import sys, json
sys.path.insert(0, "tools/blocks"); sys.path.insert(0, "tools")
import numpy as np
from PIL import Image, ImageDraw
from sotano import Floor, OUT, A, hexc, lerp, cells, SLAB, CAP, CAP_EDGE
from hangar_rooms import Room, GRATE
from torre import exit_bottom
from paintlib import rng

W, H = 32, 42
F = Floor(W, H); R = F.R

# =============================== PLANO ===============================
MEGA = cells(12, 5, 19, 7)                                                      # 4. sala de las megapiedras
CONT = cells(6, 11, 25, 16)                                                     # 3. sala de contencion
INV = cells(3, 20, 28, 29)                                                      # 2. sala de investigacion
ENTRY = cells(13, 33, 18, 40)                                                   # 1. pasillo de entrada
DOORS = {"mega": (15, 10), "cont": (15, 19), "inv": (15, 32)}                   # (x izquierda, pie del muro): puertas de dos de ancho
EXIT = (15, 16)                                                                 # salida a la Cueva, por el muro de abajo (fila 41)
FACES = [(12, 19, 4, "lab", False), (6, 25, 10, "lab", True), (3, 28, 19, "lab", True), (3, 28, 32, "lab", True)]
CAPS = [(0, 1, 0, H - 1), (30, 31, 0, H - 1), (2, 29, 0, 1), (2, 11, 2, 7), (20, 29, 2, 7), (2, 5, 8, 16), (26, 29, 8, 16),
        (2, 2, 17, 32), (29, 29, 17, 32), (2, 12, 33, 40), (19, 29, 33, 40)]
OPEN = MEGA | CONT | INV | ENTRY
DOOR_CELLS = {(x, yb - k) for x0, yb in DOORS.values() for x in (x0, x0 + 1) for k in range(3)}
BEHIND = {(x, y) for a, b, yb, _, top in FACES if top for x in range(a, b + 1) if (x, yb - 3) in OPEN for y in range(yb - 2, yb)}

# =============================== SUELOS ===============================
F.paint(OPEN | DOOR_CELLS | BEHIND, SLAB)
from scipy import ndimage                                                       # la escarcha de la Cueva que se cuela por la entrada: manchas suaves,
_n = ndimage.gaussian_filter(rng(901).random((5 * A + 8, 6 * A)), 3.0, mode="reflect")   #   mas grandes hacia la puerta (abajo), con el borde claro
_n = (_n - _n.min()) / (_n.max() - _n.min())
for yy in range(5 * A):
    for xx in range(6 * A):
        k = yy / (5 * A - 1); v = _n[yy, xx] + 0.75 * k - 0.62
        X, Y = 13 * A + xx, 36 * A + yy
        if v > 0.32: F.G[Y, X] = np.array(lerp("#a9bfca", "#c9dae2", min(1, (v - 0.32) * 3)))
        elif v > 0.27: F.G[Y, X] = (F.G[Y, X].astype(int) * 0.5 + np.array(hexc("#8fa6b2")) * 0.5).astype(np.uint8)
F.paint(cells(13, 35, 18, 35), GRATE)                                           # la rejilla de la esclusa

# =============================== MUROS ===============================
F.walls(FACES, BEHIND)
DOOR_GAPS = [(x, yb) for x0, yb in DOORS.values() for x in (x0, x0 + 1)]
F.door_gaps(DOOR_GAPS)
for x0, yb in DOORS.values():                                                    # (de dos de ancho: un solo marco, sin el poste del medio)
    F.obj.paste((0, 0, 0, 0), ((x0 + 1) * A - 3, (yb - 1) * A + 2, (x0 + 1) * A + 1, (yb + 1) * A - 2))
F.caps(CAPS)
exit_bottom(F, EXIT, 41)
R(2 * A, 41 * A, 13 * A, 42 * A, "#262d33"); R(19 * A, 41 * A, 30 * A, 42 * A, "#262d33")

# =============================== TANQUES (nuestros) ===============================
def Ri(x0, y0, x1, y1, c): R(int(x0), int(y0), int(x1), int(y1), c)    # (R con px que salen de cuentas)
def mix(c0, c1, f):                                                               # (lerp, tambien con colores ya en tupla)
    c0, c1 = (hexc(c) if isinstance(c, str) else c for c in (c0, c1)); f = max(0.0, min(1.0, f))
    return tuple(int(a * (1 - f) + b * f) for a, b in zip(c0, c1))

def _cyl(cx, rx, ry, y_top, y_bot, shade, lid=None, facets=0):
    """cilindro en 3/4 (centros de la elipse de arriba y la de abajo, en px): el frente, columna a columna, con shade(u, t) (u de -1 a 1
    de izquierda a derecha, t de 0 a 1 de arriba abajo; facets: en caras planas, como la tapa hexagonal de B/N) y, si lid, la tapa"""
    for x in range(int(cx - rx), int(cx + rx) + 1):
        u = max(-1.0, min(1.0, (x + 0.5 - cx) / rx))
        if facets: u = (round((u + 1) / 2 * facets - 0.5) + 0.5) / facets * 2 - 1
        e = ry * np.sqrt(max(0.0, 1 - ((x + 0.5 - cx) / rx) ** 2))
        y0, y1 = int(round(y_top + e)), int(round(y_bot + e))
        for yy in range(y0, y1): Ri(x, yy, x + 1, yy + 1, shade(u, (yy - y0) / max(1, y1 - y0 - 1)))
        if lid:
            for yy in range(int(round(y_top - e)), y0): Ri(x, yy, x + 1, yy + 1, lid(u, (yy - (y_top - e)) / max(1, 2 * e)))
def _steel(u, t, lo="#353d45", hi="#aab5bf"):                                    # acero con la luz de arriba a la izquierda
    k = max(0.0, min(1.0, 0.55 - 0.45 * u - 0.15 * t)); return lerp(lo, hi, k)

def tank(x, y, w, rows, ceil, broken=False, liquid=("#7fd3c8", "#2f7f86"), empty=False):   # (empty: entero pero vacio, sin liquido ni luz)
    """tanque de cultivo en 3/4 (a nuestra manera, con la construccion de las capsulas de B/N): base redonda de acero con su anillo y sus
    patas (casillas x..x+w-1, filas y..y+1), cilindro de cristal de 'rows' casillas con su liquido (el suelo y la superficie, en elipse) y
    la tapa facetada, con sus tubos por la pared hasta 'ceil' (px). El reflejo del cristal de delante va en el aire: lo de dentro (un
    evento) se ve detras. broken: roto, vacio, con lo que queda del cristal mordido y los trozos"""
    cx = (x + w / 2) * A; rx = w * A / 2 - 5; ry = max(4, int(rx * 0.32))
    YB = (y + 2) * A - 4                                                         # pie de la base
    rb, ryb = rx + 4, ry + 1
    Cb = YB - ryb - 9                                                            # (centro de la elipse de arriba de la base)
    Cg1 = Cb - rows * A + 4                                                      # (la de arriba del cristal)
    rc, ryc = rx + 3, ry + 1; Cc = Cg1 - 8                                       # la tapa
    for px in (cx - rc + 5, cx - 2, cx + rc - 9):                                # tubos por la pared, de la tapa al techo
        Ri(px, ceil, px + 4, Cc - ryc + 2, "#5b6670"); Ri(px, ceil, px + 1, Cc - ryc + 2, "#8794a0"); Ri(px + 3, ceil, px + 4, Cc - ryc + 2, "#3a434b")
        for yy in range(ceil + 8, int(Cc - ryc) - 4, 14): Ri(px - 1, yy, px + 5, yy + 2, "#46505a")
    # la base: patas, el cilindro con su anillo claro y la tapa
    for fx in (cx - rb - 1, cx + rb - 4): Ri(fx, YB - 7, fx + 5, YB + 1, "#2a3137"); Ri(fx, YB - 7, fx + 5, YB - 6, "#59636d")
    _cyl(cx, rb, ryb, Cb, Cb + 9, lambda u, t: _steel(u, t + 0.3) if not 0.25 < t < 0.5 else lerp("#c9d2da", "#7d8893", (u + 1) / 2), facets=8,
         lid=lambda u, t: lerp("#9aa6b1", "#c3ccd4", 1 - t * 0.7))
    for k in range(3): Ri(cx - 9 + k * 7, Cb + ryb + 2, cx - 6 + k * 7, Cb + ryb + 4, ("#e0953a", "#6fd0c4", "#d8dcd2")[k])   # pilotos
    F.shadow(int(cx - rb), YB, int(cx + rb))
    if broken:
        r = rng(x * 11 + y)
        _cyl(cx, rx, ry, Cg1, Cb, lambda u, t: lerp("#141a20", "#232b33", t))    # dentro: vacio, oscuro (la pared de atras del cristal)
        for xx in range(int(cx - rx), int(cx + rx) + 1):                         # el suelo mojado, en elipse
            e = ry * np.sqrt(max(0.0, 1 - ((xx + 0.5 - cx) / rx) ** 2))
            Ri(xx, int(Cb - e), xx + 1, int(Cb + e), "#2c4447")
        h = [Cb - rows * A * (0.25 + 0.3 * r.random()) for _ in range(int(2 * rx) + 1)]   # lo que queda del cristal de delante, mordido arriba
        for i in range(1, len(h)): h[i] = (h[i] + h[i - 1]) / 2 + (r.integers(-4, 5) if i % 3 == 0 else 0)
        for i, xx in enumerate(range(int(cx - rx), int(cx + rx) + 1)):
            u = (xx + 0.5 - cx) / rx; e = ry * np.sqrt(max(0.0, 1 - u * u))
            yt = int(h[min(i, len(h) - 1)] + e)
            Ri(xx, yt, xx + 1, int(Cb + e), lerp("#9cc0ce", "#4f6f80", (u + 1) / 2) + (140,)); Ri(xx, yt, xx + 1, yt + 1, "#e2f3f8")
    elif empty:                                                                  # vaciado: dentro, oscuro, y el suelo mojado
        _cyl(cx, rx, ry, Cg1, Cb, lambda u, t: lerp("#141a20", "#232b33", t))
        for xx in range(int(cx - rx), int(cx + rx) + 1):
            e = ry * np.sqrt(max(0.0, 1 - ((xx + 0.5 - cx) / rx) ** 2))
            Ri(xx, int(Cb - e), xx + 1, int(Cb + e), "#2c4447")
    else:
        lq = lambda u, t: mix(mix(liquid[0], liquid[1], 0.15 + 0.7 * t), "#1d4f55", max(0.0, abs(u) - 0.55) * 1.6)   # (mas oscuro en los bordes)
        _cyl(cx, rx, ry, Cg1, Cb, lq)
        for xx in range(int(cx - rx), int(cx + rx) + 1):                         # el suelo de dentro (elipse clara) y la superficie del liquido
            e = ry * np.sqrt(max(0.0, 1 - ((xx + 0.5 - cx) / rx) ** 2))
            Ri(xx, int(Cb - e), xx + 1, int(Cb + e), lerp(liquid[0], "#e6fbf8", 0.35))
            Ri(xx, int(Cg1 + 6 - e * 0.6), xx + 1, int(Cg1 + 6 + e * 0.6), lerp(liquid[0], "#e6fbf8", 0.5))
        r = rng(x * 13 + y)
        for _ in range(w * 6):                                                   # burbujas
            bx, by = int(r.integers(int(cx - rx + 4), int(cx + rx - 4))), int(r.integers(int(Cg1 + 12), int(Cb - 2)))
            Ri(bx, by, bx + 2, by + 2, "#d4f6f1")
    if not broken:
        for xx in range(int(cx - rx), int(cx + rx) + 1):                         # el cristal de delante, en el aire: reflejos verticales a la izquierda,
            u = (xx + 0.5 - cx) / rx; e = ry * np.sqrt(max(0.0, 1 - u * u))      #   un filo a la derecha y el borde de arriba, para que lo de dentro
            a_ = 110 if -0.72 < u < -0.5 else 60 if 0.55 < u < 0.68 else 0       #   quede detras del cristal
            if a_: F.air.paste(Image.new("RGBA", (1, int(Cb - Cg1) - 6), (230, 252, 252, a_)), (xx, int(Cg1 + e) + 3))
            F.air.paste(Image.new("RGBA", (1, 1), (230, 252, 252, 120)), (xx, int(Cb + e) - 1))
    if not broken and not empty:
        gw, gh = int(2 * rb) + 16, 2 * ryb + 6                                      # su luz en el suelo, en elipse, mas fuerte en el centro
        yy_, xx_ = np.mgrid[0:gh, 0:gw]; d_ = ((xx_ - gw / 2) / (gw / 2)) ** 2 + ((yy_ - gh / 2) / (gh / 2)) ** 2
        ga = np.zeros((gh, gw, 4), np.uint8); ga[..., :3] = hexc(liquid[0]); ga[..., 3] = np.where(d_ < 1, (1 - d_) * 70, 0).astype(np.uint8)
        F.obj.alpha_composite(Image.fromarray(ga), (int(cx - gw / 2), int(YB - gh / 2 + 3)))
    for xx in (int(cx - rx), int(cx + rx)):                                      # los montantes de los lados (marco de acero)
        Ri(xx - 1, int(Cg1), xx + 2, int(Cb + 1), "#59636d"); Ri(xx - 1, int(Cg1), xx, int(Cb + 1), "#8794a0")
    # la tapa facetada (hexagonal, como las de B/N), con su elipse de arriba y los remaches
    _cyl(cx, rc, ryc, Cc, Cg1 + 2, _steel, facets=6, lid=lambda u, t: lerp("#aab5bf", "#d3dbe2", 1 - t))
    Ri(cx - rc + 3, Cg1 + ryc, cx + rc - 3, Cg1 + ryc + 2, (8, 12, 22, 90))       # (su sombra sobre el cristal)
    F.block(x, y, w, 2)

_mew_before = np.array(F.obj)
MEW_TANK = tank(9, 11, 3, 3, 8 * A + 5)                                                    # sala de contencion: el grande (rosa palido) y el otro, roto
_mew_after = np.array(F.obj); _mew_mask = (_mew_after != _mew_before).any(2)        # (el de Mew, vaciado al meter el codigo: recambio)
_obj, _air = F.obj, F.air
F.obj = Image.new("RGBA", _obj.size, (0, 0, 0, 0)); F.air = Image.new("RGBA", _air.size, (0, 0, 0, 0)); F.d = ImageDraw.Draw(F.obj)
tank(9, 11, 3, 3, 8 * A + 5, empty=True)
MEW_EMPTY = F.obj
F.obj, F.air = _obj, _air; F.d = ImageDraw.Draw(F.obj)
_before = np.array(F.obj)                                                         # (para el tanque de Mewtwo entero del recuerdo: lo de antes)
M2_TANK = tank(20, 11, 3, 3, 8 * A + 5, broken=True)
_m_tank = (np.array(F.obj) != _before).any(2)                                     # (lo del roto: el tanque...)
for yy, th in ((8 * A + 5, 4), (8 * A + 11, 3)):                                  # tubos que los unen, por la pared por encima de la puerta, de tapa a tapa
    R(12 * A - 2, yy, 20 * A + 2, yy + th, "#5b6670"); R(12 * A - 2, yy, 20 * A + 2, yy + 1, "#8794a0"); R(12 * A - 2, yy + th - 1, 20 * A + 2, yy + th, "#343c44")
    for xx in range(12 * A + 6, 20 * A, 20): R(xx, yy - 1, xx + 3, yy + th + 1, "#46505a")
R(13 * A + 6, 8 * A + 3, 13 * A + 10, 8 * A + 16, "#46505a"); R(13 * A + 5, 8 * A + 2, 13 * A + 11, 8 * A + 4, "#c0443a")   # (una valvula, con su volante)
r = rng(77)
_before_floor = np.array(F.obj)                                                   # (...y, despues de los tubos, los cristales y el charco)
for _ in range(26):                                                              # cristales rotos por el suelo, delante del roto
    cx, cy = int(r.integers(19 * A, 25 * A)), int(r.integers(13 * A, 15 * A + 8))
    R(cx, cy, cx + 3, cy + 2, "#b9dbe6"); R(cx, cy + 2, cx + 3, cy + 3, "#5f8294")
R(20 * A, 13 * A + 2, 23 * A, 13 * A + 10, (120, 170, 160, 60))                  # el charco de lo que habia dentro
# el tanque de Mewtwo entero, sin cristales por el suelo, para la vision de Mew (antes de que lo rompa): baldosas de recambio de la capa de
# objetos (MGTiles.swap; MGTiles.restore lo deja roto). Lo del roto se quita (vuelve lo de antes) y encima, el entero
_m_floor = (np.array(F.obj) != _before_floor).any(2)
_before[_m_floor] = _before_floor[_m_floor]; M2_BROKEN = _m_tank | _m_floor
_obj, _air = F.obj, F.air
F.obj = Image.new("RGBA", _obj.size, (0, 0, 0, 0)); F.air = Image.new("RGBA", _air.size, (0, 0, 0, 0)); F.d = ImageDraw.Draw(F.obj)
tank(20, 11, 3, 3, 8 * A + 5, liquid=("#9fd0c8", "#3f7f86"))
M2_INTACT = F.obj
F.obj, F.air = _obj, _air; F.d = ImageDraw.Draw(F.obj)
INV_TANKS = [10, 19, 24]                                                        # sala de investigacion: dos a cada lado de la puerta, simetricos (el
_inv_before, _inv_air_before = np.array(F.obj), np.array(F.air)                  #   autor), grandes como los de contencion, enteros, con un Ditto cada
for x in INV_TANKS: tank(x, 20, 3, 3, 17 * A + 5)                               #   uno (sus eventos); el del Ditto que se hace Mew, el de la izquierda
DITTO_TANK = tank(5, 20, 3, 3, 17 * A + 5)
# los mismos, rotos y con sus cristales por el suelo: cuando los Ditto se escapan, tras lo de Mew (baldosas de recambio que pone la historia,
# MGTiles: lo de los enteros se quita, vuelve lo de antes, y encima los rotos; su cristal del aire, fuera)
_inv_after = np.array(F.obj)
_inv_mask = (_inv_after != _inv_before).any(2); _inv_air = (np.array(F.air) != _inv_air_before).any(2)
_obj, _air = F.obj, F.air
F.obj = Image.new("RGBA", _obj.size, (0, 0, 0, 0)); F.air = Image.new("RGBA", _air.size, (0, 0, 0, 0)); F.d = ImageDraw.Draw(F.obj)
_r = rng(132)
for x in INV_TANKS + [5]:
    tank(x, 20, 3, 3, 17 * A + 5, broken=True)
    for _ in range(14):                                                          # (sus cristales, por el suelo de delante)
        cx, cy = int(_r.integers((x - 1) * A, (x + 4) * A)), int(_r.integers(22 * A + 2, 23 * A + 12))
        R(cx, cy, cx + 3, cy + 2, "#b9dbe6"); R(cx, cy + 2, cx + 3, cy + 3, "#5f8294")
INV_BROKEN = F.obj
F.obj, F.air = _obj, _air; F.d = ImageDraw.Draw(F.obj)

for x0, y0, x1 in ((6, 22, 5), (11, 22, 10), (20, 22, 22), (25, 22, 23)):        # cables por el suelo, de los tanques rotos a las terminales (sueltos, curvos)
    X, Y = x0 * A + 8, y0 * A + 2; XT = x1 * A + 8; YT = (26 if x1 in (5, 22, 23) else 25) * A - 6
    pts = [(int(X + (XT - X) * t + 6 * np.sin(t * 3.1)), int(Y + (YT - Y) * t)) for t in np.linspace(0, 1, 40)]
    for (ax, ay) in pts: R(ax, ay, ax + 2, ay + 2, "#262c31"); R(ax, ay, ax + 1, ay + 1, "#4a535b")
from fr_muebles import bw_paper
PAPERS = [(7, 28, 0, 1), (12, 27, "diario", 0), (19, 28, 1, 0), (25, 25, 2, 1), (16, 23, 3, 0), (15, 15, 0, -1)]   # papeles por el suelo (casilla, su
for x, y, k, j in PAPERS:                                                         #   dibujo y un poco de desorden): cada uno dentro de su casilla, la de
    pp = Image.open(OUT + "cuaderno.png").convert("RGBA") if k == "diario" else bw_paper(k)   #   su evento (se lee); el diario, abierto (tools/cuaderno_lab.py, B)
    F.obj.alpha_composite(pp, (x * A + (A - pp.width) // 2 + j, y * A + max(0, (A - pp.height) // 2) - j))

# =============================== CONSOLAS, ESCANER Y VITRINAS ===============================
CONSOLES = {"code": (12, 10, 2), "diary4": (18, 10, 2), "diary1": (4, 26, 3), "diary3": (21, 26, 3), "diary2": (10, 25, 2)}   # (x, y, ancho): la del
for x, y, w in CONSOLES.values(): Room.console(F, x, y, w, "down")              #   codigo del tanque y las terminales (se usan desde abajo, en
#                                                                                 cualquiera de sus casillas: sus eventos)
def scanner(x, yb):                                                              # escaner genetico en el muro, a la derecha de la puerta: placa con su pantalla
    X0, Y0 = x * A + 3, (yb - 1) * A - 2                                         #   verde y la ranura de la muestra con su luz
    R(X0, Y0, X0 + 11, Y0 + 20, "#3a434b"); R(X0, Y0, X0 + 11, Y0 + 1, "#7c8893")
    R(X0 + 2, Y0 + 3, X0 + 9, Y0 + 9, "#24413a"); R(X0 + 3, Y0 + 4, X0 + 8, Y0 + 5, "#8fe6b0"); R(X0 + 3, Y0 + 6, X0 + 6, Y0 + 7, "#5fbf86")
    R(X0 + 3, Y0 + 12, X0 + 8, Y0 + 15, "#1b2025"); R(X0 + 4, Y0 + 13, X0 + 7, Y0 + 14, "#e0953a")
    R(X0, Y0 + 20, X0 + 11, Y0 + 22, (8, 12, 22, 70))
scanner(DOORS["cont"][0] + 2, DOORS["cont"][1])
scanner(DOORS["mega"][0] + 2, DOORS["mega"][1])                                  # (y el de la puerta de las megapiedras: solo con Mewtwo)
def showcase(x, y):                                                             # vitrina (2x1, contra la pared): pedestal de acero y campana de cristal con la
    X0, X1 = x * A + 4, (x + 2) * A - 4; YB = (y + 1) * A - 2                   #   peana (la piedra la pone un evento)
    R(X0, YB - 12, X1, YB - 8, "#8a96a1"); R(X0, YB - 12, X1, YB - 11, "#c3ccd4")
    for k, yy in enumerate(range(YB - 8, YB)): R(X0, yy, X1, yy + 1, lerp("#59636d", "#353d45", k / 7))
    R(X0 + 3, YB - 34, X1 - 3, YB - 12, (127, 163, 180, 70)); R(X0 + 3, YB - 34, X1 - 3, YB - 33, "#d6eef5")
    R(X0 + 3, YB - 34, X0 + 4, YB - 12, "#9cc0ce"); R(X1 - 4, YB - 34, X1 - 3, YB - 12, "#5f8294")
    R(X0 + 9, YB - 14, X1 - 9, YB - 12, "#3a434b")                               # la peana
    R(X0 - 4, YB - 40, X1 + 4, YB - 10, (240, 220, 160, 25))                     # su luz
    F.shadow(X0, YB, X1, 4); F.block(x, y, 2, 1); F.high |= {(x, y - 1), (x + 1, y - 1)}
showcase(13, 5); showcase(17, 5)
# la esclusa: dos postes con las boquillas del vapor y la viga de arriba (en el aire: se pasa por debajo)
for px in (13 * A + 1, 19 * A - 7):
    R(px, 34 * A - 4, px + 6, 36 * A - 2, "#59636d"); R(px, 34 * A - 4, px + 1, 36 * A - 2, "#8794a0")
    for k in range(3): R(px + (6 if px < 16 * A else -2), 34 * A + 4 + k * 8, px + (8 if px < 16 * A else 0), 34 * A + 7 + k * 8, "#c3ccd4")
    F.shadow(px, 36 * A - 2, px + 6, 4)
F.air.paste(Image.new("RGBA", (6 * A - 2, 6), hexc("#59636d") + (255,)), (13 * A + 1, 33 * A + 8))
F.air.paste(Image.new("RGBA", (6 * A - 2, 1), hexc("#9aa6b1") + (255,)), (13 * A + 1, 33 * A + 8))
for x in range(13, 19): F.air.paste(Image.new("RGBA", (2, 3), hexc("#c3ccd4") + (255,)), (x * A + 7, 33 * A + 14))

# =============================== COMPROBAR Y GUARDAR ===============================
FLOOR = OPEN | DOOR_CELLS | BEHIND | {(x, 41) for x in EXIT}
WALK = (FLOOR - F.blocked) | DOOR_CELLS | {(x, 41) for x in EXIT}
seen, todo = set(), [(EXIT[0], 40)]
while todo:
    c = todo.pop()
    if c in seen or c not in WALK: continue
    seen.add(c); todo += [(c[0] + dx, c[1] + dy) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))]
assert seen == WALK, f"casillas sueltas: {sorted(WALK - seen)}"
USE = {"code": (12, 12), "diary4": (18, 12), "diary1": (5, 28), "diary2": (10, 27), "diary3": (22, 28), "scanner": (17, 20), "scanner_mega": (17, 11),
       "mew": (10, 13), "ditto": (6, 22), "mega_x": (13, 6), "mega_y": (17, 6)}
ITEMS = [(3, 29, ":MAXREVIVE"), (28, 29, ":MAXELIXIR"), (17, 39, ":ULTRABALL")]    # objetos (el plano: dos en la sala de investigacion y uno en la entrada)
PAPER_CELLS = [(x, y) for x, y, _, _ in PAPERS]
CONSOLE_USE = [(k, (x + i, y + 2)) for k, (x, y, w) in CONSOLES.items() for i in range(w)]
for k, c in list(USE.items()) + [(i, (x, y)) for x, y, i in ITEMS] + [("papel", c) for c in PAPER_CELLS] + CONSOLE_USE: assert c in seen, f"no se llega a {k} {c}"
_fin = np.array(F.obj); _whole = _fin.copy(); _whole[M2_BROKEN] = _before[M2_BROKEN]
_whole = np.array(Image.alpha_composite(Image.fromarray(_whole), M2_INTACT))
M2_SWAPS = {f"m2_{x}_{y}": (x, y, _whole[y * A:(y + 1) * A, x * A:(x + 1) * A]) for x in range(18, 26) for y in range(5, 17)
            if (_whole[y * A:(y + 1) * A, x * A:(x + 1) * A] != _fin[y * A:(y + 1) * A, x * A:(x + 1) * A]).any()}
_keep = (_fin == _inv_after).all(2)                                              # (lo dibujado despues de los tanques, como los cables, se queda)
_wb = _fin.copy(); _m = _inv_mask & _keep; _wb[_m] = _inv_before[_m]
_wb = np.array(Image.alpha_composite(Image.fromarray(_wb), INV_BROKEN))
INV_SWAPS = {f"invb_{x}_{y}": (x, y, _wb[y * A:(y + 1) * A, x * A:(x + 1) * A]) for x in range(2, 30) for y in range(14, 25)
             if (_wb[y * A:(y + 1) * A, x * A:(x + 1) * A] != _fin[y * A:(y + 1) * A, x * A:(x + 1) * A]).any()}
INV_AIR = {(x, y) for x in range(2, 30) for y in range(14, 25) if _inv_air[y * A:(y + 1) * A, x * A:(x + 1) * A].any()}
_we = _fin.copy(); _m = _mew_mask & (_fin == _mew_after).all(2); _we[_m] = _mew_before[_m]
_we = np.array(Image.alpha_composite(Image.fromarray(_we), MEW_EMPTY))
MEW_SWAPS = {f"mewe_{x}_{y}": (x, y, _we[y * A:(y + 1) * A, x * A:(x + 1) * A]) for x in range(7, 14) for y in range(5, 15)
             if (_we[y * A:(y + 1) * A, x * A:(x + 1) * A] != _fin[y * A:(y + 1) * A, x * A:(x + 1) * A]).any()}
n = F.save("lab_secreto", "Shadow Moses Secret Lab", WALK, swaps={**M2_SWAPS, **INV_SWAPS, **MEW_SWAPS})
json.dump({"exit": [[x, 41] for x in EXIT], "arrive": [EXIT[0], 40], "doors": {k: list(v) for k, v in DOORS.items()},
           "tanks": {"mew": [10, 11], "mewtwo": [21, 11], "ditto": [6, 20], "clones": [[x + 1, 20] for x in INV_TANKS]}, "use": {k: list(v) for k, v in USE.items()},
           "showcases": [[13, 5], [17, 5]], "zone": [3, 20, 28, 29], "airlock": [14, 35], "items": [list(i) for i in ITEMS], "papers": [list(c) for c in PAPER_CELLS],
           "consoles": {k: list(v) for k, v in CONSOLES.items()},
           "m2_cells": [[x, y] for x, y, _ in M2_SWAPS.values()],
           "mew_empty": [[x, y] for x, y, _ in MEW_SWAPS.values()],
           "inv_broken": sorted({(x, y) for x, y, _ in INV_SWAPS.values()} | INV_AIR), "inv_air": sorted(INV_AIR)}, open(OUT + "lab_secreto_points.json", "w"))
Image.open(OUT + "lab_secreto_preview.png").save("work/capturas/lab_secreto_mapa.png")
print(f"laboratorio secreto: {n} baldosas; {len(WALK)} casillas transitables")
