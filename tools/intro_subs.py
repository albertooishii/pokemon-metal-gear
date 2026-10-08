#!/usr/bin/env python3
"""Submarino Discovery y VOA de la intro generados con Gemini (fondo magenta) -> Graphics/Pictures/intro_sub.png
y intro_sdv.png a la escala de pixel del juego (arte a la mitad, ampliado x2).
Uso: python3 tools/intro_subs.py submarino.png voa.png [carpeta_salida]"""
import sys, os
import numpy as np
from PIL import Image
sys.path.insert(0, "tools/gemini")
from extract_figures import mask_of, pixelate

def sprite(src, w):
    im = Image.open(src).convert("RGBA"); a = np.asarray(im).copy(); a[..., 3] = np.where(mask_of(im), 255, 0)
    r, g, b = [a[..., c].astype(int) for c in range(3)]
    a[(r - g > 20) & (b - g > 20) & (abs(r - b) < 40), 3] = 0                  # borde mezclado con el magenta
    f = Image.fromarray(a); f = f.crop(f.getbbox())
    p = pixelate(f, (w // 2) / f.width)
    return p.resize((p.width * 2, p.height * 2), Image.NEAREST)

if __name__ == "__main__":
    out = sys.argv[3] if len(sys.argv) > 3 else "game/Graphics/Pictures"
    os.makedirs(out, exist_ok=True)
    sprite(sys.argv[1], 460).save(f"{out}/intro_sub.png")
    sprite(sys.argv[2], 96).save(f"{out}/intro_sdv.png")
