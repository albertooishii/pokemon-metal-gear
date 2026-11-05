#!/usr/bin/env python3
"""El Hind D visto desde arriba, con el morro hacia donde mira: su hoja traia las cuatro filas iguales, de espaldas (las del Helipuerto, con
dir_fix); las de abajo, izquierda y derecha, giradas alrededor del rotor. Uso: python3 tools/hind_filas.py [--install]
(sin --install, a work/capturas/hind_filas.png; antes de instalar, copia en work/backup_sprites/)"""
import sys, shutil
from PIL import Image
SRC = "game/Graphics/Characters/hind.png"
im = Image.open(SRC).convert("RGBA"); F = im.width // 4
back = im.crop((0, 3 * F, 4 * F, 4 * F))
out = Image.new("RGBA", im.size, (0, 0, 0, 0))
for row, rot in ((0, 180), (1, 90), (2, 270), (3, 0)):
    for c in range(4):
        out.paste(back.crop((c * F, 0, (c + 1) * F, F)).rotate(rot), (c * F, row * F))
if "--install" in sys.argv:
    shutil.copy(SRC, "work/backup_sprites/hind_antes_filas.png"); out.save(SRC); print(SRC)
else:
    bg = Image.new("RGBA", im.size, (60, 70, 90, 255)); bg.alpha_composite(out); bg.resize((896, 896), Image.NEAREST).save("work/capturas/hind_filas.png"); print("work/capturas/hind_filas.png")
