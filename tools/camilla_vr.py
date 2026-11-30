#!/usr/bin/env python3
"""La camilla de la VR del laboratorio de Otacon (posjuego: el autor): donde se tumba Snake para entrar en el simulador (MGVR). Dos casillas
de ancho, en 3/4, en los grises verdosos y el turquesa de las luces del laboratorio: la tapa con luz, los frentes en sombra, su sombra al
suelo y nada negro. Tres variantes para elegir (A camilla con casco, B capsula con la tapa abierta, C camilla bajo un arco).
Salida: work/capturas/camilla_vr_variantes.png (sobre el suelo del laboratorio); --install: la A (la elegida por el autor), con la luz
del casco latiendo, a Graphics/Characters/camilla_vr.png (un evento del laboratorio, tools/lab_events.rb)."""
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H = 32, 34                                                         # (px de arte: 2 casillas justas de ancho)
C = {"ol": (52, 64, 62), "frame": (120, 136, 132), "frame_l": (170, 184, 178), "frame_d": (84, 98, 96), "pad": (150, 166, 150),
     "pad_l": (190, 204, 186), "pad_d": (108, 122, 110), "teal": (64, 208, 192), "teal_l": (170, 248, 236), "teal_d": (36, 128, 122),
     "glass": (150, 220, 214), "dark": (40, 52, 52), "shadow": (12, 18, 30, 90)}


def base(d, x0=2, y0=12, x1=29, legs=True):                          # el colchon en 3/4 (tapa, frente) sobre su armazon con patas
    d.rectangle((x0 + 1, y0 + 17, x1 + 2, y0 + 20), fill=C["shadow"])                  # (su sombra al suelo)
    if legs:
        for lx in (x0 + 2, x1 - 4):
            d.rectangle((lx, y0 + 10, lx + 2, y0 + 17), fill=C["frame_d"]); d.point((lx, y0 + 10), fill=C["frame_l"])
        d.rectangle((x0 + 3, y0 + 14, x1 - 3, y0 + 15), fill=C["frame_d"])          # (el travesano, entre las patas)
    d.rectangle((x0, y0 + 6, x1, y0 + 10), fill=C["frame"]); d.line((x0, y0 + 6, x1, y0 + 6), fill=C["frame_l"])
    d.rectangle((x0, y0 + 9, x1, y0 + 10), fill=C["frame_d"])
    d.rectangle((x0 + 1, y0, x1 - 1, y0 + 6), fill=C["pad"]); d.line((x0 + 2, y0, x1 - 2, y0), fill=C["pad_l"])
    d.rectangle((x0 + 1, y0 + 5, x1 - 1, y0 + 6), fill=C["pad_d"])
    d.rectangle((x0 - 1, y0 - 1, x1 + 1, y0 + 10), outline=C["ol"])


def variant_a(k=0):                                                  # A: camilla con el casco de la VR a la cabecera y su cable
    im = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(im)
    base(d)
    d.rectangle((22, 8, 29, 16), fill=C["dark"]); d.rectangle((23, 9, 28, 14), fill=C["frame_d"])   # (el casco, en su soporte)
    d.rectangle((24, 10, 27, 12), fill=C["teal"] if k in (0, 3) else C["teal_l"]); d.point((25, 10), fill=C["teal_l"])
    d.line((29, 16, 31, 23), fill=C["dark"]); d.line((30, 16, 31, 20), fill=C["teal_d"])           # (su cable, al suelo)
    for x in (6, 11, 16): d.point((x, 21), fill=C["teal"])           # (las luces del armazon)
    return im


def variant_b():                                                     # B: capsula, con la tapa de cristal abierta hacia atras
    im = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(im)
    d.pieslice((1, 1, 30, 23), 180, 360, fill=C["glass"] + (110,), outline=C["teal_d"])      # (la tapa, levantada detras)
    d.arc((4, 4, 27, 21), 200, 340, fill=C["teal_l"] + (160,))
    base(d, legs=False)
    d.rectangle((2, 21, 29, 27), fill=C["frame_d"]); d.line((2, 21, 29, 21), fill=C["frame"])       # (la base, cerrada hasta el suelo)
    d.rectangle((1, 20, 30, 28), outline=C["ol"])
    for x in range(5, 28, 5): d.point((x, 24), fill=C["teal"])       # (la tira de luces de la base)
    d.rectangle((1, 29, 31, 31), fill=C["shadow"])
    return im


def variant_c():                                                     # C: camilla bajo un arco de luz, a la altura del pecho
    im = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(im)
    base(d)
    d.rectangle((12, 1, 14, 22), fill=C["frame_d"]); d.rectangle((20, 1, 22, 22), fill=C["frame_d"])   # (los pies del arco)
    d.line((12, 1, 12, 22), fill=C["frame_l"]); d.line((20, 1, 20, 22), fill=C["frame_l"])
    d.rectangle((12, 0, 22, 3), fill=C["frame"]); d.line((12, 0, 22, 0), fill=C["frame_l"])
    d.rectangle((14, 3, 20, 4), fill=C["teal"]); d.line((15, 3, 19, 3), fill=C["teal_l"])            # (su luz, hacia abajo)
    d.rectangle((11, -1, 23, 23), outline=C["ol"])
    return im


if __name__ == "__main__":
    floor = Image.open("work/blocks/lab_preview.png").convert("RGBA").crop((26 * 32 - 48, 14 * 32 - 64, 26 * 32 + 112, 14 * 32 + 64))
    fnt = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 14)
    out = Image.new("RGBA", (3 * (floor.width * 2 + 20) + 10, floor.height * 2 + 30), (24, 26, 30, 255)); d = ImageDraw.Draw(out)
    for k, (name, f) in enumerate((("A camilla con casco", variant_a), ("B capsula abierta", variant_b), ("C camilla bajo arco", variant_c))):
        bg = floor.copy(); im = f().resize((W * 2, H * 2), Image.NEAREST)
        bg.alpha_composite(im, (48, 96 - 62))
        out.alpha_composite(bg.resize((bg.width * 2, bg.height * 2), Image.NEAREST), (10 + k * (floor.width * 2 + 20), 26))
        d.text((10 + k * (floor.width * 2 + 20), 4), name, fill=(255, 255, 255), font=fnt)
    out.save("work/capturas/camilla_vr_variantes.png")
    if "--install" in sys.argv:                                       # (charset de 4x4: sus 4 fotogramas, la luz del casco)
        sheet = Image.new("RGBA", (W * 2 * 4, H * 2 * 4))
        for r_ in range(4):
            for c_ in range(4): sheet.alpha_composite(variant_a(c_).resize((W * 2, H * 2), Image.NEAREST), (c_ * W * 2, r_ * H * 2))
        sheet.save("game/Graphics/Characters/camilla_vr.png"); print("camilla_vr instalada")
