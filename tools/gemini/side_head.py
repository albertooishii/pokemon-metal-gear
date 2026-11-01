#!/usr/bin/env python3
"""Cabeza fija en los pasos de lado de un charset (filas 2 y 3 de la hoja): Gemini dibuja cada paso aparte y la cabeza cambia un poco (a
Meryl se le iba el ojo un pixel adelante y atras al andar). Como en Pokemon Blanco/Negro, de lado la cabeza no cambia: la del quieto (paso
0) se copia en los otros tres, en su mismo sitio (las HEAD primeras filas de arte; por debajo, el cuerpo de cada paso).
Uso: side_head.py charset.png [salida.png] (por defecto encima). Tambien como modulo: steady_head(imagen) (tools/meryl_ropa.py)"""
import sys
import numpy as np
from PIL import Image
HEAD = 16                                                                    # (filas de arte de un fotograma de 32: hasta la barbilla)

def steady_head(im, head=HEAD):
    a = np.asarray(im.convert("RGBA")).copy(); fw, fh = a.shape[1] // 4, a.shape[0] // 4; h = head * fh // 32
    for r in (1, 2):
        for k in (1, 2, 3): a[r * fh:r * fh + h, k * fw:(k + 1) * fw] = a[r * fh:r * fh + h, 0:fw]
    return Image.fromarray(a)

if __name__ == "__main__":
    steady_head(Image.open(sys.argv[1])).save(sys.argv[2] if len(sys.argv) > 2 else sys.argv[1])
