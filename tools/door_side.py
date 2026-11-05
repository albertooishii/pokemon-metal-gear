#!/usr/bin/env python3
"""Puerta corredera de una salida lateral (Floor.side_exit: la puerta 6 de la sala de tortura, por la que se va Wolf, su reflejo en el
B1 y la del aseo), en el hueco de la pared, vista desde arriba: la hoja de acero (de las correderas de los almacenes) de dos casillas
que sube y se mete en el muro (en la mitad de fuera del hueco), y su panel en el muro de encima (como el de la puerta doble del ala),
con la pantallita roja cerrada y verde abierta, justo debajo de la placa del nivel (Room.plaque) y centrado con ella. Fotograma de 1x4
casillas (el panel, en las de arriba): fila abajo =
cerrada, izquierda/derecha = abriendose, arriba = abierta (OPEN_LEAF /
CLOSE_LEAF, evlib.rb). Salida: work/blocks/door_side.png y door_side_l.png, su reflejo para el muro izquierdo (las copian
tools/tortura.rb y tools/b1.rb). Uso: python3 tools/door_side.py"""
from PIL import Image, ImageDraw
def hexc(h): h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (255,)
A = 16; FW, FH = A, 4 * A                                                       # fotograma en pixeles de arte
def frame(h, on):                                                               # h: lo que queda de hoja a la vista
    im = Image.new("RGBA", (FW, FH), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    def R(x0, y0, x1, y1, c): d.rectangle((x0, y0, x1 - 1, y1 - 1), fill=hexc(c))
    PY = A - 4                                                                  # panel, bajo la placa (la de la casilla de arriba: Y + 1..Y + 10),
    R(4, PY, 12, PY + 12, "#26323e"); R(5, PY + 2, 11, PY + 5, "#6fd0c4" if on else "#c25a4c")   #   de su mismo centro (tambien en el
    R(5, PY + 7, 11, PY + 8, "#4f5b63")                                                          #   reflejo)
    if h:                                                                       # la hoja, en la mitad de fuera del hueco (en la de dentro,
        Y = 2 * A                                                               #   el umbral y medio felpudo): cantos con luz y en sombra
        R(8, Y, A, Y + h, "#5d6b79"); R(8, Y, 10, Y + h, "#8794a1"); R(A - 1, Y, A, Y + h, "#3a454f")
        R(8, Y + h - 1, A, Y + h, "#2f3740")
    return im
sheet = Image.new("RGBA", (FW * 4, FH * 4), (0, 0, 0, 0))
for row, h in enumerate((2 * A, 21, 10, 0)):                                    # abajo, izquierda, derecha, arriba
    for col in range(4): sheet.alpha_composite(frame(h, row == 3), (col * FW, row * FH))
sheet = sheet.resize((sheet.width * 2, sheet.height * 2), Image.NEAREST); sheet.save("work/blocks/door_side.png")
sheet.transpose(Image.FLIP_LEFT_RIGHT).save("work/blocks/door_side_l.png")      # la del muro izquierdo (la puerta 6 del B1), su reflejo
print("door_side.png, door_side_l.png")
