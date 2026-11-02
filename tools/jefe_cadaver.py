#!/usr/bin/env python3
"""El Jefe DARPA muerto en la celda de Snake (MGS1, cap. 15: "un cadaver en avanzado estado de descomposicion"; tools/tortura_events.rb,
CORPSE_T): su cuerpo tirado (anderson_down) sobre la mancha de lo que sueltan los muertos (la de Otacon, tools/otacon_mancha.py: interior
y un borde mas suave, sin difuminar) y con gusanos que se retuercen, uno distinto en cada fotograma de la fila (el evento, con step_anime).
En pixel de arte (48x32 por fotograma, como anderson_down; x2 en el juego). La mancha empieza donde acaba el cristal de la celda (el evento
va a media casilla, apoyado en el: offset(-12,0) en su nombre).
Salida: work/capturas/jefe_cadaver.png/.gif y, con --install, Graphics/Characters/anderson_gusanos.png.
Uso: python3 tools/jefe_cadaver.py [--install]"""
import sys
from PIL import Image
from otacon_mancha import frame
W, H = 48, 32
OX = -6                                                                  # (el desplazamiento del evento, en pixel de arte)
FLOOR = (-OX, 16)                                                        # (el suelo de la celda: a la derecha del cristal y bajo el muro)
STAIN = (30, 25, 16, 200), (30, 25, 16, 120)                              # (lo que sueltan: pardo oscuro; el borde, a medias)
WORM, TAIL = (231, 224, 196, 255), (170, 158, 126, 255)                  # (gusanos: blanco hueso, la cola algo mas oscura)
# cada gusano: donde esta y sus cuatro posturas (pixeles relativos; el primero, la cabeza): se estira, se dobla, se encoge, se dobla al otro lado
POSES = [[(0, 0), (1, 0), (2, 0)], [(0, 0), (1, 0), (2, -1)], [(0, 0), (1, 0)], [(0, 0), (1, 0), (2, 1)]]
WORMS = [(11, 15, 1), (14, 13, 3), (16, 22, 0), (19, 30, 2), (33, 19, 2), (36, 22, 0)]   # (x, y, fase: en la cabeza, en el charco y en los pantalones)

body = Image.open("game/Graphics/Characters/anderson_down.png").convert("RGBA").crop((0, 0, W * 2, H * 2)).resize((W, H), Image.NEAREST)
stain = frame(21, 6, *STAIN, c=(27, 25.5), size=(W, H), lo=FLOOR)
def still(k):                                                             # el fotograma k: la mancha, el cuerpo y los gusanos
    im = stain.copy(); im.alpha_composite(body); p = im.load()
    for x, y, ph in WORMS:
        pose = POSES[(k + ph) % 4]
        for i, (dx, dy) in enumerate(pose):
            p[x + dx, y + dy] = WORM if i < len(pose) - 1 else TAIL
    return im
frames = [still(k) for k in range(4)]
sheet = Image.new("RGBA", (W * 4, H * 4), (0, 0, 0, 0))
for r in range(4):
    for k, f in enumerate(frames): sheet.alpha_composite(f, (k * W, r * H))
sheet = sheet.resize((W * 8, H * 8), Image.NEAREST)
if "--install" in sys.argv:
    sheet.save("game/Graphics/Characters/anderson_gusanos.png"); print("instalado: game/Graphics/Characters/anderson_gusanos.png")
# vista para el autor: en su sitio de la celda (6, 21, a media casilla), con la puerta de la celda, x3
bg = Image.open("work/blocks/tortura_preview.png").convert("RGBA")
dc = Image.open("game/Graphics/Characters/door_cell.png").convert("RGBA"); dw, dh = dc.width // 4, dc.height // 4
bg.alpha_composite(dc.crop((0, 0, dw, dh)), (8 * 32 + 16 - dw // 2, 21 * 32 - dh))
shots = []
for f in frames:
    im = bg.copy(); im.alpha_composite(f.resize((W * 2, H * 2), Image.NEAREST), (6 * 32 + 16 - W + OX * 2, 22 * 32 - H * 2))
    shots.append(im.crop((3 * 32, 18 * 32, 11 * 32, 24 * 32)).resize((8 * 32 * 3, 6 * 32 * 3), Image.NEAREST))
shots[0].save("work/capturas/jefe_cadaver.png")
shots[0].convert("RGB").save("work/capturas/jefe_cadaver.gif", save_all=True, append_images=[s.convert("RGB") for s in shots[1:]], duration=200, loop=0)
print("cadaver listo")
