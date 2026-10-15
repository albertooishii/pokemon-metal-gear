#!/usr/bin/env python3
"""Vistas por la rejilla del conducto del B1 sobre las celdas, giradas 90 grados (el catre queda arriba en horizontal):
la del Jefe DARPA (grate_b1_jefe, fija) y la de la mujer (Meryl). Tres ejercicios, uno por visita (MGGrate.peek_meryl, rejillas.rb):
  meryl_situp: abdominales sobre el catre (ropa normal): el tronco se recoge hacia la cintura y se acerca un poco
  meryl_push : flexiones en el suelo, al lado del catre y en paralelo: arriba un poco de brazo y acercamiento,
               abajo medio brazo hasta el codo
  meryl_egg  : abdominales en ropa interior (easter egg)
Se dibuja a la resolucion de pantalla (x2) desde los sprites aprobados (work/gemini/b1/). Salida:
game/Graphics/Pictures/grate_<vista>_<0-3>.png (sin barrotes: los pone el plugin) y los charsets del catre; sin --install, en
work/capturas/celda_meryl/ para verlos. Meryl vestida, con su ropa de MGS1 (las fuentes *_gris: tools/meryl_ropa.py).
Uso: python3 tools/meryl_cell_views.py [--install]"""
import os, sys
from PIL import Image
G = 32                                                                       # casilla en pixeles de pantalla
SRC = "work/gemini/b1/"
PICS, CHARS = ("game/Graphics/Pictures/", "game/Graphics/Characters/") if "--install" in sys.argv else ("work/capturas/celda_meryl/",) * 2
os.makedirs(PICS, exist_ok=True)
base = Image.open("work/blocks/b1_preview.png").convert("RGBA")
cell = Image.open("work/blocks/door_cell.png").convert("RGBA")
import json
MX, MYB = json.load(open("work/blocks/b1_points.json"))["cell_doors"][1]
base.alpha_composite(cell.crop((0, 0, 36, 60)), (MX * G + 16 - 18, (MYB + 1) * G - 60))   # su puerta, cerrada
def frame(n, r): return Image.open(SRC + n + ".png").convert("RGBA").crop((0, r * 32, 32, r * 32 + 32)).resize((64, 64), Image.NEAREST)
def single(n): return Image.open(SRC + n + ".png").convert("RGBA").resize((64, 64), Image.NEAREST)
def rs(p, sx, sy): return p.resize((max(1, round(p.width * sx)), max(1, round(p.height * sy))), Image.NEAREST)
def situp(spr, sx, sy, ly, cut=34):                                          # tronco recogido hacia la cintura; las piernas, un poco
    im = Image.new("RGBA", (96, 96), (0, 0, 0, 0)); ox = oy = 16
    low = rs(spr.crop((0, cut, 64, 64)), 1.0, ly); im.alpha_composite(low, (ox, oy + 64 - low.height))
    up = rs(spr.crop((0, 0, 64, cut)), sx, sy); im.alpha_composite(up, (ox + 32 - up.width // 2, oy + 64 - low.height - up.height))
    return im
def pushup(spr, s, feet=10):                                                 # todo menos los pies se acerca a la camara
    im = Image.new("RGBA", (96, 96), (0, 0, 0, 0)); ox = oy = 16
    im.alpha_composite(spr.crop((0, 64 - feet, 64, 64)), (ox, oy + 64 - feet))
    body = rs(spr.crop((0, 0, 64, 64 - feet)), s, s); im.alpha_composite(body, (ox + 32 - body.width // 2, oy + 64 - feet - body.height))
    return im
def view(spr, tx):
    im = base.copy(); im.alpha_composite(spr, (tx * G + 16 - 48, 4 * G - 24))
    c = im.crop((18 * G, 1 * G, 26 * G, 10 * G)).rotate(-90, expand=True)   # la celda, girada
    v = Image.new("RGBA", (512, 384), (11, 14, 18, 255)); v.alpha_composite(c, ((512 - c.width) // 2 - 48, (384 - c.height) // 2 + 30))
    return v
# la celda del Jefe DARPA, girada igual (el Jefe, de pie, lo pone el plugin derecho: MGGrate.place)
jefe = base.copy(); jefe.alpha_composite(cell.crop((0, 0, 36, 60)), (16 * G + 16 - 18, 10 * G - 60))
c = jefe.crop((11 * G, 1 * G, 19 * G, 10 * G)).rotate(-90, expand=True)
v = Image.new("RGBA", (512, 384), (11, 14, 18, 255)); v.alpha_composite(c, ((512 - c.width) // 2 - 3, (384 - c.height) // 2 + 30))   # (el Jefe, entre barrotes)
v.convert("RGB").save(PICS + "grate_b1_jefe.png")
SIT = [(1.0, 1.0, 1.0), (1.02, 0.92, 0.97), (1.04, 0.84, 0.94), (1.02, 0.92, 0.97)]
N, E, LI, HA = frame("meryl_normal_gris", 0), frame("meryl_egg", 0), single("meryl_back_little_gris"), single("meryl_back_half_gris")
views = {"meryl_situp": [view(situp(N, *p), 19) for p in SIT],
         "meryl_egg": [view(situp(E, *p), 19) for p in SIT],
         "meryl_push": [view(pushup(LI, 1.05), 20), view(pushup(LI, 1.025), 20), view(pushup(HA, 1.0), 20), view(pushup(LI, 1.025), 20)]}
for name, frames in views.items():
    for k, f in enumerate(frames): f.convert("RGB").save(f"{PICS}grate_{name}_{k}.png")
print("vistas de la celda de Meryl listas")

# en el mapa (B1), la mujer en su catre haciendo abdominales: los mismos fotogramas sin girar, como charset (4x4 de 96x96,
# bajados 8 px para que caigan sobre el catre con el evento en (19, 5)). Characters/meryl_situp.png y meryl_egg_situp.png
for name, spr in (("meryl_situp", N), ("meryl_egg_situp", E)):
    sh = Image.new("RGBA", (96 * 4, 96 * 4), (0, 0, 0, 0))
    for c, p in enumerate(SIT):
        f = situp(spr, *p)
        for r in range(4): sh.alpha_composite(f.crop((0, 0, 96, 88)), (c * 96, r * 96 + 8))
    sh.save(f"{CHARS}{name}.png")
print("charsets de Meryl en el catre listos")
