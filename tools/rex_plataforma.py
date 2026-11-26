#!/usr/bin/env python3
"""La plataforma de REX del hangar (mapa 130) para su subida (MGRex.rise, rex.rb): recortada del dibujo del mapa
(work/blocks/hangar_rex_preview.png, de tools/blocks/hangar_rex_blocks.py) con su forma de octogono, y el foso que queda en su sitio
mientras sube (oscuro, con la boca un poco mas clara y la cara de dentro en sombra). No es arte nuevo: el mismo de las baldosas.
Uso: PYTHONPATH=tools/pilfix python3 tools/rex_plataforma.py [--install]
-> work/capturas/rex_plataforma.png y, con --install, Graphics/Pictures/rex_plataforma.png y rex_foso.png"""
import sys
import numpy as np
from PIL import Image, ImageDraw

A = 32
PLAT = (8, 9, 23, 17)                                                    # (como en hangar_rex_blocks.py: casillas x0, y0, x1, y1)
X0, Y0, X1, Y1 = PLAT[0] * A, PLAT[1] * A, (PLAT[2] + 1) * A, (PLAT[3] + 1) * A
C_ = 2 * A
M = 1                                                                    # (la ranura de alrededor, 1 px: va con la plataforma)

def octo(m=0):
    return [(X0 + C_ - m, Y0 - m), (X1 - C_ + m, Y0 - m), (X1 + m, Y0 + C_ - m), (X1 + m, Y1 - C_ + m), (X1 - C_ + m, Y1 + m),
            (X0 + C_ - m, Y1 + m), (X0 - m, Y1 - C_ + m), (X0 - m, Y0 + C_ - m)]

def mask(m=M):
    im = Image.new("L", (1024, 1024), 0); ImageDraw.Draw(im).polygon(octo(m), fill=255)
    return im.crop((X0 - M, Y0 - M, X1 + M, Y1 + M))

def plataforma():
    src = Image.open("work/blocks/hangar_rex_preview.png").convert("RGBA").crop((X0 - M, Y0 - M, X1 + M, Y1 + M))
    src.putalpha(mask())
    return src

def foso():
    w, h = X1 - X0 + 2 * M, Y1 - Y0 + 2 * M
    a = np.array(mask()) > 0
    yy = np.mgrid[0:h, 0:w][0]
    k = np.clip(yy / (h * 0.55), 0, 1)[..., None]                       # (la cara de dentro de arriba, en sombra; hacia abajo, aun mas
    g = (np.array([24, 30, 34]) * (1 - k) + np.array([9, 11, 13]) * k)  #   oscuro: el fondo del pozo)
    rgba = np.zeros((h, w, 4), np.uint8); rgba[..., :3] = g.astype(np.uint8); rgba[..., 3] = a * 255
    edge = a & ~(np.array(Image.fromarray((a * 255).astype(np.uint8)).resize((w - 8, h - 8)).resize((w, h))) > 0)   # (la boca)
    rgba[edge, :3] = (40, 48, 53)
    return Image.fromarray(rgba)

if __name__ == "__main__":
    p, f = plataforma(), foso()
    prev = Image.new("RGBA", (p.width * 2 + 16, p.height), (30, 30, 30, 255))
    prev.alpha_composite(p, (0, 0)); prev.alpha_composite(f, (p.width + 16, 0))
    prev.save("work/capturas/rex_plataforma.png")
    if "--install" in sys.argv:
        p.save("game/Graphics/Pictures/rex_plataforma.png"); f.save("game/Graphics/Pictures/rex_foso.png")
        print("-> Graphics/Pictures/rex_plataforma.png, rex_foso.png")
