#!/usr/bin/env python3
"""Escena del submarino (intro): piezas en pixel art x2 para game/Graphics/Pictures/.
intro_ocean (fondo), intro_sub (USS Discovery), intro_sdv (vehiculo de insercion con Snake), intro_ray (rayo de luz), intro_snow (particula)."""
import sys
sys.path.insert(0, "tools")
import numpy as np
from PIL import Image, ImageDraw
from paintlib import fbm, dither_levels

OUT = "game/Graphics/Pictures/"
def hexc(h, a=255): h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (a,)
def x2(im): return im.resize((im.width * 2, im.height * 2), Image.NEAREST)

# fondo: degradado de mar profundo con dither (mas claro arriba) y fondo marino oscuro abajo
W, H = 256, 192
yy, xx = np.mgrid[0:H, 0:W].astype(float)
OCEAN = np.array([hexc(c)[:3] for c in ("#010408", "#03101a", "#072030", "#0c3044", "#124058")], np.uint8)
v = np.clip(1 - yy / H + (fbm(H, W, 3, 40, 3) - 0.5) * 0.25, 0, 0.999)
bg = Image.fromarray(OCEAN[dither_levels(v, 5, 0.6)])
d = ImageDraw.Draw(bg)
r = np.random.default_rng(2)
pts = [(0, 176)] + [(x, 170 + int(r.integers(-6, 6))) for x in range(0, 257, 16)] + [(256, 192), (0, 192)]
d.polygon(pts, fill=hexc("#010305"))
x2(bg).save(OUT + "intro_ocean.png")

# submarino (vista lateral), casco oscuro con canto iluminado, vela con timones, cola en cruz
sub = Image.new("RGBA", (220, 60), (0, 0, 0, 0)); d = ImageDraw.Draw(sub)
d.ellipse((4, 26, 60, 50), fill=hexc("#0b141b")); d.rectangle((30, 26, 190, 50), fill=hexc("#0b141b"))
d.polygon([(190, 26), (214, 36), (214, 40), (190, 50)], fill=hexc("#0b141b"))
d.line((14, 27, 200, 27), fill=hexc("#1f3a4a")); d.line((10, 29, 14, 27), fill=hexc("#1f3a4a"))
d.rectangle((70, 10, 96, 27), fill=hexc("#0b141b")); d.line((70, 10, 96, 10), fill=hexc("#1f3a4a"))
d.rectangle((60, 16, 106, 18), fill=hexc("#0e1a22")); d.line((82, 2, 82, 10), fill=hexc("#0b141b"))
d.polygon([(206, 22), (212, 22), (214, 36), (206, 36)], fill=hexc("#0b141b")); d.polygon([(206, 40), (214, 40), (212, 56), (206, 56)], fill=hexc("#0b141b"))
d.rectangle((214, 34, 219, 42), fill=hexc("#070c10"))
for x in range(40, 180, 18): d.point((x, 38), fill=hexc("#16242e"))
x2(sub).save(OUT + "intro_sub.png")

# SDV (vehiculo de insercion) con el buzo encima
sdv = Image.new("RGBA", (40, 16), (0, 0, 0, 0)); d = ImageDraw.Draw(sdv)
d.ellipse((2, 6, 38, 14), fill=hexc("#121e27")); d.line((6, 7, 34, 7), fill=hexc("#2a4a5c"))
d.ellipse((14, 2, 24, 8), fill=hexc("#0e161d")); d.point((16, 3), fill=hexc("#6fb3c7"))
d.polygon([(36, 8), (40, 5), (40, 15), (36, 12)], fill=hexc("#0e161d"))
x2(sdv).save(OUT + "intro_sdv.png")

# rayo de luz: franja vertical con degradado de transparencia
ray = Image.new("RGBA", (40, 160), (0, 0, 0, 0)); a = np.zeros((160, 40, 4), np.uint8)
for y in range(160):
    for x in range(40):
        t = 1 - abs(x - 20) / 20; al = t * (1 - y / 160) * 70
        a[y, x] = (120, 200, 220, int(al))
x2(Image.fromarray(a)).save(OUT + "intro_ray.png")
# particula de "nieve marina"
p = Image.new("RGBA", (2, 2), hexc("#8fb8c8", 200)); x2(p).save(OUT + "intro_snow.png")
print("arte del submarino listo")
