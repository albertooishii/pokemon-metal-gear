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
from sotano import Floor, A, cells, hexc, W_COL, W_LITE, W_DARK
import horno as hn
import barandilla
from compuerta import exit_gap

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

def shaft_wall(F, x0, x1, y_floor, y_end):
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
    F.R(0, 0, F.AW, 11, "#3a454c"); F.R(0, 0, F.AW, 2, "#8a98a2"); F.R(0, 2, F.AW, 3, "#5d6a72")   # la viga, de lado a lado, arriba del todo:
    F.R(0, 9, F.AW, 11, "#252c31")                                      #   ala de arriba con luz, alma y ala de abajo; remaches; su sombra
    for xx in range(6, F.AW, 16): F.R(xx, 5, xx + 2, 7, "#6f7d86")      #   en la pared
    F.R(0, 11, F.AW, 14, (8, 12, 22, 90))

def pit(F, cs):
    """el pozo (hueco hasta abajo): oscuro"""
    for x, y in cs: F.G[y * A:(y + 1) * A, x * A:(x + 1) * A] = (7, 9, 11)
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
    F.blocked |= cells(x, y, x + 1, y + 1)

def rails(F, x0, y0, down=None, R=None):
    """la barandilla de la plataforma: los lados, fijos; delante y detras, salvo la que esta bajada (down: "front" o "back")"""
    R = R or F.R
    X0, Y0, X1, Y1 = x0 * A, y0 * A, (x0 + PLAT_W) * A, (y0 + PLAT_H) * A
    h = [(R, X0 + 1, X1 - 1, Y0 + 2)] * (down != "back") + [(R, X0 + 1, X1 - 1, Y1 - 1)] * (down != "front")
    barandilla.fence(h, [(R, X0 + 1, Y0 + 2, Y1 - 1, False), (R, X1 - 5, Y0 + 2, Y1 - 1, False)])

def u_room(F, x0, gate=True):
    """la sala en U (23 x 19 casillas desde x0): pared del fondo (4 filas; encima del pozo, la del pozo), pasarelas de 3 a los lados y
    abajo, el pozo y la plataforma en medio (su barandilla de delante, bajada: se sube a ella por la pasarela de abajo), la barandilla de
    las pasarelas junto al pozo y, abajo, la salida a la compuerta del alto horno (gate)"""
    W = 23; px = x0 + 3; pw = W - 6                                     # el pozo: x0+3 .. x0+19
    F.paint(cells(x0, 4, x0 + W - 1, 17) - cells(px, 4, px + pw - 1, 14), hn.blue(hn.FLOOR))
    F.face(x0, x0 + 2, 3, "steel", top=False, rows=4); F.face(x0 + W - 3, x0 + W - 1, 3, "steel", top=False, rows=4)
    shaft_wall(F, px, px + pw - 1, 4 * A, 5 * A)
    for xx in (px * A - 3, (px + pw) * A - 2): F.R(xx, 11, xx + 5, 4 * A, W_COL); F.R(xx, 11, xx + 1, 4 * A, W_LITE); F.R(xx + 4, 11, xx + 5, 4 * A, W_DARK)
    pit(F, cells(px, 4, px + pw - 1, 4) | cells(px, 5, px, 14) | cells(px + pw - 1, 5, px + pw - 1, 14))
    F.G[4 * A:5 * A, px * A:(px + pw) * A] = np.asarray(F.obj)[4 * A:5 * A, px * A:(px + pw) * A, :3]   # (el pozo de arriba: la pared, bajando)
    platform(F, px + 1, 5)
    console(F, px + pw - 4, 7)
    R = F.R
    barandilla.fence([(R, px * A - 5, (px + 1) * A, 15 * A), (R, (px + pw - 1) * A, (px + pw) * A + 4, 15 * A)],
                     [(R, px * A - 5, 4 * A, 15 * A, True), (R, (px + pw) * A, 4 * A, 15 * A, True)])
    rails(F, px + 1, 5, down="front")
    ground = np.zeros((F.AH, F.AW), bool)
    for x, y in cells(x0, 4, x0 + W - 1, 17) - cells(px, 4, px, 14) - cells(px + pw - 1, 4, px + pw - 1, 14) - cells(px, 4, px + pw - 1, 4):
        ground[y * A:(y + 1) * A, x * A:(x + 1) * A] = True
    barandilla.cast(lambda: F.obj, ground)
    if gate: exit_gap(F.R, F.d, F.C, (x0 + 9) * A, (x0 + 14) * A, 18 * A)

def flat(F):                                                            # (la vista previa: suelo, objetos y lo de delante)
    im = Image.fromarray(F.G).convert("RGBA"); im.alpha_composite(F.obj); im.alpha_composite(F.front); im.alpha_composite(F.air)
    return im.convert("RGB")

if __name__ == "__main__":
    F = Floor(23, 19); u_room(F, 0)
    flat(F).resize((23 * A * 2, 19 * A * 2), Image.NEAREST).save("work/capturas/montacargas_u.png")
    print("work/capturas/montacargas_u.png")
