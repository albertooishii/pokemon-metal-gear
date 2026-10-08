#!/usr/bin/env python3
"""Hind-D visto desde arriba (morro al norte) y haz de los focos. Pixel art x2.
Salida: Characters/hind.png (4 fotogramas del rotor, 448x448 cada uno) y Characters/searchlight.png (96x64)."""
import math
from PIL import Image, ImageDraw
K = 1.6                                       # escala del dibujo (arte); el rotor queda en el centro del fotograma
S = 224                                       # fotograma de arte (x2 = 448)
OL, BODY, BODY2, BODY3, GLASS, GLASS2 = "#141810", "#4b5636", "#5d6a43", "#3a4329", "#7fa4b8", "#c8e0ea"

def hind(angle):
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im); cx, cy = S // 2, S // 2
    f = lambda x, y: (cx + x * K, cy + (y - 46) * K)                                   # coords del dibujo base (buje en 0,46)
    box = lambda x0, y0, x1, y1: [*f(x0, y0), *f(x1, y1)]
    d.ellipse(box(-22, 44, 22, 62), fill=(0, 0, 0, 70))                                 # sombra
    d.rectangle(box(-3, 66, 3, 118), fill=BODY3, outline=OL)                            # cola
    d.rectangle(box(-14, 112, 14, 117), fill=BODY2, outline=OL)                         # estabilizador
    d.line(box(5, 104, 5, 124), fill=OL, width=3)                                       # rotor de cola
    d.rectangle(box(-30, 44, 30, 50), fill=BODY2, outline=OL)                           # alas
    for wx in (-30, -22, 17, 25): d.rectangle(box(wx, 41, wx + 5, 53), fill=BODY3, outline=OL)   # cohetes
    d.ellipse(box(-11, 14, 11, 74), fill=BODY, outline=OL)                              # fuselaje
    d.rectangle(box(-5, 30, 5, 66), fill=BODY2)
    d.ellipse(box(-7, 12, 7, 26), fill=GLASS, outline=OL); d.ellipse(box(-5, 14, 1, 20), fill=GLASS2)   # cabina delantera
    d.ellipse(box(-8, 24, 8, 38), fill=GLASS, outline=OL); d.ellipse(box(-6, 26, 0, 31), fill=GLASS2)   # cabina trasera
    d.rectangle(box(-2, 8, 2, 13), fill=OL)                                             # canon
    for k in range(5):                                                                  # rotor (5 palas)
        a = angle + k * 2 * math.pi / 5
        d.line((cx, cy, cx + 100 * math.cos(a), cy + 100 * math.sin(a)), fill=(30, 34, 26, 230), width=4)
    d.ellipse((cx - 6, cy - 6, cx + 6, cy + 6), fill=OL)
    return im

sheet = Image.new("RGBA", (S * 4, S * 4), (0, 0, 0, 0))
for f in range(4):
    fr = hind(f * (2 * math.pi / 5) / 4)
    for r in range(4): sheet.alpha_composite(fr, (f * S, r * S))
sheet.resize((S * 8, S * 8), Image.NEAREST).save("game/Graphics/Characters/hind.png")   # fotograma 448x448: rotor a 224 px del pie

# haz de foco: elipse calida translucida (fusion aditiva en el juego), 48x32 de arte
fw, fh = 48, 32
lamp = Image.new("RGBA", (fw, fh), (0, 0, 0, 0)); px = lamp.load()
for y in range(fh):
    for x in range(fw):
        dd = ((x - fw / 2 + 0.5) / (fw / 2)) ** 2 + ((y - fh / 2 + 0.5) / (fh / 2)) ** 2
        if dd < 1: px[x, y] = (255, 240, 170, int(150 * (1 - dd) ** 0.5) // 32 * 32)     # bandas (pixel art)
sl = Image.new("RGBA", (fw * 4, fh * 4), (0, 0, 0, 0))
for f in range(4):
    for r in range(4): sl.alpha_composite(lamp, (f * fw, r * fh))
sl.resize((fw * 8, fh * 8), Image.NEAREST).save("game/Graphics/Characters/searchlight.png")
