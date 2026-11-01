#!/usr/bin/env python3
"""Pieza fija en los pasos de espaldas de un charset (fila 4 de la hoja): Gemini dibuja cada paso aparte y algo de la espalda cambia o
desaparece (a Snake, en los pasos 1 y 3, el azul de la cinta le tapaba la mochila). La pieza del quieto (paso 0; rectangulo x0 y0 x1 y1 en
px de arte de su fotograma de 32, con su contorno: tapa lo que quedaba de la de cada paso) se pega en los pasos 1 y 3 en el mismo sitio,
sin tocar el resto: los brazos y los pies de cada paso, tal cual.
Uso: back_piece.py charset.png x0 y0 x1 y1 [salida.png] (por defecto encima). Snake: back_piece.py snake_walk.png 12 18 19 23"""
import sys
import numpy as np
from PIL import Image
C, ROW = 32, 3
src, (x0, y0, x1, y1) = sys.argv[1], map(int, sys.argv[2:6]); dst = sys.argv[6] if len(sys.argv) > 6 else src
full = np.asarray(Image.open(src).convert("RGBA")).copy(); F = 2 * C                # (fotogramas de 64: el arte, x2)
Y0, Y1, X0, X1 = 2 * y0, 2 * (y1 + 1), 2 * x0, 2 * (x1 + 1)
piece = full[ROW * F + Y0:ROW * F + Y1, X0:X1].copy()
for k in (1, 3): full[ROW * F + Y0:ROW * F + Y1, k * F + X0:k * F + X1] = piece
Image.fromarray(full).save(dst)
