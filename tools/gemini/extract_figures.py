#!/usr/bin/env python3
"""Separa figuras de una imagen generada sobre fondo magenta (por su silueta, no por cortes fijos) y las
reduce a pixel art del tamano del juego (color mayoritario por bloque).
  front: la figura mas grande -> lienzo cuadrado (Graphics/Trainers/<X>.png)
  strip: las N figuras mas grandes, de izquierda a derecha, misma escala, alineadas por la base -> tira"""
import numpy as np
from collections import Counter
from PIL import Image
from scipy import ndimage

def mask_of(img):
    a = np.asarray(img.convert("RGB")).astype(int); r, g, b = a[..., 0], a[..., 1], a[..., 2]
    bg = (r > 170) & (b > 170) & (g < 120)                                  # magenta
    sh = (r > 90) & (b > 90) & (g < 80) & (abs(r - b) < 70)                 # sombra magenta oscura
    return ~(bg | sh)

def figures(img, n=None, min_area=4000):
    m = mask_of(img); lab, k = ndimage.label(ndimage.binary_dilation(m, iterations=3))
    objs = []
    for i, sl in enumerate(ndimage.find_objects(lab), 1):
        area = int((lab[sl] == i).sum())
        if area >= min_area: objs.append((area, sl, i))
    objs.sort(key=lambda o: -o[0]); objs = objs[:n] if n else objs
    return sorted(objs, key=lambda o: o[1][1].start), lab, m

def crop(img, sl, lab, i, m):
    y0, y1, x0, x1 = sl[0].start, sl[0].stop, sl[1].start, sl[1].stop
    rgba = np.asarray(img.convert("RGBA")).copy()[y0:y1, x0:x1]
    rgba[..., 3] = np.where((lab[y0:y1, x0:x1] == i) & m[y0:y1, x0:x1], 255, 0)
    r, g, b = [rgba[..., c].astype(int) for c in range(3)]
    tint = (r - g > 20) & (b - g > 20) & (abs(r - b) < 40)                   # borde mezclado con el magenta del fondo
    rgba[tint & (np.maximum(r, b) < 110), :3] = (20, 20, 28)                 # oscuro: era contorno negro
    rgba[tint & (np.maximum(r, b) >= 110), 3] = 0                            # claro: era fondo
    return Image.fromarray(rgba)

def pixelate(fig, scale):
    """Reduce por bloques tomando el color mayoritario (mantiene el pixel nitido)."""
    w, h = max(1, round(fig.width * scale)), max(1, round(fig.height * scale)); a = np.asarray(fig)
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0)); px = out.load(); bs = 1 / scale
    for y in range(h):
        for x in range(w):
            blk = a[int(y * bs):max(int((y + 1) * bs), int(y * bs) + 1), int(x * bs):max(int((x + 1) * bs), int(x * bs) + 1)].reshape(-1, 4)
            op = blk[blk[:, 3] > 0]
            if len(op) * 2 < len(blk): continue
            q = (op[:, :3] // 8) * 8                                           # agrupa colores casi iguales
            px[x, y] = tuple(int(v) for v in Counter(map(tuple, q)).most_common(1)[0][0]) + (255,)
    return out

def front(src, dst, size=128, height=124):
    img = Image.open(src); objs, lab, m = figures(img, 1); _, sl, i = objs[0]
    fig = crop(img, sl, lab, i, m); fig = pixelate(fig, height / fig.height)
    out = Image.new("RGBA", (size, size), (0, 0, 0, 0)); out.alpha_composite(fig, ((size - fig.width) // 2, size - fig.height)); out.save(dst)

def strip(src, dst, n=5, size=160, height=124, keep=0.72, fw=None):
    """Espalda de combate B/N: cada figura cortada a medio muslo, misma escala, alineadas por el cinturon.
    Solo la figura: una Poke Ball suelta en el aire es otra mancha y se queda fuera (la dibuja el juego)."""
    img = Image.open(src); objs, lab, m = figures(img, n)
    figs = [crop(img, sl, lab, i, m) for _, sl, i in objs]
    H1 = figs[0].height; scale = height / (H1 * keep)
    fw = fw or size
    out = Image.new("RGBA", (fw * len(figs), size), (0, 0, 0, 0))
    for k, f in enumerate(figs):
        top = max(0, f.height - int(H1 * 1.2)); cut = f.height - int(H1 * (1 - keep))
        p = pixelate(f.crop((0, top, f.width, cut)), scale)
        low = np.asarray(p).astype(int)[-p.height // 4:]; r, g, b, al = [low[..., c] for c in range(4)]
        tan = (al > 0) & (r > 100) & (g > 80) & (b < 110) & (r - b > 30)      # cinturon y cartucheras
        cx = int(np.nonzero(tan)[1].mean()) if tan.any() else p.width // 2
        out.alpha_composite(p, (k * fw + max(0, min(fw - p.width, (fw // 2) - cx)), size - p.height))
    out.save(dst)

if __name__ == "__main__":
    import sys
    mode, src, dst = sys.argv[1:4]
    if mode == "front": front(src, dst)
    elif mode == "back_bw": strip(src, dst, size=240, height=224, keep=0.62, fw=200)   # espalda a escala B/N (kit BW)
    else: strip(src, dst)
    print("hecho:", dst)
