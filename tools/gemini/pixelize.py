#!/usr/bin/env python3
"""Convierte una imagen generada en pixel art limpio para el juego.
- Quita el fondo (color plano de la esquina, por defecto) -> transparente.
- Recorta, reduce a una rejilla exacta (cols x rows celdas de cell x cell pixeles de arte) con muestreo por moda de color.
- Cuantiza a N colores y opcionalmente escala x2 (escala del juego).
Uso: pixelize.py in.png out.png --cols 4 --rows 4 --cell 32 [--colors 16] [--scale 2] [--tol 60]"""
import argparse
import numpy as np
from PIL import Image

def remove_bg(im, tol):
    a = np.asarray(im.convert("RGBA")).astype(int)
    bg = np.median(np.concatenate([a[0, :, :3], a[-1, :, :3], a[:, 0, :3], a[:, -1, :3]]), axis=0)
    dist = np.abs(a[..., :3] - bg).sum(-1)
    a[..., 3] = np.where(dist < tol, 0, 255)
    return Image.fromarray(a.astype(np.uint8))

def downsample_mode(im, w, h):
    """Cada pixel destino = color mas frecuente (opaco) de su bloque origen; transparente si el bloque es mayoritariamente fondo."""
    a = np.asarray(im); H, W = a.shape[:2]; out = np.zeros((h, w, 4), np.uint8)
    for y in range(h):
        for x in range(w):
            blk = a[y * H // h:(y + 1) * H // h, x * W // w:(x + 1) * W // w].reshape(-1, 4)
            op = blk[blk[:, 3] > 0]
            if len(op) < len(blk) * 0.45: continue
            q = (op[:, :3] // 8).astype(np.int32); key = q[:, 0] * 1024 + q[:, 1] * 32 + q[:, 2]
            vals, cnt = np.unique(key, return_counts=True); best = vals[cnt.argmax()]
            out[y, x, :3] = op[key == best, :3].mean(0); out[y, x, 3] = 255
    return Image.fromarray(out)

def quantize(im, n):
    rgb = im.convert("RGB").quantize(colors=n, method=Image.Quantize.MEDIANCUT).convert("RGB")
    out = np.asarray(im).copy(); out[..., :3] = np.asarray(rgb); return Image.fromarray(out)

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("inp"); ap.add_argument("out")
    ap.add_argument("--cols", type=int, default=1); ap.add_argument("--rows", type=int, default=1); ap.add_argument("--cell", type=int, default=32)
    ap.add_argument("--colors", type=int, default=16); ap.add_argument("--scale", type=int, default=2); ap.add_argument("--tol", type=int, default=60)
    a = ap.parse_args()
    im = remove_bg(Image.open(a.inp), a.tol)
    px = downsample_mode(im, a.cols * a.cell, a.rows * a.cell)
    px = quantize(px, a.colors)
    px.resize((px.width * a.scale, px.height * a.scale), Image.NEAREST).save(a.out); print("guardado", a.out, px.size)
