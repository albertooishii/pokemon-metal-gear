#!/usr/bin/env python3
"""Soldado Genoma de interior con el uniforme verde oliva apagado (MGS1) en vez de gris azulado: mismo dibujo, solo
cambia el tono de la ropa; el pasamontanas (la cabeza) se queda negro. Mapa, combate y caido.
Lee las copias originales de work/backup_sprites/genome_interior_azul/ y escribe en work/blocks/olive/.
Uso: python3 tools/genome_interior_olive.py"""
import colorsys, os
import numpy as np
from PIL import Image
SRC, OUT = "work/backup_sprites/genome_interior_azul/", "work/blocks/olive/"
os.makedirs(OUT, exist_ok=True)
HUE = 72 / 360                                                                   # verde oliva

def olive(px, keep):
    r, g, b, a = px
    if a == 0 or keep: return px
    h, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
    if not (190 / 360 <= h <= 250 / 360) or s < 0.08 or v < 0.24: return px      # solo la ropa gris azulada (lo casi negro, igual)
    s2 = min(0.5, s * 1.15 + 0.08); v2 = v * 0.98
    r2, g2, b2 = colorsys.hsv_to_rgb(HUE, s2, v2)
    return (int(r2 * 255), int(g2 * 255), int(b2 * 255), a)

def recolor(name, frames, head_frac, side=False):                                # side: tumbado, la cabeza a la izquierda
    im = Image.open(SRC + name).convert("RGBA"); a = np.array(im)
    H, W = a.shape[:2]; fh, fw = H // frames[0], W // frames[1]
    out = a.copy()
    for fr in range(frames[0]):
        for fc in range(frames[1]):
            blk = a[fr * fh:(fr + 1) * fh, fc * fw:(fc + 1) * fw]
            ys = np.where(blk[..., 3].max(1) > 0)[0]; xs = np.where(blk[..., 3].max(0) > 0)[0]
            if not len(ys): continue
            head_end = ys.min() + int((ys.max() - ys.min()) * head_frac)
            head_x = xs.min() + int((xs.max() - xs.min()) * 0.5)
            top = ys.min() + int((ys.max() - ys.min()) * 0.10)                         # colores del pasamontanas (arriba del todo)
            head_cols = {tuple(c) for c in blk[ys.min():top].reshape(-1, 4) if c[3] > 0}
            mask_end = ys.min() + int((ys.max() - ys.min()) * (head_frac + 0.08))
            for y in range(fh):
                for x in range(fw):
                    keep = (x < head_x) if side else (y < head_end or (y < mask_end and tuple(blk[y, x]) in head_cols))
                    out[fr * fh + y, fc * fw + x] = olive(tuple(blk[y, x]), keep)
    Image.fromarray(out).save(OUT + name)

recolor("trainer_GENOMESOLDIER_interior.png", (4, 4), 0.56)                      # mapa: 4x4 fotogramas
recolor("GENOMESOLDIER_INTERIOR.png", (1, 1), 0.16)                              # combate: cuerpo entero
recolor("genome_down_interior.png", (4, 4), 0.0, side=True)                      # caido en el suelo (de lado)
print("soldado de interior en verde oliva:", OUT)
