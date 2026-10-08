#!/usr/bin/env python3
"""Fondo de combate 'heliport' (Helipuerto nevado, de noche) estilo B/N, pixel art 2x. Mismos tamanos que backdrop.py:
heliport_bg.png (512x288), heliport_base0.png (512x64), heliport_base1.png (256x128), heliport_message.png (512x96)."""
import sys, shutil
sys.path.insert(0, "tools")
import numpy as np
from PIL import Image, ImageDraw
from paintlib import fbm, dither_levels

OUT = "game/Graphics/Battlebacks/"
def hexc(h): h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
def ramp(*hs): return np.array([hexc(h) for h in hs], dtype=np.uint8)
AW, AH, HOR = 256, 144, 62
yy, xx = np.mgrid[0:AH, 0:AW].astype(float)
# ---- cielo nocturno con nubes de nieve
SKY = ramp("#0b1020", "#121a30", "#1a2541", "#233154")
v = fbm(AH, AW, 21, 30, 3) * 0.5 + (yy / HOR) * 0.55
im = Image.fromarray(SKY[dither_levels(np.clip(v, 0, 0.999), 4, 0.4)]); d = ImageDraw.Draw(im)
# ---- montanas al fondo y fachada del hangar
d.polygon([(0, 30), (40, 14), (70, 26), (110, 8), (150, 22), (200, 10), (256, 28), (256, HOR), (0, HOR)], fill=hexc("#28344e"))
d.polygon([(0, 30), (40, 14), (52, 20), (30, 22)], fill=hexc("#8d9cb8")); d.polygon([(110, 8), (124, 15), (100, 16)], fill=hexc("#8d9cb8"))
d.polygon([(200, 10), (214, 17), (190, 18)], fill=hexc("#8d9cb8"))
d.rectangle((44, 22, 212, HOR), fill=hexc("#4e586a"))                                        # hangar
d.rectangle((44, 22, 212, 25), fill=hexc("#dfe7f1"))                                         # nieve en el tejado
for x in range(52, 212, 14): d.line((x, 26, x, HOR - 1), fill=hexc("#434c5c"))
d.rectangle((44, 38, 212, 40), fill=hexc("#7b8698"))                                         # pasarela 2F
d.rectangle((104, 44, 152, HOR), fill=hexc("#6e7a8c"))                                       # persiana
for y in range(46, HOR, 3): d.line((104, y, 152, y), fill=hexc("#596374"))
for x in range(104, 153):
    d.point((x, 43), fill=hexc("#e0b830" if (x // 3) % 2 == 0 else "#171b21"))
a = np.asarray(im).astype(float)
for lx in (76, 180):                                                                          # focos con halo
    a += (np.clip(1 - np.hypot(xx - lx, (yy - 48) * 1.3) / 40, 0, 1) ** 2)[..., None] * np.array([120, 110, 60]) * 0.7
im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)
for lx in (76, 180): d.rectangle((lx - 4, 46, lx + 4, 50), fill=hexc("#f4f0c8")); d.rectangle((lx - 5, 45, lx + 5, 45), fill=hexc("#22272f"))
a = np.asarray(im).astype(float)
# ---- suelo nevado en perspectiva
SNOW = ramp("#9fb0c9", "#b6c4d9", "#cbd7e7", "#e2eaf4")
depth = np.clip((yy - HOR) / (AH - HOR), 0, 1)
sv = 0.2 + depth * 0.6 + (fbm(AH, AW, 23, 20, 3) - 0.5) * 0.35
sn = SNOW[dither_levels(np.clip(sv, 0, 0.999), 4, 0.3)].astype(float)
vx, vy = 128.0, HOR - 60.0
zc = 1.0 / np.maximum(0.02, (yy - vy) / (AH - vy)); u = vx + (xx - vx) / np.maximum(0.05, (yy - vy) / (AH - vy))
track = (np.abs(((u + 1000) % 90) - 45) > 43.5) & (yy > HOR + 4)                              # rodadas en la nieve
sn[track] *= 0.86
a = np.where((yy >= HOR)[..., None], sn, a)
a[HOR - 1:HOR + 1] *= 0.7
im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)
r = np.random.default_rng(9)                                                                  # copos
for _ in range(110):
    x, y = int(r.integers(0, AW)), int(r.integers(0, AH)); c = "#ffffff" if r.random() < 0.5 else "#c9d6ea"
    d.point((x, y), fill=hexc(c))
    if r.random() < 0.25: d.point((x + 1, y), fill=hexc(c))
im.resize((512, 288), Image.NEAREST).save(OUT + "heliport_bg.png")

# ---- bases: monticulo de nieve compactada
def base(w, h, ew, eh, cy):
    b = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(b); cx = w // 2
    d.ellipse((cx - ew // 2 + 2, cy - eh // 2 + 3, cx + ew // 2 + 2, cy + eh // 2 + 3), fill=(40, 52, 80, 120))
    d.ellipse((cx - ew // 2, cy - eh // 2, cx + ew // 2, cy + eh // 2), fill=hexc("#93a5c2") + (255,))
    d.ellipse((cx - ew // 2, cy - eh // 2 - 2, cx + ew // 2, cy + eh // 2 - 2), fill=hexc("#d3dfee") + (255,))
    d.ellipse((cx - ew // 2 + 6, cy - eh // 2, cx + ew // 2 - 6, cy + eh // 2 - 5), fill=hexc("#e8eff8") + (255,))
    d.arc((cx - ew // 2, cy - eh // 2 - 2, cx + ew // 2, cy + eh // 2 - 2), 190, 350, fill=hexc("#ffffff") + (255,))
    arr = np.asarray(b).copy(); ay, ax = np.mgrid[0:h, 0:w]
    speck = (fbm(h, w, 25, 6, 2) > 0.86) & (arr[..., 3] > 0) & (ay < cy + eh // 2 - 4)
    arr[speck, :3] = hexc("#b9c8dc")
    return Image.fromarray(arr)
base(256, 32, 196, 26, 17).resize((512, 64), Image.NEAREST).save(OUT + "heliport_base0.png")
base(128, 64, 108, 22, 33).resize((256, 128), Image.NEAREST).save(OUT + "heliport_base1.png")
shutil.copy("game/Graphics/UI/Battle/overlay_message.png", OUT + "heliport_message.png")
canvas = Image.new("RGBA", (512, 384)); canvas.alpha_composite(Image.open(OUT + "heliport_bg.png").convert("RGBA"))
canvas.alpha_composite(Image.open(OUT + "heliport_base1.png"), (256, 112)); canvas.alpha_composite(Image.open(OUT + "heliport_base0.png").crop((128, 0, 512, 64)), (0, 240))
canvas.alpha_composite(Image.open(OUT + "heliport_message.png").convert("RGBA"), (0, 288))
canvas.save("work/battle_heliport_preview.png"); print("fondo heliport listo")
