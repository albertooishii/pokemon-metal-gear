#!/usr/bin/env python3
"""El chorro de vapor del rapel (MGS1: en horizontal, a lo largo del muro; MGRappel, rapel.rb): sale fino de la boca, se abre y acaba deshaciendose en
nubecillas, a la misma escala de pixel que el mapa (x2). FRAMES fotogramas, uno debajo de otro, con la turbulencia corriendo hacia fuera.
Salida: work/capturas/vapor.png (sobre el muro); --install: Graphics/Pictures/vapor.png. Uso: python3 tools/vapor_rapel.py [--install]"""
import sys
import numpy as np
from PIL import Image
L, H, FRAMES = 150, 18, 4                                                        # (px de arte; en el juego, x2: 300x36)
EDGE, MID, CORE = (150, 166, 186), (205, 216, 228), (244, 248, 252)
BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16

def wave(x, f, seed):                                                            # (la turbulencia: unas ondas que corren hacia fuera, y se repiten cada FRAMES)
    r = np.random.default_rng(seed); out = 0
    for k in (2, 3, 5, 8):
        out = out + np.sin((2 * np.pi * (k * x / L - f / FRAMES)) + (r.random() * 6.3)) / k
    return out / 1.1

def frame(f):
    a = np.zeros((H, L, 4), np.uint8); x = np.arange(L)
    r = 1.6 + (6.6 * (x / L) ** 0.65)                                            # (se abre segun se aleja de la boca)
    top, bot = r * (0.8 + (0.28 * wave(x, f, 1))), r * (0.8 + (0.28 * wave(x, f, 2)))
    mid = (H - 1) / 2
    for xx in x:
        keep = 1 - max(0, (xx - 104) / (L - 104)) ** 1.4                          # (al final se deshace)
        for yy in range(H):
            d = yy - mid; lim = top[xx] if d < 0 else bot[xx]
            if abs(d) > lim or (keep < 1 and BAYER[yy % 4, xx % 4] > keep): continue
            k = abs(d) / max(lim, 0.1)
            a[yy, xx] = (*(CORE if k < 0.5 else MID if k < 0.85 else EDGE), 235)
    return a

im = np.vstack([frame(f) for f in range(FRAMES)])
out = Image.fromarray(im).resize((L * 2, H * 2 * FRAMES), Image.NEAREST)
if "--install" in sys.argv: out.save("game/Graphics/Pictures/vapor.png"); print("vapor.png", out.size)
else:
    bg = Image.new("RGBA", out.size, (124, 134, 145, 255)); bg.alpha_composite(out); bg.resize((L * 4, H * 4 * FRAMES), Image.NEAREST).save("work/capturas/vapor.png"); print(out.size)
