#!/usr/bin/env python3
"""Las marcas pintadas que Gemini pone en amarillo en un suelo azulado, al gris claro de las de la plataforma del montacargas (tools/blocks/
montacargas.py: sus marcas no llevan amarillo): lo que tiene menos azul que rojo y verde, a ese gris con su misma luz. Sobre la imagen.
Uso: python3 tools/battle/marcas_gris.py imagen.png [margen]   (la cambia; margen: 8 en la de Gemini, 3 en el arte ya reducido)"""
import sys
import numpy as np
from PIL import Image

def grey_paint(im, margin=8):
    a = np.asarray(im.convert("RGB")).astype(float); r, g, b = a[..., 0], a[..., 1], a[..., 2]
    paint = (r > b + margin) & (g > b + margin)
    lum = 0.3 * r + 0.59 * g + 0.11 * b
    a[paint] = np.clip((np.array([159, 180, 189]) * np.clip(lum / 150, 0.45, 1.15)[..., None])[paint], 0, 255)
    return Image.fromarray(a.astype(np.uint8))

if __name__ == "__main__":
    src = sys.argv[1]; grey_paint(Image.open(src), int(sys.argv[2]) if len(sys.argv) > 2 else 8).save(src)
