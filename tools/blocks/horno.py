#!/usr/bin/env python3
"""Piezas del alto horno (MGS1, tras la puerta 6 del campo nevado): a partir de las de Pokemon Anil (su hoja Interior1, piezas al estilo de la
guarida Rocket de Oro HeartGold y Plata SoulSilver), recoloreadas a oxido apagado (MGS). A 1x (16 px de arte por casilla), como sotano.Floor.
  - FLOOR: el suelo de la nave, la chapa con tornillos (aprobada por el autor el 15-nov-2026, frente a la de refuerzo en X y la lisa)
  - GRATE: la rejilla de las pasarelas (por los agujeros de la malla, el hueco oscuro)
El foso de metal fundido, aparte: tools/foso_metal.py (un autotile animado).
Uso: python3 tools/blocks/horno.py -> work/capturas/horno_piezas.png (el suelo con una pasarela y el foso, para verlo)"""
import sys
import numpy as np
from PIL import Image

ANIL = "referencias/anil/Pokemon Anil v4.14/Graphics/Tilesets/Interior1.png"
_sheet = np.array(Image.open(ANIL).convert("RGBA"))
def anil(x, y, w=1, h=1):                                               # una pieza de Interior1 (sus px, a 32 por casilla: dobles), a 1x
    return _sheet[y:y + 32 * h, x:x + 32 * w][::2, ::2]

def lum(t): return 0.3 * t[..., 0] + 0.59 * t[..., 1] + 0.11 * t[..., 2]
def rust(t, base=(112, 90, 76), spread=(64, 52, 42)):                  # a oxido apagado: cada pixel, por su luz, en una rampa de marron
    out = t.copy(); L = lum(t.astype(float)); on = t[..., 3] > 0
    k = (L - L[on].min()) / max(1, L[on].max() - L[on].min()) - 0.5
    for i in range(3): out[..., i] = np.clip(base[i] + spread[i] * k, 0, 255)
    return out

Y4 = 4 * 2560                                                           # (el trozo de la hoja con las chapas y la rejilla)
FLOOR = rust(anil(192, Y4 + 192))[..., :3].copy()                       # la chapa con tornillos
_g = rust(anil(64, Y4 + 192), base=(92, 80, 72), spread=(40, 34, 30))   # la rejilla (el tramo de en medio de su tira)
_g[_g[..., 3] < 128] = (34, 28, 26, 255)
GRATE = _g[..., :3].copy()

if __name__ == "__main__":
    sys.path.insert(0, "tools")
    import foso_metal as fm
    W, H, T = 12, 8, 16
    a = np.tile(FLOOR, (H, W, 1)); a[:, 10 * T:11 * T] = np.tile(GRATE, (H, 1, 1))
    cells = {(x, y) for x in range(1, 6) for y in range(2, 6)} | {(x, y) for x in range(4, 8) for y in range(5, 7)}
    im = Image.fromarray(a).convert("RGBA"); im.alpha_composite(Image.fromarray(fm.compose(cells, fm.FRAMES[0], W, H)))
    im.resize((im.width * 3, im.height * 3), Image.NEAREST).save("work/capturas/horno_piezas.png")
    print("work/capturas/horno_piezas.png")
