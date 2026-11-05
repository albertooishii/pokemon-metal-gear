#!/usr/bin/env python3
"""Snake haciendo rapel, de espaldas (poses de Gemini, work/gemini/rapel/poses_2.png, recuperadas con grid_sample.py): contra el muro, cogiendo
impulso y en el aire. Se quita la cuerda que dibujo Gemini (la pone el juego, de la barandilla a sus manos) y cada pose se coloca en
su lienzo de 32x32 de arte, con los pies en la fila 30. Salida: work/capturas/snake_rapel.png; --install: Graphics/Pictures/snake_rapel.png
(tres fotogramas seguidos, x2). Uso: python3 tools/snake_rapel.py [--install]"""
import sys
import numpy as np
from PIL import Image
from scipy import ndimage
SRC = "work/gemini/rapel/poses_2_px.png"
FOOT, HAIR = 30, 10
BACK = np.array(Image.open("game/Graphics/Characters/snake_walk.png").convert("RGBA").crop((0, 192, 64, 256)).resize((32, 32), Image.NEAREST))
def frames():
    a = np.array(Image.open(SRC).convert("RGBA")); H, W = a.shape[:2]; out = []
    for j, i in ((0, 0), (0, 1), (1, 0)):                                           # (la cuarta, de lado, se rompe al recuperarla: no se usa)
        cell = a[j * H // 2:(j + 1) * H // 2, i * W // 2:(i + 1) * W // 2].copy()
        lab, n = ndimage.label(cell[..., 3] > 0, np.ones((3, 3)))                       # solo la figura
        cell[lab != 1 + int(np.argmax(ndimage.sum(cell[..., 3] > 0, lab, range(1, n + 1))))] = 0
        solid = (cell[..., 3] > 0).sum(1)
        top = int(np.argmax(solid >= 8))                                                # donde empieza la cabeza
        if j == 0:                                                                      # sin la cuerda: el pelo, el del sprite aprobado (de espaldas)
            ys0, xs0 = np.where(cell[top:top + 9, :, 3] > 0); cx = (xs0.min() + xs0.max() + 1) // 2
            cell[:top + HAIR - 1] = 0
            bx = max(0, cx - 16)
            piece = BACK[1:HAIR + 1]
            for y in range(piece.shape[0]):
                for x in range(32):
                    if piece[y, x, 3] > 0: cell[top - 1 + y, bx + x] = piece[y, x]
        px = cell[..., :3].astype(int); stray = (cell[..., 3] > 0) & (px[..., 0] > px[..., 1] + 18) & (px[..., 2] > px[..., 1] + 18)   # (restos del fondo magenta)
        cell[stray] = (30, 26, 34, 255)
        ys, xs = np.where(cell[..., 3] > 0)
        y0 = max(ys.min(), ys.max() - 30)                                               # (lo que sobresale por arriba, fuera: 31 filas)
        fr = Image.new("RGBA", (32, 32), (0, 0, 0, 0)); piece = Image.fromarray(cell[y0:ys.max() + 1, xs.min():xs.max() + 1])
        fr.paste(piece, ((32 - piece.width) // 2, FOOT - piece.height + 1)); out.append(fr)
        print(f"pose {j},{i}: {piece.size}")
    return out
fs = frames()
sheet = Image.new("RGBA", (96, 32), (0, 0, 0, 0))
for k, f in enumerate(fs): sheet.paste(f, (k * 32, 0))
sheet = sheet.resize((192, 64), Image.NEAREST)
if "--install" in sys.argv: sheet.save("game/Graphics/Pictures/snake_rapel.png"); print("snake_rapel.png")
else:
    bg = Image.new("RGBA", (192, 64), (124, 134, 145, 255)); bg.alpha_composite(sheet); bg.resize((768, 256), Image.NEAREST).save("work/capturas/snake_rapel.png"); print("work/capturas/snake_rapel.png")
