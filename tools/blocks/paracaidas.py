#!/usr/bin/env python3
"""El paracaidas del campo nevado (MGS1: "Una gran mancha blanca, como una tela, esta colgando de uno de los arboles del exterior"; el de
Liquid, tras el Hind), enganchado en un pino nevado (pino.py). Tela blanca en tonos apagados (sin negro), con sus pliegues en sombra y sus
cuerdas. Variantes:
  A: echado sobre la copa, como una sabana, con el borde ondulado y las cuerdas colgando
  B: enganchado arriba y colgando por un lado hasta la nieve, como una cortina
  C: enganchado arriba y medio hinchado por el viento, mas ancho que el pino, con las cuerdas y el arnes en la nieve
Salida: work/capturas/paracaidas.png (las tres, en su pino, sobre la nieve). Uso: python3 tools/blocks/paracaidas.py"""
import sys
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, "tools/blocks"); sys.path.insert(0, "tools")
from pino import sprite, shadow
from nieve import SNOW

A = 16
CLOTH = ["#eef2f6", "#d8e0e8", "#b9c4d0", "#95a2b2"]                             # tela: con luz, media, en sombra y el pliegue hondo
EDGE, CORD = "#7d8a9a", "#9aa3ac"
hx = lambda h: tuple(int(h[i:i + 2], 16) for i in (1, 3, 5)) + (255,)

def shade(im, mask, folds, light_left=True):
    """pinta la tela de una mascara: con luz arriba a la izquierda, mas en sombra hacia abajo y a la derecha, y los pliegues (x de cada uno)"""
    a = np.array(im); m = np.array(mask) > 0; H, W = m.shape
    ys, xs = np.nonzero(m)
    if not len(ys): return im
    y0, y1, x0, x1 = ys.min(), ys.max(), xs.min(), xs.max()
    for y, x in zip(ys, xs):
        f = 0.55 * (y - y0) / max(1, y1 - y0) + 0.45 * ((x - x0) / max(1, x1 - x0) if light_left else 1 - (x - x0) / max(1, x1 - x0))
        k = 0 if f < 0.32 else 1 if f < 0.6 else 2
        if any(abs(x - fx(y)) < 1 for fx in folds): k = min(3, k + 2)           # (el pliegue: una raya mas oscura)
        elif any(abs(x - fx(y) - 1) < 1 for fx in folds): k = min(3, k + 1)
        a[y, x] = hx(CLOTH[k])
    for y, x in zip(ys, xs):                                                     # (su borde, en un tono de la tela: nada negro)
        if any(not (0 <= y + dy < H and 0 <= x + dx < W and m[y + dy, x + dx]) for dy, dx in ((1, 0), (0, 1), (0, -1))): a[y, x] = hx(EDGE) if y > y0 + 2 else a[y, x]
    return Image.fromarray(a)

def build(v):
    W, H = 64, 64                                                                # (el lienzo: el pino en medio, 2 casillas de margen)
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); p = Image.fromarray(sprite()); px, py = (W - p.width) // 2, H - p.height
    im.alpha_composite(p, (px, py)); d = ImageDraw.Draw(im)
    m = Image.new("L", (W, H), 0); md = ImageDraw.Draw(m)
    cx = px + p.width // 2
    if v == "A":                                                                 # sobre la copa: una sabana con el borde ondulado
        hem = [(cx - 18 + i * 3, py + 26 + (2 if i % 2 else 0)) for i in range(13)]
        md.polygon([(cx - 2, py + 1), (cx + 2, py + 1), (cx + 14, py + 12), (cx + 19, py + 24)] + hem[::-1] + [(cx - 19, py + 24), (cx - 13, py + 12)], fill=255)
        folds = [lambda y, k=k: cx + k * (y - py) / 26 for k in (-11, -4, 4, 11)]
        cloth = shade(im, m, folds); im = Image.composite(cloth, im, m)
        d = ImageDraw.Draw(im)
        for i, (hx_, hy_) in enumerate(hem[1::3]):                               # las cuerdas, flojas, hasta la nieve
            d.line([(hx_, hy_ + 1), (hx_ + (i - 2) * 2, hy_ + 10), (hx_ + (i - 2) * 3, py + p.height - 2)], fill=hx(CORD))
    elif v == "B":                                                               # colgando por un lado, como una cortina
        md.polygon([(cx - 4, py + 2), (cx + 6, py + 1), (cx + 16, py + 10), (cx + 20, py + 26), (cx + 21, py + 40), (cx + 23, py + p.height - 3),
                    (cx + 9, py + p.height - 2), (cx + 10, py + 34), (cx + 8, py + 18), (cx + 1, py + 9)], fill=255)
        folds = [lambda y, k=k: cx + 6 + k + (y - py) * 0.22 for k in (2, 7, 11)]
        cloth = shade(im, m, folds, light_left=True); im = Image.composite(cloth, im, m)
        d = ImageDraw.Draw(im)
        for k in range(3): d.line([(cx - 4 + k * 3, py + 6), (cx - 10 + k * 2, py + 24), (cx - 8 + k * 4, py + p.height - 2)], fill=hx(CORD))
    else:                                                                        # medio hinchado por el viento, con el arnes en la nieve
        md.ellipse((cx - 26, py - 4, cx + 26, py + 22), fill=255)
        md.rectangle((cx - 26, py + 9, cx + 26, py + 22), fill=0)
        hem = [(cx - 26 + i * 4, py + 9 + (3 if i % 2 else 0)) for i in range(14)]
        md.polygon([(cx - 26, py + 8)] + hem + [(cx + 26, py + 8)], fill=255)
        folds = [lambda y, k=k: cx + k * (1 + (y - py + 4) / 20) for k in (-16, -7, 3, 13)]
        cloth = shade(im, m, folds); im = Image.composite(cloth, im, m)
        d = ImageDraw.Draw(im); hx0, hy0 = cx + 14, py + p.height - 4
        for (ex, ey) in hem[::3]: d.line([(ex, ey + 2), ((ex + hx0) // 2, (ey + hy0) // 2 + 4), (hx0, hy0)], fill=hx(CORD))
        d.rectangle((hx0 - 3, hy0 - 2, hx0 + 4, hy0 + 1), fill=hx("#5d6650")); d.rectangle((hx0 - 3, hy0 - 2, hx0 + 4, hy0 - 2), fill=hx("#76806a"))   # el arnes
    return im, (px, py, p)

if __name__ == "__main__":
    tiles = []
    for v in "ABC":
        im, (px, py, p) = build(v)
        g = Image.fromarray(np.tile(SNOW, (3, 3, 1))[:96, :96]).convert("RGBA")
        ox, oy = (96 - im.width) // 2, 96 - 8 - im.height
        g.alpha_composite(shadow(p.width + 6, 7), (ox + px - 3, oy + py + p.height - 5)); g.alpha_composite(im, (ox, oy))
        tiles.append((v, g))
    sheet = Image.new("RGBA", (len(tiles) * 104, 110), (30, 30, 34, 255)); d = ImageDraw.Draw(sheet)
    for i, (v, g) in enumerate(tiles): sheet.alpha_composite(g, (i * 104, 14)); d.text((i * 104 + 3, 1), v, fill=(240, 240, 240))
    sheet = sheet.resize((sheet.width * 4, sheet.height * 4), Image.NEAREST); sheet.save("work/capturas/paracaidas.png"); print("paracaidas", sheet.size)
