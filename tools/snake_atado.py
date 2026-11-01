#!/usr/bin/env python3
"""Snake atado en la maquina de tortura (MGS1, cap. 14: le capturan tras la emboscada de Wolf), sin la parte de arriba del traje y con
los brazos en cruz, esposado. La eligio el autor entre las de Gemini (opcion A, desde su fotograma de frente: sus pixeles recuperados con
tools/gemini/grid_sample.py y los colores ajustados a la paleta de snake_walk.png); fuente aprobada en work/backup_sprites/snake_atado/A.png
(32x32 de arte; A_gemini.png, la de Gemini tal cual). Charset: en la primera columna, con los ojos abiertos; en la segunda, cerrados
(el pestaneo al despertar: tortura_events.rb), con la piel en sombra donde van los ojos.
Salida: work/capturas/snake_atado_maquina.png (sobre la maquina, subido como en la sala: tortura_events STRAP_Y) y, con --install,
Characters/snake_atado.png. Uso: python3 tools/snake_atado.py [--install]"""
import sys
from PIL import Image

EYES = [(13, 14), (18, 14)]                                                    # (los dos pixeles negros de los ojos)
LID = (143, 113, 99, 255)                                                       # (cerrados: la sombra de su piel)
art = Image.open("work/backup_sprites/snake_atado/A.png").convert("RGBA")
shut = art.copy()
for x, y in EYES: shut.putpixel((x, y), LID)
fr, fr_shut = (im.resize((64, 64), Image.NEAREST) for im in (art, shut))
if "--install" in sys.argv:
    sheet = Image.new("RGBA", (256, 256), (0, 0, 0, 0))
    for r in range(4):
        for c in range(4): sheet.alpha_composite(fr_shut if c == 1 else fr, (c * 64, r * 64))
    sheet.save("game/Graphics/Characters/snake_atado.png"); print("game/Graphics/Characters/snake_atado.png")
else:
    G = 32; mx, my, dy = 7, 5, -42                                          # (la maquina y lo que sube: tortura_events.rb)
    room = Image.open("work/blocks/tortura_preview.png").convert("RGBA")
    room.alpha_composite(fr, (mx * G + G // 2 - 32, (my + 1) * G - 64 + dy))
    room.crop((4 * G, 1 * G, 11 * G, 7 * G)).resize((7 * G * 3, 6 * G * 3), Image.NEAREST).convert("RGB").save("work/capturas/snake_atado_maquina.png")
    print("work/capturas/snake_atado_maquina.png")
