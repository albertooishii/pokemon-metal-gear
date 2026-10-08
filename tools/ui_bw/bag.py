#!/usr/bin/env python3
"""Mochila con el diseno de Blanco/Negro en verde: se parte de los fondos de Essentials v21 (tools/orig/UI/Bag,
misma distribucion que espera el codigo) y cada zona se repinta: la zona de color del bolsillo con la trama de
cruces del kit Essentials-BW (bagbgdown) en verde, la lista blanca como panel oscuro con filete verde, la franja
de descripcion como acero oscuro y los contornos en verde. Uso: python3 tools/ui_bw/bag.py [carpeta_salida]"""
import sys, os, colorsys
import numpy as np
from PIL import Image
ORIG = "tools/orig/UI/Bag/"
KIT = "referencias/essentials_bw/kit/Graphics/Pictures/Bag/bagbgdown.png"
OUT = (sys.argv[1] if len(sys.argv) > 1 else "game/Graphics/UI/Bag").rstrip("/") + "/"
os.makedirs(OUT, exist_ok=True)

# trama de cruces del kit (azul) -> verde, por luminosidad
kit = np.asarray(Image.open(KIT).convert("RGB")).astype(float)[40:360, 0:500]
kl = kit @ [0.3, 0.59, 0.11]; kl = (kl - kl.min()) / max(1, kl.max() - kl.min())
TEX = np.stack([8 + 26 * kl, 30 + 84 * kl, 20 + 46 * kl], 2)   # verde codec apagado
def tex(h, w):
    reps = (h // TEX.shape[0] + 1, w // TEX.shape[1] + 1, 1)
    return np.tile(TEX, reps)[:h, :w]

PANEL, LINE, LINE_D, STEEL = np.array([8, 20, 14]), np.array([79, 209, 138]), np.array([31, 90, 60]), np.array([20, 30, 26])

def convert(src, dst):
    a = np.asarray(Image.open(src).convert("RGBA")).astype(float)
    rgb = a[..., :3]; out = rgb.copy()
    hsv = np.array([[colorsys.rgb_to_hsv(*(p / 255)) for p in row] for row in rgb])
    s, v = hsv[..., 1], hsv[..., 2]
    pocket = s > 0.25                                   # zona de color del bolsillo (rosa, azul...)
    white = (s <= 0.25) & (v > 0.9)                     # lista de objetos
    light = (s <= 0.25) & (v > 0.6) & ~white            # grises claros: biseles
    mid = (s <= 0.25) & (v > 0.4) & (v <= 0.6)          # franja de descripcion
    dark = (s <= 0.25) & (v <= 0.4)                     # contornos
    t = tex(*rgb.shape[:2])
    out[pocket] = t[pocket] * (0.55 + 0.45 * v[pocket, None])
    out[white] = PANEL
    out[light] = LINE_D
    out[mid] = STEEL + (np.indices(rgb.shape[:2])[0][mid, None] % 2) * 4    # acero con lineas de barrido
    from scipy import ndimage                           # zonas oscuras grandes (barras laterales): acero; las finas: filete
    thick = ndimage.binary_erosion(dark, iterations=2); thick = ndimage.binary_dilation(thick, iterations=2) & dark
    out[dark & ~thick] = LINE; out[thick] = STEEL * 0.7
    # franja de descripcion (y >= 282): se repinta entera; la conversion por zonas dejaba barras laterales y el
    # recuadro del icono con bordes cortados
    ys = np.indices(rgb.shape[:2])[0]
    out[282:] = STEEL + (ys[282:, :, None] % 2) * 4; out[282:284] = LINE; out[284:286] = LINE_D
    im = Image.fromarray(np.dstack([out.clip(0, 255), a[..., 3]]).astype(np.uint8))
    from PIL import ImageDraw
    ImageDraw.Draw(im).rounded_rectangle((16, 304, 79, 367), radius=6, fill=tuple(PANEL) + (255,), outline=tuple(LINE) + (255,), width=2)   # recuadro del icono (centrado en 48, 336)
    im.save(dst)

for i in range(1, 9): convert(f"{ORIG}bg_{i}.png", f"{OUT}bg_{i}.png")
print("mochila B/N (verde) generada en", OUT)
