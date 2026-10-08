#!/usr/bin/env python3
"""Pantalla de codec (estilo MGS1: monocromo verde con barrido). Salida en game/Graphics/Pictures/:
codec_bg.png (512x384), codec_<quien>.png (retratos 80x96 ya tintados), codec_digits.png (0-9 y '.', 7 segmentos)."""
import sys
sys.path.insert(0, "tools/sprites"); sys.path.insert(0, "tools")
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from celart import Cel

OUT = "game/Graphics/Pictures/"
G = [(6, 20, 12), (18, 60, 34), (40, 120, 70), (90, 200, 120), (170, 255, 190)]      # rampa verde
def green(im):
    a = np.asarray(im.convert("RGBA")).astype(float)
    lum = (a[..., 0] * 0.3 + a[..., 1] * 0.55 + a[..., 2] * 0.15) / 255
    idx = np.clip((lum * 1.25 * (len(G) - 1)).round().astype(int), 0, len(G) - 1)
    out = np.zeros_like(a); out[..., :3] = np.array(G)[idx]; out[..., 3] = a[..., 3]
    out[1::2, :, :3] *= 0.78                                                        # lineas de barrido
    return Image.fromarray(out.astype(np.uint8))

# ---------------- fondo
bg = Image.new("RGBA", (512, 384), (14, 18, 16, 255)); d = ImageDraw.Draw(bg)
for y in range(0, 384, 2): d.line((0, y, 511, y), fill=(18, 23, 20, 255))
for y0 in (18, 262):
    d.rectangle((0, y0, 511, y0 + 3), fill=(40, 120, 70, 255)); d.line((0, y0 + 5, 511, y0 + 5), fill=(18, 60, 34, 255))
def frame(x, y, w, h):
    d.rectangle((x - 4, y - 4, x + w + 3, y + h + 3), fill=(40, 120, 70, 255)); d.rectangle((x - 2, y - 2, x + w + 1, y + h + 1), fill=(6, 20, 12, 255))
frame(64, 70, 80, 96); frame(368, 70, 80, 96)
d.rectangle((176, 70, 335, 165), fill=(10, 30, 18, 255)); d.rectangle((176, 70, 335, 165), outline=(40, 120, 70, 255), width=2)
F = ImageFont.truetype("game/Fonts/power clear bold.ttf", 26)
for text, y in (("PTT", 60), ("MEMORY", 162)):
    tw = d.textlength(text, font=F); d.rectangle((256 - tw / 2 - 8, y, 256 + tw / 2 + 8, y + 16), fill=(14, 18, 16, 255))
    d.text((256, y + 8), text, font=F, fill=(90, 200, 120, 255), anchor="mm")
bg.save(OUT + "codec_bg.png")

# ---------------- digitos de 7 segmentos (24x40 cada uno): 0-9 y '.'
SEG = {0: "abcdef", 1: "bc", 2: "abged", 3: "abgcd", 4: "fgbc", 5: "afgcd", 6: "afgedc", 7: "abc", 8: "abcdefg", 9: "abcfgd"}
dig = Image.new("RGBA", (24 * 11, 40), (0, 0, 0, 0)); dd = ImageDraw.Draw(dig)
ON, OFF = (170, 255, 190, 255), (22, 52, 32, 255)
def segs(x0, on):
    S = {"a": (4, 2, 19, 5), "g": (4, 18, 19, 21), "d": (4, 34, 19, 37), "f": (1, 5, 4, 18), "b": (19, 5, 22, 18), "e": (1, 21, 4, 34), "c": (19, 21, 22, 34)}
    for k, (a, b, c, e) in S.items(): dd.rectangle((x0 + a, b, x0 + c, e), fill=ON if k in on else OFF)
for n in range(10): segs(n * 24, SEG[n])
dd.rectangle((10 * 24 + 9, 33, 10 * 24 + 13, 37), fill=ON)
dig.save(OUT + "codec_digits.png")

# ---------------- retratos (40x48 arte -> 80x96), luego tintados en verde
SKIN = ("#f2cdb0", "#d9a07c", "#b07656")
def portrait(name, hair, hair_fn, outfit, extra=None):
    c = Cel(48, {"skin": SKIN, "hair": hair, "cloth": outfit, "dark": ("#3a3f48", "#23272e", "#15181d"), "white": ("#ffffff", "#e8e8e8", "#c0c0c0"),
                 "band": ("#5a6d96", "#34425f", "#1f283a"), "red": ("#e06050", "#b04030", "#802820")})
    c.part(lambda d: d.polygon([(4, 40), (44, 40), (47, 48), (1, 48)]), "cloth")                       # hombros
    c.part(lambda d: d.rectangle((19, 32, 29, 41)), "skin")                                              # cuello
    c.part(lambda d: d.ellipse((12, 10, 36, 38)), "skin")                                                # cara
    hair_fn(c)
    for ex in (17, 26):                                                                                   # ojos
        c.part(lambda d, ex=ex: d.rectangle((ex, 23, ex + 4, 25)), "white", line=False); c.part(lambda d, ex=ex: d.rectangle((ex + 2, 23, ex + 3, 25)), "dark", line=False)
        c.part(lambda d, ex=ex: d.line((ex - 1, 21, ex + 5, 21)), "hair", line=False)
    c.part(lambda d: d.line((22, 31, 26, 31)), "red", line=False)                                        # boca
    if extra: extra(c)
    img = green(c.image(1).crop((4, 0, 44, 48)))
    img.resize((80, 96), Image.NEAREST).save(OUT + f"codec_{name}.png")

