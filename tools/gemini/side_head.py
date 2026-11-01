#!/usr/bin/env python3
"""Cabeza fija en los pasos de lado de un charset (filas 2 y 3 de la hoja): Gemini dibuja cada paso aparte y la cabeza cambia un poco (a
Meryl se le iba el ojo un pixel adelante y atras al andar). Como en Pokemon Blanco/Negro, de lado la cabeza no cambia: la del quieto (paso
0) se copia en los otros tres, en su mismo sitio (las HEAD primeras filas de arte; por debajo, el cuerpo de cada paso).
Uso: side_head.py charset.png [salida.png] (por defecto encima); con --todas N, en las cuatro filas, el cuerpo del quieto hasta la fila N
de arte y el tercer paso, el quieto (Gemini cambia la cabeza y el tamano en cada paso: Liquid). Tambien como modulo: steady_head(imagen) (tools/meryl_ropa.py)"""
import sys
import numpy as np
from PIL import Image
HEAD = 16                                                                    # (filas de arte de un fotograma de 32: hasta la barbilla)

def steady_head(im, head=HEAD, rows=(1, 2), still=False):
    """rows: las filas que se arreglan (todas: 0-3); still: ademas, el tercer paso es el quieto (como en B/N: quieto, un pie, quieto,
    el otro pie) y de los pasos solo se usan las piernas (head: las filas de arte de arriba que se copian del quieto, p. ej. hasta la cintura)"""
    a = np.asarray(im.convert("RGBA")).copy(); fw, fh = a.shape[1] // 4, a.shape[0] // 4; h = head * fh // 32
    for r in rows:
        for k in (1, 2, 3):
            if still:                                                          # (Gemini mueve de lado todo el paso: se centra con el
                st = a[r * fh + h:(r + 1) * fh, 0:fw, 3] > 0                   #   quieto, por lo que queda debajo, para que las piernas
                f = a[r * fh:(r + 1) * fh, k * fw:(k + 1) * fw]                #   casen con el cuerpo)
                dx = max(range(-fw // 4, fw // 4 + 1), key=lambda d: ((np.roll(f[h:, :, 3] > 0, d, 1)) & st).sum())
                a[r * fh:(r + 1) * fh, k * fw:(k + 1) * fw] = np.roll(f, dx, 1)
            a[r * fh:r * fh + h, k * fw:(k + 1) * fw] = a[r * fh:r * fh + h, 0:fw]
        if still: a[r * fh:(r + 1) * fh, 2 * fw:3 * fw] = a[r * fh:(r + 1) * fh, 0:fw]
    return Image.fromarray(a)

if __name__ == "__main__":                                                     # side_head.py charset.png [salida.png] [--todas N]
    args = [x for x in sys.argv[1:] if not x.startswith("--")]
    if "--todas" in sys.argv:                                                  # (las cuatro filas, con el cuerpo hasta la fila N de arte)
        n = int(sys.argv[sys.argv.index("--todas") + 1]); args = [x for x in args if x != str(n)]
        steady_head(Image.open(args[0]), head=n, rows=(0, 1, 2, 3), still=True).save(args[1] if len(args) > 1 else args[0])
    else:
        steady_head(Image.open(args[0])).save(args[1] if len(args) > 1 else args[0])
