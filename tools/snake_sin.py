#!/usr/bin/env python3
"""Snake sin camiseta (desde la tortura hasta que recupera el equipo del maletin: MGGear, tortura.rb), sus poses de escena, sacadas de sus
hojas aprobadas (snake_sin, andar, y snake_sin_crouch, gatear: de Gemini, en work/gemini/snake_sin/):
  snake_arrastrado: arrastrado de la sala de tortura a la celda (tools/tortura_events.rb, DRAG_T): su gatear de frente, en las cuatro
                    filas (solo se le arrastra hacia abajo)
  snake_tumbado   : tumbado boca arriba en el catre de la celda, al despertar: el de frente, girado (la cabeza a la derecha, en la
                    almohada); los ojos abiertos en el fotograma 0 y cerrados en el 1, como snake_atado (el pestaneo)
Salida: work/capturas/snake_sin.png; --install: Graphics/Characters/snake_arrastrado.png y snake_tumbado.png
Uso: python3 tools/snake_sin.py [--install]"""
import sys
from PIL import Image
CH = "game/Graphics/Characters/"
LID, LIGHT = (143, 113, 99, 255), (210, 165, 139, 255)                   # (el parpado, el de snake_atado; y la piel)
SHUT = {(12, 13): LID, (13, 13): LID, (16, 13): LID, (17, 13): LID, (12, 14): LIGHT, (17, 14): LIGHT}   # (los ojos cerrados del de frente)
cell = lambda im, c: im.crop((c * 64, 0, c * 64 + 64, 64))               # (la fila de abajo)
def sheet(frames):                                                       # las cuatro filas, iguales
    out = Image.new("RGBA", (256, 256), (0, 0, 0, 0))
    for r in range(4):
        for c, f in enumerate(frames): out.alpha_composite(f, (c * 64, r * 64))
    return out
crouch = Image.open(CH + "snake_sin_crouch.png").convert("RGBA")
drag = sheet([cell(crouch, c) for c in range(4)])
front = cell(Image.open(CH + "snake_sin.png").convert("RGBA"), 0).resize((32, 32), Image.NEAREST); shut = front.copy()
for xy, col in SHUT.items(): shut.putpixel(xy, col)
lie = [f.transpose(Image.ROTATE_270).resize((64, 64), Image.NEAREST) for f in (front, shut)]   # (girado 90 grados a la derecha)
lying = sheet([lie[0], lie[1], lie[0], lie[0]])
view = Image.new("RGBA", (256 + 16 + 128, 64), (90, 90, 110, 255)); view.alpha_composite(drag.crop((0, 0, 256, 64)), (0, 0))
view.alpha_composite(lying.crop((0, 0, 128, 64)), (272, 0)); view.resize((view.width * 3, view.height * 3), Image.NEAREST).save("work/capturas/snake_sin.png")
if "--install" in sys.argv:
    drag.save(CH + "snake_arrastrado.png"); lying.save(CH + "snake_tumbado.png"); print("instalados: snake_arrastrado.png y snake_tumbado.png")
