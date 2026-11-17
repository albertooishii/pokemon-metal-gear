#!/usr/bin/env python3
"""Las piezas del montacargas (MGS1, tras el alto horno; boceto aprobado: work/planos/montacargas_plano.py). La sala en U del piso 1 se
repite en el piso 2 (el autor): la pared del fondo, que encima del pozo es la del pozo (su estructura de vigas, racimos de tubos que bajan a
lo oscuro y tubos fluorescentes, como el pozo del ascensor del Muelle: tools/lift_art.py); las pasarelas en U, de la chapa en acero azulado
de la zona del montacargas del alto horno (horno.blue), con su barandilla junto al pozo; el pozo; la plataforma (la misma en los dos
ascensores y en todos los pisos: horizontal; referencias/montacargas_plataforma_mgs1_a/b.webp) y, abajo, la salida a la compuerta del
alto horno.
La plataforma (MGS1): planchas grandes con sus marcas pintadas (una franja, una linea y el cuadro con el emblema), detras la franja de malla
con sus dos luces (por donde se baja), el pupitre del panel arriba a la derecha (pantalla verde y teclado) y barandilla alrededor: la de los
lados, fija; la de delante y la de detras suben y bajan (abajo, la de delante para subir; al llegar, la de detras para bajarse).
Uso (vista previa): PYTHONPATH=tools/pilfix python3 tools/blocks/montacargas.py -> work/capturas/montacargas_u.png"""
import sys
sys.path.insert(0, "tools/blocks")
import numpy as np
from PIL import Image, ImageDraw
from sotano import Floor, A, cells, hexc, periodic, W_COL, W_LITE, W_DARK
import horno as hn
import barandilla
from compuerta import exit_gap, gate_swaps, draw_slide_gate
from hangar_rooms import Room

PLAT_W, PLAT_H = 15, 10                                                 # la plataforma (casillas): impar, centrada con la compuerta de 5
SHAFT = [hexc(c) for c in ("#38434a", "#2c353b", "#20272c", "#151a1e")]   # la pared del pozo, de arriba a abajo
PIPE = [hexc(c) for c in ("#2c353b", "#71828c", "#8fa0aa", "#7a8b95", "#5f6e78", "#4a5760", "#38434b", "#2a3238")]   # tubo vertical: de su luz
#                                                                         (izquierda) a su sombra
TUBE = ("#3fd0e8", "#d8fbff", "#1a262a")                                # tubo fluorescente (el del pozo del Muelle): luz, centro y sus tapas
PLATE = ("#66767f", "#6b7b85", "#61717b", "#6f7f89")                    # planchas de la plataforma (un tono por plancha)
SEAM, PLATE_LIT, PLANK = hexc("#36424b"), hexc("#8797a1"), hexc("#5d6c76")

