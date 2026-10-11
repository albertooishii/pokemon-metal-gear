"""Papelera de Pokemon Blanco/Negro (con papeles dentro; referencias/bw_tilesets), recoloreada de rojo al gris verdoso de
MGS (como los bidones), en px de arte (16x20: asoma por arriba de su casilla). La usan b1_blocks.py e interiors.py."""
import numpy as np
from PIL import Image

BIN_RAMP = [(147, 160, 143), (114, 126, 111), (100, 111, 97), (67, 75, 66), (58, 66, 57), (50, 57, 49), (43, 49, 42)]
BIN_RED = [(200, 72, 56), (152, 56, 48), (136, 48, 40), (72, 24, 16), (56, 16, 16), (40, 16, 8), (32, 8, 8)]   # rampa roja original

def bw_bin():
    src = np.asarray(Image.open("referencias/bw_tilesets/gen5_RriSFxo.png").convert("RGBA").crop((224, 14872, 256, 14912)))[::2, ::2].copy()   # (x2 -> arte)
    for red, new in zip(BIN_RED, BIN_RAMP):
        m = (src[..., :3] == red).all(-1) & (src[..., 3] == 255); src[m, :3] = new
    src[(src[..., 3] > 0) & (src[..., 3] < 255)] = 0                                 # (sin su sombra en diagonal: va la nuestra, debajo)
    return Image.fromarray(src, "RGBA")
