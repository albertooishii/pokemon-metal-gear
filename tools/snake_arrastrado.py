#!/usr/bin/env python3
"""Snake arrastrado tras la tortura (tools/tortura_events.rb, DRAG_T): su sprite de gatear de frente (snake_crouch, la fila de abajo),
sin la parte de arriba del traje, como en la tortura (snake_atado): los brazos y las manos (con sus coderas y guantes), en la piel de
Snake atado; los pantalones, las botas, el pelo y la cinta, como estan. Solo se le arrastra hacia abajo: las cuatro filas, esa.
Salida: work/capturas/snake_arrastrado.png (el de gatear y este); --install: game/Graphics/Characters/snake_arrastrado.png"""
import sys
from PIL import Image
SKIN = [(143, 113, 99), (182, 134, 109), (210, 165, 139)]               # la piel de snake_atado, de sombra a luz
src = Image.open("game/Graphics/Characters/snake_crouch.png").convert("RGBA")
row = src.crop((0, 0, 256, 64)); out = row.copy(); px, sp = out.load(), row.load()
L = lambda p: (0.3 * p[0]) + (0.59 * p[1]) + (0.11 * p[2])
for fx in range(4):                                                      # (en pixeles de arte, de 2 en 2: los brazos van por fuera del
    for ay in range(14, 32):                                             #   pelo y la cinta, de la fila 14 abajo, sin las piernas de arriba)
        for ax in [*range(10), *range(22, 32)]:
            x, y = (fx * 64) + (ax * 2), ay * 2; p = sp[x, y]
            if p[3] == 0 or L(p) <= 22: continue                         # (el contorno, como esta)
            l = L(p); c = (*SKIN[0 if l < 35 else 1 if l < 52 else 2], p[3])
            for dx in (0, 1):
                for dy in (0, 1): px[x + dx, y + dy] = c
sheet = Image.new("RGBA", src.size, (0, 0, 0, 0))
for k in range(4): sheet.alpha_composite(out, (0, k * 64))
view = Image.new("RGBA", (256, 128), (90, 90, 110, 255)); view.alpha_composite(row, (0, 0)); view.alpha_composite(out, (0, 64))
view.resize((768, 384), Image.NEAREST).save("work/capturas/snake_arrastrado.png")
if "--install" in sys.argv:
    sheet.save("game/Graphics/Characters/snake_arrastrado.png"); print("instalado: game/Graphics/Characters/snake_arrastrado.png")
