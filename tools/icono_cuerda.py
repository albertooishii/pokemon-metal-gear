#!/usr/bin/env python3
"""Icono de la Cuerda de escalada (objeto clave: la cuerda de la base de la Torre A, para el rapel, MGS1), sacado del de la Cuerda Huida
de Pokemon (24x24 de arte, x2), con el contorno en un tono oscuro de la propia cuerda (nada negro). Tres versiones:
  A: verde oliva militar, con un mosqueton de acero en la punta
  B: la de la Cuerda Huida (su color) con el mosqueton
  C: verde oliva, sin mosqueton
Salida: work/capturas/icono_cuerda.png (las tres) y work/iconos/cuerda_<v>.png; --install <v>: Graphics/Items/CLIMBROPE.png
Uso: python3 tools/icono_cuerda.py [--install A]"""
import sys
from PIL import Image, ImageDraw, ImageFont
BASE = Image.open("game/Graphics/Items/ESCAPEROPE.png").convert("RGBA").resize((24, 24), Image.NEAREST)
OUT0, DK, MID, MIDL, LT = (48, 48, 48), (96, 72, 8), (144, 120, 40), (184, 160, 80), (216, 192, 112)   # (los de la Cuerda Huida)
ROPES = {"A": [(44, 48, 30), (62, 72, 40), (98, 110, 62), (128, 140, 84), (170, 180, 120)],          # contorno, oscuro, medio, medio
         "B": [(70, 52, 10), DK, MID, MIDL, LT],                                                      #   claro, claro
         "C": [(44, 48, 30), (62, 72, 40), (98, 110, 62), (128, 140, 84), (170, 180, 120)]}
STEEL = [(52, 58, 66), (132, 142, 152), (196, 204, 212)]                                             # acero: contorno, medio, luz

def recolor(v):
    im = BASE.copy(); m = dict(zip([OUT0, DK, MID, MIDL, LT], ROPES[v]))
    for y in range(24):
        for x in range(24):
            p = im.getpixel((x, y))
            if p[3]: im.putpixel((x, y), m.get(p[:3], p[:3]) + (255,))
    return im

def put(im, pts, c):
    for x, y in pts: im.putpixel((x, y), c + (255,))

CARABINER = ["..ooo..",                                             # mosqueton: una anilla de acero (luz a la izquierda, sombra
             ".ollmo.",                                             #   a la derecha) con su hueco en medio, colgando de la punta
             "olloomo",                                             #   de la cuerda
             "olo.omo",
             "olo.omo",
             "olloomo",
             ".ommmo.",
             "..ooo.."]
def carabiner(im, x0=9, y0=16):
    o, m, l = STEEL
    for dy, row in enumerate(CARABINER):
        for dx, ch in enumerate(row):
            if ch in "olmg": im.putpixel((x0 + dx, y0 + dy), {"o": o, "l": l, "m": m, "g": l}[ch] + (255,))

def icon(v):
    im = recolor(v)
    if v != "C": carabiner(im)
    return im

if __name__ == "__main__":
    ims = {v: icon(v) for v in "ABC"}
    for v, im in ims.items(): im.resize((48, 48), Image.NEAREST).save(f"work/iconos/cuerda_{v}.png")
    if "--install" in sys.argv:
        v = sys.argv[sys.argv.index("--install") + 1]; ims[v].resize((48, 48), Image.NEAREST).save("game/Graphics/Items/CLIMBROPE.png"); print("instalada", v)
    f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 18)
    out = Image.new("RGB", (4 * 230 + 20, 290), (40, 44, 52)); d = ImageDraw.Draw(out)
    for i, (t, im) in enumerate([("Cuerda Huida", BASE)] + [(v, ims[v]) for v in "ABC"]):
        bg = Image.new("RGBA", (24, 24), (200, 204, 212, 255)); bg.alpha_composite(im)
        out.paste(bg.resize((192, 192), Image.NEAREST).convert("RGB"), (20 + i * 230, 50)); d.text((20 + i * 230, 14), t, fill=(255, 230, 120), font=f)
        out.paste(im.resize((48, 48), Image.NEAREST), (20 + i * 230, 250), im.resize((48, 48), Image.NEAREST))
    out.save("work/capturas/icono_cuerda.png"); print("work/capturas/icono_cuerda.png")
