#!/usr/bin/env python3
"""Vistas a traves de las rejillas de los conductos (MGS1): fondo de lo que se ve al otro lado, a la escala del juego
(arte x2), y los barrotes que van delante con los bordes oscurecidos. Los guardias los pone el plugin (rejillas.rb).
  grate_bars.png       barrotes de la rejilla, de cerca (512x384, con transparencia)
  grate_room.png       sala que se ve por la rejilla del suelo del conducto de arriba (la conversacion)
  grate_hangar_up.png  el Hangar visto desde la rejilla del conducto de arriba (esquina sur, mirando al norte)
  grate_hangar_low.png el Hangar visto desde la rejilla del ramal oeste del conducto de abajo
  grate_b1_wc.png      el lavabo del Sotano B1 (rejilla del conducto del B1)
Salida: work/blocks/<nombre>.png. Uso: python3 tools/grate_views.py (despues de tools/blocks/hangar_blocks.py, b1_blocks.py y door_full.py)"""
import sys
sys.path.insert(0, "tools")
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage
from paintlib import dither_levels, rng

OUT = "work/blocks/"; SW, SH = 512, 384; A = 16
def hexc(h): h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
def ramp(*hs): return np.array([hexc(h) for h in hs], dtype=np.uint8)
def periodic(n, seed, sig):
    r = rng(seed); v = sum(ndimage.gaussian_filter(r.random((n, n)), s, mode="wrap") * w for s, w in sig)
    return (v - v.min()) / (v.max() - v.min() + 1e-9)

