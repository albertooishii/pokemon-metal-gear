#!/usr/bin/env python3
"""La bomba con temporizador junto a Meryl en el hangar de REX (MGS1, cap. 25: el modulo nuclear que Liquid activa; aqui solo se
señala y Snake la desactiva al llegar a ella), a la escala del mapa (16 px de arte por casilla, x2), en 3/4: tapa con luz, frente en
sombra con la pantalla de cifras rojas, los cables y su sombra en el suelo. Dos versiones:
  A: el bloque de explosivo del icono de la Bomba con temporizador (crema, con la pantalla al frente)
  B: una caja de acero oscura con la pantalla y una luz roja encima
Salida: work/capturas/bomba_suelo.png (las dos, junto a Meryl) y, con --install <v>, Graphics/Characters/bomba_suelo.png (4x4 iguales)
Uso: python3 tools/bomba_suelo.py [--install A]"""
import sys
from PIL import Image, ImageDraw

def hexc(h): h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (255,)
RED, RD, SCR, SCRL = hexc("#f04838"), hexc("#962822"), hexc("#3a3e46"), hexc("#545a66")
SHADOW = (40, 48, 62, 90)

def bomb(v):
    im = Image.new("RGBA", (16, 16), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse((2, 11, 14, 15), fill=SHADOW)                                       # la sombra, en el suelo justo debajo
    if v == "A":
        TOP, TOPL, FR, FRD, OL = hexc("#d9d2b0"), hexc("#ece6c8"), hexc("#b3ab86"), hexc("#8e8768"), hexc("#5d5843")
    else:
        TOP, TOPL, FR, FRD, OL = hexc("#7b8590"), hexc("#97a1ab"), hexc("#555e68"), hexc("#434a53"), hexc("#2c3238")
    d.rectangle((3, 5, 12, 7), fill=TOP); d.line((3, 5, 12, 5), fill=TOPL)       # la tapa, con luz (y su canto, mas claro)
    d.rectangle((3, 8, 12, 12), fill=FR); d.line((3, 12, 12, 12), fill=FRD)      # el frente, en sombra
    d.rectangle((2, 5, 13, 12), outline=OL)
    d.line((3, 8, 12, 8), fill=FRD)                                              # (el canto entre tapa y frente)
    d.rectangle((5, 9, 10, 11), fill=SCR); d.line((5, 9, 10, 9), fill=SCRL)      # la pantalla del temporizador
    for x in (6, 7, 9): im.putpixel((x, 10), RED)                                # (sus cifras rojas)
    im.putpixel((8, 10), RD)
    if v == "A":
        d.line((4, 6, 4, 7), fill=FRD); d.line((11, 6, 11, 7), fill=FRD)          # (las cintas que sujetan el bloque)
    else:
        im.putpixel((11, 4), RED); im.putpixel((11, 3), hexc("#ff9a80"))         # (la luz roja de encima, encendida)
        im.putpixel((10, 4), OL)
    d.line((13, 10, 14, 11), fill=hexc("#c8443c")); d.line((13, 11, 15, 12), fill=hexc("#4a6cc0"))   # los cables, rojo y azul
    return im.resize((32, 32), Image.NEAREST)

if __name__ == "__main__":
    meryl = Image.open("game/Graphics/Characters/meryl_desmayada.png").convert("RGBA").crop((0, 0, 64, 64))
    floor = (98, 108, 116, 255)
    prev = Image.new("RGBA", (2 * 112 + 16, 80), (30, 30, 30, 255))
    for i, v in enumerate("AB"):
        p = Image.new("RGBA", (112, 64), floor); p.alpha_composite(meryl, (8, 0)); p.alpha_composite(bomb(v), (70, 32))
        prev.alpha_composite(p, (i * 128, 16)); ImageDraw.Draw(prev).text((i * 128 + 4, 2), v, fill="white")
    prev.resize((prev.width * 3, prev.height * 3), Image.NEAREST).save("work/capturas/bomba_suelo.png")
    if "--install" in sys.argv:
        b = bomb(sys.argv[sys.argv.index("--install") + 1]); sheet = Image.new("RGBA", (128, 128), (0, 0, 0, 0))
        for r in range(4):
            for c in range(4): sheet.alpha_composite(b, (c * 32, r * 32))
        sheet.save("game/Graphics/Characters/bomba_suelo.png")
