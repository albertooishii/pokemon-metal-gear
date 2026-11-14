#!/usr/bin/env python3
"""Pino nevado (el campo nevado, MGS1; la variante A, aprobada el 15-nov-2026), adaptado del pino suelto de Blanco/Negro (tileset gen5 de referencias/bw_tilesets: el de 2x3
casillas, sin sombra; a escala de arte, un pixel de cada 2x2): la nieve, en lo de arriba de cada capa de ramas (los tonos con luz del
pino), y su sombra en la nieve, justo debajo (gris azulado, de borde suave). Variantes:
  A: nieve ligera (1 px encima de cada capa)        B: nevado (2 px)
  C: muy nevado (3 px)                               D: B, con el verde mas apagado (los colores de MGS)
  E: alto (D, con una capa mas: como los pinos altos de MGS1)
pine(F, x, y): un pino en un mapa de bloques (sotano.Floor), con el tronco en la casilla de abajo a la izquierda (x, y): ocupa x..x+1 y las
filas y-2..y; se bloquea su fila de abajo y lo de arriba tapa a quien pasa por detras (F.high); su sombra, en el suelo (F.G).
Uso: python3 tools/blocks/pino.py -> work/capturas/pinos_nevados.png (las cinco variantes, sobre la nieve)"""
import sys
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, "tools/blocks"); sys.path.insert(0, "tools")
from nieve import SNOW
from functools import lru_cache

A = 16
SRC = ("referencias/bw_tilesets/gen5_Cmm6Jjn.png", (128, 9600 + 384, 192, 9600 + 512))   # el pino pequeno, sin sombra (a x2)
SNOW_C = [(238, 244, 248), (214, 226, 236), (186, 202, 218)]                             # nieve: con luz, media y en sombra
lum = lambda c: 0.299 * c[0] + 0.587 * c[1] + 0.114 * c[2]

def base():
    im = Image.open(SRC[0]).convert("RGBA").crop(SRC[1])
    a = np.array(im)[::2, ::2].copy()                                                   # (a escala de arte)
    a[a[..., 3] < 255] = 0                                                              # (sin la sombra de B/N: va la nuestra)
    ys, xs = np.nonzero(a[..., 3]); return a[ys.min():ys.max() + 1, xs.min():xs.max() + 1]

def green(px):                                                                          # lo verde del pino (no el tronco gris)
    r, g, b = int(px[0]), int(px[1]), int(px[2])
    return px[3] > 0 and g > r + 20

def snowy(a, depth=2, muted=False):
    """la nieve, encima de cada capa de ramas: en cada columna, donde empieza lo de arriba de una capa (donde el tono se aclara de golpe
    respecto al de encima, o arriba no hay nada), depth pixeles: el de arriba, con luz; los de debajo, a media luz"""
    out = a.copy(); H, W = a.shape[:2]
    if muted:                                                                            # (apagado: menos saturado y algo mas oscuro)
        for y in range(H):
            for x in range(W):
                if green(a[y, x]): g = lum(a[y, x]) * 0.92; out[y, x, :3] = [int(c * 0.55 + g * 0.45) for c in a[y, x, :3]]
    for y in range(H):
        for x in range(W):
            if not green(a[y, x]) or lum(a[y, x]) < 77: continue                      # (no en el borde mas oscuro de cada capa)
            if lum(a[y, x]) >= 121: out[y, x, :3] = SNOW_C[0]; continue                  # (la punta, con luz: nevada entera)
            up = a[y - 1, x] if y else None
            if not (up is None or up[3] == 0 or (green(up) and lum(up) < lum(a[y, x]) - 6)): continue   # (donde empieza lo de arriba de una capa)
            for k in range(depth):
                if y + k < H and green(a[y + k, x]): out[y + k, x, :3] = SNOW_C[0] if k == 0 else SNOW_C[1 if k < depth - 1 or depth == 2 else 2]
    return out

def taller(a):                                                                          # una capa mas: repite la tercera (filas 17-25)
    return np.concatenate([a[:26], a[17:26], a[26:]], axis=0)

def shadow(w, h):                                                                       # su sombra en la nieve (ovalo de borde suave)
    m = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(m)
    d.ellipse((0, 0, w - 1, h - 1), fill=(60, 72, 96, 60)); d.ellipse((2, 1, w - 3, h - 2), fill=(60, 72, 96, 95))
    return m

def tree_on_snow(a, tiles_w=4, tiles_h=None):
    th = tiles_h or (a.shape[0] // A + 2)
    g = Image.fromarray(np.tile(SNOW, (th * A // SNOW.shape[0] + 1, tiles_w * A // SNOW.shape[1] + 1, 1))[:th * A, :tiles_w * A]).convert("RGBA")
    t = Image.fromarray(a); x = (g.width - t.width) // 2; y = g.height - A // 2 - t.height
    g.alpha_composite(shadow(t.width + 6, 7), (x - 3, y + t.height - 5)); g.alpha_composite(t, (x, y))
    return g

@lru_cache(None)
def sprite():                                                                           # el aprobado: la variante A (nieve ligera)
    return snowy(base(), 1)

def _paste(dst, src, X, Y):                                                            # (recortado al mapa: los del borde se salen)
    x0, y0 = max(0, -X), max(0, -Y); x1, y1 = min(src.width, dst.width - X), min(src.height, dst.height - Y)
    if x1 > x0 and y1 > y0: dst.alpha_composite(src.crop((x0, y0, x1, y1)), (X + x0, Y + y0))

def pine(F, x, y):
    a = sprite(); h, w = a.shape[:2]
    X0, Y1 = x * A + (2 * A - w) // 2, (y + 1) * A
    _paste(F.obj, Image.fromarray(a), X0, Y1 - h)
    g = Image.fromarray(F.G).convert("RGBA"); _paste(g, shadow(w + 6, 7), X0 - 3, Y1 - 5)   # (su sombra, mezclada en el suelo: sin prioridad)
    F.G[:] = np.asarray(g)[..., :3]
    F.blocked |= {(x, y), (x + 1, y)}; F.high |= {(x + i, y - k) for i in (0, 1) for k in (1, 2)}

if __name__ == "__main__":
    a = base(); hi = sorted({lum(p) for row in a for p in row if green(p)})
    l1, l2 = hi[-2], hi[-4]                                                             # (los dos tonos con mas luz; y los cuatro)
    V = [("A", snowy(a, 1)), ("B", snowy(a, 2)), ("C", snowy(a, 3)), ("D", snowy(a, 2, muted=True)), ("E", snowy(taller(a), 2, muted=True))]
    tiles = [tree_on_snow(v, 4, 6) for _, v in V]
    sheet = Image.new("RGBA", (sum(t.width + 8 for t in tiles), tiles[0].height + 14), (30, 30, 34, 255)); d = ImageDraw.Draw(sheet)
    x = 0
    for (n, _), t in zip(V, tiles): sheet.alpha_composite(t, (x, 14)); d.text((x + 2, 1), n, fill=(240, 240, 240)); x += t.width + 8
    sheet = sheet.resize((sheet.width * 4, sheet.height * 4), Image.NEAREST)
    sheet.save("work/capturas/pinos_nevados.png"); print("pinos_nevados", sheet.size, "tonos", [round(h) for h in hi])
