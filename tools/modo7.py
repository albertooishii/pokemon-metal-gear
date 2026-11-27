#!/usr/bin/env python3
"""El modo 7 de los creditos (MGSled, trineo.rb; la maqueta aprobada, la B con el cielo 2: work/planos/modo7_maqueta.py): la ladera en
perspectiva mirando cuesta arriba, con los pinos de pie y el cielo de noche. Saca sus tres dibujos:
- modo7_cielo.png: el azul del cielo del fondo de combate del campo nevado (campo_bg), a escalones hacia el horizonte, con estrellas
  sueltas y la bruma de lejos (FOG, la de su horizonte) en las ultimas filas;
- modo7_suelo.png: el suelo de la ladera sin los pinos (con sus sombras y las rocas): work/blocks/ladera_suelo.png, de
  tools/blocks/ladera_blocks.py;
- modo7_pino.png: el pino nevado de tools/blocks/pino.py, a la escala del juego (x2).
Salida: work/capturas/modo7_piezas.png y, con --install, en Graphics/Pictures.
Uso: PYTHONPATH=tools/pilfix python3 tools/modo7.py [--install] (despues de tools/blocks/ladera_blocks.py)"""
import sys
sys.path.insert(0, "tools/blocks"); sys.path.insert(0, "tools")
import numpy as np
from PIL import Image
import pino

SW, H = 512, 72                                     # (el ancho de la pantalla; el horizonte, como en MGSled::M7_H)
FOG = np.array([30, 45, 52])                       # (la bruma del horizonte de campo_bg, sus filas 112-117: MGSled::M7_FOG)

def sky():
    top, low = np.array([16, 32, 40]), np.array([40, 56, 72]); a = np.zeros((H + 1, SW, 3))
    for y in range(H + 1):
        f = round((y / H) * 5) / 5; a[y] = top * (1 - f) + low * f
    r = np.random.default_rng(7)
    for _ in range(70):
        x, y = r.integers(0, SW // 2) * 2, r.integers(0, (H - 24) // 2) * 2; c = r.choice([150, 190, 230])
        a[y:y + 2, x:x + 2] = [c, c, min(255, c + 15)]
    n = 22                                          # (la bruma: las ultimas filas, a escalones)
    for j in range(n):
        f = round((((j + 1) / n) ** 1.6) * 6) / 6
        a[H + 1 - n + j] = a[H + 1 - n + j] * (1 - f) + FOG * f
    return Image.fromarray(a.astype(np.uint8))

if __name__ == "__main__":
    t = Image.fromarray(pino.sprite()); t = t.resize((t.width * 2, t.height * 2), Image.NEAREST)
    pieces = {"modo7_cielo": sky(), "modo7_suelo": Image.open("work/blocks/ladera_suelo.png").convert("RGB"), "modo7_pino": t}
    p = Image.new("RGB", (SW + 20 + t.width, max(H + 1, t.height)), (20, 22, 26)); p.paste(pieces["modo7_cielo"], (0, 0))
    p.paste(t, (SW + 20, 0), t); p.save("work/capturas/modo7_piezas.png")
    print("suelo", pieces["modo7_suelo"].size, "pino", t.size)
    if "--install" in sys.argv:
        for k, im in pieces.items(): im.save(f"game/Graphics/Pictures/{k}.png")
