#!/usr/bin/env python3
"""Soldados Genoma muertos del pasillo de los muertos del almacen B2 (los mato el Ninja), con el traje y la mascara de gas, en varias posturas
y reutilizando lo que ya hay: tirados (genome_down_gas, sin las estrellas de aturdido; y su reflejo) y sentados contra la pared (el
dormido, genome_sleep, sin las Z, con los colores del traje de gas y la cabeza del de gas (capucha y mascara); y su reflejo) boca abajo con la cabeza hacia abajo (el de gas de espaldas, dado la vuelta), tirado con la cabeza hacia arriba (el tirado, girado) y
tirado con la cabeza a la derecha (el de gas de perfil, girado). Quietos: los 16 fotogramas iguales.
Salida: work/blocks/genome_dead_{1..7}.png y la muestra work/capturas/genome_muertos.png; con --install, a Graphics/Characters (solo con el
visto bueno del autor).
Uso: python3 tools/genome_dead.py [--install]"""
import sys
import numpy as np
from PIL import Image, ImageOps
CH = "game/Graphics/Characters/"
def frame0(name):
    im = Image.open(CH + name + ".png").convert("RGBA"); fw, fh = im.width // 4, im.height // 4
    return im.crop((0, 0, fw, fh)), im.size
def clear_above(a, min_px=6):                                                   # lo que hay por encima del cuerpo (estrellas, Z): fuera
    top = min(y for y in range(a.shape[0]) if (a[y, :, 3] > 0).sum() >= min_px); a[:top] = 0; return a
def lum(c): return 0.299 * c[0] + 0.587 * c[1] + 0.114 * c[2]

# tirado: el aturdido de gas sin las estrellas
down, down_size = frame0("genome_down_gas")
a = np.asarray(down).copy()
for c in ((255, 230, 80), (255, 250, 200), (200, 150, 30)): a[(a[..., :3] == c).all(-1)] = 0     # las estrellas (sus tres colores)
lying = Image.fromarray(a)

# sentado: el dormido, sin las Z, con la rampa de colores del traje de gas (por luminosidad)
sleep, sleep_size = frame0("genome_sleep")
s = np.asarray(sleep).copy(); s[(s[..., :3] == (235, 245, 255)).all(-1)] = 0                    # (la Z, de su color)
gas, _ = frame0("trainer_GENOMESOLDIER_gas")
ga = np.asarray(gas).reshape(-1, 4); ramp = sorted({tuple(c[:3]) for c in ga if c[3] == 255}, key=lum)
src = sorted({tuple(c[:3]) for c in s.reshape(-1, 4) if c[3] == 255}, key=lum)
lo, hi = lum(src[0]), lum(src[-1])
for y in range(s.shape[0]):
    for x in range(s.shape[1]):
        if s[y, x, 3] == 0: continue
        t = (lum(s[y, x, :3]) - lo) / max(1, hi - lo); s[y, x, :3] = ramp[min(len(ramp) - 1, int(t * (len(ramp) - 1) + 0.5))]
s[26:52, 14:50] = 0                                                              # la cabeza (casco y gafas): fuera, y en su sitio la del soldado
sitting = Image.fromarray(s)                                                    #   de gas de frente (capucha y mascara), con el mismo tamano
sitting.alpha_composite(gas.crop((0, 4, gas.width, 34)), (0, 26))

# boca abajo, con la cabeza hacia abajo (contra la pared del final del pasillo): el de gas de espaldas, dado la vuelta
back = Image.open(CH + "trainer_GENOMESOLDIER_gas.png").convert("RGBA").crop((0, 3 * gas.height, gas.width, 4 * gas.height))
pa = np.asarray(back).copy(); r, g, b = (pa[..., i].astype(int) for i in range(3))
op = pa[..., 3] > 0
pa[op & (((b * 10 > g * 8) & (r + g + b > 150)) | ((r > 150) & (g < 90)))] = (132, 123, 59, 255)             # la Poke Ball de la mano (rojo, blanco, gris rosado): guante del traje
pa[op & (r < 30) & (g < 10) & (b > r - 5) & (b > 10)] = (3, 1, 2, 255)            # (y su contorno morado, como el resto)
prone = ImageOps.flip(Image.fromarray(pa))

