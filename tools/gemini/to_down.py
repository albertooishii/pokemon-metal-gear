#!/usr/bin/env python3
"""Soldado derrotado de Gemini (tumbado, cabeza a la izquierda, fondo magenta) -> charset como genome_down.png:
la figura reducida a pixeles de arte en vinetas de 48x32 (mas anchas que las del soldado: tumbado ocupa mas), sombra, y estrellitas girando sobre la cabeza
(4 fotogramas, iguales en las 4 filas), luego x2. Uso: to_down.py entrada.png salida.png [px_por_pixel_de_arte]
  o, a un charset ya hecho: to_down.py --estrellas charset.png salida.png hx hy (la cabeza, en pixeles de arte del fotograma)"""
import math, sys, numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from extract_figures import mask_of, pixelate
S = 32; SW = 48

def stars(d, hx, hy, col):
    """las estrellitas girando alrededor de (hx, hy), fotograma col de 4"""
    for k in range(3):
        ang = (col / 4 + k / 3) * 2 * math.pi
        sx, sy = int(hx + 5 * math.cos(ang)), int(hy + 2 * math.sin(ang))
        d.point((sx, sy), fill=(255, 230, 80, 255)); d.point((sx + 1, sy), fill=(255, 250, 200, 255))
        d.point((sx, sy - 1), fill=(255, 230, 80, 255)); d.point((sx, sy + 1), fill=(200, 150, 30, 255))

def stars_on(src, dst, hx, hy):
    """a un charset ya hecho (x2, 4x4 fotogramas iguales), las estrellitas sobre la cabeza (hx, hy en pixeles de arte del fotograma)"""
    im = Image.open(src).convert("RGBA"); im = im.resize((im.width // 2, im.height // 2), Image.NEAREST)
    fw, fh = im.width // 4, im.height // 4
    for col in range(4):
        fr = im.crop((col * fw, 0, (col + 1) * fw, fh)); stars(ImageDraw.Draw(fr), hx, hy, col)
        for row in range(4): im.paste(fr, (col * fw, row * fh))
    im.resize((im.width * 2, im.height * 2), Image.NEAREST).save(dst)

def convert(src, dst, art_px=None):
    """art_px: tamano en px de la imagen de cada pixel de arte (si Gemini ya lo dibujo a escala); si no, se ajusta"""
    im = Image.open(src).convert("RGBA"); a = np.asarray(im).copy()
    a[..., 3] = np.where(mask_of(im), 255, 0)
    r, g, b = [a[..., c].astype(int) for c in range(3)]
    tint = (r - g > 20) & (b - g > 20) & (abs(r - b) < 40)                     # borde mezclado con el magenta
    a[tint & (np.maximum(r, b) < 110), :3] = (20, 20, 28); a[tint & (np.maximum(r, b) >= 110), 3] = 0
    from scipy import ndimage                                                   # la figura mas grande (en una hoja, la primera)
    lab, n = ndimage.label(ndimage.binary_dilation(a[..., 3] > 0, iterations=2))
    big = 1 + int(np.argmax(ndimage.sum(np.ones_like(lab), lab, range(1, n + 1))))
    a[lab != big, 3] = 0
    fig = Image.fromarray(a); fig = fig.crop(fig.getbbox())
    body = pixelate(fig, min((SW - 2) / fig.width, 24 / fig.height, 1 / art_px if art_px else 99))
    sheet = Image.new("RGBA", (SW * 4, S * 4), (0, 0, 0, 0))
    for col in range(4):
        fr = Image.new("RGBA", (SW, S), (0, 0, 0, 0)); d = ImageDraw.Draw(fr)
        x0 = (SW - body.width) // 2; y0 = S - body.height - 2
        d.ellipse((x0, S - 6, x0 + body.width, S - 1), fill=(0, 0, 0, 60))     # sombra
        fr.alpha_composite(body, (x0, y0))
        stars(d, x0 + 7, max(3, y0 - 2), col)                                    # sobre la cabeza
        for row in range(4): sheet.alpha_composite(fr, (col * SW, row * S))
    sheet.resize((SW * 8, S * 8), Image.NEAREST).save(dst)

if __name__ == "__main__":
    if sys.argv[1] == "--estrellas":                                            # to_down.py --estrellas charset.png salida.png hx hy
        stars_on(sys.argv[2], sys.argv[3], int(sys.argv[4]), int(sys.argv[5]))
    else:
        convert(sys.argv[1], sys.argv[2], float(sys.argv[3]) if len(sys.argv) > 3 else None)
