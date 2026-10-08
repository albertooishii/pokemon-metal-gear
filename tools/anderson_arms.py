#!/usr/bin/env python3
"""El Jefe DARPA (Decoy Octopus disfrazado) atado en la maquina de tortura (MGS1): su sprite de frente (anderson.png)
con los brazos abiertos a la altura de los hombros. Se quitan los brazos caidos y se dibujan extendidos con los mismos
colores (manga blanca con su luz y su sombra, mano en piel, contorno oscuro). Charset con el mismo fotograma en todo.
Salida: Characters/anderson_brazos.png (y work/capturas con --preview). Uso: python3 tools/anderson_arms.py [--preview]"""
import sys
import numpy as np
from PIL import Image

OUT = (1, 1, 1, 255); LIT, MID, SHADE = (213, 230, 237, 255), (205, 226, 231, 255), (145, 172, 181, 255)
SKIN, SKIN_D = (140, 99, 71, 255), (105, 72, 53, 255)
f = np.asarray(Image.open("game/Graphics/Characters/anderson.png").convert("RGBA"))[0:64:2, 0:64:2].copy()   # (x2 -> arte)
f[16:23, :9] = 0; f[16:23, 23:] = 0                                           # fuera los brazos caidos (y las manos)
for y in range(19, 23):                                                       # costados del tronco, ya sin brazos
    for x in (8, 22):
        if f[y, x + (1 if x == 8 else -1), 3]: f[y, x] = OUT
for side in (-1, 1):                                                          # brazos extendidos: filas 16-20
    xs = range(1, 9) if side < 0 else range(23, 31)
    for x in xs:
        f[16, x] = OUT; f[17, x] = LIT; f[18, x] = MID; f[19, x] = SHADE; f[20, x] = OUT
    hx = 1 if side < 0 else 28                                                # mano abierta al final
    f[16:21, hx:hx + 3] = OUT
    f[17:20, hx + (1 if side < 0 else 0):hx + (3 if side < 0 else 2)] = SKIN
    f[19, hx + (1 if side < 0 else 0):hx + (3 if side < 0 else 2)] = SKIN_D
    f[16, hx] = 0 if side < 0 else f[16, hx]; f[16, hx + 2] = 0 if side > 0 else f[16, hx + 2]   # (mano redondeada)
    f[20, hx] = 0 if side < 0 else f[20, hx]; f[20, hx + 2] = 0 if side > 0 else f[20, hx + 2]
for y in range(19, 23):                                                       # restos de las manos caidas junto a la cadera
    for x in list(range(7, 11)) + list(range(20, 24)):
        r, g, b, al = (int(v) for v in f[y, x])
        if al and r > g + 20 and r > 90: f[y, x] = OUT
f[16:22, 19:30] = f[16:22, 0:11][:, ::-1]; f[16:22, 30:] = 0                  # el brazo derecho: espejo del izquierdo (el tronco va
f[22:24, 20:] = 0                                                               # centrado en 14,5) y fuera los restos del brazo caido
fr = Image.fromarray(f, "RGBA").resize((64, 64), Image.NEAREST)
sheet = Image.new("RGBA", (256, 256), (0, 0, 0, 0))
for r in range(4):
    for c in range(4): sheet.alpha_composite(fr, (c * 64, r * 64))
dst = "work/capturas/anderson_brazos.png" if "--preview" in sys.argv else "game/Graphics/Characters/anderson_brazos.png"
sheet.save(dst); print(dst)
