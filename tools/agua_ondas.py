#!/usr/bin/env python3
"""Las ondas del agua a los pies (Klein Water Bubbles del kit Essentials-BW: Pictures/water.png, 3 fotogramas de 23x23) en los colores de
nuestra agua y a x2: las pinta charcos.rb (MGRipple) bajo quien esta en el agua del Muelle, en un charco o en el agua de los conductos.
Salida: game/Graphics/Pictures/water_ripple.png. Uso: python3 tools/agua_ondas.py"""
from PIL import Image
PAL = {(232, 232, 208): (206, 220, 224), (96, 184, 208): (84, 140, 158), (56, 120, 168): (44, 86, 104), (144, 192, 208): (140, 178, 188),
       (112, 176, 208): (104, 156, 172), (176, 208, 208): (170, 196, 202), (96, 168, 208): (80, 134, 152), (200, 216, 216): (190, 208, 212)}
k = Image.open("referencias/essentials_bw/repo/Graphics/Pictures/water.png").convert("RGBA"); px = k.load()
for y in range(k.height):
    for x in range(k.width):
        c = px[x, y]
        if c[3]: px[x, y] = PAL.get(c[:3], c[:3]) + (c[3],)
k.resize((k.width * 2, k.height * 2), Image.NEAREST).save("game/Graphics/Pictures/water_ripple.png"); print("ondas listas")
