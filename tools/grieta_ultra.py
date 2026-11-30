#!/usr/bin/env python3
"""La grieta del ultraespacio (posjuego, los ultraentes: el autor; la B1 elegida, work/planos/grieta_ultra_plano.py): como la grieta al corazon
del volcan del crater (tools/blocks/crater_blocks.py), una raja de arriba abajo, ancha al pie, pero abierta al espacio: azul oscuro con dos
estrellas, el borde de dentro y el halo en violeta (en la pared y en el suelo de delante). Es un evento (aparece al acabar el juego y se
cierra al capturar a su ultraente: MGUltra, ultra.rb): su dibujo, con fondo transparente, se pone contra una pared o una roca con los pies
en la casilla de delante. Charset de 4x4 (32x48 pixeles de arte por fotograma, a x2): cuatro fotogramas con el halo latiendo.
Salida: work/capturas/grieta_ultra.png; --install: Graphics/Characters/grieta_ultra.png.
Uso: PYTHONPATH=tools/pilfix python3 tools/grieta_ultra.py [--install]"""
import sys
import numpy as np
from PIL import Image

FW, FH = 32, 48
hexc = lambda h: np.array([int(h.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4)], float)
EDGE, HOLE, CORE = hexc("#141a2e"), hexc("#060a18"), (hexc("#0e1c52"), hexc("#2c4ea8"))
RIM_L, RIM_R, GLOW = hexc("#6a52d8"), hexc("#4a3aa8"), hexc("#8a66ff")
FT, FB, GX = 14, 40, FW // 2                                           # (la raja: de la fila 14 a la 40, los pies en la 47)


def frame(k):
    rgb = np.zeros((FH, FW, 3)); a = np.zeros((FH, FW))
    yy, xx = np.mgrid[0:FH, 0:FW]
    g = np.exp(-(((xx - GX) / 9.0) ** 2 + ((yy - FB) / 10.0) ** 2)) * (0.5 + 0.08 * np.sin(k * np.pi / 2))   # el halo, que late,
    g *= np.clip(1 - (np.abs(xx - GX + 0.5) / (FW / 2)) ** 3, 0, 1) * np.clip((FH - 1 - yy) / 4.0, 0, 1)   #   apagado antes del borde del
    #                                                                                                       dibujo (sin recuadro)
    rgb[:] = GLOW; a[:] = g
    for Y in range(FT, FB + 1):
        u = (Y - FT) / (FB - FT); c = GX + int(2.5 * np.sin(Y / 4.0)); w = 1 + int(5 * u ** 1.5)
        rgb[Y, c - w - 1:c + w + 2] = EDGE; a[Y, c - w - 1:c + w + 2] = 1
        rgb[Y, c - w:c + w + 1] = HOLE
        if w > 1:
            rgb[Y, c - w + 1:c + w] = CORE[0] * (1 - u) + CORE[1] * u
            rgb[Y, c - w + 1] = RIM_L; rgb[Y, c + w - 1] = RIM_R
        if Y == FT + 13: rgb[Y, c - 1] = hexc("#fff6d8")              # (las dos estrellas)
        if Y == FT + 21: rgb[Y, c + 1] = hexc("#b8d4ff")
    return Image.fromarray(np.dstack([rgb.clip(0, 255), (a.clip(0, 1) * 255)]).astype(np.uint8), "RGBA")


if __name__ == "__main__":
    frames = [frame(k).resize((FW * 2, FH * 2), Image.NEAREST) for k in range(4)]
    sheet = Image.new("RGBA", (FW * 2 * 4, FH * 2 * 4), (0, 0, 0, 0))
    for r in range(4):
        for c in range(4): sheet.alpha_composite(frames[c], (c * FW * 2, r * FH * 2))
    view = Image.new("RGBA", (FW * 2 * 4 + 30, FH * 2 + 20), (70, 66, 80, 255))
    for c in range(4): view.alpha_composite(frames[c], (10 + c * (FW * 2 + 5), 10))
    view.save("work/capturas/grieta_ultra.png")
    if "--install" in sys.argv: sheet.save("game/Graphics/Characters/grieta_ultra.png"); print("grieta_ultra.png instalada")
