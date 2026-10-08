#!/usr/bin/env python3
"""Pantalla de equipo con el diseno de Blanco/Negro (kit Essentials-BW: fondo de rejilla y paneles en angulo),
recoloreada al verde del codec y a las medidas de Essentials v21 (paneles 256x98, fondo 512x384).
Uso: python3 tools/ui_bw/party.py [carpeta_salida]   (por defecto game/Graphics/UI/Party/)"""
import sys, os, colorsys
import numpy as np
from PIL import Image
K = "referencias/essentials_bw/kit/Graphics/Pictures/Party/"
OUT = (sys.argv[1] if len(sys.argv) > 1 else "game/Graphics/UI/Party").rstrip("/") + "/"
os.makedirs(OUT, exist_ok=True)
W, H, C = 256, 98, 14                                   # panel de v21 y tamano de esquina para el 9-slice

def rehue(im, hue, sat=1.0, val=1.0):
    """Cambia el tono de todos los pixeles opacos (conserva brillo y saturacion relativos)"""
    a = np.asarray(im.convert("RGBA")).astype(float) / 255
    out = a.copy()
    for y in range(a.shape[0]):
        for x in range(a.shape[1]):
            r, g, b, al = a[y, x]
            if al == 0: continue
            h, s, v = colorsys.rgb_to_hsv(r, g, b)
            if s < 0.12: continue                       # blancos y grises (filetes) se quedan
            out[y, x, :3] = colorsys.hsv_to_rgb(hue, min(1, s * sat), min(1, v * val))
    return Image.fromarray((out * 255).astype(np.uint8))

def nine(src, w, h, c):
    sw, sh = src.size; out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    xs = [(0, c, 0, c), (c, sw - c, c, w - c), (sw - c, sw, w - c, w)]
    ys = [(0, c, 0, c), (c, sh - c, c, h - c), (sh - c, sh, h - c, h)]
    for sx0, sx1, dx0, dx1 in xs:
        for sy0, sy1, dy0, dy1 in ys:
            out.alpha_composite(src.crop((sx0, sy0, sx1, sy1)).resize((dx1 - dx0, dy1 - dy0), Image.NEAREST), (dx0, dy0))
    return out

GREEN, RED, AMBER = 0.40, 0.99, 0.11                     # verde codec, rojo (debilitado), ambar (cambiar de sitio)
def panel(kit, hue, sat=1.0, val=0.8):
    im = Image.open(K + kit + ".png").convert("RGBA")
    im = rehue(im, hue, sat, val)
    return nine(im.crop(im.getbbox()), W - 4, H - 10, C)

def place(p):                                           # el panel de v21 deja margen arriba y abajo
    a = np.asarray(p).copy(); a[..., 3] = np.where(a[..., 3] > 0, 255, 0)   # opaco: que no se transparente la rejilla
    out = Image.new("RGBA", (W, H), (0, 0, 0, 0)); out.alpha_composite(Image.fromarray(a), (2, 6)); return out

for shape, kit in (("round", "advPartyActive"), ("rect", "advPartyInactive")):
    place(panel(kit, GREEN)).save(OUT + f"panel_{shape}.png")
    place(panel(kit + "Sel", GREEN, 0.85, 1.0)).save(OUT + f"panel_{shape}_sel.png")
    place(panel(kit + "Fnt", RED)).save(OUT + f"panel_{shape}_faint.png")
    place(panel(kit + "FntSel", RED, 0.85, 1.0)).save(OUT + f"panel_{shape}_faint_sel.png")
    place(panel(kit + "Swap", AMBER)).save(OUT + f"panel_{shape}_swap.png")
    place(panel(kit + "SwapSel", AMBER, 0.85, 1.0)).save(OUT + f"panel_{shape}_swap_sel.png")
    place(panel(kit + "SwapSel", GREEN, 0.85, 1.0)).save(OUT + f"panel_{shape}_swap_sel2.png")
blank = place(panel("advPartyInactive", GREEN, 0.7, 0.4)); blank.save(OUT + "panel_blank.png")   # hueco vacio: apagado

# fondo: rejilla de radar del kit, en verde
bg = np.asarray(Image.open(K + "partybg.png").convert("RGB")).astype(int)
lum = bg.sum(2) / 3; lo, hi = lum.min(), lum.max()
k = (lum - lo) / max(1, hi - lo)
out = np.stack([8 + 30 * k, 22 + 120 * k, 14 + 60 * k], 2).clip(0, 255).astype(np.uint8)
Image.fromarray(out).save(OUT + "bg.png")
# etiquetas en espanol, como en el combate: "PS" (barra de vida 138x14; la barra va en (32, 2)) y "Nv"
from PIL import ImageDraw, ImageFont
TAG = ImageFont.truetype("game/Fonts/power clear bold.ttf", 13)
def text_c(d, cx, cy, t, font, fill):           # centra por la tinta real: Power Clear deja hueco arriba y "mm" lo baja
    x0, y0, x1, y1 = d.textbbox((0, 0), t, font=font, anchor="lt")
    d.text((cx - (x0 + x1) / 2, cy - (y0 + y1) / 2), t, font=font, fill=fill, anchor="lt")
LINE, DARK = (79, 209, 138, 255), (11, 14, 18, 255)
for name, track in (("", (27, 35, 43, 255)), ("_faint", (90, 30, 30, 255)), ("_swap", (90, 70, 20, 255))):
    hb = Image.new("RGBA", (138, 14), (0, 0, 0, 0)); d = ImageDraw.Draw(hb); d.fontmode = "1"
    d.rectangle((0, 0, 137, 13), fill=DARK); d.rectangle((2, 2, 27, 11), fill=LINE)
    text_c(d, 14.5, 6.5, "PS", TAG, DARK); d.rectangle((31, 2, 135, 11), fill=track)
    hb.save(OUT + f"overlay_hp_back{name}.png")
lv = Image.new("RGBA", (22, 14), (0, 0, 0, 0)); d = ImageDraw.Draw(lv); d.fontmode = "1"
text_c(d, 11, 6.5, "Nv", TAG, LINE); lv.save(OUT + "overlay_lv.png")
print("equipo B/N (verde) generado en", OUT)
