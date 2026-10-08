#!/usr/bin/env python3
"""Limpia una hoja 4x4 recuperada con grid_sample.py: quita restos del fondo magenta (pixeles rosados del borde) y
pixeles sueltos lejos de la figura (sombras o motas), fotograma a fotograma. Uso: clean_sheet.py entrada.png salida.png"""
import sys
import numpy as np
from PIL import Image
from scipy import ndimage

def clean(a):
    r, g, b = a[..., 0].astype(int), a[..., 1].astype(int), a[..., 2].astype(int)
    pink = (r > 120) & (b > 80) & (g < r - 60) & (g < b - 40)                   # restos del magenta (rosa y morado)
    a[pink, 3] = 0
    m = a[..., 3] > 0
    lab, n = ndimage.label(m, structure=np.ones((3, 3)))
    if n > 1:
        sizes = ndimage.sum(m, lab, range(1, n + 1)); keep = 1 + int(np.argmax(sizes))
        main = ndimage.binary_dilation(lab == keep, iterations=2)
        for i in range(1, n + 1):
            if i != keep and (sizes[i - 1] < 4 and not (main & (lab == i)).any()): a[lab == i, 3] = 0
    return a

if __name__ == "__main__":
    src, dst = sys.argv[1:3]
    im = Image.open(src).convert("RGBA")
    if im.width % 4 or im.height % 4:                                            # grid_sample pierde el ultimo bloque (fondo): 127 -> 128
        pad = Image.new("RGBA", ((im.width + 3) // 4 * 4, (im.height + 3) // 4 * 4), (0, 0, 0, 0)); pad.paste(im, (0, 0)); im = pad
    a = np.asarray(im).copy(); H, W = a.shape[:2]; fh, fw = H // 4, W // 4
    for r in range(4):
        for c in range(4): a[r * fh:(r + 1) * fh, c * fw:(c + 1) * fw] = clean(a[r * fh:(r + 1) * fh, c * fw:(c + 1) * fw])
    Image.fromarray(a).save(dst)
