#!/usr/bin/env python3
"""Piezas del alto horno (MGS1, tras la puerta 6 del campo nevado): a partir de las de Pokemon Anil (su hoja Interior1, piezas al estilo de la
guarida Rocket de Oro HeartGold y Plata SoulSilver), recoloreadas a oxido apagado (MGS), y la pared del Hangar en oxido. A 1x (16 px de arte por
casilla), en un mapa de bloques (sotano.Floor). Aprobadas por el autor el 15-nov-2026:
  - FLOOR: el suelo de la nave, la chapa con tornillos (frente a la de refuerzo en X y la lisa)
  - GRATE: la rejilla de las pasarelas (por los agujeros de la malla, el hueco oscuro)
  - wall(F, ...): la pared de la nave, la del Hangar (columnas cada 3 casillas y paneles rebajados) en oxido; con pipes (dos tuberias a lo
    largo, con bridas), vents (rejillas de ventilacion de Anil, en medio de sus paneles) y arch (el arco de tubos de Anil, contra ella):
    las tres se reparten por la nave
El foso de metal fundido, aparte: tools/foso_metal.py (un autotile animado).
Uso: python3 tools/blocks/horno.py -> work/capturas/horno_piezas.png (las piezas en un trozo de nave, para verlas)"""
import sys
import numpy as np
from PIL import Image
sys.path.insert(0, "tools/blocks"); sys.path.insert(0, "tools")
from sotano import Floor, A, cells

ANIL = "referencias/anil/Pokemon Anil v4.14/Graphics/Tilesets/Interior1.png"
_sheet = np.array(Image.open(ANIL).convert("RGBA"))
def anil(x, y, w=32, h=32): return _sheet[y:y + h, x:x + w][::2, ::2]   # una pieza de Interior1 (en px de su hoja: dobles), a 1x

def lum(t): return 0.3 * t[..., 0] + 0.59 * t[..., 1] + 0.11 * t[..., 2]
def rust(t, base=(112, 90, 76), spread=(64, 52, 42)):                  # a oxido apagado: cada pixel, por su luz, en una rampa de marron
    out = t.copy(); L = lum(t.astype(float)); on = t[..., 3] > 0
    k = (L - L[on].min()) / max(1, L[on].max() - L[on].min()) - 0.5
    for i in range(3): out[..., i] = np.clip(base[i] + spread[i] * k, 0, 255)
    return out

Y2, Y4 = 2 * 2560, 4 * 2560                                             # (los trozos de la hoja con el arco de tubos y con las chapas)
FLOOR = rust(anil(192, Y4 + 192))[..., :3].copy()                       # la chapa con tornillos
_g = rust(anil(64, Y4 + 192), base=(92, 80, 72), spread=(40, 34, 30))   # la rejilla (el tramo de en medio de su tira)
_g[_g[..., 3] < 128] = (34, 28, 26, 255)
GRATE = _g[..., :3].copy()
VENT = rust(anil(8, Y4 + 302, 48, 40), base=(96, 80, 70), spread=(70, 58, 50))          # rejilla de ventilacion (24x20)
ARCH = rust(anil(0, Y2 + 1765, 128, 96), base=(112, 92, 80), spread=(110, 92, 80))     # arco de tubos (4x3 casillas)

def hx(h): h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
def mix(a, b, f): return tuple(int(x * (1 - f) + y * f) for x, y in zip(a, b))
W_BASE, W_LITE, W_DARK, W_COL = hx("#6e5a4e"), hx("#86705f"), hx("#4a3c35"), hx("#5c4a40")
EDGE_LITE, EDGE_DARK, FOOT = hx("#a08672"), hx("#4c3e36"), hx("#352b26")
PIPE = [hx(c) for c in ("#3e332d", "#8a7666", "#a48c78", "#7a6658", "#5e4e44", "#463a33", "#3a302a")]   # tubo: de su luz arriba a su sombra

def _box(F, x0, y0, x1, y1, c): F.R(x0, y0, x1 + 1, y1 + 1, c)         # (rectangulo con los extremos incluidos)

