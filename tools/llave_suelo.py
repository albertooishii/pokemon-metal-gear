#!/usr/bin/env python3
"""La llave PAL en el mapa (la que se le cae a Snake en la sala de control y acaba en el foso de la planta baja, MGPalDrop de pal.rb):
una tarjeta pequena, a la escala del mapa (x2), con los colores del icono de la mochila (tools/item_icons.py): oscura, con la franja
amarilla a la derecha y el emblema arriba a la izquierda (la variante A, aprobada por el autor). Uso: python3 tools/llave_suelo.py [--install]
-> work/capturas/llave_suelo.png y, con --install, Graphics/Pictures/pal_suelo.png"""
import sys
from PIL import Image, ImageDraw

CARD, OL, Y, YD, SHINE = "#2e333b", "#1b1e24", "#e3c23a", "#7a6418", "#5a606a"

def card(w=10, h=7, stripe=3):
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, w - 1, h - 1), fill=CARD, outline=OL)
    d.rectangle((w - 1 - stripe, 1, w - 2, h - 2), fill=Y); d.line((w - 1 - stripe, h - 2, w - 2, h - 2), fill=YD)   # la franja, con su sombra
    d.rectangle((2, 1, 4, 3), outline=Y)                                                                           # el emblema
    d.point((1, 1), fill=SHINE)                                                                                    # (brillo en la esquina)
    return im.resize((w * 2, h * 2), Image.NEAREST)

if __name__ == "__main__":
    im = card()
    im.resize((im.width * 4, im.height * 4), Image.NEAREST).save("work/capturas/llave_suelo.png")
    if "--install" in sys.argv: im.save("game/Graphics/Pictures/pal_suelo.png"); print("-> Graphics/Pictures/pal_suelo.png")