portrait("campbell", ("#d8d8d8", "#a8a8a8", "#787878"),
         lambda c: (c.part(lambda d: d.chord((11, 7, 37, 30), 180, 360), "hair"), c.part(lambda d: d.rectangle((11, 15, 13, 26)), "hair"), c.part(lambda d: d.rectangle((35, 15, 37, 26)), "hair")),
         ("#6f7a52", "#525c3c", "#3a412a"), lambda c: c.part(lambda d: d.line((16, 29, 18, 30)), "dark", line=False))
portrait("snake", ("#86603f", "#5e4030", "#3a2820"),
         lambda c: (c.part(lambda d: d.chord((10, 5, 38, 30), 180, 360), "hair"), [c.part(lambda d, x=x: d.polygon([(x, 12), (x + 3, 3), (x + 6, 12)]), "hair") for x in (11, 17, 23, 29)],
                    c.part(lambda d: d.rectangle((11, 14, 37, 18)), "band", line=False), c.part(lambda d: d.polygon([(36, 15), (46, 22), (44, 25), (35, 19)]), "band")),
         ("#6a7a98", "#435069", "#2b3242"), lambda c: c.part(lambda d: d.chord((14, 26, 34, 38), 0, 180), "hair", line=False))
portrait("meiling", ("#3a3040", "#221c28", "#120e16"),
         lambda c: (c.part(lambda d: d.chord((10, 6, 38, 34), 180, 360), "hair"), c.part(lambda d: d.rectangle((10, 18, 14, 40)), "hair"), c.part(lambda d: d.rectangle((34, 18, 38, 40)), "hair"),
                    c.part(lambda d: d.rectangle((14, 14, 34, 19)), "hair")),
         ("#d0d4dc", "#a8aebb", "#7e8594"))
portrait("naomi", ("#9a6a44", "#744c30", "#4e321e"),
         lambda c: (c.part(lambda d: d.chord((10, 6, 38, 34), 180, 360), "hair"), c.part(lambda d: d.rectangle((10, 18, 14, 36)), "hair"), c.part(lambda d: d.rectangle((34, 18, 38, 36)), "hair")),
         ("#f0f0f0", "#cfd3da", "#a5abb5"))
portrait("nastasha", ("#f0d890", "#c8a860", "#9a7c40"),                                              # media melena rubia y gafas
         lambda c: (c.part(lambda d: d.chord((10, 6, 38, 32), 180, 360), "hair"), c.part(lambda d: d.rectangle((10, 18, 14, 33)), "hair"), c.part(lambda d: d.rectangle((34, 18, 38, 33)), "hair"),
                    c.part(lambda d: d.polygon([(14, 12), (30, 10), (34, 18), (16, 16)]), "hair")),
         ("#4a4f5a", "#353a44", "#23272e"),
         lambda c: (c.part(lambda d: d.rectangle((15, 21, 22, 27)), "dark", line=False), c.part(lambda d: d.rectangle((25, 21, 32, 27)), "dark", line=False),
                    c.part(lambda d: d.rectangle((16, 22, 21, 26)), "white", line=False), c.part(lambda d: d.rectangle((26, 22, 31, 26)), "white", line=False),
                    c.part(lambda d: d.rectangle((18, 23, 19, 25)), "dark", line=False), c.part(lambda d: d.rectangle((28, 23, 29, 25)), "dark", line=False)))
# vista previa
p = Image.open(OUT + "codec_bg.png").convert("RGBA")
p.alpha_composite(Image.open(OUT + "codec_campbell.png"), (64, 70)); p.alpha_composite(Image.open(OUT + "codec_snake.png"), (368, 70))
dg = Image.open(OUT + "codec_digits.png")
for i, ch in enumerate("140.85"):
    k = 10 if ch == "." else int(ch); p.alpha_composite(dg.crop((k * 24, 0, k * 24 + 24, 40)), (184 + i * 24, 96))
p.save("work/codec_preview.png"); print("codec listo")
