#!/usr/bin/env python3
"""Charset de Gemini cuyo paso lateral no anda (dibuja las piernas abiertas en los cuatro pasos; p. ej. Otacon, walk_K) -> paso a mano. Ciclo de Pokemon:
# quieto (piernas juntas bajo el cuerpo), paso, quieto, paso (con la otra pierna delante: la de delante, mas oscura). Fila 2 (izquierda), la de
Gemini con la cabeza alineada (el cuerpo y los brazos de cada paso); fila 3 (derecha), su espejo. De frente y de espaldas, tal cual.
Uso: side_walk.py charset.png salida.png (despues de grid_sample.py, sheet_frames.py y fix_facing.py)"""
import sys
import numpy as np
from PIL import Image
a = np.asarray(Image.open(sys.argv[1]).convert("RGBA").resize((128, 128), Image.NEAREST)).copy(); C = 32
def hx(v): xs = np.nonzero((v[:12, :, 3] > 0).any(0))[0]; return (xs.min() + xs.max()) / 2
def facing_left(v):                                                       # (la cara, a la izquierda de la cabeza: piel en su mitad izquierda)
    h = v[6:12].astype(int); skin = (h[..., 0] > 180) & (h[..., 1] > 120) & (h[..., 2] < 150) & (h[..., 3] > 0)
    xs = np.nonzero(skin.any(0))[0]; return xs.mean() < hx(v)
r = 1 if facing_left(a[C:2 * C, 0:C]) else 2
base = a[r * C:(r + 1) * C, 0:C].copy(); orig = a.copy()
L0 = 26
legs = base[L0:C].copy()
cols = np.nonzero(legs[..., 3].any(0))[0]
gap = [x for x in range(cols.min(), cols.max() + 1) if not legs[1:3, x, 3].any()]
mid = (min(gap) + max(gap)) // 2
front, back = legs.copy(), legs.copy(); front[:, mid:] = 0; back[:, :mid] = 0
def paste(dst, src, dx):
    for y in range(src.shape[0]):
        for x in range(C):
            if src[y, x, 3] and 0 <= x + dx < C: dst[y, x + dx] = src[y, x]
stand = base.copy(); stand[L0:] = 0
paste(stand[L0:], back, -3); paste(stand[L0:], front, 3)                 # piernas juntas (la de delante tapa a la de atras)
stride_a = base.copy()
stride_b = base.copy()
for y in range(L0, C):
    for x in range(mid):
        if stride_b[y, x, 3] and stride_b[y, x, :3].astype(int).sum() > 120: stride_b[y, x, :3] = (stride_b[y, x, :3] * 0.8).astype(np.uint8)
h0 = hx(base)
for c, f in enumerate([stand, stride_a, stand, stride_b]):
    v = orig[r * C:(r + 1) * C, c * C:(c + 1) * C]; v = np.roll(v, int(round(h0 - hx(v))), axis=1)   # (el cuerpo y los brazos de cada paso de
    f = f.copy(); f[:L0] = v[:L0]                                                                  #   Gemini, alineados por la cabeza)
    a[C:2 * C, c * C:(c + 1) * C] = f
    a[2 * C:3 * C, c * C:(c + 1) * C] = f[:, ::-1]
Image.fromarray(a).resize((256, 256), Image.NEAREST).save(sys.argv[2])
print("fila de la izquierda en la hoja:", r + 1)
