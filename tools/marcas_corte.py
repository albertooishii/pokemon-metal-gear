#!/usr/bin/env python3
"""Las marcas que dejan los cortes de Gray Fox en REX (una capa encima de su dibujo, sin tocarlo: MGRex.scar): una raja en la direccion del
tajo (horizontal o diagonal), en pixeles de arte (x2), recortada por la silueta de REX. Dos versiones:
  A: raja oscura con el borde de abajo brillante (el metal cortado)
  B: igual, pero recien hecha brilla al rojo y se enfria hasta quedar como la A
Solo la vista previa (sobre el REX del hangar, con unos tajos donde corta Gray Fox): work/capturas/marcas_corte.png
(la de B, en tres momentos). Uso: python3 tools/marcas_corte.py
En el juego va la B, más grande (32 px de arte) y algo transparente (el autor), dibujada en tiempo real por MGRex.scar (rex.rb)."""
import numpy as np
from PIL import Image, ImageDraw

DARK, LIT = (44, 46, 36), (226, 228, 206)
HOT = [(255, 244, 200), (255, 170, 70), (190, 70, 30)]                         # (al rojo: recien hecha, enfriandose)

def gash(im, mask, cx, cy, kind, length=12, colors=(DARK, LIT)):
    """una raja de length px de arte centrada en (cx, cy) (px de arte), en la direccion kind (h, d, d2), solo donde mask"""
    dx, dy = {"h": (1, 0), "d": (1, 1), "d2": (1, -1)}[kind]
    px = im.load()
    for i in range(-length // 2, length // 2 + 1):
        edge = abs(i) > length // 2 - 2                                          # (las puntas, solo la raja: afiladas)
        x, y = cx + i * dx if dx else cx, cy + i * dy
        if kind != "h": x = cx + i
        mid = abs(i) < length // 2 - 3                                           # (en medio, la raja mas abierta: dos pixeles)
        for (ox, oy), c in (((0, -1), colors[0]), ((0, 0), colors[0]), ((0, 1), colors[1])):
            if (edge and c == colors[1]) or (oy == -1 and not mid): continue
            X, Y = x + ox, y + oy
            if 0 <= X < im.width and 0 <= Y < im.height and mask[Y, X]: px[X, Y] = c + (255,)

if __name__ == "__main__":
    sheet = Image.open("game/Graphics/Characters/$rex_hangar.png").convert("RGBA")
    fw, fh = sheet.width // 4, sheet.height // 4
    rex = sheet.crop((0, 0, fw, fh)).resize((fw // 2, fh // 2), Image.NEAREST)   # (a pixeles de arte)
    mask = np.array(rex)[..., 3] > 0
    cuts = [(70, 110, "d"), (78, 120, "h"), (128, 52, "h"), (122, 44, "d2"), (136, 60, "d"), (178, 100, "d2"), (186, 108, "h"), (200, 196, "d2"), (206, 204, "h")]
    def panel(colors_for):
        layer = Image.new("RGBA", rex.size, (0, 0, 0, 0))
        for i, (x, y, k) in enumerate(cuts): gash(layer, mask, x, y, k, colors=colors_for(i))
        p = Image.new("RGBA", rex.size, (90, 100, 110, 255)); p.alpha_composite(rex); p.alpha_composite(layer)
        return p.resize((rex.width * 2, rex.height * 2), Image.NEAREST)
    pans = [("A", panel(lambda i: (DARK, LIT)))]
    for j, t in enumerate(("B recién hecha", "B enfriándose", "B fría")):
        pans.append((t, panel(lambda i, j=j: ((HOT[j], HOT[min(j + 1, 2)]) if j < 2 else (DARK, LIT)))))
    W = pans[0][1].width
    out = Image.new("RGBA", (W * 4 + 30, pans[0][1].height + 20), (30, 30, 30, 255)); d = ImageDraw.Draw(out)
    for i, (t, p) in enumerate(pans): out.alpha_composite(p, (i * (W + 10), 20)); d.text((i * (W + 10) + 4, 4), t, fill="white")
    out.save("work/capturas/marcas_corte.png")
    crop = Image.new("RGBA", (360 * 2 + 10, 260), (30, 30, 30, 255))
    crop.alpha_composite(pans[0][1].crop((100, 40, 460, 300)), (0, 0)); crop.alpha_composite(pans[1][1].crop((100, 40, 460, 300)), (370, 0))
    crop.save("work/capturas/marcas_corte_cerca.png")
