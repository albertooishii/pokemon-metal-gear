#!/usr/bin/env python3
"""Arregla que un personaje 'cambie de lado' al caminar: en la fila de caminar a la izquierda (fila 2 del charset)
cada fotograma se compara (mitad superior: cabeza y torso) con los demas tal cual y en espejo; los que van al reves
que la mayoria se voltean. Despues la fila derecha (3) pasa a ser el espejo de la izquierda.
Uso: fix_facing.py charset.png salida.png"""
import sys, numpy as np
from PIL import Image, ImageOps

def top(fr):
    a = np.asarray(fr).astype(float); bb = fr.getbbox()
    a = a[bb[1]:bb[1] + (bb[3] - bb[1]) // 2, bb[0]:bb[2]]                     # mitad superior de la figura
    return np.asarray(Image.fromarray(a.astype(np.uint8)).resize((24, 16), Image.NEAREST)).astype(float)

def diff(a, b): return np.abs(a - b).mean()

def fix(src, dst):
    im = Image.open(src).convert("RGBA"); C = im.width // 4
    frames = [im.crop((c * C, C, (c + 1) * C, 2 * C)) for c in range(4)]
    tops = [top(f) for f in frames]; mir = [top(ImageOps.mirror(f)) for f in frames]
    # orientacion relativa al fotograma 0: True si hay que voltearlo para que coincida
    flip = [False] + [diff(mir[k], tops[0]) < diff(tops[k], tops[0]) for k in range(1, 4)]
    if sum(flip) > 2: flip = [not f for f in flip]                              # manda la mayoria
    for c, f in enumerate(frames):
        if flip[c]: f = ImageOps.mirror(f)
        im.paste(f, (c * C, C)); im.paste(ImageOps.mirror(f), (c * C, 2 * C))
    im.save(dst); return flip

if __name__ == "__main__":
    print("volteados:", fix(sys.argv[1], sys.argv[2]))
