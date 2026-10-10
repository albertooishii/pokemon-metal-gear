#!/usr/bin/env python3
"""Retrato de Gemini (fondo magenta) -> retrato de codec 80x96 (Graphics/Pictures/codec_<x>.png).
Dos acabados: color (pixelado, fondo de la pantalla del codec) y verde (tono del monitor del codec con lineas).
Uso: to_codec.py entrada.png salida.png [verde]"""
import sys, numpy as np
from PIL import Image
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from extract_figures import mask_of, pixelate
W, H = 80, 96
BG = (8, 28, 18)

def convert(src, dst, green=False):
    im = Image.open(src).convert("RGBA")
    h = im.height; w = h * W // H                                               # recorte 5:6: centrado a lo ancho o, si la
    if w > im.width: w = im.width; h = w * H // W                               #   imagen es mas estrecha, por arriba (sin
    x0 = (im.width - w) // 2                                                    #   bandas vacias a los lados)
    im = im.crop((x0, 0, x0 + w, h))
    a = np.asarray(im).copy(); a[..., 3] = np.where(mask_of(im), 255, 0)
    r, g, b = [a[..., c].astype(int) for c in range(3)]
    tint = (r - g > 20) & (b - g > 20) & (abs(r - b) < 40)                     # borde mezclado con el magenta
    a[tint & (np.maximum(r, b) < 110), :3] = (20, 20, 28); a[tint & (np.maximum(r, b) >= 110), 3] = 0
    p = pixelate(Image.fromarray(a), W / w).resize((W, H), Image.NEAREST)
    out = Image.new("RGBA", (W, H), BG + (255,)); out.alpha_composite(p)
    if green:
        o = np.asarray(out).astype(float)
        lum = (0.3 * o[..., 0] + 0.59 * o[..., 1] + 0.11 * o[..., 2]) / 255
        lum = np.round(lum * 5) / 5                                             # pocos tonos, como el monitor
        o[..., 0] = 10 + 90 * lum; o[..., 1] = 30 + 225 * lum; o[..., 2] = 20 + 130 * lum
        o[1::2, :, :3] *= 0.8                                                   # lineas de barrido
        out = Image.fromarray(o.clip(0, 255).astype(np.uint8))
    out.save(dst)

if __name__ == "__main__":
    convert(sys.argv[1], sys.argv[2], len(sys.argv) > 3)
