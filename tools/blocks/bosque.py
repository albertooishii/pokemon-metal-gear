"""Piezas de bosque de la hoja de exterior "ExteriorBosqueCeleste" de Pokemon Anil (a sus pixeles de arte): la hierba, los arboles redondos y
los abetos, el lago con su orilla de tierra y sus esquinas de dentro, y las flores. De color, apagadas (desat, como la Cueva) y, en la isla
Akun, aun mas (muted: los verdes de B/N en los apagados de MGS). Las usan bosque_mew_blocks.py (la vision de Mew), costa_blocks.py y
bosque_blocks.py (la isla Akun)."""
import numpy as np
from PIL import Image
from sotano import A
from bw_cave import desat

SHEET = np.asarray(Image.open("referencias/anil/Pokemon Anil v4.14/Graphics/Tilesets/ExteriorBosqueCeleste.png").convert("RGBA"))[::2, ::2]

def mute(a, k=0.5, mul=(0.9, 0.92, 0.86)):                               # (los verdes de B/N, en los apagados de MGS)
    a = np.array(a, float); g_ = a[..., :3].mean(2, keepdims=True)
    a[..., :3] = ((a[..., :3] * (1 - k) + g_ * k) * mul).clip(0, 255); return a.astype(np.uint8)

def cut(x, y, w, h, muted=False):                                          # (px de arte de la hoja)
    t = desat(SHEET[y:y + h, x:x + w]); return mute(t) if muted else t

def lawn(muted=False): return cut(0, 0, 64, 64, muted)[..., :3]            # la hierba (su dibujo de 4x4)
def tree_pieces(muted=False): return cut(64, 660, 32, 60, muted), cut(96, 660, 32, 60, muted)   # el redondo y el abeto sueltos

def blob(F, cs, base, inner, lawn_min=110):
    """una mancha con orilla, por cuartos, como un autotile: base(c, r), el 3x3 (esquinas, bordes y el centro); inner(qx, qy), las cuatro
    esquinas de dentro. La hierba clara de la pieza (mas clara que lawn_min) no se pinta (se queda la del suelo, que no case con su dibujo);
    las matas oscuras, si"""
    q = A // 2
    for x, y in cs:
        if not (0 <= x < F.W and 0 <= y < F.H): continue                  # (las de fuera del mapa: solo para que siga sin orilla, el rio que sale)
        for qx, qy in ((0, 0), (1, 0), (0, 1), (1, 1)):
            dx, dy = (qx * 2 - 1), (qy * 2 - 1)
            h_, v_, d_ = (x + dx, y) in cs, (x, y + dy) in cs, (x + dx, y + dy) in cs
            if h_ and v_ and not d_: t = inner(qx, qy)
            else: t = base(1 if h_ else 2 * qx, 1 if v_ else 2 * qy)
            src = t[qy * q:(qy + 1) * q, qx * q:(qx + 1) * q, :3].astype(int)
            r_, g_, b_ = src[..., 0], src[..., 1], src[..., 2]
            green = (g_ > r_ + 12) & (g_ > b_ + 12) & (src.mean(2) > lawn_min)
            reg = F.G[y * A + qy * q:y * A + (qy + 1) * q, x * A + qx * q:x * A + (qx + 1) * q]
            reg[~green] = src[~green]

def lake(F, cs, muted=False):                                            # el lago de la hoja (su 3x3 desde (0, 288) y sus esquinas de dentro, (48, 288))
    blob(F, cs, lambda c, r: cut(c * A, 288 + r * A, A, A, muted), lambda qx, qy: cut(48 + qx * A, 288 + qy * A, A, A, muted), 80 if muted else 110)

def trees(F, cells, r, muted=False, round_p=0.55):
    """arboles de 2x2 casillas (cells: la casilla de arriba a la izquierda; el pie, en la fila de abajo), de arriba abajo: cada fila tapa el pie
    de la de detras; se bloquean sus cuatro casillas"""
    rnd, pine = tree_pieces(muted)
    obj = np.array(F.obj)
    for x, y in sorted(cells, key=lambda c: c[1]):
        t = rnd if r.random() < round_p else pine
        X, Y = x * A, (y + 2) * A - t.shape[0]
        sx0, sy0 = max(0, -X), max(0, -Y); ex, ey = min(t.shape[1], F.AW - X), min(t.shape[0], F.AH - Y)
        if ex <= sx0 or ey <= sy0: continue
        src = t[sy0:ey, sx0:ex].astype(float); al = src[..., 3:4] / 255.0
        reg = obj[Y + sy0:Y + ey, X + sx0:X + ex].astype(float)
        reg[..., :3] = src[..., :3] * al + reg[..., :3] * (1 - al); reg[..., 3:] = np.maximum(reg[..., 3:], src[..., 3:])
        obj[Y + sy0:Y + ey, X + sx0:X + ex] = reg.astype(np.uint8)
        F.blocked |= {(x + i, y + j) for i in (0, 1) for j in (0, 1)}
    F.obj = Image.fromarray(obj)
