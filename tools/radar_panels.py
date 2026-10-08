#!/usr/bin/env python3
"""Paneles del radar en ALERTA / EVASION / JAMMING (como en MGS1: el propio radar cambia y muestra el aviso) y los
digitos del contador. Se dibujan a x1 (65x47) y se amplian x2 = el tamano del radar (130x94).
Salida: game/Graphics/Pictures/radar_alert.png, radar_evasion.png, radar_jamming.png, radar_digits.png
Uso: python3 tools/radar_panels.py [carpeta_salida]"""
import sys, os
from PIL import Image, ImageDraw, ImageFont
OUT = (sys.argv[1] if len(sys.argv) > 1 else "game/Graphics/Pictures").rstrip("/") + "/"
W, H = 65, 47
DARK, BAR = (38, 38, 42, 255), (44, 44, 48, 255)
JP = ImageFont.truetype("/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc", 12, index=0)   # JP
LAT = ImageFont.truetype("game/Fonts/power clear bold.ttf", 16)          # la fuente de Pokemon (no tiene kanji)
def txt(d, xy, s, font, fill, anchor="la"):
    d.fontmode = "1"; d.text(xy, s, font=font, fill=fill, anchor=anchor)
def stripes(d, x0, y0, x1, n, col):
    for k in range(n):
        y = y0 + k * 3
        for x in range(x0, x1, 4): d.line((x, y, min(x + 2, x1), y), fill=col)
def panel(name, col, title, kanji, timer):
    im = Image.new("RGBA", (W, H), col); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W - 1, 13), fill=BAR); d.line((0, 0, W - 1, 0), fill=col)         # barra del titulo
    bb = d.textbbox((0, 0), title, font=LAT); txt(d, ((W - (bb[2] - bb[0])) // 2 - bb[0], 7 - (bb[1] + bb[3]) // 2), title, LAT, col)
    if timer:
        txt(d, (3, 13), kanji, JP, DARK); stripes(d, 32, 16, W - 4, 4, DARK)
        d.line((2, 28, W - 3, 28), fill=DARK)                                             # separa el contador
    else:
        bb = d.textbbox((0, 0), kanji, font=JP)                   # centrado por el dibujo, entre la barra y las rayas
        txt(d, ((W - (bb[2] - bb[0])) // 2 - bb[0], 22 - (bb[1] + bb[3]) // 2), kanji, JP, DARK)
        stripes(d, 4, 31, W - 4, 2, DARK); stripes(d, 8, 39, W - 18, 2, DARK)
    d.rectangle((0, 0, W - 1, H - 1), outline=DARK)
    im.resize((W * 2, H * 2), Image.NEAREST).save(OUT + f"radar_{name}.png")
# digitos 0-9 y punto en 7 segmentos, como los del Codec y los relojes digitales: celdas de 10x16 de arte
GW, GH = 10, 16
SEGS = {"a": (2, 0, 6, 1), "b": (7, 2, 8, 6), "c": (7, 9, 8, 13), "d": (2, 14, 6, 15), "e": (0, 9, 1, 13), "f": (0, 2, 1, 6), "g": (2, 7, 6, 8)}
ON = {0: "abcdef", 1: "bc", 2: "abged", 3: "abgcd", 4: "fgbc", 5: "afgcd", 6: "afgedc", 7: "abc", 8: "abcdefg", 9: "abcfgd"}
dig = Image.new("RGBA", (GW * 11, GH), (0, 0, 0, 0)); dd = ImageDraw.Draw(dig)
for n in range(10):
    for k in ON[n]:
        x0, y0, x1, y1 = SEGS[k]
        if k in "fb" and "a" not in ON[n]: y0 = 0                 # el 1 y el 4 (sin barra arriba) llegan hasta arriba
        dd.rectangle((n * GW + x0, y0, n * GW + x1, y1), fill=DARK)
dd.rectangle((10 * GW + 3, 14, 10 * GW + 4, 15), fill=DARK)                               # punto
os.makedirs(OUT, exist_ok=True)
panel("alert", (214, 40, 36, 255), "ALERT", "危険", True)
panel("evasion", (236, 222, 40, 255), "EVASION", "回避", True)
panel("jamming", (60, 222, 70, 255), "JAMMING", "電波障害", False)
dig.resize((dig.width * 2, dig.height * 2), Image.NEAREST).save(OUT + "radar_digits.png")
print("paneles del radar listos en", OUT)
