#!/usr/bin/env python3
"""Ficha del Pokemon con el diseno de Blanco/Negro en verde: fondos de Essentials v21 (tools/orig/UI/Summary,
misma distribucion que espera el codigo) repintados como la ficha del kit Essentials-BW (summary1): zonas de color
-> cabecera oscura, zonas claras -> menta con renglones finos cada 16 px, grises -> tonos intermedios y contornos
verde oscuro. El texto sigue oscuro sobre claro. Uso: python3 tools/ui_bw/summary.py [carpeta_salida] [carpeta_origen]
     Pokedex: python3 tools/ui_bw/summary.py game/Graphics/UI/Pokedex tools/orig/UI/Pokedex"""
import sys, os, colorsys
import numpy as np
from PIL import Image
ORIG = (sys.argv[2] if len(sys.argv) > 2 else "tools/orig/UI/Summary").rstrip("/") + "/"   # tambien vale para la Pokedex
OUT = (sys.argv[1] if len(sys.argv) > 1 else "game/Graphics/UI/Summary").rstrip("/") + "/"
os.makedirs(OUT, exist_ok=True)
HEAD, HEAD_L = np.array([22, 52, 38]), np.array([40, 86, 62])
PAPER, RULE = np.array([222, 242, 230]), np.array([196, 226, 208])
MID, MID_D, EDGE = np.array([150, 196, 168]), np.array([104, 152, 124]), np.array([18, 46, 32])

def convert(src, dst):
    a = np.asarray(Image.open(src).convert("RGBA")).astype(float); rgb = a[..., :3]; out = rgb.copy()
    hsv = np.array([[colorsys.rgb_to_hsv(*(p / 255)) for p in row] for row in rgb]); s, v = hsv[..., 1], hsv[..., 2]
    ys = np.indices(rgb.shape[:2])[0]
    color = s > 0.3
    out[color & (v > 0.75)] = HEAD_L; out[color & (v <= 0.75)] = HEAD
    grey = ~color
    light = grey & (v > 0.82); out[light] = np.where((ys[light] % 16 == 15)[:, None], RULE, PAPER)   # renglones
    out[grey & (v > 0.62) & (v <= 0.82)] = MID
    out[grey & (v > 0.38) & (v <= 0.62)] = MID_D
    out[grey & (v <= 0.38)] = EDGE
    im = Image.fromarray(np.dstack([out.clip(0, 255), a[..., 3]]).astype(np.uint8))
    lv = (20, 97, 52, 117)                                  # "Lv." impreso en el fondo -> "Nv."
    if os.path.basename(src) != "bg_egg.png" and (np.asarray(im)[lv[1]:lv[3], lv[0]:lv[2], :3] == EDGE).all(-1).sum() > 10:
        from PIL import ImageDraw, ImageFont
        d = ImageDraw.Draw(im); d.fontmode = "1"
        bgc = tuple(np.asarray(im)[lv[1], lv[2] + 4, :3].tolist())
        d.rectangle(lv, fill=tuple(PAPER.tolist()))
        for yy in range(lv[1], lv[3] + 1):
            if yy % 16 == 15: d.line((lv[0], yy, lv[2], yy), fill=tuple(RULE.tolist()))   # renglon
        d.text((lv[0] + 2, lv[1] + 8), "Nv.", font=ImageFont.truetype("game/Fonts/power clear bold.ttf", 14), fill=tuple(EDGE.tolist()), anchor="lm")
    tabs = {"bg_info.png": 0, "bg_area.png": 1, "bg_forms.png": 2}  # pestanas de la Pokedex: en espanol
    if os.path.basename(src) in tabs:
        from PIL import ImageDraw, ImageFont
        d = ImageDraw.Draw(im); d.fontmode = "1"; f = ImageFont.truetype("game/Fonts/power clear bold.ttf", 22)
        from collections import Counter
        band = np.asarray(im)[3:31, 34:305, :3].reshape(-1, 3)
        head = Counter(map(tuple, band.tolist())).most_common(1)[0][0]           # color de fondo de la cabecera
        d.rectangle((34, 3, 305, 30), fill=head)
        for i, (word, cx) in enumerate((("DATOS", 82), ("ÁREA", 170), ("FORMAS", 260))):
            col = (248, 248, 248) if i == tabs[os.path.basename(src)] else tuple(MID.tolist())
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1), (1, 1)): d.text((cx + dx, 17 + dy), word, font=f, fill=tuple(EDGE.tolist()), anchor="mm")
            d.text((cx, 17), word, font=f, fill=col, anchor="mm")
    im.save(dst)

for f in sorted(os.listdir(ORIG)):
    if f.startswith("bg") and f.endswith(".png"): convert(ORIG + f, OUT + f)
print("ficha B/N (verde) generada en", OUT)
