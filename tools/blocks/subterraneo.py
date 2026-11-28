#!/usr/bin/env python3
"""Piezas de la zona bajo tierra tras el almacen de Raven (MGS1, cap. 22: el Pasaje subterraneo y la base de mantenimiento de REX), comunes a
sus mapas (pasaje_blocks.py, base_blocks.py):
  - recolor: el agua de cueva y la cascada de cueva de Pokemon Anil (piezas de B/N, autotiles animados), en el verde apagado de las aguas
    residuales radiactivas; el borde de roca, al acero azulado de la chapa (como el foso del horno, tools/foso_metal.py);
  - cap_union: muros gruesos vistos desde arriba, de una pieza (la tapa en sombra con su canto solo por fuera: las esquinas casan);
  - green_light: la luz verde del agua (MGS1: todo con una luz verdosa), como el metal fundido del horno (horno.molten_glow): tine lo que tiene
    cerca, mas cuanto mas cerca, en escalones (pixel art, nada borroso), y todo lleva algo de ese tono; lo negro de fuera y el agua, no."""
import numpy as np
from PIL import Image, ImageDraw
from sotano import A, OUT, hexc

ANIL = "referencias/anil/Pokemon Anil v4.14/Graphics/Autotiles/"
GREEN = [hexc(c) for c in ("#152c26", "#20443a", "#2d5a49", "#43765b", "#679879", "#a0c69d", "#d8ecd0")]

def ramp(t):
    t = np.clip(t, 0, 1) * (len(GREEN) - 1); i = np.floor(t).astype(int).clip(0, len(GREEN) - 2); f = (t - i)[..., None]
    g = np.array(GREEN, float); return (g[i] * (1 - f) + g[i + 1] * f).round()

def recolor(src, dst, rim=True, fill=None):
    """el autotile src de Anil, recoloreado, a work/blocks/<dst>.png (lo que es agua, por su luz, a la rampa de verdes; su borde, en acero).
    fill: el agua de dentro, la de B/N del kit (orilla.kit_fill: el mar o una corriente, que se ve correr), en esos verdes, en sus 8
    fotogramas; el borde, el de Anil"""
    a = np.array(Image.open(ANIL + src + ".png").convert("RGBA")); rgb = a[..., :3].astype(float)
    L = rgb @ np.array([0.3, 0.59, 0.11]); vis = a[..., 3] > 0
    water = vis & (rgb[..., 2] > rgb[..., 0] + 25) if rim else vis
    lo, hi = np.percentile(L[water], 1), np.percentile(L[water], 99.5)
    out = a.copy(); out[..., :3][water] = ramp((L[water] - lo) / max(1, hi - lo))
    if rim:                                                                     # (el borde, en el acero de la chapa: horno.blue, algo mas oscuro)
        edge = vis & ~water
        out[..., :3][edge] = np.clip(np.stack([L[edge] * k + c for k, c in ((0.70, 6), (0.78, 10), (0.88, 16))], -1), 0, 255)
    if fill:                                                                    # (8 fotogramas: el agua de B/N; el borde, el del fotograma de Anil)
        from orilla import kit_fill
        n = a.shape[1] // 96; fr = [kit_fill(fill, k) for k in range(8)]
        FL = [f[..., :3].astype(float) @ np.array([0.3, 0.59, 0.11]) for f in fr]; allv = np.concatenate([l[f[..., 3] > 0] for l, f in zip(FL, fr)])
        flo, fhi = np.percentile(allv, 1), np.percentile(allv, 99.5)
        frames = []
        for k in range(8):
            o = out[:, (k % n) * 96:][:, :96].copy(); w = water[:, (k % n) * 96:][:, :96]
            o[..., :3][w] = ramp((FL[k][w] - flo) / max(1, fhi - flo) * 0.42 + 0.24)   # (en la mitad de la rampa: agua, no un estampado)
            frames.append(o)
        out = np.concatenate(frames, 1)
    Image.fromarray(out).save(OUT + dst + ".png"); return dst

def cap_union(F, cs):
    """muros gruesos (las casillas cs) vistos desde arriba, de una pieza: la tapa en sombra y su canto solo donde da a lo que no es muro"""
    R = F.R
    for x, y in cs:
        X0, Y0 = x * A, y * A; n = lambda dx, dy: (x + dx, y + dy) in cs
        R(X0, Y0, X0 + A, Y0 + A, "#2c343a")
        if not n(-1, 0): R(X0, Y0, X0 + 3, Y0 + A, "#262d33"); R(X0, Y0, X0 + 2, Y0 + A, "#3c464d"); R(X0 + 2, Y0, X0 + 3, Y0 + A, "#5a666e")
        if not n(1, 0): R(X0 + A - 3, Y0, X0 + A, Y0 + A, "#262d33"); R(X0 + A - 2, Y0, X0 + A, Y0 + A, "#3c464d")
        if not n(0, -1): R(X0, Y0, X0 + A, Y0 + 3, "#262d33"); R(X0, Y0, X0 + A, Y0 + 2, "#3c464d"); R(X0, Y0 + 2, X0 + A, Y0 + 3, "#5a666e")
        if not n(0, 1): R(X0, Y0 + A - 3, X0 + A, Y0 + A, "#262d33"); R(X0, Y0 + A - 2, X0 + A, Y0 + A, "#3c464d")
        for dx, dy in ((-1, -1), (1, -1), (-1, 1), (1, 1)):                       # (esquinas de dentro: el canto, tambien en el rincon)
            if n(dx, 0) and n(0, dy) and not n(dx, dy):
                cx, cy = X0 + (0 if dx < 0 else A - 2), Y0 + (0 if dy < 0 else A - 2); R(cx, cy, cx + 2, cy + 2, "#3c464d")
    F.blocked |= cs; F.cap_cells |= cs

GLOW, AMBIENT, AMB_F = np.array((84, 178, 116), float), np.array((52, 92, 70), float), 0.06
def green_light(F, water, plain=()):
    """tine F (su suelo y sus capas) con la luz del agua de las casillas water (las de plain, solo con el tono de toda la zona: las tapas de los
    muros, que miran hacia arriba); devuelve green(a, X, Y), para tenir igual baldosas sueltas (a: RGB o RGBA, en su sitio a partir de X, Y px)"""
    from scipy import ndimage
    m = np.zeros((F.AH, F.AW), bool)
    for x, y in water: m[y * A:(y + 1) * A, x * A:(x + 1) * A] = True
    glow_f = (np.round(0.28 * np.exp(-ndimage.distance_transform_edt(~m) / 36) * 12) / 12)[..., None] if m.any() else np.zeros((F.AH, F.AW, 1))
    for x, y in plain: glow_f[y * A:(y + 1) * A, x * A:(x + 1) * A] = 0
    void = np.array(hexc("#0b0e12"))
    def green(a, X=0, Y=0):
        h_, w_ = a.shape[:2]; f = glow_f[Y:Y + h_, X:X + w_]
        lit = (np.abs(a[..., :3].astype(int) - void).sum(-1) > 6)[..., None]   # (lo negro de fuera, no: alli no hay nada)
        t = np.clip(a[..., :3] * (1 - f - AMB_F) + GLOW * f + AMBIENT * AMB_F, 0, 255).astype(np.uint8)
        a[..., :3] = np.where(lit, t, a[..., :3])
        return a
    green(F.G)
    for name in ("obj", "front", "up", "air"):
        setattr(F, name, Image.fromarray(green(np.array(getattr(F, name))), "RGBA"))
    F.d = ImageDraw.Draw(F.obj)
    return green
