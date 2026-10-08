#!/usr/bin/env python3
"""Fondo de combate 'dock' (Muelle en caverna) estilo B/N, pixel art 2x. Salida en game/Graphics/Battlebacks/:
dock_bg.png (512x288), dock_base0.png (512x64, jugador), dock_base1.png (256x128, rival), dock_message.png (512x96)."""
import sys, shutil
sys.path.insert(0, "tools")
import numpy as np
from PIL import Image, ImageDraw
from paintlib import fbm, dither_levels

OUT = "game/Graphics/Battlebacks/"
def hexc(h): h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
def ramp(*hs): return np.array([hexc(h) for h in hs], dtype=np.uint8)
AW, AH, HOR = 256, 144, 58          # arte; linea del horizonte (pared/suelo)
yy, xx = np.mgrid[0:AH, 0:AW].astype(float)

# ---- pared de roca (4 tonos, mas clara hacia el horizonte) + estalactitas
ROCK = ramp("#10151d", "#18202b", "#212c3a", "#2d3b4d")
v = fbm(AH, AW, 3, 18, 3) * 0.6 + (yy / HOR) * 0.5
img = ROCK[dither_levels(np.clip(v * 0.85, 0, 0.999), 4, 0.35)]
im = Image.fromarray(img); d = ImageDraw.Draw(im)
r = np.random.default_rng(4)
for x in range(0, AW, 9):
    L = int(r.integers(4, 16)); x0 = x + int(r.integers(0, 5))
    d.polygon([(x0, 0), (x0 + 6, 0), (x0 + 3, L)], fill=hexc("#0b0f15")); d.line((x0 + 1, 0, x0 + 3, L - 2), fill=hexc("#2a3747"))
