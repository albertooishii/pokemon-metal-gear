#!/usr/bin/env python3
"""El uniforme de soldado Genoma de interior que Meryl deja en el vater del aseo de senoras (MGS1: "un uniforme de soldado... tirado en el
cubiculo"): la chaqueta verde oliva arrugada sobre la taza, con una manga y una pernera colgando por delante, y el pasamontanas gris sobre la
cisterna. En pixel de arte (32x32 por fotograma, x2 en el juego), para la casilla del vater (la misma en las 16 vinetas).
Salida: work/capturas/uniforme_vater.png y, con --install, Graphics/Characters/uniforme_vater.png.
Uso: python3 tools/uniforme_vater.py [--install]"""
import sys
from PIL import Image, ImageDraw
LT, MD, DK, OL = (149, 161, 100), (108, 118, 68), (80, 88, 48), (56, 62, 34)   # verde oliva del uniforme de interior
GL, GM, GD = (110, 116, 126), (81, 89, 99), (52, 56, 64)                       # el pasamontanas, gris
f = Image.new("RGBA", (32, 32), (0, 0, 0, 0)); d = ImageDraw.Draw(f)
R = lambda x0, y0, x1, y1, c: d.rectangle((x0, y0, x1, y1), fill=c + (255,))
# (la taza: x 10-21, y 16-26; su frente, y 26-31; la cisterna, y 9-16)
R(13, 12, 18, 15, GM); R(14, 11, 17, 11, GM); R(14, 11, 17, 12, GL); R(15, 13, 16, 13, GD)                # pasamontanas, tirado en la cisterna
R(14, 16, 17, 16, GD)                                                                                 # (su sombra)
# la chaqueta arrugada sobre la taza, ladeada: bulto irregular con luz arriba, cuello y pliegues en diagonal
d.polygon([(10, 18), (12, 16), (16, 15), (20, 16), (22, 18), (22, 22), (19, 25), (13, 25), (10, 23)], fill=MD + (255,), outline=OL + (255,))
R(12, 17, 19, 17, LT); R(11, 18, 14, 19, LT); R(16, 16, 18, 16, LT)
R(17, 18, 19, 18, DK); R(18, 19, 18, 19, DK)                                                          # el cuello, vuelto
for x0, y in ((12, 21), (13, 22), (15, 20), (16, 21), (17, 22)): R(x0, y, x0 + 1, y, DK)              # pliegues en diagonal
R(19, 21, 20, 23, DK)
R(20, 24, 21, 24, MD); R(21, 25, 22, 26, MD); R(22, 27, 22, 30, MD); R(23, 26, 23, 30, DK)            # una manga que cae por el lado hasta el suelo
R(22, 31, 23, 31, OL); R(21, 26, 21, 26, LT)
R(13, 25, 18, 25, OL)                                                                                 # (el canto de abajo, en sombra sobre el frente)
sheet = Image.new("RGBA", (128, 128), (0, 0, 0, 0))
for i in range(16): sheet.alpha_composite(f, ((i % 4) * 32, (i // 4) * 32))
sheet = sheet.resize((256, 256), Image.NEAREST)
if "--install" in sys.argv: sheet.save("game/Graphics/Characters/uniforme_vater.png")
# vista para el autor: en el vater de la derecha del aseo de senoras (x 35, y 5), x3
bg = Image.open("work/blocks/almacen_b1_preview.png").convert("RGBA").crop((29 * 32, 2 * 32, 37 * 32, 8 * 32))
im = bg.copy(); im.alpha_composite(f.resize((64, 64), Image.NEAREST), ((35 - 29) * 32 + 16 - 32, (5 - 2 + 1) * 32 - 64))
o = Image.new("RGBA", (bg.width * 2 + 16, bg.height), (22, 26, 30, 255)); o.paste(bg, (0, 0)); o.paste(im, (bg.width + 16, 0))
o.resize((o.width * 2, o.height * 2), Image.NEAREST).save("work/capturas/uniforme_vater.png")
print("uniforme listo")
