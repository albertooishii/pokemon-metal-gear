#!/usr/bin/env python3
"""Iconos de los botones A y B (grises, como los de la DS) para los avisos (el de accion sobre Snake; el de volver del recorrido del
Pokemon, electrico.rb): 15x15 de arte, x2. Salida: game/Graphics/Pictures/boton_a.png y boton_b.png. Uso: python3 tools/action_button.py"""
from PIL import Image, ImageDraw
RIM, FACE, HI, SH, TXT = (58, 62, 70, 255), (214, 218, 224, 255), (246, 248, 250, 255), (168, 174, 184, 255), (52, 56, 64, 255)
GLYPHS = {"a": ["..#..", ".#.#.", "#...#", "#...#", "#####", "#...#", "#...#"], "b": ["####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."]}
for letter, rows in GLYPHS.items():
    im = Image.new("RGBA", (15, 15), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse((0, 0, 14, 14), fill=RIM); d.ellipse((1, 1, 13, 13), fill=SH); d.ellipse((1, 1, 13, 12), fill=FACE); d.arc((2, 2, 12, 11), 200, 290, fill=HI)
    for y, row in enumerate(rows):
        for x, c in enumerate(row):
            if c == "#": d.point((5 + x, 3 + y), fill=TXT)
    out = f"game/Graphics/Pictures/boton_{letter}.png"
    im.resize((30, 30), Image.NEAREST).save(out); print("boton listo:", out)