def _cluster(F, x, widths, y0, y1, clamps):                             # un racimo de tubos verticales, juntos, con sus abrazaderas
    xx = x
    for w in widths:
        for k in range(w): F.R(xx + k, y0, xx + k + 1, y1, PIPE[min(7, k * 8 // w)])
        xx += w + 1
    for cy in clamps:
        F.R(x - 2, cy, xx + 1, cy + 4, "#56646d"); F.R(x - 2, cy, xx + 1, cy + 1, "#93a3ad"); F.R(x - 2, cy + 3, xx + 1, cy + 4, "#262e34")
        F.R(x - 1, cy + 1, x + 1, cy + 3, "#a6b4bd"); F.R(xx - 2, cy + 1, xx, cy + 3, "#a6b4bd")   # (sus tornillos)

def shaft_wall(F, x0, x1, y_floor, y_end, beam=None):
    """la pared del pozo encima de el (x0..x1 casillas): de lo alto a y_end (px), por debajo del suelo (y_floor) perdiendose en lo oscuro;
    una viga de doble T arriba, a lo ancho; columnas con cruces de San Andres entre ellas, racimos de tubos y dos tubos fluorescentes"""
    X0, X1 = x0 * A, (x1 + 1) * A
    for yy in range(0, y_end):                                          # la chapa, mas oscura hacia abajo, con sus juntas
        k = yy / max(1, y_floor) * 0.66 if yy < y_floor else 0.66 + (yy - y_floor) / max(1, y_end - y_floor) * 0.34
        i = min(2, int(k * 3)); F.R(X0, yy, X1, yy + 1, tuple(int(a + (b - a) * (k * 3 - i)) for a, b in zip(SHAFT[i], SHAFT[i + 1])))
    for yy in range(30, y_end, 20): F.R(X0, yy, X1, yy + 1, (14, 18, 22, 110)); F.R(X0, yy + 1, X1, yy + 2, (120, 140, 150, 30))
    bays = 4; bw = (X1 - X0) / bays; cols = [round(X0 + bw * i) for i in range(bays + 1)]
    for i in range(bays):                                               # cruces entre columnas (detras de todo)
        a, b = cols[i] + 6, cols[i + 1] - 1
        for t in range(0, 1000):
            f = t / 999
            for (xa, ya, xb, yb) in ((a, 16, b, y_end - 4), (b, 16, a, y_end - 4)):
                px_, py_ = round(xa + (xb - xa) * f), round(ya + (yb - ya) * f)
                F.R(px_, py_, px_ + 2, py_ + 2, "#283138"); F.R(px_, py_ - 1, px_ + 2, py_, "#46535c")
    for i, c in enumerate(cols):                                        # columnas
        c = min(max(c, X0), X1 - 6)
        F.R(c, 11, c + 6, y_end, "#3d484f"); F.R(c, 11, c + 1, y_end, "#6f7d86"); F.R(c + 5, 11, c + 6, y_end, "#232a30")
        for yy in range(18, y_end, 14): F.R(c + 2, yy, c + 4, yy + 2, "#7d8b94")   # (remaches)
    racimos = [(8, (8, 5), (22, 50)), (20, (6, 6, 4), (34,)), (10, (10,), (26, 54)), (12, (5, 8), (40,))]   # (en cada hueco: donde, gruesos, abrazaderas)
    for i, (dx, ws, cl) in enumerate(racimos):
        _cluster(F, cols[i] + dx, ws, 11, y_end, cl)
    for c in (cols[1], cols[3]):                                        # tubos fluorescentes en dos columnas, con su luz alrededor
        cx = min(max(c, X0), X1 - 6) + 1
        halo = np.zeros((y_end, F.AW)); yy, xx = np.mgrid[0:y_end, 0:F.AW]
        halo = np.clip(1 - np.abs(xx - (cx + 2)) / 22, 0, 1) ** 2 * np.clip(1 - np.abs(yy - 34) / 30, 0, 1)
        o = np.asarray(F.obj).astype(float)
        o[:y_end, :, :3] = np.clip(o[:y_end, :, :3] + halo[..., None] * np.array([12, 70, 84]) * (o[:y_end, :, 3:4] > 0), 0, 255)
        F.obj.paste(Image.fromarray(o.astype(np.uint8), "RGBA"), (0, 0)); F.d = ImageDraw.Draw(F.obj)
        F.R(cx - 1, 15, cx + 5, 18, TUBE[2]); F.R(cx - 1, 50, cx + 5, 53, TUBE[2])
        F.R(cx, 18, cx + 4, 50, TUBE[0]); F.R(cx + 1, 18, cx + 3, 50, TUBE[1])
    for k, yy in enumerate(range(y_floor, y_end)):                      # (bajo el suelo, se pierde en lo oscuro)
        F.R(X0, yy, X1, yy + 1, (6, 8, 10, int(255 * min(1, (k / (y_end - y_floor)) ** 0.8))))
    B0, B1 = beam or (0, F.AW)                                          # la viga, de lado a lado de la sala (beam, en px), arriba del todo:
    F.R(B0, 0, B1, 11, "#3a454c"); F.R(B0, 0, B1, 2, "#8a98a2"); F.R(B0, 2, B1, 3, "#5d6a72")   #   ala de arriba con luz, alma y ala de
    F.R(B0, 9, B1, 11, "#252c31")                                       #   abajo; remaches; su sombra en la pared
    for xx in range(B0 + 6, B1, 16): F.R(xx, 5, xx + 2, 7, "#6f7d86")
    F.R(B0, 11, B1, 14, (8, 12, 22, 90))

_PLANE = []
def depth(y, y_top): return min(0.6, 0.22 + 0.045 * (y - y_top))      # (lo oscuro del pozo, segun lo hondo: de la fila del suelo hacia abajo)

def pit(F, cs, x_off=0, y_top=None):
    """el pozo (el hueco hasta abajo): su pared bajando (la de la bajada, shaft_plane: el autor, «el mismo fondo de la pared de arriba»; x_off,
    la columna del mapa de su columna 0), mas oscura cuanto mas honda (y_top: la fila del suelo, donde empieza a bajar)"""
    if not _PLANE: _PLANE.append(np.asarray(shaft_plane(19).convert("RGB")).astype(float))
    tex = _PLANE[0]; y_top = min(y for _, y in cs) if y_top is None else y_top
    for x, y in cs:
        c = min(max(x - x_off, 1), 17); rows = np.arange(y * A, (y + 1) * A) % tex.shape[0]
        F.G[y * A:(y + 1) * A, x * A:(x + 1) * A] = (tex[rows][:, c * A:(c + 1) * A] * (1 - depth(y, y_top))).astype(np.uint8)
    F.blocked |= cs

def _mesh(d, X0, Y0, X1, Y1):                                           # malla de rombos en su marco (la franja de detras)
    d.rectangle((X0, Y0, X1 - 1, Y1 - 1), fill=hexc("#1d252b"))
    for xx in range(X0, X1):
        for yy in range(Y0, Y1):
            if (xx + yy) % 6 == 0 or (xx - yy) % 6 == 0: d.point((xx, yy), fill=hexc("#3c4953"))
    d.rectangle((X0, Y0, X1 - 1, Y1 - 1), outline=hexc("#3b4750")); d.line((X0, Y0, X1 - 1, Y0), fill=hexc("#6f7f89"))

def platform(F, x0, y0):
    """la plataforma (PLAT_W x PLAT_H casillas desde x0, y0), en el suelo: sus planchas, la franja de malla de detras con sus dos luces,
    las marcas pintadas y las ranuras de las barandillas de delante y de detras"""
    X0, Y0, X1, Y1 = x0 * A, y0 * A, (x0 + PLAT_W) * A, (y0 + PLAT_H) * A
    g = Image.fromarray(F.G); d = ImageDraw.Draw(g)
    for n, (px_, py_) in enumerate((px_, py_) for py_ in range(Y0 + A, Y1, 2 * A) for px_ in range(X0, X1, 3 * A)):   # planchas de 3x2
        pw_, ph_ = min(3 * A, X1 - px_), min(2 * A, Y1 - py_)
        d.rectangle((px_, py_, px_ + pw_ - 1, py_ + ph_ - 1), fill=hexc(PLATE[(n * 7 + n // 5) % 4]))
        for xx in range(px_ + 8, px_ + pw_ - 2, 8): d.line((xx, py_ + 2, xx, py_ + ph_ - 3), fill=PLANK)   # (sus tablas)
        d.line((px_, py_, px_ + pw_ - 1, py_), fill=PLATE_LIT); d.line((px_, py_, px_, py_ + ph_ - 1), fill=PLATE_LIT)
        d.line((px_ + pw_ - 1, py_, px_ + pw_ - 1, py_ + ph_ - 1), fill=SEAM); d.line((px_, py_ + ph_ - 1, px_ + pw_ - 1, py_ + ph_ - 1), fill=SEAM)
        for bx, by in ((px_ + 3, py_ + 3), (px_ + pw_ - 4, py_ + 3), (px_ + 3, py_ + ph_ - 4), (px_ + pw_ - 4, py_ + ph_ - 4)):
            d.point((bx, by), fill=hexc("#a3b2bb")); d.point((bx + 1, by + 1), fill=SEAM)
    for hx_ in (X0 + A + 4, X0 + 2 * A + 6):                             # (trampillas rebajadas, a la izquierda)
        d.rectangle((hx_, Y0 + 2 * A + 4, hx_ + 4, Y0 + 4 * A + 2), fill=hexc("#2a333a")); d.line((hx_, Y0 + 4 * A + 2, hx_ + 4, Y0 + 4 * A + 2), fill=PLATE_LIT)
    d.rectangle((X0, Y0, X1 - 1, Y0 + A - 1), fill=hexc("#2c353c"))       # la franja de detras: malla en marcos de 3 casillas, y sus dos luces
    for mx in range(X0, X1, 3 * A): _mesh(d, mx + 1, Y0 + 3, min(mx + 3 * A, X1) - 1, Y0 + A - 2)
    for lx in (X0 + 2 * A, X1 - 3 * A):
        d.rectangle((lx + 2, Y0 + 2, lx + 13, Y0 + A - 2), fill=hexc("#2c353b")); d.rectangle((lx + 4, Y0 + 4, lx + 11, Y0 + A - 4), fill=hexc("#7fc8d6"))
        d.rectangle((lx + 5, Y0 + 5, lx + 10, Y0 + A - 5), fill=hexc("#d8fbff"))
    LINE = hexc("#9fb4bd")                                              # marcas pintadas: la franja, la linea y el cuadro con el emblema
    sx0, sy0 = X0 + 4 * A, Y0 + 5 * A                                   #   (el cuadro: 3x3 casillas desde aqui)
    d.rectangle((sx0 + 3 * A, Y0 + 2 * A + 4, sx0 + 3 * A + 7, sy0 + 3 * A - 1), fill=hexc("#7d8f99"))   # franja (una plancha clara)
    d.line((sx0 + 3 * A, Y0 + 2 * A + 4, sx0 + 3 * A + 7, Y0 + 2 * A + 4), fill=LINE); d.line((sx0 + 3 * A + 7, Y0 + 2 * A + 4, sx0 + 3 * A + 7, sy0 + 3 * A - 1), fill=SEAM)
    d.rectangle((sx0, sy0 - 6, X0 + 11 * A, sy0 - 5), fill=LINE)         # linea
    d.rectangle((sx0, sy0, sx0 + 3 * A - 2, sy0 + 3 * A - 2), outline=LINE, width=2)   # cuadro
    ex, ey = sx0 + 10, sy0 + 10                                         # emblema: el "A" del original, oscuro, en un cuadro claro
    d.rectangle((ex, ey, ex + 19, ey + 19), fill=hexc("#8ea2ac")); d.rectangle((ex, ey, ex + 19, ey + 19), outline=hexc("#2a333a"))
    d.line((ex + 3, ey + 16, ex + 10, ey + 3, ex + 17, ey + 16), fill=hexc("#2a333a"), width=2); d.line((ex + 4, ey + 10, ex + 16, ey + 10), fill=hexc("#2a333a"), width=2)
    d.line((ex + 10, ey + 3, ex + 10, ey + 16), fill=hexc("#2a333a"))
    for yy, c in ((Y0, "#1c2328"), (Y1 - 2, "#1c2328")): d.rectangle((X0, yy, X1 - 1, yy + 1), fill=hexc(c))   # ranuras de las barandillas
    d.rectangle((X0, Y1 - 3, X1 - 1, Y1 - 3), fill=PLATE_LIT)
    d.rectangle((X0, Y0, X0, Y1 - 1), fill=PLATE_LIT); d.rectangle((X1 - 1, Y0, X1 - 1, Y1 - 1), fill=SEAM)   # cantos de los lados
    F.G[:] = np.asarray(g)

def console(F, x, y):
    """el pupitre del panel (MGS1: a la derecha, con la pantalla verde encendida y el teclado): 2x2 casillas desde x, y, en 3/4: su tablero
    inclinado (pantalla y teclado), el frente y su sombra; sube una casilla por encima de las suyas; la luz de la pantalla alrededor"""
    X0, X1, Yb = x * A + 2, (x + 2) * A - 2, (y + 2) * A - 2
    yy, xx = np.mgrid[0:F.AH, 0:F.AW]                                    # (la luz verde de la pantalla, alrededor)
    k = np.clip(1 - np.hypot((xx - (X0 + X1) / 2) / 30, (yy - (Yb - 30)) / 24), 0, 1) ** 2
    glow = np.zeros((F.AH, F.AW, 4), np.uint8); glow[..., :3] = (90, 230, 170); glow[..., 3] = (k * 60).astype(np.uint8)
    F.obj.alpha_composite(Image.fromarray(glow, "RGBA")); F.d = ImageDraw.Draw(F.obj)
    F.R(X0 + 1, Yb, X1 + 1, Yb + 4, (8, 12, 22, 100))                   # sombra
    F.R(X0, Yb - 14, X1, Yb, "#3d4850"); F.R(X0, Yb - 14, X1, Yb - 13, "#5e6c75"); F.R(X1 - 1, Yb - 14, X1, Yb, "#262e34")   # frente
    F.R(X0, Yb - 1, X1, Yb, "#20272c")
    for yy in (Yb - 10, Yb - 6): F.R(X0 + 3, yy, X1 - 3, yy + 1, "#2c353c")   # (rejilla del frente)
    F.R(X0, Yb - 40, X1, Yb - 14, "#6f7e88"); F.R(X0, Yb - 40, X1, Yb - 39, "#a6b4bd"); F.R(X0, Yb - 15, X1, Yb - 14, "#4a5760")   # tablero
    F.R(X0 + 3, Yb - 37, X1 - 3, Yb - 26, "#2f8f6e"); F.R(X0 + 4, Yb - 36, X1 - 4, Yb - 27, "#5fe0b0"); F.R(X0 + 7, Yb - 34, X1 - 7, Yb - 29, "#c8ffe8")   # pantalla
    for ky in range(3):                                                 # teclado
        for kx in range(5): F.R(X0 + 6 + kx * 4, Yb - 24 + ky * 3, X0 + 9 + kx * 4, Yb - 22 + ky * 3, "#2a333a")
    F.R(X1 - 6, Yb - 24, X1 - 3, Yb - 21, "#e35548")
    F.blocked |= cells(x, y, x + 1, y + 1); F.high |= cells(x, y - 1, x + 1, y - 1)

def front_R(F):
    """R que pinta en la capa delantera (prioridad 1: tapa a quien esta en su fila, detras de ella)"""
    d = ImageDraw.Draw(F.front)
    def R(x0, y0, x1, y1, c):
        c = F.C(c)
        if x1 <= x0 or y1 <= y0: return
        if c[3] == 255: d.rectangle((x0, y0, x1 - 1, y1 - 1), fill=c)
        else: F.front.alpha_composite(Image.new("RGBA", (x1 - x0, y1 - y0), c), (x0, y0))
    return R

def rails(F, x0, y0, down=None, R=None):
    """la barandilla de la plataforma: los lados, fijos; delante y detras, salvo la que esta bajada (down: "front" o "back"). La de delante,
    en la capa delantera: tapa a Snake si esta detras de ella, en la ultima fila de la plataforma (el autor)"""
    R = R or F.R
    X0, Y0, X1, Y1 = x0 * A, y0 * A, (x0 + PLAT_W) * A, (y0 + PLAT_H) * A
    h = [(R, X0 + 1, X1 - 1, Y0 + 2)] * (down != "back") + [(front_R(F), X0 + 1, X1 - 1, Y1 - 1)] * (down != "front")
    barandilla.fence(h, [(R, X0 + 1, Y0 + 2, Y1 - 1, False), (R, X1 - 5, Y0 + 2, Y1 - 1, False)])

def u_room(F, x0, gate=True, rail="front", lift=True):
    """la sala en U (23 x 19 casillas desde x0): pared del fondo (4 filas; encima del pozo, la del pozo), pasarelas de 3 a los lados y
    abajo, el pozo y la plataforma en medio (su barandilla de delante, bajada: se sube a ella por la pasarela de abajo), la barandilla de
    las pasarelas junto al pozo y, abajo, la salida a la compuerta del alto horno (gate)"""
    W = 23; px = x0 + 3; pw = W - 6                                     # el pozo: x0+3 .. x0+19
    F.paint(cells(x0, 4, x0 + W - 1, 17) - cells(px, 4, px + pw - 1, 14), hn.blue(hn.FLOOR))
    F.face(x0, x0 + 2, 3, "steel", top=False, rows=4); F.face(x0 + W - 3, x0 + W - 1, 3, "steel", top=False, rows=4)
    shaft_wall(F, px, px + pw - 1, 4 * A, 4 * A, (x0 * A, (x0 + W) * A))
    for xx in (px * A - 3, (px + pw) * A - 2): F.R(xx, 11, xx + 5, 4 * A, W_COL); F.R(xx, 11, xx + 1, 4 * A, W_LITE); F.R(xx + 4, 11, xx + 5, 4 * A, W_DARK)
    gaps = cells(px, 4, px + pw - 1, 4) | cells(px, 5, px, 14) | cells(px + pw - 1, 5, px + pw - 1, 14)
    pit(F, gaps if lift else cells(px, 4, px + pw - 1, 14), px - 1, 4)  # (el pozo: alrededor de la plataforma o, sin ella, entero)
    if lift: platform(F, px + 1, 5); console(F, px + pw - 4, 7)
    R = F.R
    barandilla.fence([(R, px * A - 5, (px + 1) * A, 15 * A), (R, (px + pw - 1) * A, (px + pw) * A + 4, 15 * A)],
                     [(R, px * A - 5, 4 * A, 15 * A, True), (R, (px + pw) * A, 4 * A, 15 * A, True)])
    if lift: rails(F, px + 1, 5, down=rail)
    ground = np.zeros((F.AH, F.AW), bool)
    for x, y in cells(x0, 4, x0 + W - 1, 17) - cells(px, 4, px, 14) - cells(px + pw - 1, 4, px + pw - 1, 14) - cells(px, 4, px + pw - 1, 4):
        ground[y * A:(y + 1) * A, x * A:(x + 1) * A] = True
    barandilla.cast(lambda: F.obj, ground)
    if gate: exit_gap(F.R, F.d, F.C, (x0 + 9) * A, (x0 + 14) * A, 18 * A)

TENT, TENT_DOOR = (1, 3, 5, 4), (3, 6)                                  # la carpa del piso 3 (x, y, ancho, alto) y su entrada: arriba a la izquierda,
CRATES3 = [(2, 9), (18, 6), (18, 9)]                                    #   metida contra la pared (el autor: su fondo, en el pie del muro), en vez
#                                                                         de la caja de alli; a la derecha, las dos
ICE = [hexc(c) for c in ("#e6f0f7", "#c4dcec", "#9ec3dc", "#7aa6c4")]   # la escarcha (la de la puerta helada: tools/door_full.py)

def side_shaft(F, x, y0, y1, step=28):
    """la pared de un lado del pozo (casilla x, de la fila y0 a la y1), en la bajada: oscura, con sus vigas y un tubo"""
    X0, X1, Y0, Y1 = x * A, (x + 1) * A, y0 * A, (y1 + 1) * A
    F.R(X0, Y0, X1, Y1, "#1c2227"); F.R(X0 + 6, Y0, X0 + 11, Y1, "#2a3238"); F.R(X0 + 6, Y0, X0 + 7, Y1, "#56646d")
    for yy in range(Y0 + 10, Y1, step): F.R(X0, yy, X1, yy + 4, "#323c43"); F.R(X0, yy, X1, yy + 1, "#6f7d86"); F.R(X0, yy + 4, X1, yy + 6, (6, 8, 10, 160))

def chill(a, k=0.3, dark=24, only=None):
    """cada color de a (RGB o RGBA), un poco hacia el hielo; menos las luces, lo mas oscuro que dark y, si only, lo que no este en esa mascara"""
    rgb = a[..., :3].astype(float); mx, mn = rgb.max(-1), rgb.min(-1)
    keep = ((mx > 190) & (mx - mn > 70)) | (mx < dark)
    if only is not None: keep |= ~only
    a[..., :3] = np.where(keep[..., None], rgb, rgb * (1 - k) + np.array(ICE[1]) * k).astype(np.uint8)

def rime(F, walk, seed=11):
    """escarcha en el suelo (walk), blanquecina junto a lo que lo rodea y que se pierde hacia fuera en tres escalones (nada borroso) con el
    borde irregular: al pie de las paredes (por encima y a los lados, no por debajo) y alrededor de la base de los objetos (F.blocked:
    montones, cajas, la carpa), redondeada en sus esquinas"""
    from scipy import ndimage
    def mask(cs):
        m = np.zeros((F.AH, F.AW), bool)
        for x, y in cs: m[y * A:(y + 1) * A, x * A:(x + 1) * A] = True
        return m
    m, obj = mask(walk), mask(F.blocked)
    room = m | obj                                                      # (para las paredes, las bases de los objetos cuentan como suelo)
    def run(a):                                                         # (cuantos pixeles de suelo seguidos hay hasta el borde, por filas)
        out = np.zeros(a.shape, int)
        for i in range(1, a.shape[0]): out[i] = np.where(a[i], out[i - 1] + 1, 0)
        return np.where(a, out, 0)
    up, left, right = run(room), run(room.T).T, run(room.T[::-1])[::-1].T
    n = periodic(max(F.AH, F.AW), seed, ((3, 1.0),))[:F.AH, :F.AW]
    a = np.maximum(1 - up / (8 + 12 * n), np.maximum(1 - left / (6 + 9 * n), 1 - right / (6 + 9 * n)))
    if obj.any(): a = np.maximum(a, 1 - ndimage.distance_transform_edt(~obj) / (6 + 9 * n))
    f = (np.ceil(np.clip(a, 0, 1) * 3) / 3 * 0.5 * m)[..., None]
    F.G[:] = (F.G * (1 - f) + np.array(ICE[0]) * f).astype(np.uint8)

def frost(F, walk, k=0.3, seed=11):
    """todo escarchado (el piso 3): cada color, un poco hacia el hielo (menos las luces y lo negro de fuera y del pozo), la escarcha al pie
    de las paredes y de lo que haya ya en el suelo (walk: rime) y carambanos bajo la viga"""
    chill(F.G, k); o = np.asarray(F.obj).copy(); chill(o, k); F.obj = Image.fromarray(o, "RGBA"); F.d = ImageDraw.Draw(F.obj)
    r = np.random.default_rng(seed)
    if walk: rime(F, walk - F.blocked, seed)
    xx = 3                                                              # carambanos bajo el canto de la pared, a trechos
    while xx < F.AW - 4:
        L = int(r.integers(2, 8))
        F.R(xx, 4, xx + 2, 6, ICE[0]); F.R(xx, 6, xx + 1, 4 + L, ICE[1]); F.R(xx, 4 + L, xx + 1, 5 + L, ICE[2])
        xx += int(r.integers(4, 11))
    F.R(0, 0, F.AW, 2, ICE[0]); F.R(0, 2, F.AW, 4, ICE[1])                 # (la escarcha en el canto)

def iced(F, paint):
    """lo que pinta paint en la capa de objetos de F, escarchado como lo de alrededor (frost), menos lo oscuro (los huecos de las puertas)"""
    before = np.asarray(F.obj).copy(); paint()
    a = np.asarray(F.obj).copy(); chill(a, dark=70, only=(a != before).any(-1)); F.obj.paste(Image.fromarray(a, "RGBA"), (0, 0))

GATE_W = 5                                                              # (las puertas grandes: 5 casillas, como la del alto horno)

def icy_gate(F, X0, yb, lv=None, floor=("#3b454a", "#56616a", "#2f383d")):
    """la puerta corredera del montacargas (la del alto horno, draw_slide_gate, de su mismo tamano: GATE_W casillas desde el pixel X0; su pie
    en la fila yb), helada como el piso 3 (el autor: la 6 y la 7 del almacen de Raven): escarchada menos su hueco oscuro, carambanos bajo el
    dintel y, a la derecha, su lector de tarjeta con la placa amarilla de su nivel encima (lv: Room.plaque, la de las demas puertas). La deja
    cerrada en F (despues de frost) y da sus fotogramas abriendose (gate_swaps, MGGate)"""
    X1, Y1, h = X0 + GATE_W * A, (yb + 1) * A, 46
    def side(cx1, cy1):                                                 # (el lector, a media altura, y su placa encima)
        F.reader(cx1 + 5, cy1 - h + 14)
        if lv: Room.plaque(F, cx1 + 8, cy1 - h + 10, lv)
    def draw(R, d, C, cx0, cx1, cy1, k, fl):
        iced(F, lambda: (draw_slide_gate(R, d, C, cx0, cx1, cy1, k, fl, h=h), side(cx1, cy1)))
        xx, r = cx0 - 5, np.random.default_rng(X0 + yb)
        while xx < cx1 + 5:
            L = int(r.integers(1, 4)); R(xx, cy1 - h - 1, xx + 1, cy1 - h - 1 + L, ICE[1]); R(xx, cy1 - h - 1 + L, xx + 1, cy1 - h + L, ICE[2])
            xx += int(r.integers(4, 9))
    return gate_swaps(F, X0, X1, Y1, cells(X0 // A, yb - 2, (X1 - 1) // A, yb), floor, draw=draw)

def ride(F):
    """la bajada (19 x 15 casillas): la plataforma, con toda su barandilla subida, abajo del todo; alrededor, la pared del pozo, que pasa
    por debajo de las baldosas (Pictures/montacargas_pozo, de shaft_plane: montacargas.rb)"""
    gaps = cells(1, 5, 1, 14) | cells(F.W - 2, 5, F.W - 2, 14)               # (a los lados de la plataforma, la pared que pasa, mas oscura cuanto
    for x, y in gaps: F.R(x * A, y * A, (x + 1) * A, (y + 1) * A, (6, 8, 10, int(255 * depth(y, 4))))   #   mas honda: como el pozo de los
    F.blocked |= cells(0, 0, F.W - 1, 14) - cells(2, 5, 16, 14)                 #   pisos; debajo, nada: el mapa acaba en ella y el hueco se ve
    #                                                                             arriba, el autor)
    platform(F, 2, 5); console(F, 13, 7); rails(F, 2, 5)
    ground = np.zeros((F.AH, F.AW), bool); ground[5 * A:15 * A, 2 * A:17 * A] = True
    barandilla.cast(lambda: F.obj, ground)

def shaft_plane(W, unit=128):
    """la pared del pozo en la bajada, que se repite hacia abajo cada unit px (de arte), para Graphics/Pictures/montacargas_pozo (montacargas.rb
    la pasa por debajo de las baldosas, hacia arriba al bajar): a los lados, las paredes del pozo; entre ellas, la del fondo (como la de la
    sala en U: columnas, cruces, racimos de tubos con abrazaderas y dos fluorescentes), sin principio ni fin"""
    F = Floor(W, unit // A); X0, X1 = A, (W - 1) * A
    F.R(0, 0, F.AW, unit, SHAFT[1])
    for yy in range(0, unit, 32): F.R(X0, yy, X1, yy + 1, (14, 18, 22, 110)); F.R(X0, yy + 1, X1, yy + 2, (120, 140, 150, 30))
    bays = 4; bw = (X1 - X0) / bays; cols = [round(X0 + bw * i) for i in range(bays + 1)]
    for i in range(bays):
        a, b = cols[i] + 6, cols[i + 1] - 1
        for y0 in range(0, unit, 64):
            for t in range(400):
                f = t / 399
                for (xa, ya, xb, yb) in ((a, y0, b, y0 + 64), (b, y0, a, y0 + 64)):
                    px_, py_ = round(xa + (xb - xa) * f), round(ya + (yb - ya) * f) % unit
                    F.R(px_, py_, px_ + 2, py_ + 2, "#283138"); F.R(px_, (py_ - 1) % unit, px_ + 2, (py_ - 1) % unit + 1, "#46535c")
    for c in cols:
        c = min(max(c, X0), X1 - 6)
        F.R(c, 0, c + 6, unit, "#3d484f"); F.R(c, 0, c + 1, unit, "#6f7d86"); F.R(c + 5, 0, c + 6, unit, "#232a30")
        for yy in range(4, unit, 14 if unit % 14 == 0 else 16): F.R(c + 2, yy, c + 4, yy + 2, "#7d8b94")
    for i, (dx, ws, cl) in enumerate([(8, (8, 5), (22, 86)), (20, (6, 6, 4), (54,)), (10, (10,), (30, 94)), (12, (5, 8), (70,))]):
        _cluster(F, cols[i] + dx, ws, 0, unit, cl)
    for c in (cols[1], cols[3]):
        cx = min(max(c, X0), X1 - 6) + 1
        yy, xx = np.mgrid[0:unit, 0:F.AW]
        halo = np.clip(1 - np.abs(xx - (cx + 2)) / 22, 0, 1) ** 2 * np.clip(1 - np.abs(yy - 40) / 30, 0, 1)
        o = np.asarray(F.obj).astype(float)
        o[..., :3] = np.clip(o[..., :3] + halo[..., None] * np.array([12, 70, 84]) * (o[..., 3:4] > 0), 0, 255)
        F.obj = Image.fromarray(o.astype(np.uint8), "RGBA"); F.d = ImageDraw.Draw(F.obj)
        F.R(cx - 1, 21, cx + 5, 24, TUBE[2]); F.R(cx - 1, 56, cx + 5, 59, TUBE[2]); F.R(cx, 24, cx + 4, 56, TUBE[0]); F.R(cx + 1, 24, cx + 3, 56, TUBE[1])
    for x in (0, W - 1): side_shaft(F, x, 0, unit // A - 1, step=32)
    im = Image.fromarray(F.G).convert("RGBA"); im.alpha_composite(F.obj)
    return im

def floor3(F, rail="back"):
    """el piso 3 (23 x 21 casillas; el radar de referencias/montacargas_piso3_mgs1.webp): arriba, la sala ancha con la puerta 6 (la corredera
    helada, algo a la derecha), dos cajas de acero a la derecha, una encima de otra, y a la izquierda la carpa medica del descanso y una caja; abajo, mas estrecha (las paredes entran
    3 a cada lado), el pozo con la plataforma, que llega con la barandilla de detras bajada; todo escarchado, menos la plataforma"""
    walk = cells(1, 4, 21, 10)
    F.paint(walk, hn.blue(hn.FLOOR))
    F.face(0, 22, 3, "steel", top=False, rows=4)
    F.caps([(0, 0, 4, 10), (22, 22, 4, 10), (0, 2, 11, 11), (20, 22, 11, 11), (2, 2, 12, 20), (20, 20, 12, 20)])   # (fuera, negro)
    from caja import metal_crate
    for cx, cy in CRATES3:
        X0, X1, Y1 = cx * A + 1, (cx + 3) * A - 1, (cy + 1) * A - 1
        metal_crate(F.R, lambda x0, y0, x1, y1, c: F.d.rectangle((x0, y0, x1 - 1, y1 - 1), outline=F.C(c)), X0, Y1 - 32, X1, Y1)
        F.shadow(X0, Y1 + 1, X1); F.blocked |= cells(cx, cy, cx + 2, cy); F.high |= cells(cx, cy - 1, cx + 2, cy - 1)   # (su tapa tapa a quien pasa por detras)
    from carpa import med_tent                                          # el descanso de antes de Raven (el autor): la carpa medica del
    tx, ty, tw, th = TENT; X0, Y, X1 = tx * A + 2, (ty + th) * A - 2, (tx + tw) * A + 1   #   Helipuerto y la Torre B (por dentro, la de la
    for y0_, y1_, a in ((Y, Y + 5, 100), (Y + 5, Y + 7, 45)):           #   Torre B: catre, PC y Vial extra), sin nieve ni vientos
        F.G[y0_:y1_, X0:X1] = (F.G[y0_:y1_, X0:X1] * (1 - (a / 255)) + (np.array((8, 12, 22)) * (a / 255))).astype(np.uint8)
    med_tent(F.R, lambda x0, y0, x1, y1, c, w=1: F.d.line((x0, y0, x1, y1), fill=F.C(c), width=w), TENT, TENT_DOOR, snow=False, ropes=False)
    F.blocked |= cells(tx, ty, tx + tw - 1, ty + th - 1); F.high |= cells(tx, ty - 1, tx + tw - 1, ty - 1)
    pit(F, cells(3, 11, 3, 20) | cells(19, 11, 19, 20), 2, 11)          # (debajo de la plataforma, nada: el mapa acaba en ella)
    frost(F, walk)                                                      # (la plataforma, despues: es la misma que llega de arriba, sin
    F.gate = icy_gate(F, 11 * A, 3, 6)                                  #   escarcha: el autor; la puerta 6, la corredera helada)
    platform(F, 4, 11); console(F, 15, 13); rails(F, 4, 11, down=rail)  #   escarcha: el autor)
    ground = np.zeros((F.AH, F.AW), bool)
    for x, y in walk | cells(4, 11, 18, 20): ground[y * A:(y + 1) * A, x * A:(x + 1) * A] = True
    barandilla.cast(lambda: F.obj, ground)

def wall_lamps(F, xs, Y):
    """lamparitas en la pared (MGS1, la sala del piso 2: un tubo vertical en su caja), en las x (px) y a la altura Y; con su luz alrededor"""
    yy, xx = np.mgrid[0:F.AH, 0:F.AW]
    for X in xs:
        k = np.clip(1 - np.hypot((xx - (X + 4)) / 18, (yy - (Y + 7)) / 16), 0, 1) ** 2
        glow = np.zeros((F.AH, F.AW, 4), np.uint8); glow[..., :3] = (150, 220, 235); glow[..., 3] = (k * 70).astype(np.uint8)
        F.obj.alpha_composite(Image.fromarray(glow, "RGBA")); F.d = ImageDraw.Draw(F.obj)
        F.R(X, Y, X + 8, Y + 15, "#2c353b"); F.R(X, Y, X + 8, Y + 1, "#6f7d86"); F.R(X + 2, Y + 2, X + 6, Y + 13, "#7fc8d6"); F.R(X + 3, Y + 3, X + 5, Y + 12, "#d8fbff")
        F.R(X + 1, Y + 15, X + 7, Y + 17, (8, 12, 22, 90))

def floor2(F, left="back", right="front"):
    """el piso 2 (46 x 19): a la izquierda, la sala a la que llega el ascensor 1 (referencias/montacargas_piso2_mgs1.webp: el autor, «nada
    especial»: paneles y cuatro lamparitas en la pared); llega con la barandilla de detras bajada y Snake sale al rellano de arriba; por el
    pasillo de arriba a la derecha (como en el original), a la sala en U del ascensor 2 (la del piso 1, sin la compuerta). La sala de la
    izquierda va dos filas mas abajo que la U: su plataforma acaba en el borde del mapa (el autor: sin hueco debajo)"""
    F.face(0, 20, 5, "steel", top=False, rows=4)
    wall_lamps(F, [2 * A + 4, 6 * A + 4, 11 * A + 4, 15 * A + 4], 2 * A + 18)
    F.paint(cells(1, 6, 17, 8) | cells(18, 6, 21, 7), hn.blue(hn.FLOOR))
    F.caps([(0, 0, 2, 18), (18, 18, 8, 18), (19, 21, 8, 8), (21, 21, 2, 5), (21, 21, 9, 17), (45, 45, 0, 17)])   # (x 21: la pared de la U)
    pit(F, cells(1, 9, 1, 18) | cells(17, 9, 17, 18), 0, 9)
    platform(F, 2, 9); console(F, 13, 11); rails(F, 2, 9, down=left)
    ground = np.zeros((F.AH, F.AW), bool)
    for x, y in cells(1, 6, 21, 7) | cells(1, 8, 17, 8) | cells(2, 9, 16, 18): ground[y * A:(y + 1) * A, x * A:(x + 1) * A] = True
    barandilla.cast(lambda: F.obj, ground)
    u_room(F, 22, gate=False, rail=right)

def flat(F):                                                            # (la vista previa: suelo, objetos y lo de delante)
    im = Image.fromarray(F.G).convert("RGBA"); im.alpha_composite(F.obj); im.alpha_composite(F.front); im.alpha_composite(F.air)
    return im.convert("RGB")

if __name__ == "__main__":
    F = Floor(23, 19); u_room(F, 0)
    flat(F).resize((23 * A * 2, 19 * A * 2), Image.NEAREST).save("work/capturas/montacargas_u.png")
    F = Floor(19, 15); ride(F)
    flat(F).resize((19 * A * 2, 15 * A * 2), Image.NEAREST).save("work/capturas/montacargas_bajada.png")
    F = Floor(46, 19); floor2(F)
    flat(F).resize((46 * A * 2, 19 * A * 2), Image.NEAREST).save("work/capturas/montacargas_piso2.png")
    F = Floor(23, 21); floor3(F)
    flat(F).resize((23 * A * 2, 21 * A * 2), Image.NEAREST).save("work/capturas/montacargas_piso3.png")
    print("work/capturas/montacargas_u.png, montacargas_bajada.png, montacargas_piso3.png")
