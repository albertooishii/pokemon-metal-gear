#!/usr/bin/env python3
"""Bases de combate del conducto: charcos planos de agua estancada sobre la chapa del suelo (en vez de plataformas,
que en un pasillo tan estrecho parecian flotar). Paleta del agua de los conductos (tools/duct_water.py).
Tambien el charco del Muelle (dock_puddle: combates con Snake metido en el agua poco profunda), con la paleta de su agua.
Salida: <carpeta>/<zona>_base1.png (256x128, rival) y <zona>_base0.png (512x64, jugador).
Uso: python3 tools/battle/base_duct.py [carpeta] [duct|dock_puddle|puddle]"""
import sys, numpy as np
from PIL import Image
OUT = sys.argv[1] if len(sys.argv) > 1 else "game/Graphics/Battlebacks"
ZONE = sys.argv[2] if len(sys.argv) > 2 else "duct"
PALS = {"duct": ((24, 34, 33, 110), (22, 38, 39), (44, 74, 72), (34, 58, 58), (104, 150, 140), (170, 202, 190)),        # agua estancada
        "dock_puddle": ((20, 40, 46, 110), (22, 65, 77), (45, 116, 131), (36, 96, 111), (121, 201, 207), (200, 242, 242))}   # agua del Muelle
PALS["puddle"] = PALS["dock_puddle"]                                            # (los de cualquier fondo: al hacer surf en la isla Akun, surf.rb)
WET, DARK, BODY, MID, RIP, HI = PALS[ZONE]

def puddle(w, h, seed):                                                         # w x h pixeles de arte
    rnd = np.random.RandomState(seed)
    yy, xx = np.mgrid[0:h, 0:w].astype(float)
    nx, ny = (xx - (w - 1) / 2) / (w / 2), (yy - (h - 1) / 2) / (h / 2)
    ang = np.arctan2(ny, nx)
    wob = 1 + 0.05 * np.sin(ang * 3 + 1.3) + 0.04 * np.sin(ang * 5 + 0.4)     # borde un poco irregular, como un charco
    r = np.hypot(nx, ny) / (0.9 * wob)                                            # que el borde no toque el lienzo
    a = np.zeros((h, w, 4), np.uint8)
    a[r <= 1.0] = WET                                                           # chapa mojada alrededor
    water = r <= 0.86
    a[water] = BODY + (255,)
    a[water & (ny < -0.45)] = MID + (255,)                                     # el fondo del charco, mas oscuro (la pared tapa la luz)
    a[water & (r > 0.78)] = DARK + (255,)                                      # orilla
    a[water & (r > 0.70) & (r <= 0.78) & (ny > 0.2)] = HI + (255,)             # brillo de la orilla de delante
    for _ in range(w // 9):                                                    # ondas
        cx, cy, L = rnd.randint(w // 6, w * 5 // 6), rnd.randint(h // 4, h * 3 // 4), rnd.randint(3, 7)
        if r[cy, cx] < 0.6: a[cy, cx:cx + L][water[cy, cx:cx + L]] = RIP + (255,)
    return Image.fromarray(a).resize((w * 2, h * 2), Image.NEAREST)

b1 = Image.new("RGBA", (256, 128), (0, 0, 0, 0)); p = puddle(92, 24, 3); b1.alpha_composite(p, ((256 - p.width) // 2, 64 - p.height // 2))
b1.save(f"{OUT}/{ZONE}_base1.png")
b0 = Image.new("RGBA", (512, 64), (0, 0, 0, 0)); p = puddle(196, 30, 5); b0.alpha_composite(p, ((512 - p.width) // 2, 32 - p.height // 2))
b0.save(f"{OUT}/{ZONE}_base0.png")
print("bases del conducto en", OUT)
