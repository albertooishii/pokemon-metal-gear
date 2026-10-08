#!/usr/bin/env python3
"""Sombra del VOA (vehiculo de operacion acuatica) posado en el fondo del agua honda del muelle, a partir del
grafico de la intro (intro_sdv.png). Charset de 4x4 fotogramas iguales de 128x64. Salida: Characters/voa_shadow.png"""
from PIL import Image
from PIL import ImageOps
sdv = ImageOps.mirror(Image.open("game/Graphics/Pictures/intro_sdv.png").convert("RGBA"))   # mira a la derecha, como llega en la intro
sdv = sdv.resize((min(120, sdv.width * 3 // 2), min(120, sdv.width * 3 // 2) * sdv.height // sdv.width), Image.NEAREST)   # cabe en el fotograma de 128
px = sdv.load()
for y in range(sdv.height):
    for x in range(sdv.width):
        r, g, b, a = px[x, y]
        if a: px[x, y] = (6, 18, 30, 255)                   # silueta oscura: el agua la tine (opacidad del evento)
fr = Image.new("RGBA", (128, 64), (0, 0, 0, 0)); fr.alpha_composite(sdv, ((128 - sdv.width) // 2, 64 - sdv.height - 4))
sheet = Image.new("RGBA", (512, 256), (0, 0, 0, 0))
for r in range(4):
    for c in range(4): sheet.alpha_composite(fr, (c * 128, r * 64))
sheet.save("game/Graphics/Characters/voa_shadow.png"); print("voa_shadow listo")