def wall(F, x0, x1, yb, rows=4):
    """la pared de la nave: filas yb-rows+1..yb, de x0 a x1 (casillas); mas oscura hacia abajo, su canto con luz, su pie y su sombra"""
    X0, X1, Y0, Y1 = x0 * A, (x1 + 1) * A, (yb - rows + 1) * A, (yb + 1) * A
    for k, yy in enumerate(range(Y0, Y1)): F.R(X0, yy, X1, yy + 1, mix(W_BASE, W_DARK, k / (Y1 - Y0 - 1) * 0.45))
    for xx in range(X0, X1, 48):                                        # columnas cada 3 casillas y un panel rebajado entre ellas
        xe = min(xx + 48, X1)
        _box(F, xx, Y0, xx + 4, Y1 - 1, W_COL); _box(F, xx, Y0, xx, Y1 - 1, W_LITE); _box(F, xx + 4, Y0, xx + 4, Y1 - 1, W_DARK)
        if xe - xx > 24:
            _box(F, xx + 11, Y0 + 14, xe - 7, Y0 + 30, mix(W_BASE, W_DARK, 0.35))
            _box(F, xx + 11, Y0 + 14, xe - 7, Y0 + 14, W_LITE); _box(F, xx + 11, Y0 + 30, xe - 7, Y0 + 30, W_DARK)
    _box(F, X0, Y0, X1 - 1, Y0 + 2, EDGE_LITE); _box(F, X0, Y0 + 3, X1 - 1, Y0 + 3, EDGE_DARK)
    _box(F, X0, Y1 - 3, X1 - 1, Y1 - 1, FOOT)
    F.shadow(X0, Y1, X1)
    F.blocked |= cells(x0, yb - rows + 1, x1, yb)

def _flange(F, xx, Y, w=4, out=1):                                      # brida de un tubo (out: lo que sobresale arriba y abajo)
    _box(F, xx, Y - out, xx + w - 1, Y + 6 + out, hx("#6a584c")); _box(F, xx, Y - out, xx + w - 1, Y - out, hx("#b29a86"))
    _box(F, xx, Y + 6 + out, xx + w - 1, Y + 6 + out, hx("#3a302a"))
def pipes(F, x0, x1, yb, rows=4):                                       # dos tuberias a lo largo de la pared, con bridas cada 2 casillas y,
    X0, X1, Y0 = x0 * A, (x1 + 1) * A, (yb - rows + 1) * A              #   en sus puntas, una brida mas grande que las remata
    for Y in (Y0 + 2 * A + 10, Y0 + 3 * A + 2):
        for k, c in enumerate(PIPE): _box(F, X0 + 2, Y + k, X1 - 3, Y + k, c)
        for xx in range(X0 + 12, X1 - 12, 32): _flange(F, xx, Y)
        _flange(F, X0 + 1, Y, 5, 2); _flange(F, X1 - 6, Y, 5, 2)

def vents(F, x0, x1, yb, rows=4, panels=(1, 3)):                        # rejillas de ventilacion en medio de esos paneles (0: el primero)
    Y0 = (yb - rows + 1) * A
    for k in panels: F.obj.alpha_composite(Image.fromarray(VENT), (x0 * A + 48 * k + 12, Y0 + 12))

def arch(F, x, yb):                                                     # el arco de tubos contra la pared (pie en yb): sus bases, enteras en la
    F.obj.alpha_composite(Image.fromarray(ARCH), (x * A, (yb - 1) * A))   #   fila de suelo de debajo de la pared (el autor) y los tubos subiendo
    F.blocked |= cells(x, yb + 1, x + 3, yb + 1)                        #   por ella; esa fila, sin paso (pegado a la pared: no se rodea)

if __name__ == "__main__":
    import foso_metal as fm
    W, H, rows = 36, 9, 4
    F = Floor(W, H); F.paint(cells(0, 0, W - 1, H - 1), FLOOR); F.paint(cells(10, rows, 10, H - 1), GRATE)
    wall(F, 0, 11, rows - 1); wall(F, 12, 23, rows - 1); vents(F, 12, 23, rows - 1); pipes(F, 12, 23, rows - 1)
    wall(F, 24, 35, rows - 1); vents(F, 24, 35, rows - 1, panels=(0, 3)); arch(F, 28, rows - 1)
    im = Image.fromarray(F.G).convert("RGBA"); im.alpha_composite(F.obj)
    cells_pit = {(x, y) for x in range(1, 6) for y in range(5, 8)} | {(x, y) for x in range(4, 8) for y in range(7, 9)}
    im.alpha_composite(Image.fromarray(fm.compose(cells_pit, fm.FRAMES[0], W, H)))
    im.resize((im.width * 3, im.height * 3), Image.NEAREST).save("work/capturas/horno_piezas.png")
    print("work/capturas/horno_piezas.png", im.size)
