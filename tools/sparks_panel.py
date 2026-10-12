#!/usr/bin/env python3
"""Chispas del lector roto de la puerta del laboratorio (almacen B2: el Ninja lo raja con la espada). Charset 4x4 de fotogramas de 16x16 de
arte (x2): las cuatro columnas son el parpadeo (step_anime); las filas, iguales. Las chispas salen del lector (a la derecha de la casilla y a
media altura del muro). Salida: work/blocks/sparks_panel.png y la muestra work/capturas/chispas_panel.gif; con --install, a Graphics/Characters.
Uso: python3 tools/sparks_panel.py [--install]"""
import sys, random
from PIL import Image, ImageDraw
W = 16; CX, CY = 9, 2                                                           # (de donde salen: el lector)
COLS = ["#fffbe0", "#ffd84a", "#ff9a2e"]
def frame(k):
    im = Image.new("RGBA", (W, W), (0, 0, 0, 0)); d = ImageDraw.Draw(im); r = random.Random(k * 7 + 3)
    n = (5, 9, 3, 0)[k]
    for _ in range(n):                                                          # chispas: rayitas que salen del lector, alguna cayendo
        dx, dy = r.choice((-1, 1)) * r.randint(1, 4), r.randint(-2, 5)
        x1, y1 = CX + dx, CY + dy
        d.line((CX, CY, x1, y1), fill=COLS[r.randint(1, 2)]); d.point((x1, y1), fill=COLS[0])
    if k in (0, 1): d.point((CX, CY), fill=COLS[0]); d.point((CX + 1, CY), fill=COLS[1])
    return im
fr = [frame(k) for k in range(4)]
sheet = Image.new("RGBA", (W * 4, W * 4), (0, 0, 0, 0))
for row in range(4):
    for col in range(4): sheet.alpha_composite(fr[col], (col * W, row * W))
sheet = sheet.resize((sheet.width * 2, sheet.height * 2), Image.NEAREST)
sheet.save("work/blocks/sparks_panel.png")
if "--install" in sys.argv: sheet.save("game/Graphics/Characters/sparks_panel.png")
bg = Image.new("RGBA", (W * 6, W * 6), (70, 80, 88, 255))
gif = [Image.alpha_composite(bg, Image.new("RGBA", bg.size, (0, 0, 0, 0))).copy() for _ in fr]
for g, f in zip(gif, fr): g.alpha_composite(f.resize((W * 2, W * 2), Image.NEAREST), (W * 2, W * 2))
gif = [g.resize((g.width * 4, g.height * 4), Image.NEAREST).convert("P", palette=Image.ADAPTIVE) for g in gif]
gif[0].save("work/capturas/chispas_panel.gif", save_all=True, append_images=gif[1:], loop=0, duration=[90, 70, 110, 160])
print("chispas listas")
