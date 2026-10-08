#!/usr/bin/env python3
"""Puerta del almacen del Helipuerto animada como las de Essentials (charset 4x4: cada fila es una fase de apertura,
de cerrada a abierta; se usan girando el evento). Una casilla de ancho y la altura de Snake, hoja de contenedor con
costillas que se abre hacia dentro. Uso: python3 tools/blocks/door_store.py [salida]   (por defecto work/blocks/door_store.png)"""
import sys
from PIL import Image, ImageDraw
A = 16; FW, FH = 16, 32                                    # fotograma de arte (x2 en el juego): 1 casilla de ancho, 2 de alto
def hexc(h): h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (255,)
HOLE_TOP = FH - 25                                         # mismo hueco que el dibujado en el tileset
def frame(stage):                                          # la hoja gira hacia dentro sobre la bisagra de la izquierda: su canto
    im = Image.new("RGBA", (FW, FH), (0, 0, 0, 0)); d = ImageDraw.Draw(im)   # libre se va hacia el fondo (sube en pantalla)
    R = lambda x0, y0, x1, y1, c: d.rectangle((x0, y0, x1 - 1, y1 - 1), fill=hexc(c))
    R(1, HOLE_TOP, FW - 1, FH, "#10141a"); R(1, HOLE_TOP, FW - 1, HOLE_TOP + 4, "#1d232b")      # interior en sombra
    if stage < 3: R(1, FH - 3, FW - 1, FH - 1, "#262c33")                                      # suelo del interior que se descubre
    x0, ybot = 1, FH                                                                        # hasta abajo del todo
    w, rise, col, rib = [(14, 0, "#5b6862", "#4c5852"), (10, 3, "#4d5953", "#414c47"), (6, 6, "#3f4944", "#363f3a"), (2, 8, "#333c37", "#2c3430")][stage]
    leaf = Image.new("RGBA", (FW, FH), (0, 0, 0, 0)); ld = ImageDraw.Draw(leaf)
    poly = [(x0, HOLE_TOP), (x0 + w, HOLE_TOP - rise), (x0 + w, ybot - rise), (x0, ybot)]     # trapecio en perspectiva
    ld.polygon(poly, fill=hexc(col))
    for k in range(2, w, 2):                                                                    # costillas (siguen la perspectiva)
        r = rise * k / max(1, w); ld.line((x0 + k, HOLE_TOP - r + 1, x0 + k, ybot - r - 1), fill=hexc(rib))
    ld.line((x0, HOLE_TOP, x0 + w, HOLE_TOP - rise), fill=hexc("#7d8a84"))                     # canto de arriba con luz
    ld.line((x0 + w, HOLE_TOP - rise, x0 + w, ybot - rise), fill=hexc("#2a322e"))               # canto libre
    if stage == 0: ld.rectangle((x0 + w - 4, HOLE_TOP + 11, x0 + w - 3, HOLE_TOP + 13), fill=hexc("#a3aea9"))   # tirador
    m = Image.new("L", (FW, FH), 0); ImageDraw.Draw(m).rectangle((1, HOLE_TOP, FW - 2, FH - 1), fill=255)   # el dintel tapa lo que sube
    im.paste(leaf, (0, 0), Image.composite(leaf, Image.new("RGBA", (FW, FH)), m).getchannel("A"))
    return im
sheet = Image.new("RGBA", (FW * 4, FH * 4), (0, 0, 0, 0))
for row in range(4):
    for col in range(4): sheet.alpha_composite(frame(row), (col * FW, row * FH))
out = sys.argv[1] if len(sys.argv) > 1 else "work/blocks/door_store.png"
sheet.resize((sheet.width * 2, sheet.height * 2), Image.NEAREST).save(out)
print("puerta del almacen:", out)
