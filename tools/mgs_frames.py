#!/usr/bin/env python3
"""Marcos de texto estilo MGS1: fondo casi negro translucido, doble filete gris azulado y esquineras claras.
speech mgs.png (96x48, formato de marco de dialogo de Essentials) y choice mgs.png (48x48, menus)."""
from PIL import Image, ImageDraw
BG, OUT, IN, CORNER = (8, 12, 18, 225), (150, 172, 190, 255), (58, 74, 88, 255), (225, 236, 244, 255)
def frame(w, h, name):
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle((1, 1, w - 2, h - 2), fill=BG)
    d.rectangle((1, 1, w - 2, h - 2), outline=OUT); d.rectangle((4, 4, w - 5, h - 5), outline=IN)
    for (x, y, sx, sy) in ((1, 1, 1, 1), (w - 2, 1, -1, 1), (1, h - 2, 1, -1), (w - 2, h - 2, -1, -1)):   # esquineras en L
        d.line((x, y, x + 6 * sx, y), fill=CORNER, width=1); d.line((x, y, x, y + 6 * sy), fill=CORNER, width=1)
        d.line((x + sx, y + sy, x + 4 * sx, y + sy), fill=CORNER); d.line((x + sx, y + sy, x + sx, y + 4 * sy), fill=CORNER)
    im.save(f"game/Graphics/Windowskins/{name}.png")
frame(96, 48, "speech mgs"); frame(48, 48, "choice mgs")
print("marcos MGS listos")
