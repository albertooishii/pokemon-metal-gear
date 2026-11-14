#!/usr/bin/env python3
"""El paracaidas del campo nevado (MGS1: "¿Un paracaidas? No pensaras que Liquid ha sobrevivido...", el del Hind), enganchado en la punta de
un pino nevado (pino.py) y colgando por su derecha hasta la nieve, como una cortina (la variante B, aprobada el 15-nov-2026): tela blanca en
tonos apagados (sin negro: su borde, en un gris de la propia tela), con luz arriba a la izquierda, mas en sombra hacia abajo y a la derecha,
sus pliegues y, por delante del pino, sus cuerdas hasta el suelo.
parachute(F, x, y): en un mapa de bloques (sotano.Floor), el pino con su paracaidas (x, y: el tronco, como pino.pine).
Uso: python3 tools/blocks/paracaidas.py -> work/capturas/paracaidas.png (en su pino, sobre la nieve)"""
import sys
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, "tools/blocks"); sys.path.insert(0, "tools")
from pino import sprite, _paste, A
from nieve import SNOW

CLOTH = ["#eef2f6", "#d8e0e8", "#b9c4d0", "#95a2b2"]                             # tela: con luz, media, en sombra y el pliegue hondo
EDGE, CORD = "#7d8a9a", "#9aa3ac"
hx = lambda h: tuple(int(h[i:i + 2], 16) for i in (1, 3, 5)) + (255,)
CW, CH = 64, 64                                                                  # el lienzo (arte): el pino abajo en medio

def shade(im, mask, folds):
    """pinta la tela de una mascara: con luz arriba a la izquierda, mas en sombra hacia abajo y a la derecha, y los pliegues (x de cada uno)"""
    a = np.array(im); m = np.array(mask) > 0; H, W = m.shape
    ys, xs = np.nonzero(m)
    y0, y1, x0, x1 = ys.min(), ys.max(), xs.min(), xs.max()
    for y, x in zip(ys, xs):
        f = 0.55 * (y - y0) / max(1, y1 - y0) + 0.45 * (x - x0) / max(1, x1 - x0)
        k = 0 if f < 0.32 else 1 if f < 0.6 else 2
        if any(abs(x - fx(y)) < 1 for fx in folds): k = min(3, k + 2)           # (el pliegue: una raya mas oscura)
        elif any(abs(x - fx(y) - 1) < 1 for fx in folds): k = min(3, k + 1)
        a[y, x] = hx(CLOTH[k])
    for y, x in zip(ys, xs):                                                     # (su borde, en un tono de la tela: nada negro)
        if any(not (0 <= y + dy < H and 0 <= x + dx < W and m[y + dy, x + dx]) for dy, dx in ((1, 0), (0, 1), (0, -1))): a[y, x] = hx(EDGE) if y > y0 + 2 else a[y, x]
    return Image.fromarray(a)

def shadow_on_snow(w, h):                                                        # la sombra del pino y de la tela posada (ovalo de borde suave)
    m = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(m)
    d.ellipse((0, 0, w - 1, h - 1), fill=(60, 72, 96, 60)); d.ellipse((2, 1, w - 3, h - 2), fill=(60, 72, 96, 95))
    return m

def render():
    """el pino con su paracaidas (RGBA, CW x CH), su sombra y donde va el pino en el lienzo"""
    p = Image.fromarray(sprite()); px, py = (CW - p.width) // 2, CH - p.height; cx = px + p.width // 2
    im = Image.new("RGBA", (CW, CH), (0, 0, 0, 0)); im.alpha_composite(p, (px, py))
    m = Image.new("L", (CW, CH), 0); md = ImageDraw.Draw(m)
    md.polygon([(cx - 4, py + 2), (cx - 1, py - 1), (cx + 2, py - 1), (cx + 6, py + 1), (cx + 16, py + 10), (cx + 20, py + 26), (cx + 21, py + 40),
                (cx + 24, CH - 4), (cx + 25, CH - 2), (cx + 7, CH - 2), (cx + 9, CH - 4), (cx + 10, py + 34), (cx + 8, py + 18), (cx + 1, py + 9)], fill=255)
    folds = [lambda y, k=k: cx + 6 + k + (y - py) * 0.22 for k in (2, 7, 11)]
    im = Image.composite(shade(im, m, folds), im, m); d = ImageDraw.Draw(im)
    for k in range(3): d.line([(cx - 4 + k * 3, py + 6), (cx - 10 + k * 2, py + 24), (cx - 8 + k * 4, CH - 2)], fill=hx(CORD))   # las cuerdas
    return im, shadow_on_snow(p.width + 20, 8), (px, py)

def parachute(F, x, y):
    im, sh, (px, py) = render(); X0, Y1 = x * A + A - CW // 2, (y + 1) * A    # (el pino, centrado en sus dos casillas, como pino.pine)
    g = Image.fromarray(F.G).convert("RGBA"); _paste(g, sh, X0 + px - 3, Y1 - 6); F.G[:] = np.asarray(g)[..., :3]   # (su sombra, en el suelo)
    _paste(F.obj, im, X0, Y1 - CH)
    F.blocked |= {(x, y), (x + 1, y), (x + 2, y)}; F.high |= {(x + i, y - k) for i in (0, 1, 2) for k in (1, 2)}   # (como pino.pine: su base,
    #                                                                               tronco y tela, sin paso; por detras se pasa, tapado por su copa)

if __name__ == "__main__":
    im, sh, (px, py) = render()
    g = Image.fromarray(np.tile(SNOW, (2, 2, 1))[:96, :96]).convert("RGBA")
    ox, oy = (96 - CW) // 2, 96 - 8 - CH
    g.alpha_composite(sh, (ox + px - 3, oy + CH - 6)); g.alpha_composite(im, (ox, oy))
    g.resize((g.width * 4, g.height * 4), Image.NEAREST).save("work/capturas/paracaidas.png"); print("paracaidas", g.size)
