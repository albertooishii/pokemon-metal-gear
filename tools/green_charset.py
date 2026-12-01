#!/usr/bin/env python3
"""El charset de Verde (Green, de Let's Go) para las VR Missions: la hoja de Zender1752 (DeviantArt, referencias/pokemon_let_s_go_green_
overworld_sprite_by_zender1752_df4rzpv.png, aportada por el autor), tal cual, solo recolocada: su hoja de 3x4 a escala 1 (la pequena de la
izquierda de la imagen, sobre fondo verde) a un charset de 4x4 a x2 como los demas (Characters/trainer_VR_*.png): las filas, de frente,
izquierda, derecha y espaldas, y en cada una quieto, paso, quieto, paso; con los pies en la ultima fila de su fotograma.
Salida: work/capturas/green_charset.png (con el de Hoja al lado); --install: Graphics/Characters/trainer_VR_VERDE.png.
Uso: python3 tools/green_charset.py [--install]"""
import sys
import numpy as np
from PIL import Image

SRC = "referencias/pokemon_let_s_go_green_overworld_sprite_by_zender1752_df4rzpv.png"
BG = [(88, 144, 88), (52, 86, 52)]                                              # (el fondo de la imagen)
COLS = [16, 47, 77]                                                             # (el centro de cada columna: quieto, paso, paso)
ROW_Y = [(3, 29), (34, 61), (63, 91), (93, 121)]                                # (de la cabeza a los pies de cada fila: espaldas, frente, izquierda,
#                                                                                  derecha; se recorta solo eso, que las filas estan a menos de 32 px)
ROWS = [1, 2, 3, 0]                                                             # (las del charset: frente, izquierda, derecha, espaldas)
STEPS = [0, 1, 0, 2]                                                            # (quieto, paso, quieto, paso)

a = np.asarray(Image.open(SRC).convert("RGBA")).copy()
for c in BG: a[(a[..., :3] == c).all(2), 3] = 0
src = Image.fromarray(a[:130, :100])                                            # (la hoja pequena, la de escala 1)
out = Image.new("RGBA", (128, 128))
for r, sr in enumerate(ROWS):
    for c, sc in enumerate(STEPS):
        x0, (y0, y1) = COLS[sc] - 16, ROW_Y[sr]
        out.alpha_composite(src.crop((x0, y0, x0 + 32, y1 + 1)), (c * 32, r * 32 + 32 - (y1 + 1 - y0)))   # (los pies, abajo)
big = out.resize((256, 256), Image.NEAREST)
if __name__ == "__main__":
    hoja = Image.open("game/Graphics/Characters/trainer_VR_VERDE.png").convert("RGBA")
    view = Image.new("RGBA", (256 * 2 + 16, 256), (110, 130, 150, 255)); view.alpha_composite(hoja, (0, 0)); view.alpha_composite(big, (272, 0))
    view.save("work/capturas/green_charset.png")
    if "--install" in sys.argv:
        big.save("game/Graphics/Characters/trainer_VR_VERDE.png"); print("instalado")