# ---- barrotes (arte 256x192, se amplia x2): malla cuadrada gruesa, con luz arriba/izquierda y sombra abajo/derecha ----
aw, ah = SW // 2, SH // 2
bars = Image.new("RGBA", (aw, ah), (0, 0, 0, 0)); d = ImageDraw.Draw(bars)
P, T = 48, 5                                                                     # paso y grosor de los barrotes
for x in range(-T // 2, aw, P):
    d.rectangle((x, 0, x + T - 1, ah), fill=hexc("#4a555c") + (255,)); d.line((x, 0, x, ah), fill=hexc("#7f8b93") + (255,)); d.line((x + T - 1, 0, x + T - 1, ah), fill=hexc("#262d33") + (255,))
for y in range(-T // 2, ah, P):
    d.rectangle((0, y, aw, y + T - 1), fill=hexc("#56626a") + (255,)); d.line((0, y, aw, y), fill=hexc("#8f9ba3") + (255,)); d.line((0, y + T - 1, aw, y + T - 1), fill=hexc("#262d33") + (255,))
for x in range(-T // 2, aw, P):                                                  # cruces: remaches
    for y in range(-T // 2, ah, P): d.rectangle((x + 2, y + 2, x + 3, y + 3), fill=hexc("#a3afb8") + (255,))
a = np.asarray(bars).copy()
yy, xx = np.mgrid[0:ah, 0:aw]
vig = np.clip((np.hypot((xx - aw / 2) / (aw / 2), (yy - ah / 2) / (ah / 2)) - 0.8) / 0.45, 0, 1)   # bordes en sombra (el hueco del conducto)
dark = np.zeros_like(a); dark[..., :3] = hexc("#0b0e12"); dark[..., 3] = (vig ** 1.4 * 235).astype(np.uint8)
out = Image.alpha_composite(Image.fromarray(dark), Image.fromarray(a))
out.resize((SW, SH), Image.NEAREST).save(OUT + "grate_bars.png")

# ---- sala de abajo (la conversacion): losas del Hangar, muro al fondo, cajas y una mesa con papeles ----
SLAB = ramp("#3d474a", "#414b4e", "#454f52", "#495356")[dither_levels(0.3 + periodic(128, 61, ((12, 1.0), (3, 0.3))) * 0.45, 4, 0.25)].copy()
for g in (0, 32, 64, 96):
    SLAB[:, g] = hexc("#353f42"); SLAB[g, :] = hexc("#353f42"); SLAB[1:, g + 1] = hexc("#56616a"); SLAB[g + 1, 1:] = hexc("#56616a")
room = Image.fromarray(np.tile(SLAB, (2, 2, 1))[:ah, :aw]).convert("RGBA"); rd = ImageDraw.Draw(room, "RGBA")
for k in range(40):                                                              # muro del fondo (cara que mira abajo, en sombra)
    f = k / 39; rd.line((0, k, aw, k), fill=tuple(int(a_ * (1 - f) + b_ * f) for a_, b_ in zip(hexc("#5a6770"), hexc("#3a444b"))) + (255,))
for x in range(0, aw, 48): rd.rectangle((x, 0, x + 4, 39), fill=hexc("#47525a") + (255,)); rd.line((x, 0, x, 39), fill=hexc("#75818a") + (255,))
rd.rectangle((0, 40, aw, 45), fill=(8, 12, 22, 110))
for i, (cx, cy) in enumerate(((22, 52), (22, 80))):                              # cajas metalicas a la izquierda
    rd.rectangle((cx, cy, cx + 30, cy + 10), fill=hexc("#98a4a2") + (255,)); rd.rectangle((cx, cy + 10, cx + 30, cy + 26), fill=hexc("#5b6664") + (255,))
    rd.rectangle((cx, cy, cx + 30, cy + 26), outline=hexc("#252b2a") + (255,)); rd.rectangle((cx + 1, cy + 27, cx + 31, cy + 31), fill=(8, 12, 22, 105))
rd.rectangle((190, 60, 236, 72), fill=hexc("#8a8f86") + (255,)); rd.rectangle((190, 72, 236, 74), fill=hexc("#b5b9b0") + (255,))   # mesa
rd.rectangle((192, 74, 234, 90), fill=hexc("#1f2428") + (255,)); rd.rectangle((190, 74, 193, 92), fill=hexc("#5e635b") + (255,)); rd.rectangle((233, 74, 236, 92), fill=hexc("#4a4f48") + (255,))
rd.rectangle((198, 62, 212, 68), fill=hexc("#f0eee4") + (255,)); rd.rectangle((216, 61, 228, 69), fill=hexc("#c9cbc0") + (255,))
for x in range(60, 200, 22): rd.rectangle((x, 160, x + 12, 162), fill=hexc("#968848") + (255,))   # linea amarilla del suelo
room.resize((SW, SH), Image.NEAREST).save(OUT + "grate_room.png")

# ---- el Hangar visto por las rejillas: recorte de la vista previa del mapa (ya a x2) ----
hang = Image.open(OUT + "hangar_preview.png").convert("RGBA")
hang.crop((9 * 32, 9 * 32, 9 * 32 + SW, 9 * 32 + SH)).save(OUT + "grate_hangar_up.png")
hang.crop((2 * 32, 15 * 32, 2 * 32 + SW, 15 * 32 + SH)).save(OUT + "grate_hangar_low.png")
# ---- el Sotano B1 visto desde su conducto (con las puertas cerradas puestas): el lavabo (la celda de la mujer: meryl_cell_views.py) ----
b1 = Image.open(OUT + "b1_preview.png").convert("RGBA")
import json
P1 = json.load(open(OUT + "b1_points.json"))
for name, (x, yb) in [("door_b1", P1["door1"]), ("door_b1", P1["wc_door"])] + [("door_cell", c) for c in P1["cell_doors"]]:
    ch = Image.open(OUT + name + ".png").convert("RGBA"); fw, fh = ch.width // 4, ch.height // 4
    b1.alpha_composite(ch.crop((0, 0, fw, fh)), (x * 32 + 16 - fw // 2, (yb + 1) * 32 - fh))
# (desde la rejilla no se ve el conducto por el que va Snake: el muro de la derecha, liso, como se ve desde dentro de la sala)
from PIL import ImageDraw
wd = ImageDraw.Draw(b1); wx = 25 * 32
wd.rectangle((wx, 0, b1.width, b1.height - 1), fill=(0x26, 0x2d, 0x33)); wd.rectangle((wx, 0, wx + 3, b1.height - 1), fill=(0x3c, 0x46, 0x4d))
wd.rectangle((wx + 4, 0, wx + 5, b1.height - 1), fill=(0x5a, 0x66, 0x6e))
WC_VIEW = (13 * 32 + 16, 9 * 32)                                                # el lavabo centrado y Johnny por encima del cuadro de texto
wide = Image.new("RGBA", (b1.width + SW, b1.height), (0x26, 0x2d, 0x33, 255)); wide.alpha_composite(b1)   # (a la derecha del mapa, mas muro)
wide.crop((WC_VIEW[0], WC_VIEW[1], WC_VIEW[0] + SW, WC_VIEW[1] + SH)).save(OUT + "grate_b1_wc.png")
import glob, shutil
for f in glob.glob(OUT + "grate_*.png"): shutil.copy(f, "game/Graphics/Pictures/")          # al juego
print("vistas de las rejillas listas")
