#!/usr/bin/env python3
"""Puerta corredera de una salida lateral (Room.side_exit / Floor.side_exit con door=True: la de la sala de tortura, por la
que se va Wolf, y su reflejo, la puerta 6 del B1), en el muro de fuera, vista desde arriba: la hoja de acero (de las correderas
de los almacenes) de dos casillas que sube y se mete en el muro, y el piloto de encima, rojo cerrada y verde abierta. Fotograma de
1x3 casillas (el piloto en la de arriba): fila abajo = cerrada, izquierda/derecha = abriendose, arriba = abierta (OPEN_LEAF /
CLOSE_LEAF, evlib.rb). Salida: work/blocks/door_side.png y door_side_l.png, su reflejo para el muro izquierdo (las copian
tools/tortura.rb y tools/b1.rb). Uso: python3 tools/door_side.py"""
from PIL import Image, ImageDraw
def hexc(h): h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (255,)
A = 16; FW, FH = A, 3 * A                                                       # fotograma en pixeles de arte
def frame(h, on):                                                               # h: lo que queda de hoja a la vista
    im = Image.new("RGBA", (FW, FH), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    def R(x0, y0, x1, y1, c): d.rectangle((x0, y0, x1 - 1, y1 - 1), fill=hexc(c))
    R(5, A - 5, A - 4, A - 3, "#6fd0c4" if on else "#c25a4c")                    # piloto
    if h:
        R(3, A, A - 2, A + h, "#5d6b79"); R(3, A, 5, A + h, "#8794a1"); R(A - 4, A, A - 2, A + h, "#3a454f")   # hoja: cantos con luz y en sombra
        R(8, A, 9, A + h, "#4b5763"); R(3, A + h - 1, A - 2, A + h, "#2f3740")
    return im
sheet = Image.new("RGBA", (FW * 4, FH * 4), (0, 0, 0, 0))
for row, h in enumerate((2 * A, 21, 10, 0)):                                    # abajo, izquierda, derecha, arriba
    for col in range(4): sheet.alpha_composite(frame(h, row == 3), (col * FW, row * FH))
sheet = sheet.resize((sheet.width * 2, sheet.height * 2), Image.NEAREST); sheet.save("work/blocks/door_side.png")
sheet.transpose(Image.FLIP_LEFT_RIGHT).save("work/blocks/door_side_l.png")      # la del muro izquierdo (la puerta 6 del B1), su reflejo
print("door_side.png, door_side_l.png")
