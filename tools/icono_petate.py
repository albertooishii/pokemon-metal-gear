#!/usr/bin/env python3
"""Icono del Petate (objeto clave del posjuego: la bolsa militar con los trajes de Snake, MGOutfit), 24x24 de arte (x2) como los iconos de
B/N, en 3/4 (la parte de arriba con luz y la de abajo en sombra) y con el contorno en un tono oscuro de la lona (nada negro). Tres versiones:
  A: tumbada, verde oliva, con su cincha cruzada y el asa arriba
  B: de pie, cerrada con su cordon arriba, verde oliva
  C: tumbada, mas clara (caqui), con una plantilla de letras y la manga de un traje asomando
Salida: work/capturas/icono_petate.png (las tres, ampliadas) y work/iconos/petate_<v>.png; --install <v>: Graphics/Items/OUTFITBAG.png
Uso: python3 tools/icono_petate.py [--install A]"""
import sys, os
from PIL import Image, ImageDraw

OLIVE = [(46, 52, 32), (70, 78, 46), (96, 106, 64), (126, 136, 86), (156, 164, 112)]   # contorno, sombra, medio, luz, brillo
KHAKI = [(66, 58, 40), (110, 98, 68), (142, 128, 92), (170, 156, 116), (196, 184, 146)]
STRAP = [(40, 38, 30), (66, 62, 50), (92, 88, 72)]

def lying(d, P, x0=3, y0=8, x1=20, y1=18):                                    # la bolsa tumbada: un cilindro con las puntas redondeadas
    d.rounded_rectangle((x0, y0, x1, y1), radius=4, fill=P[2], outline=P[0])
    d.rounded_rectangle((x0 + 1, y0 + 1, x1 - 1, y0 + 4), radius=3, fill=P[3])          # (lo de arriba, con luz)
    d.line((x0 + 4, y0 + 1, x1 - 5, y0 + 1), fill=P[4])                                 # (su brillo)
    d.rounded_rectangle((x0 + 1, y1 - 3, x1 - 1, y1 - 1), radius=2, fill=P[1])          # (lo de abajo, en sombra)
    for x in (x0 + 2, x1 - 2):                                                           # (las puntas, fruncidas)
        d.line((x, y0 + 3, x, y1 - 3), fill=P[1])

def strap(d, x0=3, y0=8, x1=20, y1=18):                                        # la cincha cruzada y el asa
    for x in (x0 + 5, x1 - 6):
        d.rectangle((x, y0, x + 1, y1), fill=STRAP[1]); d.line((x, y0, x, y1), fill=STRAP[2])
    d.arc((x0 + 5, y0 - 4, x1 - 5, y0 + 4), 180, 360, fill=STRAP[0], width=2); d.arc((x0 + 6, y0 - 3, x1 - 6, y0 + 3), 190, 350, fill=STRAP[2])
    d.rectangle((x1 - 9, y0 + 6, x1 - 7, y0 + 8), fill=(150, 146, 120))                 # (la hebilla)

def standing(d, P):                                                            # la bolsa de pie, cerrada con su cordon
    d.rounded_rectangle((6, 6, 17, 20), radius=4, fill=P[2], outline=P[0])
    d.rounded_rectangle((7, 7, 11, 19), radius=3, fill=P[3]); d.line((8, 9, 8, 16), fill=P[4])   # (el lado con luz, a la izquierda)
    d.rounded_rectangle((13, 8, 16, 19), radius=2, fill=P[1])                           # (el de la derecha, en sombra)
    d.polygon([(8, 6), (11, 2), (12, 2), (15, 6)], fill=P[3], outline=P[0])            # (el cuello fruncido)
    d.line((8, 6, 15, 6), fill=STRAP[0]); d.line((11, 3, 9, 1), fill=STRAP[1]); d.line((12, 3, 14, 1), fill=STRAP[1])   # (el cordon)
    d.line((7, 12, 16, 12), fill=STRAP[1]); d.line((7, 13, 16, 13), fill=STRAP[0])     # (la cincha)

def icon(v):
    img = Image.new("RGBA", (24, 24), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    if v == "A": lying(d, OLIVE); strap(d)
    elif v == "B": standing(d, OLIVE)
    else:
        d.polygon([(17, 9), (22, 6), (23, 8), (19, 11)], fill=(84, 98, 120), outline=(48, 56, 70))   # (la manga del traje de infiltracion)
        lying(d, KHAKI); strap(d)
        for x in (8, 10, 12): d.rectangle((x, 12, x, 14), fill=KHAKI[0])            # (la plantilla de letras)
        d.line((9, 12, 9, 12), fill=KHAKI[0]); d.line((11, 14, 11, 14), fill=KHAKI[0])
    return img

if __name__ == "__main__":
    os.makedirs("work/iconos", exist_ok=True)
    out = Image.new("RGBA", (3 * (24 * 6 + 20), 24 * 6 + 40), (232, 236, 240, 255))
    for i, v in enumerate("ABC"):
        im = icon(v); im.resize((48, 48), Image.NEAREST).save(f"work/iconos/petate_{v}.png")
        bg = Image.new("RGBA", (24, 24), (200, 210, 220, 255)); bg.alpha_composite(im)
        out.alpha_composite(bg.resize((144, 144), Image.NEAREST), (i * 164 + 10, 10))
        ImageDraw.Draw(out).text((i * 164 + 75, 160), v, fill=(30, 30, 30))
    out.save("work/capturas/icono_petate.png")
    if "--install" in sys.argv:
        v = sys.argv[sys.argv.index("--install") + 1]
        icon(v).resize((48, 48), Image.NEAREST).save("game/Graphics/Items/OUTFITBAG.png")
        print(f"instalado: Graphics/Items/OUTFITBAG.png ({v})")
