#!/usr/bin/env python3
"""El diploma de las VR Missions (el trofeo virtual: el autor, la variante B): en la pared de la recepcion de la VR, detras del mostrador de
Otacon, sale al superar la torre (tools/vr.rb, el interruptor 274). Un diploma de papel en su marco de acero (canto con luz arriba y sombra
abajo), con su cenefa, el titulo y las lineas de texto, la estrella de los logros de sello (tools/estrella.py) con sus cintas, y un halo cian
alrededor: que se note que es de la realidad virtual.
Salida: work/capturas/diploma_vr.png (de cerca y en su sitio); --install: Graphics/Characters/diploma_vr.png (charset de 4x4, todo igual).
Uso: PYTHONPATH=tools/pilfix python3 tools/diploma_vr.py [--install]"""
import sys
from PIL import Image, ImageDraw
from estrella import star

W, H = 48, 32                                                           # (el diploma, a pixeles de arte; con su halo, 2 mas por lado)
hexc = lambda h: tuple(int(h.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4)) + (255,)


def diploma():
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    R = lambda x0, y0, x1, y1, c: d.rectangle((x0, y0, x1, y1), fill=c)
    R(0, 0, W - 1, H - 1, hexc("#2e3442")); R(1, 1, W - 2, H - 2, hexc("#7c8698"))   # el marco de acero: canto con luz arriba,
    R(1, 1, W - 2, 1, hexc("#aab4c4")); R(1, H - 2, W - 2, H - 2, hexc("#4a5264"))  #   sombra abajo
    R(3, 3, W - 4, H - 4, hexc("#e6e0cc")); R(3, H - 4, W - 4, H - 4, hexc("#cfc8b0"))   # el papel
    R(5, 5, W - 6, 5, hexc("#b8ae90")); R(5, H - 6, W - 6, H - 6, hexc("#b8ae90"))   # la cenefa
    R(10, 8, W - 11, 9, hexc("#4a5060"))                                # el titulo
    for y, k in ((13, 0.95), (16, 0.55), (19, 0.6)): R(8, y, 8 + int((W - 17) * k), y, hexc("#8a8a84"))   # el texto (lejos del sello)
    R(8, 23, 24, 23, hexc("#8a8a84"))
    s = star(); sx, sy = W - 8 - s.width, H - 7 - s.height; im.alpha_composite(s, (sx, sy))   # el sello y sus cintas
    for p in ((sx + 4, sy + s.height), (sx + 3, sy + s.height + 1), (sx + 8, sy + s.height), (sx + 9, sy + s.height + 1)):
        im.putpixel(p, hexc("#8c3a34"))
    out = Image.new("RGBA", (W + 4, H + 4), (0, 0, 0, 0)); g = ImageDraw.Draw(out)   # el halo de la VR
    g.rectangle((0, 0, W + 3, H + 3), outline=(110, 235, 255, 90)); g.rectangle((1, 1, W + 2, H + 2), outline=(110, 235, 255, 50))
    out.alpha_composite(im, (2, 2))
    return out.resize((out.width * 2, out.height * 2), Image.NEAREST)  # (a la escala del juego)


if __name__ == "__main__":
    dip = diploma()
    lobby = Image.open("work/blocks/vr_recepcion_preview.png").convert("RGBA")   # (en su sitio: la casilla del evento, 10, 5, 8 px mas arriba, con los pies
    lobby.alpha_composite(dip, (10 * 32 + 16 - dip.width // 2, 6 * 32 - 8 - dip.height))   #   abajo en el centro, como un evento)
    view = Image.new("RGBA", (520 + 12 + dip.width * 2, 340), (20, 24, 30, 255))
    view.alpha_composite(lobby.crop((240, 60, 760, 400)), (0, 0))
    view.alpha_composite(dip.resize((dip.width * 2, dip.height * 2), Image.NEAREST), (532, 10))
    view.save("work/capturas/diploma_vr.png")
    if "--install" in sys.argv:
        sheet = Image.new("RGBA", (dip.width * 4, dip.height * 4), (0, 0, 0, 0))
        for r in range(4):
            for c in range(4): sheet.alpha_composite(dip, (c * dip.width, r * dip.height))
        sheet.save("game/Graphics/Characters/diploma_vr.png"); print("diploma_vr.png instalado")
