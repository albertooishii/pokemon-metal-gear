#!/usr/bin/env python3
"""Paso de espaldas de un charset cuyos pasos de Gemini deforman el cuerpo (p. ej. Snake: en los pasos 1 y 3 la mochila baja, encoge o
la tapa el azul de la cinta) -> pasos a partir de los quietos: el paso 1, el quieto 0 con la pierna derecha levantada (sube LIFT px de
arte); el 3, el quieto 2 con la izquierda. Como en Pokemon Blanco/Negro, el cuerpo no se mueve y solo cambian los pies.
Uso: back_walk.py charset.png [salida.png] (fila 4 de la hoja, la de espaldas; la salida, por defecto encima)"""
import sys
import numpy as np
from PIL import Image
LIFT = 2
C, ROW = 32, 3
src = sys.argv[1]; dst = sys.argv[2] if len(sys.argv) > 2 else src
a = np.asarray(Image.open(src).convert("RGBA").resize((128, 128), Image.NEAREST)).copy()
def frame(k): return a[ROW * C:(ROW + 1) * C, k * C:(k + 1) * C]
def step(base, right):
    f = base.copy(); al = f[..., 3] > 0
    rows = np.nonzero(al.any(1))[0]; feet = rows.max()                          # (la ultima fila: las suelas)
    gap = [x for x in range(C) if not al[feet - 2:feet + 1, x].any()]             # (el hueco entre las botas)
    xs = np.nonzero(al[feet - 2:feet + 1].any(0))[0]
    mid = [x for x in gap if xs.min() < x < xs.max()]; mid = (min(mid) + max(mid) + 1) // 2
    top = feet - 3                                                               # (la pierna: las 4 ultimas filas)
    cols = slice(mid, C) if right else slice(0, mid)
    leg = base[top:feet + 1, cols].copy()
    f[top:feet + 1, cols] = 0
    f[top - LIFT:feet + 1 - LIFT, cols] = np.where(leg[..., 3:] > 0, leg, f[top - LIFT:feet + 1 - LIFT, cols])
    f[top - LIFT:top, cols] = np.where(leg[:LIFT, :, 3:] > 0, leg[:LIFT], base[top - LIFT:top, cols])   # (por encima, la cadera de antes donde la pierna no llega)
    return f
s1, s3 = step(frame(0), True), step(frame(2), False)
out = np.asarray(Image.open(src).convert("RGBA")).copy()                       # (el resto de la hoja, tal cual)
for k, f in ((1, s1), (3, s3)): out[ROW * 2 * C:(ROW + 1) * 2 * C, k * 2 * C:(k + 1) * 2 * C] = f.repeat(2, 0).repeat(2, 1)
Image.fromarray(out).save(dst)
