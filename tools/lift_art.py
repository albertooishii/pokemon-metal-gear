#!/usr/bin/env python3
"""Escena del ascensor (Muelle -> Helipuerto), pixel art x2: hueco que se repite en vertical (se desplaza mientras sube)
y plataforma en primer plano. Salida: Graphics/Pictures/lift_shaft.png (512x768) lift_floor.png (suelo, bajo Snake) y lift_front.png (muretes, delante; 512x384)."""
import sys
sys.path.insert(0, "tools")
import numpy as np
from PIL import Image, ImageDraw
from paintlib import fbm, dither_levels
def hexc(h): h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
def ramp(*hs): return np.array([hexc(h) for h in hs], dtype=np.uint8)

# ---- hueco: muro de bloques, vigas y tubos fluorescentes (256x384 de arte, repetible en vertical)
W, H = 256, 384
v = fbm(H, W, 41, 16, 3); v = (v + np.roll(v, H // 2, 0)) / 2                       # ruido que empalma arriba/abajo
wall = ramp("#141e22", "#1b282d", "#223338", "#2a3e44")[dither_levels(v, 4, 0.6)]
im = Image.fromarray(wall); d = ImageDraw.Draw(im)
for y in range(0, H, 12):                                                            # bloques
    d.line((0, y, W, y), fill=hexc("#0e1518"))
    for x in range((y // 12) % 2 * 12, W, 24): d.line((x, y, x, y + 11), fill=hexc("#0e1518"))
for y in (0, H // 2):                                                                # vigas horizontales (repisas)
    d.rectangle((0, y + 40, W, y + 50), fill=hexc("#2f454c")); d.rectangle((0, y + 40, W, y + 41), fill=hexc("#5c7c84"))
    d.rectangle((0, y + 50, W, y + 54), fill=hexc("#0b1113"))
def pillar(x, w, tube):
    d.rectangle((x, 0, x + w, H), fill=hexc("#1f3036")); d.line((x + 1, 0, x + 1, H), fill=hexc("#4f7078")); d.line((x + w, 0, x + w, H), fill=hexc("#0b1113"))
    if tube:
        for y in range(0, H, 96):
            d.rectangle((x + w // 2 - 3, y + 8, x + w // 2 + 3, y + 80), fill=hexc("#3fd0e8")); d.rectangle((x + w // 2 - 1, y + 8, x + w // 2 + 1, y + 80), fill=hexc("#d8fbff"))
            d.rectangle((x + w // 2 - 5, y + 4, x + w // 2 + 5, y + 8), fill=hexc("#1a262a")); d.rectangle((x + w // 2 - 5, y + 80, x + w // 2 + 5, y + 84), fill=hexc("#1a262a"))
pillar(24, 22, True); pillar(W - 46, 22, True); pillar(W // 2 - 8, 16, False); pillar(-8, 14, False); pillar(W - 6, 14, False)
a = np.asarray(im).astype(float); yy, xx = np.mgrid[0:H, 0:W]
for cx in (35, W - 35):                                                              # halo de los tubos
    a += (np.clip(1 - np.abs(xx - cx) / 40, 0, 1) ** 2)[..., None] * np.array([10, 60, 70])
Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).resize((W * 2, H * 2), Image.NEAREST).save("game/Graphics/Pictures/lift_shaft.png")

# ---- montacargas visto de frente: chapa estriada y murete alrededor (atras con hueco y a los lados); Snake mira a camara
W, H = 256, 192
f = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(f)
TOP, L0, R0 = 146, 44, 212                                              # borde trasero del suelo
d.polygon([(L0, TOP), (R0, TOP), (256, 192), (0, 192)], fill=hexc("#6b7d8f") + (255,))
for k in range(14):                                                     # estrias en perspectiva
    t = (k + 0.5) / 14; y = int(TOP + (192 - TOP) * t ** 1.3); xl, xr = L0 - L0 * t, R0 + (256 - R0) * t
    step = 4 + int(4 * t)
    for x in range(int(xl) + 2, int(xr) - 2, step):
        d.line((x, y + 1, x + 1 + int(t), y), fill=hexc("#9fb2c3") + (255,)); d.point((x + 1, y + 1), fill=hexc("#4f6070") + (255,))
d.rectangle((L0, TOP, R0, TOP + 2), fill=hexc("#2a3440") + (255,))      # hueco al fondo
# murete que rodea el montacargas (atras y a los lados); en el de atras, el hueco por donde saldra Snake. El lado de la camara va abierto
WALL, WALLT, WALLD, WALLJ = "#2f4a50", "#7fb1bb", "#16262a", "#284045"
WH = 26                                                                          # altura del murete al fondo
GAP = (100, 156)                                                                 # hueco en el murete de atras
for xa, xb in ((L0, GAP[0]), (GAP[1], R0)):                                      # murete trasero (dos tramos)
    d.rectangle((xa, TOP - WH, xb, TOP), fill=hexc(WALL) + (255,)); d.line((xa, TOP - WH, xb, TOP - WH), fill=hexc(WALLT) + (255,), width=2)
    for k in (9, 17): d.line((xa, TOP - WH + k, xb, TOP - WH + k), fill=hexc(WALLJ) + (255,))
for x in GAP: d.line((x, TOP - WH, x, TOP), fill=hexc(WALLD) + (255,), width=2)  # cantos del hueco
for side in (0, 1):                                                              # muretes laterales en perspectiva
    bx, fx = (L0, 0) if side == 0 else (R0, 256)
    d.polygon([(bx, TOP - WH), (fx, 118), (fx, 192), (bx, TOP)], fill=hexc(WALL) + (255,))
    d.line((bx, TOP - WH, fx, 118), fill=hexc(WALLT) + (255,), width=2)
    for t in (0.33, 0.66):
        d.line((bx, TOP - WH + WH * t, fx, 118 + 74 * t), fill=hexc(WALLJ) + (255,))
    d.line((bx, TOP - WH, bx, TOP), fill=hexc(WALLD) + (255,), width=2)              # esquina
f.resize((W * 2, H * 2), Image.NEAREST).save("game/Graphics/Pictures/lift_floor.png")   # suelo: bajo Snake
f = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(f)
f.resize((W * 2, H * 2), Image.NEAREST).save("game/Graphics/Pictures/lift_front.png")
print("escena del ascensor lista")
