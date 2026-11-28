#!/usr/bin/env python3
"""El modo 7 de los creditos (MGSled, trineo.rb; la maqueta aprobada, la B con el cielo 2: work/planos/modo7_maqueta.py): la ladera en
perspectiva mirando cuesta arriba, con los pinos de pie y el cielo de noche. Saca sus tres dibujos:
- modo7_cielo.png: el azul del cielo del fondo de combate del campo nevado (campo_bg), a escalones hacia el horizonte, con estrellas
  sueltas y la bruma de lejos (FOG, la de su horizonte) en las ultimas filas;
- modo7_alba.png: ese mismo cielo al amanecer (el del final, que se funde sobre el de noche mientras bajan: MGSled::DAWN_SECS): azul hondo
  arriba, malva y la primera luz calida junto al horizonte, pocas estrellas y apagadas, y su bruma (DAWN_FOG, MGSled::M7_DAWN_FOG);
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
DAWN_FOG = np.array([150, 138, 146])               # (la del amanecer: MGSled::M7_DAWN_FOG)

def sky(stops=([16, 32, 40], [40, 56, 72]), fog=FOG, stars=70, shine=(150, 190, 230), star_h=24):
    """el cielo a escalones de arriba abajo por los colores de stops, con estrellas (en lo alto) y la bruma en las ultimas filas"""
    st = np.array(stops, float); a = np.zeros((H + 1, SW, 3))
    for y in range(H + 1):
        f = round((y / H) * 5) / 5 * (len(st) - 1); i = min(int(f), len(st) - 2); a[y] = st[i] * (1 - (f - i)) + st[i + 1] * (f - i)
    r = np.random.default_rng(7)
    for _ in range(stars):
        x, y = r.integers(0, SW // 2) * 2, r.integers(0, (H - star_h) // 2) * 2; c = r.choice(shine)
        a[y:y + 2, x:x + 2] = [c, c, min(255, c + 15)]
    n = 22                                          # (la bruma: las ultimas filas, a escalones)
    for j in range(n):
        f = round((((j + 1) / n) ** 1.6) * 6) / 6
        a[H + 1 - n + j] = a[H + 1 - n + j] * (1 - f) + fog * f
    return Image.fromarray(a.astype(np.uint8))

def dawn_sky(): return sky(([30, 42, 70], [62, 70, 104], [128, 112, 136], [196, 152, 138]), DAWN_FOG, 26, (110, 130, 150), 40)

if __name__ == "__main__":
    t = Image.fromarray(pino.sprite()); t = t.resize((t.width * 2, t.height * 2), Image.NEAREST)
    pieces = {"modo7_cielo": sky(), "modo7_alba": dawn_sky(), "modo7_suelo": Image.open("work/blocks/ladera_suelo.png").convert("RGB"), "modo7_pino": t}
    p = Image.new("RGB", (SW + 20 + t.width, max(H + 1, t.height)), (20, 22, 26)); p.paste(pieces["modo7_cielo"], (0, 0))
    p.paste(t, (SW + 20, 0), t); p.save("work/capturas/modo7_piezas.png")
    print("suelo", pieces["modo7_suelo"].size, "pino", t.size)
    if "--install" in sys.argv:
        for k, im in pieces.items(): im.save(f"game/Graphics/Pictures/{k}.png")
