#!/usr/bin/env python3
"""Agua estancada de los conductos: el autotile animado del Muelle (Dock water, 8 fotogramas) con la paleta oscura y
verdosa de agua parada. Salida: work/blocks/Duct water.png (el builder la copia a Graphics/Autotiles).
Uso: python3 tools/duct_water.py"""
from PIL import Image
PAL = {(45, 116, 131): (44, 74, 72), (22, 65, 77): (22, 38, 39), (36, 96, 111): (34, 58, 58),
       (121, 201, 207): (104, 150, 140), (200, 242, 242): (170, 202, 190), (90, 170, 179): (72, 112, 106)}
im = Image.open("game/Graphics/Autotiles/Dock water.png").convert("RGBA")
px = im.load()
for y in range(im.height):
    for x in range(im.width):
        r, g, b, a = px[x, y]
        if (r, g, b) in PAL: px[x, y] = PAL[(r, g, b)] + (a,)
im.save("work/blocks/Duct water.png")
print("Duct water:", im.size)