# ---- contenedores al fondo (izquierda y derecha) y torre de celosia al centro
def container(x0, y1, w, h, front):
    d.rectangle((x0, y1 - h, x0 + w, y1 - h + 4), fill=hexc("#141a22"))
    d.rectangle((x0, y1 - h + 4, x0 + w, y1), fill=hexc(front))
    for x in range(x0 + 1, x0 + w, 2): d.line((x, y1 - h + 5, x, y1 - 1), fill=hexc("#7d91a0"))
    d.line((x0, y1 - h + 4, x0 + w, y1 - h + 4), fill=hexc("#c3d2dc")); d.line((x0, y1, x0 + w, y1), fill=hexc("#3b4a57"))
    d.rectangle((x0 + w // 2 - 1, y1 - h + 6, x0 + w // 2, y1 - 1), fill=hexc("#5c7080"))
container(6, HOR, 44, 20, "#90a7b6"); container(30, HOR - 18, 30, 14, "#7f95a4")
container(196, HOR, 50, 20, "#90a7b6"); container(206, HOR - 18, 34, 14, "#7f95a4")
cx = 128
d.rectangle((cx - 16, 6, cx + 16, HOR - 8), fill=hexc("#0a0d12"))
for bx in (cx - 16, cx + 12): d.rectangle((bx, 6, bx + 3, HOR - 8), fill=hexc("#465666")); d.line((bx + 1, 6, bx + 1, HOR - 8), fill=hexc("#8195a7"))
for y in range(6, HOR - 10, 10):
    d.line((cx - 12, y, cx + 12, y + 10), fill=hexc("#5f7386")); d.line((cx + 12, y, cx - 12, y + 10), fill=hexc("#4b5d6e")); d.line((cx - 12, y, cx + 12, y), fill=hexc("#7b8fa1"))
d.rectangle((cx - 10, HOR - 14, cx + 10, HOR - 4), fill=hexc("#2c3948")); d.rectangle((cx - 8, HOR - 12, cx + 8, HOR - 10), fill=hexc("#e0b830"))
# ---- lamparas de la pared con halo
for lx in (84, 172):
    d.rectangle((lx - 7, HOR - 22, lx + 7, HOR - 18), fill=hexc("#c2f8f4")); d.rectangle((lx - 8, HOR - 23, lx + 8, HOR - 23), fill=hexc("#3a4c5c"))
a = np.asarray(im).astype(float)
for lx in (84, 172):
    g = np.clip(1 - np.hypot(xx - lx, (yy - (HOR - 20)) * 1.4) / 42, 0, 1) ** 2
    a += g[..., None] * np.array([40, 110, 110]) * 0.6
# ---- suelo metalico en perspectiva (punto de fuga en (128, HOR - 60))
FLOOR = ramp("#2a3646", "#34445a", "#3e5169", "#4b6180")
depth = np.clip((yy - HOR) / (AH - HOR), 0, 1)
fv = 0.25 + depth * 0.55 + (fbm(AH, AW, 7, 30, 2) - 0.5) * 0.15
fl = FLOOR[dither_levels(np.clip(fv, 0, 0.999), 4, 0.25)].astype(float)
vx, vy = 128.0, HOR - 60.0
t = (yy - vy) / np.maximum(1, (AH - vy))
u = vx + (xx - vx) / np.maximum(0.05, t)                          # coordenada "real" del suelo
zc = 1.0 / np.maximum(0.02, (yy - vy) / (AH - vy))               # profundidad
seam = (np.abs(((u + 1000) % 64) - 32) > 31.2) | (np.abs((zc * 14) % 10 - 5) > 4.6)
fl[seam] *= 0.62
puddle = (fbm(AH, AW, 8, 8, 3) > 0.80) & (yy > HOR + 6)
fl[puddle] = fl[puddle] * 0.5 + np.array([20, 70, 80]) * 0.5
a = np.where((yy >= HOR)[..., None], fl, a)
a[HOR - 1:HOR + 1] *= 0.55                                         # union pared/suelo
bg = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
bg.resize((512, 288), Image.NEAREST).save(OUT + "dock_bg.png")

# ---- bases: plataforma eliptica de rejilla metalica con borde
def base(w, h, ew, eh, cy):
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    cx = w // 2
    d.ellipse((cx - ew // 2 + 2, cy - eh // 2 + 3, cx + ew // 2 + 2, cy + eh // 2 + 3), fill=(8, 12, 18, 150))          # sombra
    d.ellipse((cx - ew // 2, cy - eh // 2, cx + ew // 2, cy + eh // 2), fill=hexc("#2c3846") + (255,))                   # canto
    d.ellipse((cx - ew // 2, cy - eh // 2 - 2, cx + ew // 2, cy + eh // 2 - 2), fill=hexc("#5b7189") + (255,))           # tapa
    d.ellipse((cx - ew // 2 + 3, cy - eh // 2, cx + ew // 2 - 3, cy + eh // 2 - 4), fill=hexc("#465a70") + (255,))
    arr = np.asarray(im).copy(); ay, ax = np.mgrid[0:h, 0:w]
    inner = ((ax - cx) / (ew / 2 - 4)) ** 2 + ((ay - (cy - 2)) / (eh / 2 - 3)) ** 2 < 1
    grid = ((ax % 4 == 0) | (ay % 3 == 0)) & inner
    arr[grid, :3] = hexc("#33455a"); hl = inner & (ay < cy - eh // 4) & (ax % 4 == 2) & (ay % 3 == 1); arr[hl, :3] = hexc("#7c93ab")
    im = Image.fromarray(arr); d = ImageDraw.Draw(im)
    d.arc((cx - ew // 2, cy - eh // 2 - 2, cx + ew // 2, cy + eh // 2 - 2), 190, 350, fill=hexc("#a9bfd2") + (255,))
    return im
base(256, 32, 196, 26, 17).resize((512, 64), Image.NEAREST).save(OUT + "dock_base0.png")
base(128, 64, 108, 22, 33).resize((256, 128), Image.NEAREST).save(OUT + "dock_base1.png")
shutil.copy("game/Graphics/UI/Battle/overlay_message.png", OUT + "dock_message.png")
# vista previa
p = Image.open(OUT + "dock_bg.png").convert("RGBA")
b0 = Image.open(OUT + "dock_base0.png"); b1 = Image.open(OUT + "dock_base1.png")
p.alpha_composite(b0, (128 - 256, 304 - 64 - 0) if False else (0, 240 - 0)) if False else None
canvas = Image.new("RGBA", (512, 384)); canvas.alpha_composite(p, (0, 0))
canvas.alpha_composite(b1, (384 - 128, 176 - 64)); canvas.alpha_composite(b0.crop((128, 0, 512, 64)), (0, 240))
canvas.alpha_composite(Image.open(OUT + "dock_message.png").convert("RGBA"), (0, 288))
canvas.save("work/battle_dock_preview.png"); print("fondo dock listo")