# tirado con la cabeza hacia arriba (el que estrella el Ninja): el tirado, girado (sin su sombra, que no gira: lleva una debajo)
la = np.asarray(lying).copy(); la[la[..., 3] < 255] = 0
body = Image.fromarray(la).rotate(-90, expand=True); body = body.crop(body.getbbox())
upright = Image.new("RGBA", (64, 64), (0, 0, 0, 0)); ox, oy = (64 - body.width) // 2, 60 - body.height   # (en un fotograma de 64x64, apoyado abajo)
from PIL import ImageDraw
ImageDraw.Draw(upright).ellipse((ox - 4, oy + 6, ox + body.width + 4, 64), fill=(30, 36, 48, 80))   # su sombra en el suelo, debajo de todo el cuerpo
upright.alpha_composite(body, (ox, oy))

# tirado con la cabeza a la derecha (el moribundo, que cae hacia donde andaba): el de gas andando hacia la derecha, quieto y girado 90 grados
# (la cabeza a la derecha), con su sombra debajo
side = Image.open(CH + "trainer_GENOMESOLDIER_gas.png").convert("RGBA").crop((0, 2 * gas.height, gas.width, 3 * gas.height))
sa = np.asarray(side).copy(); r, g, b = (sa[..., i].astype(int) for i in range(3)); op = sa[..., 3] > 0
ys, xs = np.where(op & (r > 150) & (g < 90))                                    # la Poke Ball de la mano (su rojo y, alrededor, su blanco y su gris):
if len(ys):                                                                      #   guante del traje; la mascara, intacta
    y0, y1, x0, x1 = max(0, ys.min() - 4), ys.max() + 5, max(0, xs.min() - 4), xs.max() + 5
    box = sa[y0:y1, x0:x1]; br, bg_, bb = (box[..., i].astype(int) for i in range(3))
    box[(box[..., 3] > 0) & ((br - bb) < 60) & (br + bg_ + bb > 150)] = (132, 123, 59, 255); box[(box[..., 3] > 0) & (br > 150) & (bg_ < 90)] = (132, 123, 59, 255)
side_body = Image.fromarray(sa).rotate(-90, expand=True); side_body = side_body.crop(side_body.getbbox())
fallen = Image.new("RGBA", (96, 64), (0, 0, 0, 0)); fx, fy = (96 - side_body.width) // 2, 39 - side_body.height   # (su evento va una fila mas abajo que su
ImageDraw.Draw(fallen).ellipse((fx - 4, fy + side_body.height - 8, fx + side_body.width + 4, 39), fill=(30, 36, 48, 80))   #   charco: queda tumbado en medio de el)
fallen.alpha_composite(side_body, (fx, fy))

VARIANTS = [("genome_dead_1", lying, down_size), ("genome_dead_2", ImageOps.mirror(lying), down_size),
            ("genome_dead_3", sitting, sleep_size), ("genome_dead_4", ImageOps.mirror(sitting), sleep_size),
            ("genome_dead_5", prone, Image.open(CH + "trainer_GENOMESOLDIER_gas.png").size),
            ("genome_dead_6", upright, (upright.width * 4, upright.height * 4)),
            ("genome_dead_7", fallen, (fallen.width * 4, fallen.height * 4))]
for name, fr, size in VARIANTS:
    sheet = Image.new("RGBA", size, (0, 0, 0, 0))
    for row in range(4):
        for col in range(4): sheet.alpha_composite(fr, (col * fr.width, row * fr.height))
    sheet.save(f"work/blocks/{name}.png")
    if "--install" in sys.argv: sheet.save(CH + name + ".png")
prev = Image.new("RGBA", (sum(f.width + 8 for _, f, _ in VARIANTS), max(f.height for _, f, _ in VARIANTS)), (70, 80, 84, 255)); x = 0
for _, f, _ in VARIANTS: prev.alpha_composite(f, (x, prev.height - f.height)); x += f.width + 8
prev.resize((prev.width * 3, prev.height * 3), Image.NEAREST).save("work/capturas/genome_muertos.png")
print("soldados muertos listos")
