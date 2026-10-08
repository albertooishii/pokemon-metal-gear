#!/usr/bin/env python3
"""Animacion de gatear hacia la camara a partir de UNA sola pose (la cabeza no cambia entre fotogramas): se mueven
solo los brazos 1 px (zona izquierda/derecha por debajo de la cabeza), alternando: base, brazo izq. adelante,
base, brazo der. adelante. Uso: from crawl_anim import frames4"""
import numpy as np
from PIL import Image

def shift_region(a, x0, x1, y0, dy):
    """Desplaza dy pixeles en vertical la zona [y0:, x0:x1] (lo que sale del lienzo se pierde)"""
    out = a.copy(); reg = a[y0:, x0:x1].copy(); out[y0:, x0:x1] = 0
    moved = np.roll(reg, dy, axis=0)
    if dy > 0: moved[:dy] = 0
    elif dy < 0: moved[dy:] = 0
    m = moved[..., 3] > 0; tgt = out[y0:, x0:x1]; tgt[m] = moved[m]; out[y0:, x0:x1] = tgt
    return out

def frames4(base):
    a = np.asarray(base.convert("RGBA")); ys, xs = np.where(a[..., 3] > 0)
    w = xs.max() - xs.min() + 1; cx = (xs.min() + xs.max()) // 2
    y0 = ys.min() + (ys.max() - ys.min()) // 2                  # brazos: mitad inferior (lo mas cercano a la camara)
    side = max(4, w // 3)
    left = shift_region(shift_region(a, 0, cx - side // 2, y0, 1), cx + side // 2 + 1, 32, y0, -1)
    right = shift_region(shift_region(a, cx + side // 2 + 1, 32, y0, 1), 0, cx - side // 2, y0, -1)
    return [base, Image.fromarray(left), base, Image.fromarray(right)]
