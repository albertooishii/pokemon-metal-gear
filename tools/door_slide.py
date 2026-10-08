#!/usr/bin/env python3
"""Puerta corredera de los almacenes del Hangar (MGS1): una hoja de acero del tamano de Snake que se mete en el muro
hacia la derecha. Hoja de personaje de 4x4 fotogramas (64x64): fila abajo = cerrada, izquierda/derecha = abriendose,
arriba = abierta (como las puertas animadas de Essentials: door_enter(animated: true)).
Salida: work/blocks/door_slide.png. Uso: python3 tools/door_slide.py"""
from PIL import Image, ImageDraw
def hexc(h): h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (255,)
F = 32                                                                          # fotograma en pixeles de arte
HX0, HX1, HY0 = 9, 23, 5                                                        # hueco de la puerta dentro del fotograma (1 casilla de ancho)
def leaf(off):
    im = Image.new("RGBA", (F, F), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    x0 = HX0 + off
    if x0 >= HX1: return im
    def R(a, b, c, e, col): d.rectangle((max(a, HX0), b, min(c, HX1) - 1, e - 1), fill=hexc(col)) if min(c, HX1) > max(a, HX0) else None
    R(x0, HY0, x0 + 14, F, "#5d6b79")                                            # hoja
    R(x0, HY0, x0 + 2, F, "#8794a1"); R(x0 + 12, HY0, x0 + 14, F, "#3a454f")     # canto con luz / canto en sombra
    R(x0 + 3, HY0 + 3, x0 + 11, HY0 + 5, "#2a3137"); R(x0 + 4, HY0 + 3, x0 + 10, HY0 + 4, "#c25a4c")   # luz roja (cerrada)
    R(x0 + 3, HY0 + 8, x0 + 11, HY0 + 9, "#4b5763"); R(x0 + 3, HY0 + 16, x0 + 11, HY0 + 17, "#4b5763")  # paneles
    R(x0 + 3, HY0 + 12, x0 + 5, HY0 + 15, "#2f3740")                               # tirador
    R(x0, F - 2, x0 + 14, F, "#2f3740")
    return im
sheet = Image.new("RGBA", (F * 4, F * 4), (0, 0, 0, 0))
for row, off in enumerate((0, 5, 10, 14)):                                      # abajo, izquierda, derecha, arriba
    for col in range(4): sheet.alpha_composite(leaf(off), (col * F, row * F))
sheet.resize((F * 8, F * 8), Image.NEAREST).save("work/blocks/door_slide.png")
print("door_slide.png")
