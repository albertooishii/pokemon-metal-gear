#!/usr/bin/env python3
"""Snake arrastrado tras la tortura (tools/tortura_events.rb, DRAG_T): su sprite de gatear de frente (snake_crouch, la fila de abajo),
sin la parte de arriba del traje, como en la tortura (snake_atado): los brazos y las manos, en la piel de Snake atado, con el relieve
del traje en sus dos tonos (luz y sombra: se lee como musculo), sin su tono mas oscuro ni las rayas de las munequeras; los pantalones,
las botas, el pelo y la cinta, como estan. Solo se le arrastra hacia abajo: las cuatro filas, esa.
Salida: work/capturas/snake_arrastrado.png (el de gatear y este); --install: game/Graphics/Characters/snake_arrastrado.png"""
import sys
from PIL import Image
LIGHT, MID = (210, 165, 139), (182, 134, 109)                         # la piel de snake_atado: luz y sombra
src = Image.open("game/Graphics/Characters/snake_crouch.png").convert("RGBA")
row = src.crop((0, 0, 256, 64))
L = lambda p: (0.3 * p[0]) + (0.59 * p[1]) + (0.11 * p[2])
def frame(fx):                                                           # los brazos van por fuera del pelo y la cinta, de la fila 14
    f = row.crop((fx * 64, 0, fx * 64 + 64, 64)).resize((32, 32), Image.NEAREST); p = f.load()   # abajo (sin las piernas)
    arm = lambda x, y: y >= 14 and (x <= 9 or x >= 22)
    op = lambda x, y: 0 <= x < 32 and 0 <= y < 32 and p[x, y][3] > 0
    skin = {}
    for y in range(32):
        for x in range(32):
            if not (arm(x, y) and op(x, y)): continue
            l = L(p[x, y])
            if l > 22: skin[(x, y)] = MID if l < 52 else LIGHT; continue   # (el relieve del traje, en luz y sombra: como musculos)
            edge = any(not op(x + dx, y + dy) for dx in (-1, 0, 1) for dy in (-1, 0, 1))
            head = any(op(x + dx, y + dy) and not arm(x + dx, y + dy) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))
            if not edge and not head: skin[(x, y)] = MID                  # (las rayas negras de dentro, las munequeras: sombra suave)
    n4 = lambda c: sum((c[0] + dx, c[1] + dy) in skin for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))
    for c, v in skin.items(): p[c] = (0, 0, 0, 255) if n4(c) < 2 else (*v, 255)   # (restos sueltos del hombro del traje: contorno)
    return f.resize((64, 64), Image.NEAREST)
out = Image.new("RGBA", (256, 64), (0, 0, 0, 0))
for fx in range(4): out.alpha_composite(frame(fx), (fx * 64, 0))
sheet = Image.new("RGBA", src.size, (0, 0, 0, 0))
for k in range(4): sheet.alpha_composite(out, (0, k * 64))
view = Image.new("RGBA", (256, 128), (90, 90, 110, 255)); view.alpha_composite(row, (0, 0)); view.alpha_composite(out, (0, 64))
view.resize((768, 384), Image.NEAREST).save("work/capturas/snake_arrastrado.png")
if "--install" in sys.argv:
    sheet.save("game/Graphics/Characters/snake_arrastrado.png"); print("instalado: game/Graphics/Characters/snake_arrastrado.png")
