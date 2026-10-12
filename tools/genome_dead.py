#!/usr/bin/env python3
"""Soldado Genoma muerto (pasillo de los muertos del almacen B2, el Ninja): el caido de interior (genome_down_interior) sin las estrellas
de aturdido y quieto (los 16 fotogramas iguales). Salida: work/blocks/genome_dead.png y la muestra work/capturas/genome_muerto.png;
con --install, a Graphics/Characters (solo con el visto bueno del autor).
Uso: python3 tools/genome_dead.py [--install]"""
import sys
import numpy as np
from PIL import Image
src = Image.open("game/Graphics/Characters/genome_down_interior.png").convert("RGBA")
fw, fh = src.width // 4, src.height // 4
a = np.asarray(src.crop((0, 0, fw, fh))).copy()
r, g, b, al = (a[..., i].astype(int) for i in range(4))
star = (al > 0) & (r > 170) & (g > 140) & (b < 110)                             # las estrellas amarillas
a[star] = 0
body_top = min(y for y in range(a.shape[0]) if (a[y, :, 3] > 0).sum() >= 6)    # (y lo que quede de ellas, por encima de la cabeza)
a[:body_top] = 0
frame = Image.fromarray(a)
sheet = Image.new("RGBA", src.size, (0, 0, 0, 0))
for row in range(4):
    for col in range(4): sheet.alpha_composite(frame, (col * fw, row * fh))
sheet.save("work/blocks/genome_dead.png")
if "--install" in sys.argv: sheet.save("game/Graphics/Characters/genome_dead.png")
prev = Image.new("RGBA", (fw * 2 + 10, fh), (70, 80, 84, 255))
prev.alpha_composite(src.crop((0, 0, fw, fh)), (0, 0)); prev.alpha_composite(frame, (fw + 10, 0))
prev.resize((prev.width * 3, prev.height * 3), Image.NEAREST).save("work/capturas/genome_muerto.png")
print("soldado muerto listo")
