#!/usr/bin/env python3
"""Soldado Genoma derrotado: tumbado en el suelo (el fotograma de frente girado), con estrellitas
dando vueltas sobre la cabeza (4 fotogramas). Salida: Characters/genome_down.png (como el charset del soldado)."""
import math
import numpy as np
from PIL import Image, ImageDraw
src = Image.open("game/Graphics/Characters/trainer_GENOMESOLDIER.png").convert("RGBA")
C = src.width // 4
f = src.crop((0, 0, C, C)).resize((C // 2, C // 2), Image.NEAREST)          # de vuelta a pixeles de arte (32x32)
a = np.asarray(f).copy(); a[a[..., 3] < 255] = 0                            # sin la sombra semitransparente
body = Image.fromarray(a); bb = body.getbbox(); body = body.crop(bb)
lying = body.rotate(90, expand=True)                                         # tumbado: cabeza a la izquierda
S = C // 2
sheet = Image.new("RGBA", (S * 4, S * 4), (0, 0, 0, 0))
for col in range(4):
    fr = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(fr)
    x0 = (S - lying.width) // 2; y0 = S - lying.height - 2
    d.ellipse((x0 - 1, S - 6, x0 + lying.width + 1, S - 1), fill=(0, 0, 0, 60))   # sombra
    fr.alpha_composite(lying, (x0, y0))
    hx, hy = x0 + 4, y0 - 3                                                      # sobre la cabeza
    for k in range(3):                                                           # estrellitas girando
        ang = (col / 4 + k / 3) * 2 * math.pi
        sx, sy = int(hx + 5 * math.cos(ang)), int(hy + 2 * math.sin(ang))
        d.point((sx, sy), fill=(255, 230, 80, 255)); d.point((sx + 1, sy), fill=(255, 250, 200, 255))
        d.point((sx, sy - 1), fill=(255, 230, 80, 255)); d.point((sx, sy + 1), fill=(200, 150, 30, 255))
    for row in range(4): sheet.alpha_composite(fr, (col * S, row * S))
sheet.resize((S * 8, S * 8), Image.NEAREST).save("game/Graphics/Characters/genome_down.png")
print("soldado derrotado listo")
