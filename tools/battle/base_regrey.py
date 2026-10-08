#!/usr/bin/env python3
"""Pasa las bases de combate de Gemini (que salen color beis) al gris azulado del suelo de su fondo, conservando la
pintura amarilla. Uso: python3 tools/battle/base_regrey.py base0.png [base1.png ...]  (se sobrescriben)"""
import sys, numpy as np
from PIL import Image
FLOOR = np.array([0.47, 0.53, 0.58])                                            # gris del suelo del Hangar (fondo 2)

def regrey(p):
    a = np.array(Image.open(p).convert("RGBA")).astype(float); rgb = a[..., :3] / 255
    mx, mn = rgb.max(-1), rgb.min(-1); sat = (mx - mn) / (mx + 1e-6)
    yellow = (sat > 0.35) & (rgb[..., 0] > rgb[..., 2] + 0.15) & (rgb[..., 1] > rgb[..., 2] + 0.1) & (mx > 0.45)
    lum = rgb @ [0.3, 0.59, 0.11]
    a[..., :3] = np.clip(np.where(yellow[..., None], rgb, np.clip(lum[..., None] / 0.62, 0, 1.3) * FLOOR), 0, 1) * 255
    Image.fromarray(a.astype(np.uint8)).save(p)

if __name__ == "__main__":
    for p in sys.argv[1:]: regrey(p)
